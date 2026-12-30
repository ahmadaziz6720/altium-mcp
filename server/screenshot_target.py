"""What get_screenshot captures, said precisely.

`target` names one thing on screen, and the capture shows exactly that:

    current              the Altium window as it is now; nothing is switched
    document             the active document's editing area; nothing is switched
    document:<name>      that document's editing area. <name> is a file name
                         (PD_Mon.SchDoc) or a full path. Only an open document,
                         unless open_if_closed; the previously active document
                         is brought back afterwards, and one that had to be
                         opened is closed again (when it has no changes).
    dialog               the topmost Altium dialog or popup
    panel:<name>         one panel, e.g. panel:Projects or panel:Components
    region:x,y,w,h       a rectangle inside Altium's main window, in pixels of
                         a 'current' capture (0,0 is its top left corner).
                         Nothing outside Altium's main window is ever captured.

The pure parts (parsing, choosing a window, clipping) are here so they can be
tested without Altium; the window walking needs pywin32 and runs on Windows.
"""
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from altium_files import long_path

KINDS = ("current", "document", "dialog", "panel", "region")

# Top-level windows of Altium that are never a dialog
FRAME_CLASSES = {"TDocumentForm", "TApplication"}
# Smaller than this, a top-level window is a tooltip or a hint, not a dialog
MIN_DIALOG_SIZE = 60
# A panel undocked from Altium's main window is a top-level window of this class
FLOATING_PANEL_CLASSES = {"TClientBarControl"}
# The Windows shell's window for a taskbar preview, among others
TASKBAR_PREVIEW_CLASS = "XamlExplorerHostIslandWindow"
# Altium's document kinds by file extension
DOCUMENT_KINDS = {".schdoc": "SCH", ".pcbdoc": "PCB", ".schlib": "SCHLIB",
                  ".pcblib": "PCBLIB", ".outjob": "OUTPUTJOB"}

Rect = Tuple[int, int, int, int]  # left, top, right, bottom


@dataclass
class Target:
    kind: str                         # one of KINDS
    name: str = ""                    # document or panel name
    region: Optional[Rect] = None     # for kind == "region"

    def describe(self) -> str:
        if self.kind == "region":
            l, t, r, b = self.region
            return f"region:{l},{t},{r - l},{b - t}"
        return f"{self.kind}:{self.name}" if self.name else self.kind


class TargetError(ValueError):
    pass


def parse_target(target: Optional[str]) -> Target:
    """Read the target string. An empty target means 'current'."""
    text = (target or "").strip()
    if not text:
        return Target("current")
    kind, sep, rest = text.partition(":")
    kind = kind.strip().lower()
    rest = rest.strip()
    if kind not in KINDS:
        raise TargetError(f"Unknown screenshot target '{text}'. Use one of: current, document, "
                          f"document:<file name or path>, dialog, panel:<name>, region:x,y,w,h")
    if kind in ("current", "dialog"):
        if rest:
            raise TargetError(f"'{kind}' takes no name (got '{text}')")
        return Target(kind)
    if kind == "document":
        return Target("document", rest)
    if kind == "panel":
        if not rest:
            raise TargetError("panel needs a name, e.g. panel:Projects")
        return Target("panel", rest)
    # region
    parts = [p.strip() for p in rest.split(",")]
    if len(parts) != 4:
        raise TargetError(f"region needs x,y,width,height (got '{rest}')")
    try:
        x, y, w, h = (int(round(float(p))) for p in parts)
    except ValueError:
        raise TargetError(f"region values must be numbers (got '{rest}')")
    if w <= 0 or h <= 0:
        raise TargetError(f"region width and height must be positive (got {w}x{h})")
    return Target("region", region=(x, y, x + w, y + h))


def implied_view_type(target: Optional[str], view_type: Optional[str],
                      zoom_to: Optional[Sequence[str]]) -> Optional[str]:
    """view_type to go by. zoom_to on its own means a board, as it always has."""
    if zoom_to and not (target and target.strip()) and not (view_type and view_type.strip()):
        return "pcb"
    return view_type


def resolve(target: Optional[str], view_type: Optional[str]) -> Optional[Target]:
    """The target to capture, or None for the old view_type behaviour.

    view_type alone keeps working as before ('pcb'/'sch' bring a document of
    that kind to the front); target wins when both are given.
    """
    if target and target.strip():
        return parse_target(target)
    if view_type and view_type.strip():
        return None
    return Target("current")


