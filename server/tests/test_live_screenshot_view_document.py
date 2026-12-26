"""Live test of get_screenshot's old form, view_type, in a running Altium
Designer (A90). It captures Altium's main window, the largest of its editor
windows, and named in captured_document the document Altium has focused
(Client.CurrentView). With the documents split over two editor windows the
focused one can be in the other window: the picture showed one sheet under
another's name.

Here a second, smaller editor window is opened (Client:NewDocumentForm) and a
sheet shown in it while the main window shows another. Which window was
copied is read from the image's size against the windows' rectangles, and the
document it shows from that window's title, as Altium writes it; the focused
document by script. A capture is either refused, naming both documents, or
names the document of the window it copied.

Copies of two sheets of the SpiritLevel-SL1 example Altium installs are used
(skipped when they are not there), in a temporary folder, closed unsaved; the
second editor window is closed again ("Close this window only"), and the
document that was in front is shown again. See tests/live_altium.py for how
to run it.
"""
import asyncio
import json
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, remove_folder,
                               script)

if LIVE:
    import io

    import main
    import win32api
    import win32con
    import win32gui
    import win32process
    import win_processes
    from PIL import Image

EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
TITLE_TAIL = " - Altium Designer"


def altium_forms():
    """Altium's visible editor windows: {hwnd: (title, drawn rectangle)}."""
    pids = set(win_processes.pids_by_name("X2.EXE"))
    out = {}

    def collect(h, _):
        if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1] in pids \
                and win32gui.GetClassName(h) == "TDocumentForm":
            out[h] = (win32gui.GetWindowText(h), main._visible_rect(h))
        return True
    main._run_dpi_aware(lambda: win32gui.EnumWindows(collect, 0))
    return out


def shown_document(title):
    """The document an editor window shows, from its title as Altium writes it:
    'A.SchDoc - Altium Designer (25.0.2) - Trial'; '' for none."""
    return title.split(TITLE_TAIL, 1)[0].strip().rstrip(" *") if TITLE_TAIL in title else ""


