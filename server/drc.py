"""Running Altium's design rule check from the MCP server.

PCB:DesignRuleCheck opens the modal "Design Rule Checker" dialog and waits
for someone to press "Run Design Rule Check...". No script call runs the
check without it (IPCB_Board.RunBatchDesignRuleCheck exists but fails for
every argument list), so while the bridge command waits, drive_dialog
presses that button from outside Altium. Altium's TXPBitBtn ignores
BM_CLICK; posted mouse messages addressed to the button work.

Cancelling the dialog leaves no violations, exactly like a board that passes.
So a result only counts as a check that ran when the button was pressed and
the dialog closed, and the report Altium writes is read to confirm it.

When copper under a polygon pour has changed since it was poured, Altium
answers the Run press with a "Design Rule Check" message (Run DRC, Cancel,
Repour Polygons and Run DRC) and the check waits on it. drive_dialog presses
Run DRC: the board is checked as it is, its pours not changed, and the
outcome says the message was met.

A rule scope Altium's query compiler cannot compile raises its "... Continue
execution?" box, as the board is opened or as the check runs. ScopeBoxes
answers each with Cancel, which ends that scope only (OK brings the same box
back), and the result warns that any rule with such a scope cannot be taken as
checked (A138, A156).
"""
import asyncio
import ctypes
import os
import re
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Set, Tuple

import pythoncom

import pcb_query
from pcblib_file import _CHILD, _open_root, _read_stream
from sandbox import _process_name, _window_text

DIALOG_CLASS = "TDesignRuleCheckForm"
RUN_BUTTON = "run design rule check"
WM_CLOSE, WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON = 0x0010, 0x0201, 0x0202, 0x0001
# Altium's message when the pours need repouring, and its buttons
REPOUR_CLASS = "TMessageForm"
REPOUR_TITLE = "Design Rule Check"
REPOUR_RUN = "run drc"
REPOUR_REPOUR = "repour polygons and run drc"
REPOUR_CANCEL = "cancel"
# The query compiler's box, and how many of them one check answers: a name no
# rule scope knows can fail again for every object tested
SCOPE_CLASS = "#32770"
SCOPE_END = "Continue execution?"
MAX_SCOPE_BOXES = 20


def button_key(text: str) -> str:
    """A button's caption as compared: no accelerator mark, any case."""
    return text.replace("&", "").strip().lower()


def is_repour_prompt(cls: str, title: str, buttons) -> bool:
    """Whether a window is Altium's repour message, by its class, its title
    and its buttons' captions (Run DRC and Repour Polygons and Run DRC),
    never by the position of a button."""
    keys = {button_key(b) for b in buttons}
    return (cls == REPOUR_CLASS and title.strip() == REPOUR_TITLE
            and REPOUR_RUN in keys and REPOUR_REPOUR in keys)


def is_scope_box(cls: str, text: str) -> bool:
    """Whether a window is the query compiler's box, by its class and the end
    of its text."""
    return cls == SCOPE_CLASS and text.strip().endswith(SCOPE_END)


