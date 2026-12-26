"""Altium's modal messages met while a bridge command runs (A24).

A message Altium puts up during a command holds the script that raised it,
and with it the command and every call after it, until someone answers it.
No tool knew of most of them, so a call waited out the bridge's limit (up to
30 minutes) and its result, when it came, did not say why. The bridge now
reads Altium's top-level message windows while it waits:

- one a tool's own driver answers (run_drc's repour message, and the query
  compiler's box on a rule scope) is left to it;
- one with a single OK or Close button is pressed, the command goes on, and
  the call fails naming it, with what the command answered after it;
- one with choices is left open for the user and the call fails at once
  naming it: no answer is safe to give for them;
- a call made while such a message is still open is not run;
- one with a single OK or Close button already open when a call begins is
  pressed, the topmost first (the "busy" box of a refused launch lies over
  the message it met and holds it), and that call is not run either: it says
  what was closed and asks to be made again (A33).

The server never answers a message with choices itself; the caller does,
with answer_altium_message (A29): it lists the open messages, presses the
button asked for by its caption, and reads back what the command that waited
on the message then answered, put through the tool's own handling where the
tool gave execute_command a `finish` (run_drc, A139). A script of
run_altium_script that waits on a message is answered the same way (A32): its
run is watched by main._ScriptRun, by the rules above but for a lone OK, which
is closed without failing the call.

Altium's own message boxes (TMessageForm) draw their text where it cannot be
read from outside, so each message is kept as a picture too, one per window.
"""
import ctypes
import json
import os
import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

import foreground
from sandbox import _process_name, _window_text

# Altium's message boxes, Win32 dialogs (a MessageBox, a task dialog) and the
# form that reports an exception inside Altium
MESSAGE_CLASSES = ("TMessageForm", "#32770", "TShowException")
# How long a message stays up before the bridge acts on it: a tool's driver
# polls for its own dialogs and answers them within this time
GRACE = 1.0
# Messages pressed in one call before it is ended: one that comes back after
# each press (Altium's RCW exception form came back about 280 times) is not
# answered for ever
MAX_PRESSES = 3
SAFE_BUTTONS = ("ok", "close")
WM_CLOSE, WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON = 0x0010, 0x0201, 0x0202, 0x0001
BM_CLICK = 0x00F5
# How a result tells the caller to answer a message the server leaves open
HOW_TO_ANSWER = ("answer it with answer_altium_message (button = one of its buttons; with no "
                 "button it lists the open messages and their pictures) or in Altium")
_ANSWER_FIRST = HOW_TO_ANSWER[0].upper() + HOW_TO_ANSWER[1:]


def button_key(text: str) -> str:
    """A button's caption as compared: no accelerator mark, any case."""
    return text.replace("&", "").strip().lower()


@dataclass
class Message:
    hwnd: int
    cls: str
    title: str
    text: str = ""
    buttons: List[str] = field(default_factory=list)
    picture: Optional[str] = None

    @property
    def safe_to_press(self) -> bool:
        """A single OK or Close button: the only answer there is."""
        return len(self.buttons) == 1 and button_key(self.buttons[0]) in SAFE_BUTTONS

    def describe(self) -> str:
        shown = ", ".join(b.replace("&", "") for b in self.buttons) or "none found"
        out = f"'{self.title}' ({self.cls}, buttons: {shown})"
        if self.text:
            out += f": {self.text}"
        elif self.picture:
            out += f"; its text cannot be read from outside Altium, see the picture {self.picture}"
        return out

    def as_dict(self) -> dict:
        return {"title": self.title, "class": self.cls, "text": self.text,
                "buttons": [b.replace("&", "") for b in self.buttons], "picture": self.picture}


def _is_button(cls: str) -> bool:
    return "button" in cls.lower() or "btn" in cls.lower()


def _class_name(hwnd: int) -> str:
    buf = ctypes.create_unicode_buffer(64)
    ctypes.windll.user32.GetClassNameW(hwnd, buf, 64)
    return buf.value