def close_second_window(hwnd):
    """Close an editor window this test opened. Altium asks whether to close
    the window or the application: only "Close this window only" is pressed."""
    if not win32gui.IsWindow(hwnd):
        return
    win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
    pids = set(win_processes.pids_by_name("X2.EXE"))
    for _ in range(50):
        time.sleep(0.2)
        if not win32gui.IsWindow(hwnd):
            return
        buttons = []

        def button(c, _):
            if win32gui.GetWindowText(c) == "Close this window only":
                buttons.append(c)
            return True

        def dialogs(h, _):
            if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1] in pids \
                    and win32gui.GetClassName(h) == "TThemedTaskDialog":
                win32gui.EnumChildWindows(h, button, 0)
            return True
        win32gui.EnumWindows(dialogs, 0)
        if len(buttons) == 1:
            l, t, r, b = win32gui.GetClientRect(buttons[0])
            lp = win32api.MAKELONG((r - l) // 2, (b - t) // 2)
            win32gui.PostMessage(buttons[0], win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lp)
            win32gui.PostMessage(buttons[0], win32con.WM_LBUTTONUP, 0, lp)
    if win32gui.IsWindow(hwnd):
        raise AssertionError(f"the second editor window {hwnd} is still open: close it in Altium")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless((EXAMPLE / "SL_Power.SchDoc").exists(), f"Altium's example is not at {EXAMPLE}")
class LiveScreenshotViewDocumentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        front = script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                       "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        if front:
            cls.addClassCleanup(script, f"Obj1 := Client.GetDocumentByPath('{front}');\n"
                                        "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="screenshot_view_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.main_sheet, cls.other_sheet = tmp / "MainWin.SchDoc", tmp / "SecondWin.SchDoc"
        shutil.copyfile(EXAMPLE / "SL_Power.SchDoc", cls.main_sheet)
        shutil.copyfile(EXAMPLE / "SL_LCD_SW_LED_2E.SchDoc", cls.other_sheet)
        cls.addClassCleanup(close_all_under, str(tmp))
        script(f"Obj1 := Client.OpenDocument('SCH', '{cls.main_sheet}');\nClient.ShowDocument(Obj1);")

        before = altium_forms()
        script("Client.SendMessage('Client:NewDocumentForm', '', 255, Client.CurrentView);")
        new = [h for h in altium_forms() if h not in before]
        if len(new) != 1:
            raise AssertionError(f"Client:NewDocumentForm opened {len(new)} editor windows, not one")
        cls.second = new[0]
        # Closed after the sheets (class cleanups run last in, first out)
        cls.addClassCleanup(close_second_window, cls.second)
        cls.addClassCleanup(close_all_under, str(tmp))
        # Smaller than the main window, inside it: the main window stays the largest
        main_hwnd = [h for h in before if shown_document(before[h][0]) == cls.main_sheet.name]
        if len(main_hwnd) != 1:
            raise AssertionError(f"no single editor window shows {cls.main_sheet.name}: {before}")
        cls.main_window = main_hwnd[0]
        l, t, r, b = before[cls.main_window][1]
        win32gui.ShowWindow(cls.second, win32con.SW_RESTORE)
        win32gui.MoveWindow(cls.second, l + 150, t + 120, (r - l) // 2, (b - t) // 2, True)
        main._bring_to_front(cls.second)
        time.sleep(1)
        script(f"Obj1 := Client.OpenDocument('SCH', '{cls.other_sheet}');\nClient.ShowDocument(Obj1);")

    def test_a_capture_names_the_document_it_copied_or_is_refused(self):
        focused = script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                         "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()
        forms = altium_forms()
        self.assertEqual(Path(focused).name, self.other_sheet.name, f"the set-up did not hold: {focused}")
        self.assertEqual(shown_document(forms[self.second][0]), self.other_sheet.name, forms)
        self.assertEqual(shown_document(forms[self.main_window][0]), self.main_sheet.name, forms)

        shot = asyncio.run(main.get_screenshot(None, view_type="sch"))
        if not isinstance(shot, list):
            out = json.loads(shot)
            self.assertFalse(out.get("success"), out)
            for name in (self.other_sheet.name, self.main_sheet.name):
                self.assertIn(name, out.get("error", ""), out)
            return
        meta = json.loads(shot[0])
        width, height = Image.open(io.BytesIO(shot[1].data)).size
        forms = altium_forms()

        def size_gap(h):
            l, t, r, b = forms[h][1]
            return abs((r - l) - width) + abs((b - t) - height)
        copied = min((self.main_window, self.second), key=size_gap)
        shows = shown_document(forms[copied][0])
        self.assertEqual(meta.get("captured_document"), shows,
                         f"the {width}x{height} picture is of the editor window showing {shows}, "
                         f"the result names {meta.get('captured_document')}: {meta}")

    def test_b_a_refusal_leaves_the_focus_where_it_was(self):
        # A129: the capture brings the main window up, and Altium then had
        # the main window's sheet focused, unsaid
        script(f"Obj1 := Client.GetDocumentByPath('{self.other_sheet}');\nClient.ShowDocument(Obj1);")
        self.assertEqual(Path(focused_document()).name, self.other_sheet.name, "the set-up did not hold")

        out = asyncio.run(main.get_screenshot(None, view_type="sch"))
        self.assertNotIsInstance(out, list, "captured, not refused: the set-up no longer splits the sheets")
        out = json.loads(out)
        self.assertFalse(out.get("success"), out)
        after = focused_document()
        self.assertEqual(Path(after).name, self.other_sheet.name,
                         f"after the refusal Altium has {after} focused, not {self.other_sheet.name} "
                         f"as before the call: {out}")
        self.assertEqual(shown_document(altium_forms()[self.main_window][0]), self.main_sheet.name)


def focused_document():
    """The document Altium has focused, read by script: its path, '' for none."""
    return script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                  "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()


if __name__ == "__main__":
    unittest.main()
