"""Live test of edit_schematic's place_component from an .IntLib on a sheet
in Altium's second editor window (A120). Altium places a part from an
integrated library only on the schematic in front, so the sheet is brought
to the front first (Client.ShowDocument). When the editor window holding it
is minimized, Altium leaves the focus where it was: every place_component
failed "could not bring the sheet to the front".

Here a second editor window is opened (Client:NewDocumentForm, as in
test_live_screenshot_view_document), the sheet opened in it behind another
sheet's tab, the window minimized and a sheet of the main window shown. The
part placed is read back from the sheet by script.

Copies of three sheets of the SpiritLevel-SL1 example and of the "Atmel
QTouch" integrated library Altium installs are used (skipped when they are
not there), in a temporary folder, closed unsaved; the second editor window
is closed again ("Close this window only"), and the document that was in
front is shown again. See tests/live_altium.py for how to run it.
"""
import json
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, remove_folder,
                               script, tool)

if LIVE:
    import main
    import win32api
    import win32con
    import win32gui
    from tests.test_live_screenshot_view_document import altium_forms, close_second_window, shown_document

EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
QTOUCH = Path(r"C:\Users\Public\Documents\Altium\AD25\Library\QTouch\Atmel QTouch.IntLib")


def focused():
    return script("if (Client.CurrentView <> nil) and (Client.CurrentView.OwnerDocument <> nil) then\n"
                  "    ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()


def show(path):
    script(f"Obj1 := Client.OpenDocument('SCH', '{path}');\nClient.ShowDocument(Obj1);")


def designators(sheet):
    """The designators of the components on an open sheet, read through Altium."""
    out = script(f"""var
    D : ISch_Document;
    It : ISch_Iterator;
    C : ISch_Component;
    S : String;
begin
D := SchServer.GetSchDocumentByPath('{sheet}');
S := '';
It := D.SchIterator_Create;
It.AddFilter_ObjectSet(MkSet(eSchComponent));
C := It.FirstSchObject;
while C <> nil do
begin
    S := S + C.Designator.Text + '|' + C.LibReference + #13#10;
    C := It.NextSchObject;
end;
D.SchIterator_Destroy(It);
ResultText := S;
end;""")
    return dict(line.split("|", 1) for line in out.splitlines() if line.strip())


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless((EXAMPLE / "SL_Power.SchDoc").exists() and QTOUCH.exists(),
                     f"Altium's example is not at {EXAMPLE}, or its QTouch library is not installed")
class LiveSecondWindowPlaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        front = focused()
        if front:
            cls.addClassCleanup(script, f"Obj1 := Client.GetDocumentByPath('{front}');\n"
                                        "if Obj1 <> nil then Client.ShowDocument(Obj1);")
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="sch_second_window_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.main_sheet, cls.sheet, cls.cover = tmp / "MainWin.SchDoc", tmp / "Second.SchDoc", tmp / "Cover.SchDoc"
        shutil.copyfile(EXAMPLE / "SL_Power.SchDoc", cls.main_sheet)
        shutil.copyfile(EXAMPLE / "SL_LCD_SW_LED_2E.SchDoc", cls.sheet)
        shutil.copyfile(EXAMPLE / "SL_Config_2E.SchDoc", cls.cover)
        cls.intlib = tmp / "QTouch.IntLib"
        shutil.copyfile(QTOUCH, cls.intlib)
        cls.addClassCleanup(close_all_under, str(tmp))
        show(cls.main_sheet)

        before = altium_forms()
        script("Client.SendMessage('Client:NewDocumentForm', '', 255, Client.CurrentView);")
        new = [h for h in altium_forms() if h not in before]
        if len(new) != 1:
            raise AssertionError(f"Client:NewDocumentForm opened {len(new)} editor windows, not one")
        cls.second = new[0]
        # Closed after the sheets (class cleanups run last in, first out)
        cls.addClassCleanup(close_second_window, cls.second)
        cls.addClassCleanup(close_all_under, str(tmp))
        main_hwnd = [h for h in before if shown_document(before[h][0]) == cls.main_sheet.name]
        if len(main_hwnd) != 1:
            raise AssertionError(f"no single editor window shows {cls.main_sheet.name}: {before}")
        l, t, r, b = before[main_hwnd[0]][1]
        win32gui.ShowWindow(cls.second, win32con.SW_RESTORE)
        win32gui.MoveWindow(cls.second, l + 150, t + 120, (r - l) // 2, (b - t) // 2, True)
        main._bring_to_front(cls.second)
        time.sleep(1)
        # The sheet in the second window, behind another sheet's tab there
        show(cls.sheet)
        show(cls.cover)
        forms = altium_forms()
        if shown_document(forms.get(cls.second, ("",))[0]) != cls.cover.name:
            raise AssertionError(f"the second editor window does not show {cls.cover.name}: {forms}")
        win32gui.ShowWindow(cls.second, win32con.SW_MINIMIZE)
        show(cls.main_sheet)

    def test_place_from_an_intlib_on_a_sheet_in_a_minimized_second_window(self):
        self.assertTrue(win32gui.IsIconic(self.second), "the set-up did not hold: the second window is not minimized")
        self.assertEqual(Path(focused()).name, self.main_sheet.name, "the set-up did not hold")
        ops = [{"op": "place_component", "library": str(self.intlib), "symbol": "QTouchButton",
                "designator": "S9", "x": 500, "y": 500}]
        out = tool(main.edit_schematic(None, str(self.sheet), ops))
        got = designators(self.sheet)
        self.assertEqual(got.get("S9"), "QTouchButton",
                         f"the part is not on {self.sheet.name}: {json.dumps(out)}")
        self.assertEqual(out.get("applied"), 1, out)
        self.assertNotIn("S9", designators(self.main_sheet), "the part went onto the main window's sheet")


if __name__ == "__main__":
    unittest.main()