def find(handled: Optional[Callable[["Message"], bool]] = None) -> List[Message]:
    """Altium's visible message windows, the topmost first (EnumWindows'
    order), less the ones handled says a tool answers itself."""
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    found: List[Message] = []

    def top(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        cls = _class_name(hwnd)
        if cls not in MESSAGE_CLASSES or _process_name(hwnd).lower() != "x2.exe":
            return True
        buttons, texts = [], []

        def child(h, __):
            if not user32.IsWindowVisible(h):
                return True
            c, t = _class_name(h), _window_text(h).strip()
            if _is_button(c):
                if t:
                    buttons.append(t)
            elif t and c not in ("DirectUIHWND", "CtrlNotifySink"):
                texts.append(t)
            return True

        user32.EnumChildWindows(hwnd, proto(child), 0)
        m = Message(int(hwnd), cls, _window_text(hwnd), " ".join(" ".join(texts).split()), buttons)
        if handled is None or not handled(m):
            found.append(m)
        return True

    user32.EnumWindows(proto(top), 0)
    return found


def press(m: Message, button: Optional[str] = None) -> bool:
    """Press a message's button (a posted click, which Altium's own buttons
    take where they ignore BM_CLICK). With no button given, its only OK or
    Close button, and the window is closed if that did not do it; with one
    given (A29), that button by caption and nothing else: closing the window
    would give the command another answer than the one asked for.
    True once it is gone."""
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    wanted = (button_key(button),) if button else SAFE_BUTTONS
    target = []

    def child(h, _):
        if _is_button(_class_name(h)) and button_key(_window_text(h)) in wanted:
            target.append(h)
        return True

    user32.EnumChildWindows(m.hwnd, proto(child), 0)
    if button and not target:
        return False
    if target:
        user32.PostMessageW(target[0], WM_LBUTTONDOWN, MK_LBUTTON, 0)
        user32.PostMessageW(target[0], WM_LBUTTONUP, 0, 0)
    for attempt in range(20):
        time.sleep(0.1)
        if not (user32.IsWindow(m.hwnd) and user32.IsWindowVisible(m.hwnd)):
            foreground.box_closed()
            return True
        if attempt == 9:
            if button:
                user32.PostMessageW(target[0], BM_CLICK, 0, 0)
            else:
                user32.PostMessageW(m.hwnd, WM_CLOSE, 0, 0)
    return False


def _is_window(hwnd: int) -> bool:
    return bool(ctypes.windll.user32.IsWindow(hwnd))


class Pictures:
    """One picture per message window (A29): a refusal, a listing or a watch
    that meets the same window again gives the picture taken first, not a
    new one each time. take(m) makes a picture and returns its path."""

    def __init__(self, take: Callable[[Message], Optional[str]],
                 alive: Callable[[int], bool] = _is_window,
                 exists: Callable[[str], bool] = os.path.exists):
        self._take, self._alive, self._exists = take, alive, exists
        self._kept: Dict[tuple, str] = {}

    @staticmethod
    def _key(m: Message) -> tuple:
        # A handle may be given to another window once its own is gone; the
        # class, title and buttons tell most of those apart
        return (m.hwnd, m.cls, m.title, tuple(m.buttons))

    def get(self, m: Message) -> Optional[str]:
        for key in [k for k in self._kept if not self._alive(k[0])]:
            del self._kept[key]
        path = self._kept.get(self._key(m))
        if path and self._exists(path):
            return path
        path = self._take(m)
        if path:
            self._kept[self._key(m)] = path
        return path


def pick(found: List[Message], title: str = "") -> Tuple[Optional[Message], str]:
    """The message to answer: the only one open, or the only one titled
    title (any case); else (None, why)."""
    named = ([m for m in found if m.title.strip().lower() == title.strip().lower()]
             if title else list(found))
    if len(named) == 1:
        return named[0], ""
    listed = "; ".join(m.describe() for m in found)
    if not found:
        return None, "No Altium message is open. Nothing was pressed."
    if not named:
        return None, f"No open Altium message is titled '{title}'. Open: {listed}. Nothing was pressed."
    if title:
        return None, (f"{len(named)} open Altium messages are titled '{title}', so which one to "
                      f"answer cannot be told: {listed}. Answer them in Altium. Nothing was pressed.")
    return None, (f"{len(found)} Altium messages are open: {listed}. Give the title of the one to "
                  f"answer. Nothing was pressed.")


def matching_button(m: Message, button: str) -> Optional[str]:
    """The message's button whose caption is button (no & mark, any case)."""
    for b in m.buttons:
        if button_key(b) == button_key(button):
            return b
    return None


def no_such_button(m: Message, button: str) -> dict:
    shown = ", ".join(b.replace("&", "") for b in m.buttons) or "none found"
    return {"success": False,
            "error": f"'{m.title}' has no button '{button}': its buttons are {shown}. "
                     f"Nothing was pressed.",
            "altium_messages": [m.as_dict()]}


def reply_for(text: str, request_id: str) -> Optional[dict]:
    """The reply in text when it answers request_id: one without it, or to
    another request, is not taken for the waiting command's."""
    try:
        reply = json.loads(text, strict=False)
    except (ValueError, TypeError):
        return None
    if isinstance(reply, dict) and reply.get("request_id") == request_id:
        return reply
    return None


def after_answer(m: Message, caption: str, command: Optional[str], reply: Optional[dict],
                 next_message: Optional[Message], waited: float, mutating: bool) -> dict:
    """The tool's result once a button was pressed and the window is gone:
    what was answered, and what the command that waited on it did then."""
    caption = caption.replace("&", "")
    out = {"success": True, "answered": {**m.as_dict(), "button": caption}, "command": command}
    pressed = f"'{caption}' was pressed on '{m.title}' and the message is gone"
    if command is None:
        out["outcome"] = "no_command_waiting"
        out["note"] = (f"{pressed}. No call of this server was waiting on it (it may be a script of "
                       f"the user's own, another session's command, or one from before this server "
                       f"started), so there is no reply to read.")
    elif reply is not None:
        out["outcome"] = "replied"
        out["reply"] = reply
        said = ("reported success" if reply.get("success") else
                f"reported failure: {reply.get('error', 'no reason given')}")
        out["note"] = f"{pressed}. '{command}', which waited on it, went on and {said} (reply)."
        if mutating:
            out["note"] += f" '{command}' changes the design: check what it did with this answer."
    elif next_message is not None:
        out["outcome"] = "another_message"
        out["altium_messages"] = [next_message.as_dict()]
        out["note"] = (f"{pressed}. '{command}' went on and Altium is showing another message: "
                       f"{next_message.describe()}. The command waits on it; {HOW_TO_ANSWER}.")
    else:
        out["outcome"] = "no_reply_yet"
        out["note"] = (f"{pressed}. '{command}', which waited on it, gave no reply within "
                       f"{waited:.0f} s without progress: it may still be working"
                       + (" and changing the design" if mutating else "")
                       + ". answer_altium_message with no button reads its reply once it is in, "
                         "until a call of another tool starts.")
    return out


class Watch:
    """Which messages have been up for GRACE seconds, over the readings of
    one call; each window is acted on once."""

    def __init__(self, grace: float = GRACE):
        self.grace = grace
        self.first_seen: Dict[int, float] = {}
        self.acted: set = set()

    def due(self, found: List[Message], now: float) -> List[Message]:
        here = {m.hwnd for m in found}
        for gone in [h for h in self.first_seen if h not in here]:
            del self.first_seen[gone]
        out = []
        for m in found:
            seen = self.first_seen.setdefault(m.hwnd, now)
            if m.hwnd not in self.acted and now - seen >= self.grace:
                self.acted.add(m.hwnd)
                out.append(m)
        return out


def failure(command: str, pressed: List[Message], left: Optional[Message],
            reply: Optional[dict], mutating: bool, who: str = "command") -> dict:
    """The call's result once a message was met: a failure that names each
    message, what was done with it, and what the command answered after.
    who is what waits on the message: "script" for run_altium_script's."""
    parts = []
    if pressed:
        parts.append(f"Altium showed {'a message' if len(pressed) == 1 else f'{len(pressed)} messages'} "
                     f"during '{command}' that no step of the tool expects: "
                     + "; ".join(m.describe() for m in pressed)
                     + (". It was closed with its only button" if len(pressed) == 1 else
                        ". Each was closed with its only button"))
    if left is not None and left.safe_to_press and pressed:
        parts.append(f"A message came back after each press ({len(pressed)} pressed) and was left "
                     f"open: {left.describe()}. Altium may need a restart; the command waits on it")
    elif left is not None:
        parts.append(f"Altium is showing a message during '{command}' that waits for an answer: "
                     f"{left.describe()}. It was left open, as "
                     + ("the call's time was up" if left.safe_to_press else
                        "the server gives no answer of its own")
                     + f": {HOW_TO_ANSWER}. The {who} waits on it and goes on once it is answered; "
                     f"answer_altium_message then reads its {'reply' if who == 'command' else 'result'}")
    if left is None:
        if reply is None:
            parts.append("The command gave no answer after it")
        else:
            said = ("reported success" if reply.get("success") else
                    f"reported failure: {reply.get('error', 'no reason given')}")
            parts.append(f"The command went on and {said} (reply_after_message)")
    if mutating:
        parts.append(f"'{command}' changes the design, so check the design before running it again")
    out = {"success": False, "error": ". ".join(parts) + ".",
           "altium_messages": [m.as_dict() for m in pressed + ([left] if left else [])]}
    if reply is not None:
        out["reply_after_message"] = reply
    return out


def close_lone(handled: Optional[Callable[["Message"], bool]] = None,
               picture: Callable[[Message], Optional[str]] = lambda m: None
               ) -> Tuple[List[Message], List[Message]]:
    """Before a call runs: (the messages closed, the ones still open that
    hold it). Each with a lone OK or Close is pressed, the topmost first and
    pictured before; with a message with choices open nothing is pressed.
    One that will not close ends it, as do MAX_PRESSES messages more than
    were open at first. Blocking: run in a thread."""
    closed: List[Message] = []
    found = find(handled)
    limit = len(found) + MAX_PRESSES
    while found and all(m.safe_to_press for m in found) and len(closed) < limit:
        found[0].picture = picture(found[0])
        if not press(found[0]):
            break
        closed.append(found[0])
        found = find(handled)
    left = [m for m in found if not m.safe_to_press] or found
    for m in left:
        m.picture = picture(m)
    return closed, left


def not_run(command: str, closed: List[Message], left: List[Message]) -> dict:
    """A call not run because messages were open in Altium before it: what
    close_lone closed, and what it left."""
    if not closed and not left[0].safe_to_press:
        return refusal(command, left)
    error = f"Not run: '{command}' met "
    if closed:
        one = len(closed) == 1
        error += (f"{'a message' if one else f'{len(closed)} messages'} already open in Altium, now closed "
                  f"with {'its' if one else 'their'} only button: " + "; ".join(m.describe() for m in closed) + ". ")
    if not left:
        error += "Call it again."
    else:
        shown = "; ".join(m.describe() for m in left)
        if left[0].safe_to_press:
            error += ("Still open: " if closed else
                      "a message already open in Altium, still open after its only button was pressed: ")
            error += f"{shown}. Close it in Altium, then retry."
        else:
            error += f"Then Altium showed a message that waits for an answer: {shown}. {_ANSWER_FIRST}, then retry."
    return {"success": False, "error": error, "altium_messages": [m.as_dict() for m in closed + left]}


def refusal(command: str, open_messages: List[Message]) -> dict:
    """A call not run because Altium is showing a message that waits for an
    answer: a script launched now would only queue behind it."""
    return {"success": False,
            "error": f"Not run: '{command}' would wait behind a message Altium is showing that waits "
                     f"for an answer: " + "; ".join(m.describe() for m in open_messages)
                     + f". {_ANSWER_FIRST} (it may be one the user has open), then retry.",
            "altium_messages": [m.as_dict() for m in open_messages]}