@dataclass
class Win:
    """A window as seen by the walker: enough to choose one without win32."""
    hwnd: int
    cls: str
    text: str
    rect: Rect
    parent_cls: str = ""
    children: List["Win"] = field(default_factory=list)
    pid: int = 0
    taskbar_preview: bool = False

    @property
    def width(self) -> int:
        return self.rect[2] - self.rect[0]

    @property
    def height(self) -> int:
        return self.rect[3] - self.rect[1]


def should_return_foreground(previous_pid: int, front_pid: int, altium_pids: Set[int]) -> bool:
    """Altium is in front and another program was before: hand the foreground
    back. Not when Altium was in front anyway, or the user has moved on."""
    return bool(previous_pid) and previous_pid not in altium_pids and front_pid in altium_pids


def pick_main_window(top_windows: Sequence[Win], altium_pids: Set[int]) -> Optional[Win]:
    """Altium's main frame: the largest window of an Altium process with its
    name in the title. The title alone is not enough: a maximised browser tab
    called 'Altium...' has it too."""
    frames = [w for w in top_windows if w.pid in altium_pids and "Altium" in w.text]
    return max(frames, key=lambda w: w.width * w.height, default=None)


def pick_dialog(top_windows: Sequence[Win]) -> Optional[Win]:
    """The topmost Altium window that is a dialog. top_windows is in z-order,
    topmost first, as EnumWindows lists them."""
    for w in top_windows:
        if w.cls in FRAME_CLASSES:
            continue
        if w.width < MIN_DIALOG_SIZE or w.height < MIN_DIALOG_SIZE:
            continue
        return w
    return None


def _norm(s: str) -> str:
    return " ".join((s or "").split()).lower()


def panel_names(children: Sequence[Win]) -> List[str]:
    """Names of the visible panels: TViewComponent windows that are not a
    document view (those sit on a TdxTabSheet)."""
    names = []
    for c in children:
        if c.cls == "TViewComponent" and c.parent_cls != "TdxTabSheet" and c.text \
                and c.width > 0 and c.height > 0 and c.text not in names:
            names.append(c.text)
    return names


def pick_panel(children: Sequence[Win], name: str) -> Optional[Win]:
    want = _norm(name)
    for c in children:
        if c.cls == "TViewComponent" and c.parent_cls != "TdxTabSheet" \
                and _norm(c.text) == want and c.width > 0 and c.height > 0:
            return c
    return None


def document_views(children: Sequence[Win]) -> List[Win]:
    """The visible document editing areas (one, or more when split)."""
    return [c for c in children
            if c.cls == "TViewComponent" and c.parent_cls == "TdxTabSheet"
            and c.width > 0 and c.height > 0]


def _file_name(path_or_name: str) -> str:
    return path_or_name.replace("/", "\\").rsplit("\\", 1)[-1]


def pick_document_view(children: Sequence[Win], document: str) -> Optional[Win]:
    """The editing area showing `document` (a file name or a path). Altium
    titles the view with the sheet number in front, e.g. '[24] PD_Mon.SchDoc'.
    An empty `document` means the active one: the only, or first, visible view."""
    views = document_views(children)
    if not document:
        return views[0] if views else None
    for v in views:
        if _titles(v.text, document):
            return v
    return None


def _titles(title: str, document: str) -> bool:
    """Whether a document view's window title names `document`."""
    want = _norm(_file_name(document))
    title = _norm(title)
    if title.endswith("*"):   # a view with unsaved changes: 'Board.PcbDoc *'
        title = title[:-1].rstrip()
    return title == want or title.endswith(" " + want) or title.endswith("]" + want)


def holds_document(children: Sequence[Win], document: str) -> bool:
    """Whether an editor window, by its child windows, holds a tab of
    `document`, shown or behind another tab (a hidden tab's view has no size)."""
    return any(c.cls == "TViewComponent" and c.parent_cls == "TdxTabSheet" and _titles(c.text, document)
               for c in children)


