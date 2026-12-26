"""Keep the foreground where it was while a command runs in Altium (A22).

Altium activates its main window whenever it takes a script command line
(-RScriptingSystem:RunScriptFile or RunScript), even for a script that does
nothing; a bare X2.EXE launch does not. Every call of the server is such a
command line, so without this Altium came to the front at every call, over
whatever the user had open, and the keys they typed then went to Altium and
were read as its commands.

Nothing found keeps Altium from activating itself: the launch shown without
activation (SW_SHOWNOACTIVATE, SW_SHOWMINNOACTIVE) and LockSetForegroundWindow
from this background process changed nothing (2026-11-14). So the guard
watches the foreground while a call runs and gives it back to the window that
had it as soon as an Altium window takes it.

It watches in two ways (A31, probed 2026-12-27). A WinEvent hook tells of a
change as it happens, but not of every one: Altium's main window was in front
for up to 2.2 s with no event, which came only once Altium's UI thread was
free again. So a poll looks as well. And a give-back moves the foreground
within milliseconds, but its call returns only when Altium's UI thread takes
the change, up to 2.8 s later. So each runs in a thread of its own, and the
watching goes on meanwhile.
"""
import ctypes
import logging
import threading
import time
from ctypes import wintypes
from typing import Callable, Optional

import foreground_guard

logger = logging.getLogger("AltiumMCPServer")

ALTIUM_EXE = "x2.exe"
EVENT_SYSTEM_FOREGROUND = 0x0003
WINEVENT_OUTOFCONTEXT = 0x0000
WM_QUIT = 0x0012

POLL = 0.02         # seconds between two looks at the foreground
# Give-backs in a row that did not hold: where Windows refuses them, or Altium
# takes the foreground again each time, going on would only flash the windows
MAX_TRIES = 10
HELD = 0.2          # seconds another window keeps the foreground: a new row
MAX_HANDS = 3       # give-backs waiting on Altium's UI thread at once
BOX_SECONDS = 1.0   # after a box was closed, how long no window in front is its doing
BOX_SETTLE = 0.2    # and how long a call that ends just then still looks

WINEVENTPROC = ctypes.WINFUNCTYPE(None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND,
                                  wintypes.LONG, wintypes.LONG, wintypes.DWORD, wintypes.DWORD)


def step(previous: Optional[int], current: int, is_altium: Callable[[int], bool]):
    """One foreground change: (the window to keep, whether to give it back now).

    previous None: Altium or no window was in front when the call began, so
    Altium in front is where the user is, and nothing is done. A window of
    another program coming to the front is the user's move, and becomes the
    one kept."""
    if previous is None or not current or current == previous:
        return previous, False
    if is_altium(current):
        return previous, True
    return current, False


def is_altium_window(hwnd: int) -> bool:
    import sandbox
    return sandbox._process_name(hwnd).lower() == ALTIUM_EXE


class ForegroundEvents:
    """Calls on_change(hwnd, time) from a thread of its own each time the
    foreground window changes, while open."""

    def __init__(self, on_change: Callable[[int, float], None]):
        self._on_change = on_change
        self._ready = threading.Event()
        self._thread_id = 0
        self._thread: Optional[threading.Thread] = None
        self.hooked = False

    def _run(self):
        user32 = ctypes.windll.user32
        self._thread_id = ctypes.windll.kernel32.GetCurrentThreadId()

        def on_event(hook, event, hwnd, obj, child, thread, ms):
            try:
                self._on_change(hwnd or 0, time.perf_counter())
            except Exception as e:
                logger.debug(f"foreground event: {e}")

        proc = WINEVENTPROC(on_event)
        user32.SetWinEventHook.restype = wintypes.HANDLE
        hook = user32.SetWinEventHook(EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, None,
                                      proc, 0, 0, WINEVENT_OUTOFCONTEXT)
        self.hooked = bool(hook)
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)  # the thread's queue exists now
        self._ready.set()
        try:
            if hook:
                while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                    user32.TranslateMessage(ctypes.byref(msg))
                    user32.DispatchMessageW(ctypes.byref(msg))
        finally:
            if hook:
                user32.UnhookWinEvent(wintypes.HANDLE(hook))

    def __enter__(self):
        self._thread = threading.Thread(target=self._run, name="foreground-events", daemon=True)
        self._thread.start()
        self._ready.wait(5)
        return self

    def __exit__(self, *exc):
        if self._thread is not None:
            if self.hooked:
                ctypes.windll.user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
            self._thread.join(5)
        return False


def usable(hwnd: Optional[int]) -> bool:
    """A window that may be given the foreground: not gone, hidden or minimized."""
    user32 = ctypes.windll.user32
    return bool(hwnd and user32.IsWindow(hwnd) and user32.IsWindowVisible(hwnd)
                and not user32.IsIconic(hwnd))


def wait_after(tries: int) -> float:
    """Seconds from the tries-th give-back in a row to the next: 20 ms after
    each of the first four, then twice as long each time."""
    return POLL * 2 ** max(0, tries - 4)