def find_dialog() -> Optional[int]:
    """The visible Design Rule Checker dialog of X2.EXE, if one is open."""
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    found = []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def top(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            cls = ctypes.create_unicode_buffer(64)
            user32.GetClassNameW(hwnd, cls, 64)
            if cls.value == DIALOG_CLASS and _process_name(hwnd).lower() == "x2.exe":
                found.append(hwnd)
        return True

    user32.EnumWindows(proto(top), 0)
    return found[0] if found else None


def _run_button(dialog: int) -> Optional[int]:
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    found = []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def child(hwnd, _):
        if RUN_BUTTON in _window_text(hwnd).replace("&", "").lower():
            found.append(hwnd)
        return True

    user32.EnumChildWindows(dialog, proto(child), 0)
    return found[0] if found else None


def _class_name(hwnd: int) -> str:
    cls = ctypes.create_unicode_buffer(64)
    ctypes.windll.user32.GetClassNameW(hwnd, cls, 64)
    return cls.value


def find_repour_prompt() -> Optional[Tuple[int, Dict[str, int]]]:
    """Altium's repour message, if one is up: its window and its buttons by
    caption (button_key)."""
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    found = []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def top(hwnd, _):
        if (user32.IsWindowVisible(hwnd) and _class_name(hwnd) == REPOUR_CLASS
                and _window_text(hwnd).strip() == REPOUR_TITLE
                and _process_name(hwnd).lower() == "x2.exe"):
            buttons = {}

            def child(c, _):
                buttons.setdefault(button_key(_window_text(c)), c)
                return True
            user32.EnumChildWindows(hwnd, proto(child), 0)
            if is_repour_prompt(REPOUR_CLASS, REPOUR_TITLE, buttons):
                found.append((hwnd, buttons))
        return True

    user32.EnumWindows(proto(top), 0)
    return found[0] if found else None


def _press(button: int) -> None:
    """Altium's TXPBitBtn ignores BM_CLICK: post a mouse click to it."""
    user32 = ctypes.windll.user32
    user32.PostMessageW(button, WM_LBUTTONDOWN, MK_LBUTTON, 0)
    user32.PostMessageW(button, WM_LBUTTONUP, 0, 0)


def _is_open(hwnd: int) -> bool:
    user32 = ctypes.windll.user32
    return bool(user32.IsWindow(hwnd) and user32.IsWindowVisible(hwnd))


@dataclass
class DialogOutcome:
    pressed: bool = False      # the Run button was pressed and the dialog closed
    cancelled: bool = False    # the dialog would not run and was closed (no check)
    seen: bool = False
    posted: bool = False       # a press of the Run button was sent
    repour_prompt: bool = False     # Altium's repour message was met, Run DRC pressed
    repour_cancelled: bool = False  # it would not take Run DRC and was cancelled (no check)
    notes: List[str] = field(default_factory=list)

    def ran_after_reply(self) -> bool:
        """Whether the check ran, once Altium has replied. The dialog is
        modal, so a reply means it closed. A small board is checked and
        answered within the quarter second the driver waits after a press
        before looking: the driver is then stopped with the press sent and
        the close unseen. A press sent and no close of ours means the press
        closed it. A repour message that was cancelled means no check."""
        if self.repour_cancelled:
            return False
        return self.pressed or (self.posted and not self.cancelled)


@dataclass
class _RepourAnswer:
    window: Optional[int] = None
    presses: int = 0
    last: float = 0.0


def _answer_repour_prompt(outcome: DialogOutcome, state: _RepourAnswer, attempts: int,
                          press_wait: float) -> bool:
    """Press Run DRC on Altium's repour message when it is up; True if it
    is. A message that does not take the press is cancelled after
    `attempts` presses, `press_wait` seconds apart, so Altium is never left
    blocked."""
    prompt = find_repour_prompt()
    if prompt is None:
        return False
    window, buttons = prompt
    if window != state.window:
        state.window, state.presses, state.last = window, 0, 0.0
    now = time.monotonic()
    if state.presses and now - state.last < press_wait:
        return True
    if state.presses < attempts:
        _press(buttons[REPOUR_RUN])
        state.presses += 1
        state.last = now
        outcome.repour_prompt = True
        if state.presses > 1:
            outcome.notes.append(f"repour message: Run DRC press {state.presses - 1} did not close it")
    elif not outcome.repour_cancelled:
        if REPOUR_CANCEL in buttons:
            _press(buttons[REPOUR_CANCEL])
        else:
            ctypes.windll.user32.PostMessageW(window, WM_CLOSE, 0, 0)
        outcome.repour_cancelled = True
        outcome.notes.append(f"the repour message did not take Run DRC after {attempts} presses "
                             "and was cancelled")
    return True


async def drive_dialog(outcome: DialogOutcome, progress_file: Path, keep_alive: float = 5.0,
                       settle: float = 0.6, attempts: int = 3, press_wait: float = 5.0,
                       before_press: Optional[Callable[[], None]] = None, poll: float = 0.25,
                       repour_wait: float = 2.0) -> None:
    """Press Run in the Design Rule Checker dialog when it opens, then keep the
    bridge's progress file fresh while the check runs, so a long check is not
    taken for a hung command, and press Run DRC on Altium's repour message
    when it comes. before_press is called once the dialog is up, before the
    check runs and writes its report. Runs until cancelled by the caller."""
    user32 = ctypes.windll.user32
    repour = _RepourAnswer()
    while not outcome.pressed and not outcome.cancelled:
        dialog = find_dialog()
        if dialog is None:
            await asyncio.sleep(0.2)
            continue
        if not outcome.seen and before_press is not None:
            try:
                before_press()
            except Exception as e:   # never keep the check from running
                outcome.notes.append(f"before the check: {e}")
        outcome.seen = True
        await asyncio.sleep(settle)   # the buttons answer only once the form is up
        for n in range(attempts):
            button = _run_button(dialog)
            if button is None:
                outcome.notes.append("the dialog has no Run Design Rule Check button")
                break
            _press(button)
            outcome.posted = True
            for _ in range(max(1, int(press_wait / 0.25))):
                await asyncio.sleep(0.25)
                # The repour message is Altium's answer to the press: the
                # check goes on once it is answered (below)
                if not _is_open(dialog) or find_repour_prompt() is not None:
                    outcome.pressed = True
                    break
            if outcome.pressed:
                break
            outcome.notes.append(f"press {n + 1} did not close the dialog")
        if not outcome.pressed:
            # Never leave Altium blocked behind a modal dialog
            user32.PostMessageW(dialog, WM_CLOSE, 0, 0)
            outcome.cancelled = True
    touched = None
    while True:
        try:
            _answer_repour_prompt(outcome, repour, attempts, repour_wait)
        except Exception as e:   # never stop keeping the command alive
            outcome.notes.append(f"repour message: {e}")
        now = time.monotonic()
        if touched is None or now - touched >= keep_alive:
            try:
                progress_file.touch()
            except OSError:
                pass
            touched = now
        await asyncio.sleep(poll)


class ScopeBoxes:
    """The query compiler's boxes one check met, and their answer."""

    def __init__(self, cap: int = MAX_SCOPE_BOXES):
        self.cap = cap
        self.cancelled = 0
        self.texts: List[str] = []      # each box's text once, without its question
        self._answering = False

    def handles(self, cls: str, text: str) -> bool:
        """Whether a window is a box answer() takes care of: not before the
        check's script runs, nor past the cap (left open then, as any other)."""
        return self._answering and self.cancelled < self.cap and is_scope_box(cls, text)

    def add(self, text: str) -> None:
        text = " ".join(text.split())
        if text.endswith(SCOPE_END):
            text = text[:-len(SCOPE_END)].strip()
        if text not in self.texts:
            self.texts.append(text)

    async def answer(self, poll: float = 0.1, again: float = 2.0) -> None:
        """Press Cancel on each box as it comes, up to the cap; runs until
        cancelled by the caller. One still up `again` seconds later is
        pressed again."""
        self._answering = True
        last, at = None, 0.0
        try:
            while self.cancelled < self.cap:
                for hwnd, text, _ in pcb_query._error_dialogs():
                    now = time.monotonic()
                    if not is_scope_box(SCOPE_CLASS, text) or (hwnd == last and now - at < again):
                        continue
                    self.cancelled += 1
                    self.add(text)
                    pcb_query._cancel(hwnd)
                    last, at = hwnd, now
                    if self.cancelled >= self.cap:
                        break
                await asyncio.sleep(poll)
        finally:
            self._answering = False

    def warning(self) -> dict:
        """{"scope_warning": ...} for the result, or {} when none came."""
        if not self.texts:
            return {}
        return {"scope_warning": (
            "At least one rule's scope did not compile, so any rule with such a scope cannot be taken as checked, "
            "whatever the violations and the report say of it. Altium's query compiler said: "
            + "; ".join(f'"{t}"' for t in self.texts)
            + ". It does not say which rules: get_pcb_rules lists the scopes. It says so once each time the "
              "board is opened: the next run_drc on the open board is silent about it. Correct them, "
              "then run_drc again.")}


@dataclass
class Check:
    """One run_drc call: what it asked for, and what was seen of its check
    before its reply. Kept while the call waits on a message of Altium's, so
    that the reply read later gets the same handling (A139)."""
    board_path: str
    max_violations: Optional[int]   # None: not given
    rules: List[str]
    nets: List[str]
    area: Optional[list]
    keep_report: bool
    started: float = field(default_factory=time.time)
    outcome: DialogOutcome = field(default_factory=DialogOutcome)
    boxes: ScopeBoxes = field(default_factory=ScopeBoxes)
    # What the board's folder held where the report goes, before the check
    snap: Optional["ReportSnapshot"] = None

    @property
    def filtered(self) -> bool:
        return bool(self.rules or self.nets or self.area is not None)

    @property
    def cut(self) -> bool:
        """Whether only each rule's worst violations are listed (A105)."""
        return self.max_violations is None and not self.filtered

    @property
    def fetch(self) -> int:
        """How many violations the script lists: all Altium kept, up to a
        cap, as the choice among them and each rule's count are made here
        (A167)."""
        return max(FILTER_FETCH, self.max_violations or 0)

    def answered(self, cls: str, title: str, buttons, text: str, pressed: str) -> None:
        """A message of this check's that the caller answered."""
        if is_scope_box(cls, text):
            self.boxes.add(text)
        elif is_repour_prompt(cls, title, buttons) and button_key(pressed) == REPOUR_RUN:
            self.outcome.repour_prompt = True


_RULE_RE = re.compile(r"^Processing Rule : (.*)$")
_COUNT_RE = re.compile(r"^Rule Violations :\s*(\d+)")
_TOTAL_RE = re.compile(r"^Violations Detected :\s*(\d+)")
_WAIVED_RE = re.compile(r"^Waived Violations :\s*(\d+)")
# In the line of a rule that is turned off
DISABLED = "(Disabled)"
# "ERROR : More than 500 violations detected, DRC was stopped"
_ERROR_RE = re.compile(r"^ERROR\s*:\s*(.*)$")


# What a violation's descriptor says about by how much, as Altium writes it:
#   "Clearance Constraint: (0.659mm < 1.27mm) Between Via ... And Via ..."
#   "Width Constraint: Track ... Actual Width = 0.15mm, Target Width = 0.254mm"
# A value close to its limit is written in both units, of which the mils are
# taken, being exact where the millimetres are rounded:
# "(0.3043mm (11.9808mil) < 0.3048mm (12mil))"
_NUM = r"(-?\d+(?:\.\d+)?)\s*(mm|mil|um)(?:\s*\(\s*(-?\d+(?:\.\d+)?)\s*(mm|mil|um)\s*\))?"
_PAIR = re.compile(r"\(\s*" + _NUM + r"\s*([<>]=?)\s*" + _NUM + r"\s*\)")
_ACTUAL = re.compile(r"Actual [\w ]{0,60}?=\s*" + _NUM + r",\s*Target [\w ]{0,60}?=\s*" + _NUM)
# "Board Outline Clearance(Outline Edge): (Collision < 25mil) ..."
_COLLISION = re.compile(r"^[^:]*:\s*\(Collision\b")
# What PrimPrimDistance gives, in mils, for two objects it does not measure
NO_DISTANCE = 99999
_TO_MILS = {"mm": 1 / 0.0254, "mil": 1.0, "um": 0.001 / 0.0254}
# How many violations run_drc fetches from Altium before it filters, cuts and
# counts them
FILTER_FETCH = 5000
# How many it lists: with a filter, and of each rule without one
LIST_FILTERED, LIST_PER_RULE = 200, 3
# How many rules without a line in a stopped report are named, not counted
NAME_NOT_IN_REPORT = 20


# A rule kind's report rows lead with its rule's Descriptor, and where those
# words are not the kind's name (which its violations lead with): the row's
# words and the name, both as rule_key writes them. Read from Altium (A173).
_ROW_WORDS = {
    "matchedlengths": "matchednetlengths",
    "maxviastublength": "maxviastublengthbackdrillingrule",
    "powerplaneconnectrule": "powerplaneconnectstyle",
    "routingtopologyrule": "routingtopology",
    "troutingpriorityrule": "routingpriority",
    "routingvia": "routingviastyle",
    "polygonconnectrule": "polygonconnectstyle",
    "permittedlayers": "permittedlayersrule",
    "netstimulus": "signalstimulus",
    "allowabletopvalue": "signaltopvalue",
    "allowablebasevalue": "signalbasevalue",
    "supplynet": "supplynets",
    "padsandviastofollowthedrillpairssettings": "layerpairs",
    "fanoutcontrolrule": "fanoutcontrol",
    "differentialpairsuncoupledlengthusingthegapconstraints": "differentialpairsrouting",
    "holetohole": "holetoholeclearance",
    "silktosoldermask": "silktosoldermaskclearance",
    "silktosilk": "silktosilkclearance",
    "silkprimitivewithoutsilklayer": "silktoboardregionclearance",
    "boardclearance": "boardoutlineclearance",
    "returnpathconstraints": "returnpath",
    "routingneckdownlength": "routingneckdown",
    "wirebondingruleusingtheconstraints": "wirebonding",
}


def _kind(descriptor: str) -> str:
    # the rule kind leads the descriptor, up to its values or its colon:
    # "Board Outline Clearance(Outline Edge): (Collision < 25mil) ..."
    # A room's row leads with the room's own name
    if descriptor.startswith("Room ") and "(Bounding Region" in descriptor:
        return "Room Definition"
    return re.split(r"[(:]", descriptor, 1)[0].strip()


def rule_key(text: str) -> str:
    """A rule name or kind as compared by the rules filter: any case, without
    spaces, punctuation or a trailing "Constraint", so "Un-Routed Net",
    "UnRoutedNet" and "Un-Routed Net Constraint" are the same. A report row's
    words for a kind are the kind (_ROW_WORDS): "Silk to Silk" is "Silk To
    Silk Clearance Constraint"."""
    key = re.sub(r"[\W_]", "", text.lower())
    if key.endswith("constraint"):
        key = key[:-len("constraint")]
    return _ROW_WORDS.get(key, key)


def _mils(number: str, unit: str, other: Optional[str], other_unit: Optional[str]) -> float:
    """A value of a descriptor in mils: the mils written, in either place,
    else the first unit's value converted."""
    if other_unit == "mil":
        number, unit = other, other_unit
    return round(float(number) * _TO_MILS[unit], 3)


def measurement(descriptor: str) -> dict:
    """The measured and allowed values in a violation's descriptor, in mils:
    {"kind", "actual_mils", "limit_mils", "comparison"}; only "kind" when the
    descriptor gives no numbers."""
    out = {"kind": _kind(descriptor)} if ":" in descriptor else {}
    m = _PAIR.search(descriptor)
    if m:
        out.update(actual_mils=_mils(*m.group(1, 2, 3, 4)), limit_mils=_mils(*m.group(6, 7, 8, 9)),
                   comparison=m.group(5))
        return out
    m = _ACTUAL.search(descriptor)
    if m:
        actual, limit = _mils(*m.group(1, 2, 3, 4)), _mils(*m.group(5, 6, 7, 8))
        out.update(actual_mils=actual, limit_mils=limit, comparison="<" if actual < limit else ">")
    return out


def rule_distance(kind: str, result: dict) -> None:
    """Correct which_rule's distance_mils (A174). It is PrimPrimDistance's,
    which takes a text by its box, half a stroke or more beyond the ink that
    a silk rule measures, and gives NO_DISTANCE for silk and a pad. A silk
    pair that fails gets the violation's own ("violation", its descriptor,
    taken out), 0 for a collision; of one that passes, a text's is given as
    distance_to_text_box_mils."""
    descriptor = result.pop("violation", "")
    if "distance_mils" not in result:
        return
    silk = kind.startswith("silk_")
    figure = _figure(descriptor) if silk else None
    if figure is not None:
        result["distance_mils"] = figure
    elif result["distance_mils"] >= NO_DISTANCE:
        del result["distance_mils"]
    elif silk and "text" in (result["object_a"].get("kind"), result["object_b"].get("kind")):
        result["distance_to_text_box_mils"] = result.pop("distance_mils")


def _figure(descriptor: str) -> Optional[float]:
    """The distance in a violation's descriptor, in mils: 0 for a collision,
    None when it gives none."""
    return 0 if _COLLISION.search(descriptor) else measurement(descriptor).get("actual_mils")


def silk_distances(violations: List[dict]) -> None:
    """Give check_silkscreen's violations their distance_mils from Altium's
    own text for each ("violation", taken out): 0 for silk that touches, none
    for a text on or past the board edge, which Altium calls a collision
    however far off the board it is (A174)."""
    for v in violations:
        figure = _figure(v.pop("violation", ""))
        if figure or (figure == 0 and v.get("rule") != "board_edge"):
            v["distance_mils"] = round(figure, 2)


def _past_limit(v: dict) -> float:
    """How far a violation is past its limit, in mils: objects that touch
    the furthest, one Altium gives no numbers for the least."""
    if "(collision" in v.get("description", "").lower():
        return float("inf")
    return abs(v["actual_mils"] - v["limit_mils"]) if "actual_mils" in v else -1.0


def worst_by_rule(violations: List[dict]) -> List[dict]:
    """Each rule's LIST_PER_RULE violations furthest past its limit, the
    worst first (Altium's order between equals)."""
    rules: Dict[str, List[dict]] = {}
    for v in violations:
        rules.setdefault(v.get("rule", ""), []).append(v)
    return [v for vs in rules.values() for v in sorted(vs, key=_past_limit, reverse=True)[:LIST_PER_RULE]]


def count_by_rule(violations: List[dict]) -> Dict[str, int]:
    return dict(Counter(v.get("rule", "") for v in violations))


def _points(v: dict):
    yield v.get("x_mils"), v.get("y_mils")
    for key in ("primitive1", "primitive2"):
        p = v.get(key) or {}
        yield p.get("x_mils"), p.get("y_mils")


def matches(v: dict, rules=(), nets=(), area=None) -> bool:
    """Whether a violation passes the filters: its rule's name or kind is one
    of rules (as rule_key compares them), a primitive is on one of nets, its
    location is inside area ([x1, y1, x2, y2] in mils from the board origin).
    Whole names, not substrings: "Clearance" is the electrical clearance
    rules, not Hole To Hole Clearance or Silk to Silk (Clearance=0mm)."""
    if rules:
        kind = v.get("kind") or _kind(v.get("description", ""))
        have = {rule_key(v.get("rule", "")), rule_key(kind)} - {""}
        if not have & {rule_key(r) for r in rules}:
            return False
    if nets:
        on = {(v.get(k) or {}).get("net", "").lower() for k in ("primitive1", "primitive2")}
        if not on & {n.lower() for n in nets}:
            return False
    if area is not None:
        x1, x2 = sorted((area[0], area[2]))
        y1, y2 = sorted((area[1], area[3]))
        if not any(x is not None and x1 <= x <= x2 and y1 <= y <= y2 for x, y in _points(v)):
            return False
    return True


def parse_report(text: str) -> dict:
    """Per-rule violation counts and totals from a .drc report, its errors,
    and whether Altium stopped the check at its violation limit."""
    rules, current, errors = [], None, []
    total = waived = None
    for line in text.splitlines():
        line = line.strip()
        m = _ERROR_RE.match(line)
        if m:
            errors.append(m.group(1).strip())
            continue
        m = _RULE_RE.match(line)
        if m:
            current = m.group(1).strip()
            continue
        m = _COUNT_RE.match(line)
        if m and current is not None:
            rules.append({"rule": current, "violations": int(m.group(1))})
            current = None
            continue
        m = _TOTAL_RE.match(line)
        if m:
            total = int(m.group(1))
        m = _WAIVED_RE.match(line)
        if m:
            waived = int(m.group(1))
    return {"violations": total, "waived": waived, "rules": rules, "errors": errors,
            "stopped": any("stopped" in e.lower() for e in errors)}


def narrow_report(report: dict, rules, violations=(), board_rules=()) -> dict:
    """The parsed report cut to the rules a `rules` filter asks for, by the
    same match the violations get (matches): a report entry names its rule
    by kind and settings ("Clearance Constraint (Gap=0.15mm) (All),(All)"),
    not by the rule's own name, so an entry is kept when its kind is one of
    rules; a rule's own name in rules keeps its kind, by the board's rules
    and by the violations (the ones given) that name picked. "rules_omitted" counts the entries
    left out; the totals stay the whole check's."""
    if not rules:
        return report
    kinds = {rule_key(r) for r in rules}
    kinds |= {rule_key(_kind(r["descriptor"]) or r["kind_name"])
              for r in board_rules or () if rule_key(r["name"]) in kinds}
    for v in violations:
        if matches(v, rules):
            kinds.add(rule_key(v.get("kind") or _kind(v.get("description", ""))))
    kept = [r for r in report.get("rules", []) if rule_key(_kind(r["rule"])) in kinds]
    return {**report, "rules": kept, "rules_omitted": len(report.get("rules", [])) - len(kept)}


def not_reached(report: dict, rules, violations=()) -> List[str]:
    """Of the rules asked for, those a stopped report does not show to have
    been checked: no violation of theirs in the report or among the ones
    given. Altium leaves a rule it never reached out of the report or lists
    it with 0, and the report's order is not the check's, so neither says a
    rule is clean (A95)."""
    if not report.get("stopped"):
        return []
    seen = {rule_key(_kind(r["rule"])) for r in report.get("rules", []) if r["violations"]}
    return [r for r in rules
            if rule_key(r) not in seen and not any(matches(v, [r]) for v in violations)]


def no_such_rule(names, board_rules, report: dict, violations=()) -> List[str]:
    """Of the names asked for, those that are no rule of the board: neither a
    rule's own name nor a kind as Altium or the rules filter spells it.
    board_rules: the board's rules as the check's script read them; none
    read, nothing is said of any name (A160)."""
    if not board_rules:
        return []
    known = {rule_key(_kind(r["rule"])) for r in report.get("rules", [])}
    for r in board_rules:
        known |= _rule_names(r)
    known.discard("")
    return [n for n in names if rule_key(n) not in known and not any(matches(v, [n]) for v in violations)]


def batch_kinds(board_path: str) -> Optional[Set[int]]:
    """The kinds of rule the board's batch DRC checks (Altium's rule kind
    numbers), as its file holds them: the Batch column of the Design Rule
    Checker dialog. None when they cannot be read, as of a board never saved."""
    root = options = temp = None
    try:
        with open(board_path, "rb") as f:
            if f.read(4) != b"\xd0\xcf\x11\xe0":     # not a compound file
                return None
        root, temp = _open_root(board_path)
        options = root.OpenStorage("Design Rule Checker Options6", None, _CHILD, None, 0)
        m = re.search(rb"\|RULESETTOCHECK=([^|\x00]*)", _read_stream(options, "Data"))
        return {int(k) for k in m.group(1).split(b",")} if m else None
    except (pythoncom.com_error, OSError, ValueError):
        return None
    finally:
        root = options = None
        if temp:
            try:
                os.remove(temp)
            except OSError:
                pass


def not_in_report(report: dict, board_rules, kinds: Optional[Set[int]]) -> Tuple[List[str], bool]:
    """The board's enabled rules a stopped report has no line for, of the
    kinds its batch DRC checks, and whether those kinds are known: not when
    `kinds` is None or lacks the kind of a rule that has a line (the dialog's
    options changed since the board was saved). Rules of every kind are then
    among them.

    A line gives the rule as its Descriptor does, a disabled one's with
    "(Disabled)" in it. Where the texts differ, a kind with as many lines as
    enabled rules has none missing."""
    if not report.get("stopped") or not board_rules:
        return [], True
    lines, on, absent = _without_line(report, board_rules)
    known = kinds is not None and all(r["kind"] in kinds for r, text in on if text in lines)
    return [r["name"] for r in absent if not known or r["kind"] in kinds], known


def _without_line(report: dict, board_rules) -> Tuple[List[str], list, List[dict]]:
    """The report's lines of enabled rules, the board's enabled rules as
    (rule, descriptor), and those of them the report has no line for."""
    lines = [" ".join(r["rule"].split()) for r in report.get("rules", []) if DISABLED not in r["rule"]]
    on = [(r, " ".join(r["descriptor"].split())) for r in board_rules
          if r["enabled"] and DISABLED not in r["descriptor"]]
    lines_of = Counter(rule_key(_kind(line)) for line in lines)
    rules_of = Counter(rule_key(_kind(text)) for _, text in on)
    absent = []
    for r, text in on:
        key = rule_key(_kind(text))
        if text not in lines and lines_of[key] < rules_of[key]:
            absent.append(r)
    return lines, on, absent


def not_checked(report: Optional[dict], names, board_rules) -> List[str]:
    """Of the names asked for, those whose enabled rules of the board all have
    no line in a finished check's report: this DRC did not check them, so 0
    violations of theirs is not a result (A164). Nothing is said without a
    report, or of a stopped one (not_reached)."""
    if report is None or report.get("stopped") or not board_rules:
        return []
    _, on, absent = _without_line(report, board_rules)
    out = []
    for name in names:
        mine = [r for r, _ in on if rule_key(name) in _rule_names(r)]
        if mine and all(r in absent for r in mine):
            out.append(name)
    return out


def all_disabled(names, board_rules) -> List[str]:
    """Of the names asked for, those whose rules on the board are all
    disabled: no check looks at them, so 0 violations of theirs is not a
    result (A168). A rule's own name counts that rule alone, though others of
    its kind are enabled."""
    out = []
    for name in names:
        mine = [r for r in board_rules or () if rule_key(name) in _rule_names(r)]
        if mine and not any(r["enabled"] and DISABLED not in r["descriptor"] for r in mine):
            out.append(name)
    return out


def _rule_names(rule: dict) -> Set[str]:
    """The keys a board's rule is asked for by: its own name, and its kind as
    Altium or the rules filter spells it."""
    return {rule_key(rule["name"]), rule_key(rule["kind_name"]), rule_key(_kind(rule["descriptor"]))} - {""}


def unknown_counts(report: dict) -> dict:
    """A stopped report's 0 counts as None: unknown, not clean."""
    if not report.get("stopped"):
        return report
    return {**report, "rules": [r if r["violations"] else {**r, "violations": None}
                                for r in report.get("rules", [])]}


REPORT_SUFFIXES = (".drc", ".html")
# How long a report Altium still holds is tried again before it is left
DELETE_WAIT = 6.0


def report_names(board_stem: str) -> List[str]:
    """The files Altium's check writes for a board: its report and the
    report's page."""
    return [f"Design Rule Check - {board_stem}{suffix}" for suffix in REPORT_SUFFIXES]


def _report_folders(root: Path):
    """The folders a board's report is looked for in: the board's own, the
    folders in it (the project's output folder) and the folders in those."""
    yield root
    try:
        level1 = [p for p in root.iterdir() if p.is_dir()]
    except OSError:
        return
    for folder in level1:
        yield folder
    for folder in level1:
        try:
            yield from (p for p in folder.iterdir() if p.is_dir())
        except OSError:
            pass


def find_report(board_path: str, since: float, snap: Optional["ReportSnapshot"] = None,
                suffix: str = ".drc") -> Optional[Path]:
    """The .drc report written for this board after `since`. Altium writes it
    beside the board, or into the project's output folder.

    A file's time can lag the clock (by up to 2 s on FAT), hence the slack.
    It lets a report made just before the call through, so one that was there
    before the check (`snap`) counts only when written since (A157).
    suffix ".html": the report's page instead."""
    board = Path(board_path)
    if not board.parent.is_dir():
        return None
    candidates = []
    name = report_names(board.stem)[REPORT_SUFFIXES.index(suffix)]
    for folder in _report_folders(board.parent):
        p = folder / name
        try:
            if p.stat().st_mtime >= since - 2 and written_since(p, snap):
                candidates.append(p)
        except OSError:
            pass
    return max(candidates, key=lambda p: p.stat().st_mtime) if candidates else None


def _key(path) -> str:
    return os.path.normcase(os.path.abspath(str(path)))


@dataclass
class ReportSnapshot:
    """What a board's folder held, where its report goes, before a check."""
    board: str
    root: Path
    folders: Set[str]                               # _key of each folder there
    files: Dict[str, Tuple[bytes, int, int]]        # an earlier report: bytes, atime_ns, mtime_ns


# What a call that could not delete its report left: a file by its size and
# time as left, and a folder it made. A later call takes them for its own to
# clear, never for the user's: a file the user changed or a folder holding
# anything else is the user's again (A96). Kept for the server's life.
_left_files: Dict[str, Tuple[int, int]] = {}
_left_folders: Set[str] = set()


def _is_left_file(p: Path) -> bool:
    try:
        st = p.stat()
    except OSError:
        return False
    return _left_files.get(_key(p)) == (st.st_size, st.st_mtime_ns)


def _is_left_folder(folder: Path) -> bool:
    if _key(folder) not in _left_folders:
        return False
    try:
        return all(c.is_file() and _is_left_file(c) for c in folder.iterdir())
    except OSError:
        return False


def written_since(report: Path, snap: Optional[ReportSnapshot]) -> bool:
    """Whether a report found is a new one: neither one an earlier call left
    nor the earlier one `snap` holds, unchanged in both time and content."""
    if _is_left_file(report):
        return False
    earlier = snap.files.get(_key(report)) if snap is not None else None
    if earlier is None:
        return True
    data, _, mtime = earlier
    try:
        return report.stat().st_mtime_ns != mtime or report.read_bytes() != data
    except OSError:
        return False


def snapshot_reports(board_path: str) -> Optional[ReportSnapshot]:
    """The folders a check may write the board's report into and the report
    files already there, so remove_report can leave them as they were. A
    folder or file an earlier call left (see _left_files) is not recorded: it
    is not the user's, and goes with this call's report."""
    root = Path(board_path).parent
    if not root.is_dir():
        return None
    folders, files = set(), {}
    for folder in _report_folders(root):
        if folder != root and _is_left_folder(folder):
            continue
        folders.add(_key(folder))
        for name in report_names(Path(board_path).stem):
            p = folder / name
            if _is_left_file(p):
                continue
            try:
                st = p.stat()
                files[_key(p)] = (p.read_bytes(), st.st_atime_ns, st.st_mtime_ns)
            except OSError:
                pass
    return ReportSnapshot(board_path, root, folders, files)


def remove_report(report: Path, snap: Optional[ReportSnapshot], wait: float = 0.0) -> dict:
    """Leave the folder as `snap` found it: the report this check wrote and its
    page are deleted, or, where an earlier report was, put back as it was;
    then the folders the check made for them, when empty. {"deleted": True},
    with "restored" when an earlier report was put back and "folder_left"
    when a folder the check made held something else; {"deleted": False,
    "delete_error": why} when the report stays. A file Altium still holds
    (WinError 32) is tried again for up to `wait` seconds; one that stays is
    marked, with the folders made for it, so the next call clears it instead
    of putting it back as the user's (A96), and the result says so."""
    if snap is None:
        return {"deleted": False, "delete_error": "what the folder held before the check is not known"}
    root = _key(snap.root)
    made = []
    folder = report.parent
    while _key(folder) != root:
        if folder.parent == folder:
            return {"deleted": False, "delete_error": "the report is not in the board's folder"}
        if _key(folder) not in snap.folders:
            made.append(folder)
        folder = folder.parent
    deadline = time.monotonic() + wait
    while True:
        out = {"deleted": True}
        try:
            for suffix in REPORT_SUFFIXES:
                p = report.with_suffix(suffix)
                earlier = snap.files.get(_key(p))
                if earlier is not None:
                    data, atime, mtime = earlier
                    if not p.is_file() or p.read_bytes() != data:
                        p.write_bytes(data)
                    os.utime(p, ns=(atime, mtime))
                    out["restored"] = True
                elif p.exists():
                    p.unlink()
            break
        except OSError as e:
            if time.monotonic() >= deadline:
                return _mark_left(report, snap, made, str(e))
            time.sleep(0.5)
    for folder in made:   # the deepest first
        try:
            folder.rmdir()
        except OSError:
            out["folder_left"] = str(folder)
            break
    for suffix in REPORT_SUFFIXES:
        _left_files.pop(_key(report.with_suffix(suffix)), None)
    for folder in made:
        _left_folders.discard(_key(folder))
    return out


def _mark_left(report: Path, snap: ReportSnapshot, made: List[Path], why: str) -> dict:
    """The result of a report that could not be deleted; what this call wrote
    is marked as its own, to be cleared by the next call."""
    left = []
    for suffix in REPORT_SUFFIXES:
        p = report.with_suffix(suffix)
        if _key(p) in snap.files:
            continue   # the user's earlier report: not marked
        try:
            st = p.stat()
        except OSError:
            continue
        _left_files[_key(p)] = (st.st_size, st.st_mtime_ns)
        left.append(p)
    for folder in made:
        _left_folders.add(_key(folder))
    where = made[-1] if made else (left[0].parent if left else report.parent)
    return {"deleted": False,
            "delete_error": f"{why}. What this call wrote is left in {where}: the next run_drc "
                            "on this board removes it, not as an earlier report."}