def view_type_refusal(children: Sequence[Win], focused: str) -> Optional[str]:
    """Why a view_type capture is refused, or None. It copies Altium's main
    window, and Altium names the document it has focused: with the documents
    split over two editor windows that one can be in the other window (A90).
    children are the main window's; no focused document, nothing to check."""
    if not focused or pick_document_view(children, focused) is not None:
        return None
    shown = ", ".join(view_document(v.text) for v in document_views(children)) or "no document"
    name = _file_name(focused)
    return (f"Nothing was captured: Altium has {name} focused, but its main window, which a "
            f"view_type capture copies, shows {shown}; {name} is in another editor window. "
            f"Capture a document of the main window with target=\"document:<name>\", or bring "
            f"{name} into the main window, and try again.")


def focus_not_restored(refusal: str, focused: str, now: Optional[str], error: Optional[str] = None) -> str:
    """The refusal of view_type_refusal when the focus, moved by bringing the
    main window up, could not be put back on `focused` (A129): it says where
    it is now. `now` is Altium's focused document, or the main window's when
    Altium could not be asked."""
    name = _file_name(focused)
    where = _file_name(now) if now else "another document"
    why = f" ({error})" if error else ""
    return f"{refusal} Altium's focus moved to {where} and could not be put back on {name}{why}."


def focus_params(t: Target, zoom_to, open_if_closed: bool) -> Dict:
    """The focus_document request for a document target. The path goes the way
    Altium writes it: as written, an open document may not be recognised, and
    open_if_closed would then open a second copy of it. zoom_to is a list of
    designators, or "board" for the whole board outline. A named sheet is
    fitted whole (fit_sheet); the request that brings a document back after the
    capture is not made here, so its view stays."""
    params = {"path": long_path(t.name), "open_if_closed": "true" if open_if_closed else "false"}
    if t.name:
        params["fit_sheet"] = "true"
    if zoom_to == "board":
        params["zoom_board"] = "true"
    elif zoom_to:
        params["designators"] = list(zoom_to)
    return params


def view_document(title: Optional[str]) -> str:
    """The file name in a document view's title: Altium puts the sheet number
    in front ('[24] PD_Mon.SchDoc') and marks unsaved changes with a star."""
    text = (title or "").strip()
    if text.startswith("[") and "]" in text:
        text = text.split("]", 1)[1]
    return text.rstrip(" *").strip()


def document_kind(name: str) -> str:
    """Altium's kind for a file name, '' for anything else."""
    return DOCUMENT_KINDS.get(os.path.splitext(name or "")[1].lower(), "")


def captured_metadata(t: Target, document: Optional[str], kind: Optional[str],
                      view_title: Optional[str]) -> Dict:
    """What was captured, under the keys view_type captures report too.

    document and kind are what Altium said, when it was asked; otherwise the
    view's title tells. All None for a dialog, panel or region: no document.
    """
    if t.kind not in ("current", "document"):
        return {"captured_kind": None, "captured_document": None, "view_type": None}
    name = _file_name(document) if document else view_document(view_title)
    kind = (kind or document_kind(name)).upper()
    return {"captured_kind": kind or None, "captured_document": name or None,
            "view_type": {"PCB": "pcb", "SCH": "sch"}.get(kind)}


def clip(rect: Rect, bounds: Rect) -> Optional[Rect]:
    """rect cut to bounds, or None when nothing is left."""
    l, t = max(rect[0], bounds[0]), max(rect[1], bounds[1])
    r, b = min(rect[2], bounds[2]), min(rect[3], bounds[3])
    if r <= l or b <= t:
        return None
    return (l, t, r, b)


def region_in_window(region: Rect, window: Rect) -> Rect:
    """Screen rectangle of a region given relative to Altium's main window.

    `window` is the window's rectangle on screen as a 'current' capture takes
    it, so region coordinates are pixels of that capture. A region that does
    not lie entirely inside the window is refused, never cut or moved:
    get_screenshot captures nothing outside Altium.
    """
    l, t, r, b = region
    wl, wt, wr, wb = window
    width, height = wr - wl, wb - wt
    if l < 0 or t < 0 or r > width or b > height:
        raise TargetError(
            f"region:{l},{t},{r - l},{b - t} is not inside Altium's main window "
            f"({width}x{height}). Give x,y,w,h in pixels of a 'current' capture.")
    return (wl + l, wt + t, wl + r, wt + b)