# The window the last guard kept, for a call that starts with none in front;
# None when that call found Altium in front (the user was working in it)
_last_kept: Optional[int] = None
# When this server last closed a box of Altium's (box_closed)
_box_closed_at = float("-inf")


def box_closed() -> None:
    """This server has just closed a box of Altium's, or told it to close. The
    foreground can fall to no window then (A31), and the keys typed go
    nowhere: a running guard gives it back once more."""
    global _box_closed_at
    _box_closed_at = time.monotonic()


class ForegroundGuard:
    """While open, gives the foreground back to the window that had it at the
    start whenever a window of Altium takes it, and again while Altium still
    has it. Does nothing when Altium was in front at the start (the user is
    working in it), and no more once a capture brings Altium up on purpose
    (foreground_guard.altium_wanted).

        with ForegroundGuard(give_back):
            ... launch the script, wait for its response ...
    """

    def __init__(self, give_back: Callable[[int], None],
                 is_altium: Callable[[int], bool] = is_altium_window):
        self._give_back = give_back
        self._window_is_altium = is_altium
        self._known = {}            # is_altium's answers, by window
        self._events: Optional[ForegroundEvents] = None
        self._poll: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self._lock = threading.RLock()
        self._hands = []            # the give-backs under way
        self._wanted = 0
        self._tries = 0             # give-backs in a row
        self._next = 0.0            # none before this time
        self._other_since: Optional[float] = None
        self._none_before = False   # no window in front at the look before
        self._box_done = _box_closed_at
        self.kept: Optional[int] = None
        self.given_back = 0

    def _foreground(self) -> int:
        return ctypes.windll.user32.GetForegroundWindow() or 0

    def _is_altium(self, hwnd: int) -> bool:
        if hwnd not in self._known:
            self._known[hwnd] = self._window_is_altium(hwnd)
        return self._known[hwnd]

    def _on_event(self, hwnd: int, _when: float = 0.0):
        """A change told by the hook. It can come late, so what is in front is
        read; the event itself only tells of a window the user went to."""
        with self._lock:
            self.kept, _ = step(self.kept, hwnd, self._is_altium)
        self._look()

    def _look(self):
        """One look at the foreground, and a give-back when it is due."""
        with self._lock:
            if self.kept is None or foreground_guard._epoch() != self._wanted:
                return
            now, front = time.monotonic(), self._foreground()
            self.kept, back = step(self.kept, front, self._is_altium)
            none_before, self._none_before = self._none_before, not front
            if back:
                self._other_since = None
                if self._tries < MAX_TRIES and now >= self._next:
                    self._give(now)
            elif front:
                if self._other_since is None:
                    self._other_since = now
                if now - self._other_since >= HELD:
                    self._tries, self._next = 0, 0.0
            elif none_before and _box_closed_at > self._box_done and now - _box_closed_at < BOX_SECONDS:
                # Seen twice: none is in front for a moment at any change too
                self._box_done = _box_closed_at
                self._give(now)

    def _give(self, now: float):
        self._hands = [h for h in self._hands if h.is_alive()]
        if len(self._hands) >= MAX_HANDS or not usable(self.kept):
            return
        self._tries += 1
        self._next = now + wait_after(self._tries)
        hand = threading.Thread(target=self._hand, args=(self.kept,), name="foreground-hand", daemon=True)
        self._hands.append(hand)
        hand.start()

    def _hand(self, hwnd: int):
        try:
            self._give_back(hwnd)
            with self._lock:
                self.given_back += 1
        except Exception as e:
            logger.debug(f"could not give the foreground back: {e}")

    def _run(self):
        while not self._stop.is_set():
            try:
                self._look()
            except Exception as e:
                logger.debug(f"foreground poll: {e}")
            time.sleep(POLL)

    def __enter__(self):
        global _last_kept
        self._wanted = foreground_guard._epoch()
        try:
            front = self._foreground()
            if front:
                self.kept = None if self._is_altium(front) else front
            else:
                self.kept = _last_kept if usable(_last_kept) else None
        except Exception as e:
            logger.debug(f"foreground not read: {e}")
            self.kept = None
        _last_kept = self.kept
        if self.kept is not None:
            self._events = ForegroundEvents(self._on_event).__enter__()
            self._poll = threading.Thread(target=self._run, name="foreground-poll", daemon=True)
            self._poll.start()
        return self

    def __exit__(self, *exc):
        global _last_kept
        if self._poll is not None:
            left = _box_closed_at + BOX_SETTLE - time.monotonic()
            if _box_closed_at > self._box_done and left > 0:
                time.sleep(left)
            self._stop.set()
            self._poll.join(5)
            self._events.__exit__(None, None, None)
            try:
                # Twice more: a change just before the watching ended, and one
                # while the last give-back was under way
                for _ in range(2):
                    self._tries, self._next = min(self._tries, MAX_TRIES - 1), 0.0
                    self._look()
                    end = time.monotonic() + 5
                    for hand in self._hands:
                        hand.join(max(0.0, end - time.monotonic()))
            except Exception as e:
                logger.debug(f"foreground at the end: {e}")
            _last_kept = self.kept
            if self.given_back:
                logger.info(f"gave the foreground back from Altium {self.given_back} time(s)")
        return False
