"""Live test of what get_screenshot does when a window of another program lies
over the area, in a running Altium Designer (A133), and when Altium is
minimized (A143 (a)).

A taskbar preview was in a capture, unsaid: it is a window of the Windows
shell in a z-order band above the desktop's, which EnumWindows and GetWindow
leave out. Here the taskbar's own preview is raised with Win+T just before
the copy (no mouse), then closed with Esc.

No picture is taken: the screen copy is replaced by a blank drawing that
notes what lay over the area at that moment, so nothing of another program
is copied, kept or shown. The windows this test puts over Altium are its own,
up for the length of a capture. A copy of a sheet of the SpiritLevel-SL1
example is captured, in a temporary folder, closed unsaved; Altium's window
is put back as it was. See tests/live_altium.py for how to run it.
"""
import asyncio
import json
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, remove_folder, script

if LIVE:
    import ctypes

    import main
    import win32api
    import win32con
    import win32gui
    from PIL import Image

SHEET = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1\SL_Power.SchDoc")
PREVIEW_CLASS = "XamlExplorerHostIslandWindow"
VK_LWIN, VK_ESCAPE = 0x5B, 0x1B


def press(*keys):
    for k in keys:
        win32api.keybd_event(k, 0, 0, 0)
    for k in reversed(keys):
        win32api.keybd_event(k, 0, win32con.KEYEVENTF_KEYUP, 0)


def preview_box():
    """The taskbar preview on screen, as the box of its window's region (the
    window itself is as large as the monitor), or None."""
    h = 0
    while True:
        h = win32gui.FindWindowEx(0, h, PREVIEW_CLASS, None)
        if not h:
            return None
        if win32gui.IsWindowVisible(h) and not main._is_cloaked(h):
            region = win32gui.CreateRectRgnIndirect((0, 0, 0, 0))
            if win32gui.GetWindowRgn(h, region) in (2, 3):
                l, t, _, _ = win32gui.GetWindowRect(h)
                a, b, c, d = win32gui.GetRgnBox(region)[1]
                return (l + a, t + b, l + c, t + d)


def raise_preview(area=None):
    """The taskbar's preview, by the keyboard, one over area when given. Each
    Win+T steps to the next button, and past the last one to the other
    monitor's taskbar."""
    for _ in range(12):
        press(VK_LWIN, ord("T"))
        time.sleep(0.8)     # it grows to its size
        box = preview_box()
        if box and (area is None or main.screenshot_target.clip(box, area)):
            return box
    return None


def end_preview():
    """Close it: it can stay on screen after another window has the front."""
    for _ in range(4):
        main._bring_to_front(win32gui.FindWindow("Shell_TrayWnd", None))
        time.sleep(0.3)
        front = win32gui.GetForegroundWindow()
        if front and win32gui.GetClassName(front) == "Shell_TrayWnd":
            press(VK_ESCAPE)
            time.sleep(0.7)
        if not preview_box():
            return
    raise AssertionError("a taskbar preview is still on screen")


class OwnWindow:
    """A window of this test over rect for a `with` block, never activated,
    its messages pumped by a thread of its own."""
    def __init__(self, rect, alpha=None, cloaked=False):
        self.rect, self.alpha, self.cloaked = rect, alpha, cloaked
        self.ready, self.done = threading.Event(), threading.Event()

    def _run(self):
        main._run_dpi_aware(self._show)

    def _show(self):
        l, t, r, b = self.rect
        ex = win32con.WS_EX_TOPMOST | win32con.WS_EX_TOOLWINDOW | 0x08000000  # WS_EX_NOACTIVATE
        if self.alpha is not None:
            ex |= win32con.WS_EX_LAYERED
        h = win32gui.CreateWindowEx(ex, "Static", "", win32con.WS_POPUP, l, t, r - l, b - t, 0, 0, 0, None)
        try:
            if self.alpha is not None:
                win32gui.SetLayeredWindowAttributes(h, 0, self.alpha, win32con.LWA_ALPHA)
            if self.cloaked:
                on = ctypes.c_int(1)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(h), 13, ctypes.byref(on), 4)
            win32gui.ShowWindow(h, win32con.SW_SHOWNOACTIVATE)
            self.hwnd = h
            self.ready.set()
            while not self.done.is_set():
                win32gui.PumpWaitingMessages()
                time.sleep(0.02)
        finally:
            win32gui.DestroyWindow(h)

    def __enter__(self):
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        if not self.ready.wait(5):
            raise AssertionError("the test's own window did not come up")
        return self

    def __exit__(self, *_):
        self.done.set()
        self.thread.join(5)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SHEET.exists(), f"Altium's example sheet is not at {SHEET}")
class LiveScreenshotCoveredTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        front = script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                       "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        if front:
            cls.addClassCleanup(script, f"Obj1 := Client.GetDocumentByPath('{front}');\n"
                                        "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="screenshot_covered_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.sheet = tmp / "Covered.SchDoc"
        shutil.copyfile(SHEET, cls.sheet)
        script(f"Obj1 := Client.OpenDocument('SCH', '{cls.sheet}');\nClient.ShowDocument(Obj1);")
        cls.altium = main._run_dpi_aware(main._altium_main_window)[0]

    def setUp(self):
        self.copies = []    # (area copied, the preview on screen at that moment)

        def drawn_instead(rect):
            self.copies.append((tuple(rect), preview_box()))
            img = Image.new("RGB", (rect[2] - rect[0], rect[3] - rect[1]), "white")
            img.putpixel((0, 0), (0, 0, 0))     # not blank
            return img
        for where, name, new in ((main, "_grab_screen_rect", drawn_instead),
                                 (main, "_save_debug_screenshot", lambda *_: None),
                                 (main.screenshot_target, "save_capture", lambda *_: "")):
            patch = mock.patch.object(where, name, new)
            patch.start()
            self.addCleanup(patch.stop)

    def capture(self, target="document"):
        shot = asyncio.run(main.get_screenshot(None, target=target))
        return json.loads(shot[0] if isinstance(shot, list) else shot)

    def view_rect(self):
        out = self.capture()
        self.assertTrue(out.get("success"), f"an ordinary capture, nothing over Altium: {out}")
        self.copies.clear()
        return tuple(out["rect"])

    def with_preview(self, target, area=None):
        """(a capture's result, the preview the taskbar showed during it)."""
        previous = win32gui.GetForegroundWindow()
        bring, seen = main._bring_to_front, []

        def bring_then_preview(hwnd):
            bring(hwnd)
            if hwnd == self.altium and not seen:
                seen.append(raise_preview(area))
        try:
            with mock.patch.object(main, "_bring_to_front", bring_then_preview):
                out = self.capture(target)
        finally:
            main._run_dpi_aware(end_preview)
            if previous:
                bring(previous)
        if not seen or seen[0] is None:
            self.skipTest(f"Win+T raised no taskbar preview over {area or 'the screen'}")
        return out, seen[0]

    def test_a_a_taskbar_preview_over_the_area_refuses_the_capture(self):
        view = self.view_rect()
        out, _ = self.with_preview("document", view)
        self.assertFalse(out.get("success"),
                         f"captured with a taskbar preview over it: area and preview at the copy {self.copies}")
        self.assertIn("a taskbar preview lies over the area", out["error"])     # A176
        self.assertIn("pointer off it", out["error"])
        self.assertEqual(self.copies, [])

    def test_b_a_taskbar_preview_beside_the_area_does_not(self):
        out, preview = self.with_preview("region:0,0,200,200")
        self.assertTrue(out.get("success"), f"the preview is at {preview}: {out}")
        self.assertIsNotNone(self.copies[0][1], "the preview was gone before the copy")

    def test_c_a_drawn_window_refuses_and_an_undrawn_one_does_not(self):
        l, t, _, _ = self.view_rect()
        over = (l + 50, t + 50, l + 250, t + 200)
        for name, kwargs, refused in (("topmost", {}, True), ("half transparent", {"alpha": 128}, True),
                                      ("fully transparent", {"alpha": 0}, False),
                                      ("cloaked", {"cloaked": True}, False)):
            with self.subTest(name), OwnWindow(over, **kwargs) as own:
                self.assertIsNone(main._region_box(own.hwnd), "a window without a region counts whole")
                out = self.capture()
                self.assertEqual(not out.get("success"), refused, out)
                if refused:
                    self.assertIn("lies over the area", out["error"])
                    self.assertNotIn("taskbar", out["error"])

    def test_d_a_minimized_altium_is_named_so(self):
        previous, placement = win32gui.GetForegroundWindow(), win32gui.GetWindowPlacement(self.altium)

        def put_back():
            win32gui.SetWindowPlacement(self.altium, placement)
            if previous:
                main._bring_to_front(previous)
            time.sleep(0.5)
        self.addCleanup(put_back)
        win32gui.ShowWindow(self.altium, win32con.SW_MINIMIZE)
        time.sleep(1)
        said = {}
        for name, call in (("get_altium_windows", lambda: main.get_altium_windows(None)),
                           ("dismiss_dialog", lambda: main.dismiss_dialog(None, "No such dialog")),
                           ("get_screenshot", lambda: main.get_screenshot(None, target=f"document:{self.sheet}"))):
            self.assertTrue(win32gui.IsIconic(self.altium), f"Altium was restored before {name}")
            shot = asyncio.run(call())
            said[name] = json.loads(shot[0] if isinstance(shot, list) else shot).get("error")
        for name, error in said.items():
            self.assertIn("minimized", error or "", said)


if __name__ == "__main__":
    unittest.main()