def covering(rect: Rect, above: Sequence[Win]) -> List[Win]:
    """Windows of other programs that lie over part of rect.

    `above` are the windows above the captured one in z-order, without
    Altium's own. A screen copy would show any of them, so a capture with
    one in the way is refused: get_screenshot captures nothing but Altium.
    """
    return [w for w in above if clip(w.rect, rect) is not None]


def shell_window_rect(rect: Rect, region: Optional[Rect]) -> Rect:
    """The part of the screen a window of the Windows shell draws on: the box
    of its region (relative to the window), or rect when it has none. The
    window of a taskbar preview is as large as the monitor, its region only
    the preview; by its rect every capture on that monitor would be refused."""
    if region is None:
        return rect
    l, t = rect[:2]
    return clip((l + region[0], t + region[1], l + region[2], t + region[3]), rect) or (l, t, l, t)


def is_taskbar_preview(cls: str, region: Optional[Rect]) -> bool:
    """Whether a shell window is the preview over a taskbar button, by its
    class and region (see shell_window_rect). Alt+Tab and Task View are
    windows of that class too, with no region."""
    return cls == TASKBAR_PREVIEW_CLASS and region is not None


def covering_error(programs: Sequence[str], taskbar_preview: bool = False) -> str:
    """Why a covered capture was refused. Names only the programs (e.g.
    chrome.exe), never window titles: those can carry anything the user has
    open, such as a mail subject or an address. A taskbar preview over the
    area is said on its own, as it cannot be moved away (A176)."""
    close = "Close it by moving the pointer off it, or onto its taskbar button and off again"
    if taskbar_preview and not programs:
        return f"Nothing was captured: a taskbar preview lies over the area. {close}, and try again."
    names = []
    for p in programs:
        p = p or "another program"
        if p not in names:
            names.append(p)
    shown = ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")
    return (f"Nothing was captured: Altium is not in front, a window of {shown} lies over "
            f"the area. Bring Altium to the front, or move that window away, and try again."
            + (f" A taskbar preview lies there too. {close}." if taskbar_preview else ""))


def altium_windows(top_windows: Sequence[Win], frame_hwnd: int, frame_enabled: bool) -> List[Dict]:
    """Altium's own windows besides its main frame, topmost first, as
    {hwnd, class, title, rect, kind, modal}: kind "panel" for a floating
    panel, "dialog" for anything else. A dialog is modal when the main frame
    is disabled, which is what a modal dialog does to the window it belongs
    to. Tooltips, hints and Altium's hidden helper windows are left out.
    The titles are Altium's own, so they may be reported."""
    out = []
    for w in top_windows:
        if w.hwnd == frame_hwnd or w.cls in FRAME_CLASSES \
                or w.width < MIN_DIALOG_SIZE or w.height < MIN_DIALOG_SIZE:
            continue
        panel = w.cls in FLOATING_PANEL_CLASSES
        out.append({"hwnd": w.hwnd, "class": w.cls, "title": w.text, "rect": list(w.rect),
                    "kind": "panel" if panel else "dialog", "modal": not panel and not frame_enabled})
    return out


def _area(r: Rect) -> int:
    return max(0, r[2] - r[0]) * max(0, r[3] - r[1])


def altium_windows_over(rect: Rect, windows: Sequence[Dict]) -> Tuple[Optional[str], List[Dict]]:
    """(why a capture of rect is refused, or None; the floating panels over it).

    Altium's own windows are above its main frame, so a screen copy shows
    any of them that lies over the area. A dialog there refuses the capture:
    it is what Altium is showing, not the view asked for. A floating panel
    only gets a warning, with the share of the capture it covers in
    covers_percent: get_screenshot can hide it for the capture instead.
    """
    over = []
    for w in windows:
        part = clip(tuple(w["rect"]), rect)
        if part is not None:
            over.append(dict(w, covers_percent=round(100 * _area(part) / max(1, _area(rect)))))
    dialogs = [w for w in over if w["kind"] != "panel"]
    if dialogs:
        d = dialogs[0]
        return (f"Nothing was captured: Altium's {'modal ' if d['modal'] else ''}dialog "
                f"'{d['title']}' ({d['class']}) lies over the area. Capture it with target=\"dialog\", "
                f"or close it with dismiss_dialog, and try again.", [])
    return None, over


def panel_warning(panel: Dict) -> str:
    return (f"Altium's floating panel '{panel['title'] or panel['class']}' covers about "
            f"{panel['covers_percent']}% of the capture. Pass hide_floating_panels=true to hide it "
            f"for the capture, or dock it in Altium.")


def dismissable(windows: Sequence[Dict], hwnd_or_title) -> Tuple[Optional[Dict], str]:
    """(the Altium dialog to dismiss, "") or (None, why not). Only a dialog
    from altium_windows: never the main frame, a panel or another program."""
    dialogs = [w for w in windows if w["kind"] == "dialog"]
    try:
        found = [w for w in dialogs if w["hwnd"] == int(str(hwnd_or_title).strip())]
    except ValueError:
        found = []
    if not found:   # a title, which may also be all digits
        want = _norm(str(hwnd_or_title))
        found = [w for w in dialogs if _norm(w["title"]) == want]
    if len(found) == 1:
        return found[0], ""
    open_ = ", ".join(f"{w['hwnd']} '{w['title']}'" for w in dialogs) or "none"
    if not found:
        return None, f"No open Altium dialog is {hwnd_or_title!r}. Open dialogs: {open_}"
    return None, f"Several Altium dialogs are titled {hwnd_or_title!r}; give the hwnd. Open dialogs: {open_}"


def blocking_dialog(windows: Sequence[Dict], is_ours) -> Optional[Dict]:
    """The dialog a stuck script waits on (A112): the topmost modal dialog of
    altium_windows that is_ours(title) does not claim (the server's own
    resident form shows as a modal dialog while Altium runs a modal loop)."""
    return next((w for w in windows if w["kind"] == "dialog" and w["modal"]
                 and not is_ours(w["title"])), None)


def wedge_view(frame_title: str, frame_class: str, windows: Sequence[Dict], texts: Dict[int, str],
               is_ours) -> Dict:
    """What Altium shows while a script of ours is stuck (A112), read from
    outside, no picture: the window in front of Altium's own (its topmost
    dialog, else its main frame) and its dialogs, each with the text that
    can be read (texts by hwnd: a Windows message box's; an Altium message
    box draws its text, so it has none). The server's own forms left out."""
    dialogs = []
    for w in windows:
        if w["kind"] != "dialog" or is_ours(w["title"]):
            continue
        d = {"class": w["class"], "title": w["title"], "modal": w["modal"]}
        if texts.get(w["hwnd"]):
            d["text"] = texts[w["hwnd"]]
        dialogs.append(d)
    front = dialogs[0] if dialogs else {"class": frame_class, "title": frame_title}
    return {"front": {"class": front["class"], "title": front["title"]}, "dialogs": dialogs}


# Captures get_screenshot keeps in the server's own folder; older ones are deleted
CAPTURES_KEPT = 50

MINIMIZED_ERROR = "Altium is minimized: restore its window, and try again"

# GetCursorPos fails with "Access is denied" while Windows gives this process
# no input desktop, and a screen copy then shows nothing of Altium
DESKTOP_DENIED_ERROR = ("Nothing was captured: Windows denies access to the screen, so the desktop is "
                        "locked or a secure desktop (a UAC prompt, Ctrl+Alt+Del) is showing. Unlock it, "
                        "or answer the prompt, and try again.")

# On a hidden desktop (hidden_desktop.py) there is no screen to copy. Altium's
# windows draw themselves there (PrintWindow), all but the canvas of a document,
# which stays black: these child windows. A board's and a sheet's are drawn from
# the data instead, by the tool named here, and the reply says so (A199).
CANVAS_CLASSES = {"View_Graphical", "SchView"}
CANVAS_TOOLS = {"PCB": "render_pcb", "SCH": "render_sheet"}
CANVAS_NOTES = {
    "PCB": "Drawn from the board's data by render_pcb, not captured from Altium's window. Not in it: 3D, "
           "highlights and dimming, the selection, DRC marks. The top layer is over the bottom one, whichever "
           "is current.",
    "SCH": "Drawn from the sheet's file by render_sheet, not captured from Altium's window. Not in it: "
           "edits not saved, highlights, the selection, error marks, the sheet's border and title block."}
HUD_WARNING = ("hide_hud did nothing: on a hidden desktop the canvas is drawn without the heads-up display, "
               "and the pointer was not moved.")


@dataclass
class ViewArea:
    """What a document's view shows: x1, y1, x2, y2 in mils, a board's from
    its absolute origin; and whether a board is seen in 3D or flipped."""
    box: Tuple[float, float, float, float]
    is_3d: bool = False
    flipped: bool = False


def view_area(kind: str, state: str) -> Optional[ViewArea]:
    """The area in a view's state as Altium writes it, or None: for a board
    'Lx=..|Hx=..|Ly=..|Hy=..|Is3D=False|..|BoardFlipped=False' in its internal
    units (1/10000 mil), for a sheet 'Left=..|Right=..|Top=..|Bottom=..' in 10 mil."""
    values = dict(part.split("=", 1) for part in (state or "").split("|") if "=" in part)
    names, mils = {"PCB": (("Lx", "Ly", "Hx", "Hy"), 1e-4),
                   "SCH": (("Left", "Bottom", "Right", "Top"), 10)}.get(kind, ((), 0))
    try:
        box = tuple(float(values[n]) * mils for n in names)
    except (KeyError, ValueError):
        return None
    if not box or box[2] <= box[0] or box[3] <= box[1]:
        return None
    return ViewArea(box, values.get("Is3D") == "True", values.get("BoardFlipped") == "True")


def canvas_note(kind: str, area: ViewArea) -> str:
    """What the reply says of a drawn canvas."""
    return (CANVAS_NOTES[kind]
            + (" Altium shows the board in 3D; it is drawn flat here." if area.is_3d else "")
            + (" It is mirrored, as Altium shows a flipped board." if area.flipped else ""))


def document_canvases(children: Sequence[Win], rect: Rect) -> List[Tuple[Win, str]]:
    """(canvas, its view's title) of every document's canvas that reaches
    into rect. Another canvas, such as a panel's preview, is left out."""
    out = []
    for c in children:
        if c.cls in CANVAS_CLASSES and clip(c.rect, rect):
            out += [(c, v.text) for v in document_views(children) if clip(c.rect, v.rect) == c.rect][:1]
    return out


def unseen_panels(panels: Sequence[Dict], hide: bool) -> Dict:
    """What the reply says of floating panels over the area on a hidden
    desktop: each is a window of its own, so none is in the picture. With
    hide (hide_floating_panels) that is what was asked for."""
    names = [p["title"] or p["class"] for p in panels]
    if not names:
        return {}
    return {"hidden_panels": names} if hide else {"warnings": [
        f"Altium's floating panel '{n}' lies over this area; it is not in the picture." for n in names]}


def save_capture(directory: Path, png: bytes, now: float, keep: int = CAPTURES_KEPT) -> str:
    """Write a capture into directory (the server's own folder) and return
    its path. A new file every time, named by the time, never one that
    exists; only the newest `keep` captures stay."""
    directory.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(now)) + f"-{int(now * 1000) % 1000:03d}"
    n = 0
    while True:
        path = directory / f"screenshot_{stamp}{f'_{n}' if n else ''}.png"
        try:
            with open(path, "xb") as f:
                f.write(png)
            break
        except FileExistsError:
            n += 1
    old = sorted(directory.glob("screenshot_*.png"), key=lambda p: (p.stat().st_mtime, p.name))[:-keep]
    for p in old:
        try:
            p.unlink()
        except OSError:
            pass  # another server is reading or deleting it
    return str(path)


def park_point(views: Sequence[Rect], screen: Rect, cursor: Tuple[int, int]) -> Optional[Tuple[int, int]]:
    """Where to move the mouse pointer for a capture, or None to leave it:
    over a document view Altium draws its heads-up coordinate display by
    the pointer, and a capture would show it. Just outside the views, on
    the screen: left of them, right of them, above, or below."""
    if not views:
        return None
    l, t = min(v[0] for v in views), min(v[1] for v in views)
    r, b = max(v[2] for v in views), max(v[3] for v in views)
    x, y = cursor
    if not (l <= x < r and t <= y < b):
        return None
    for px, py in ((l - 1, t), (r, t), (l, t - 1), (l, b)):
        if screen[0] <= px < screen[2] and screen[1] <= py < screen[3]:
            return (px, py)
    return None


def is_blank(img) -> bool:
    """True when an image (PIL) is a single colour: a view not painted yet."""
    lo_hi = img.getextrema()
    return all(lo == hi for lo, hi in lo_hi)
