"""Live test of the sheet's modified flag after an edit_schematic call that
applied nothing, in a running Altium Designer (A42): the flag is as it was
before the call (a sheet saved is not left marked modified when no operation
changed it; one the user had changed stays so), and a call that applied an
operation still leaves the sheet marked modified for the user to review.

The flag is read through Altium (the open document's Modified), the file by
its hash. See tests/live_altium.py for how to run it. The library is a copy
of the "SpiritLevel-SL1" example's, the sheet is built from it in a
temporary folder, and everything is closed unsaved at the end.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool
from tests.test_live_place_library_state import file_hash, open_state
from tests.test_live_symbol_footprint import JUMPER, PCBLIB, SCHLIB

if LIVE:
    import main
    import win32api

NOT_IN_LIBRARY = "NO_SUCH_SYMBOL_A42"


def set_modified(path, flag):
    script(f"Obj1 := Client.GetDocumentByPath('{path}');\nObj1.SetModified({'True' if flag else 'False'});\n"
           "ResultText := 'set';")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists() and PCBLIB.exists(), "Altium's example libraries are not there")
class LiveEditNothingAppliedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="nothing_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        cls.lib = cls.tmp / "Parts.SchLib"
        shutil.copyfile(SCHLIB, cls.lib)
        project = cls.tmp / "Target.PrjPcb"
        assert tool(main.create_project(None, str(project))).get("success")
        cls.sheet = cls.tmp / "Sheet.SchDoc"
        part = {"designator": "R1", "symbol_library": str(cls.lib), "symbol": "RES", "x": 1000, "y": 1000}
        out = tool(main.build_schematic(None, [part], project_path=str(project), sheet_path=str(cls.sheet)))
        assert out.get("success"), out
        close_all_under(str(cls.lib))

    def setUp(self):
        # The sheet open, saved, unmodified: the start of each case
        script(f"Obj1 := Client.OpenDocument('SCH', '{self.sheet}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := Obj1.FileName;")
        set_modified(self.sheet, False)
        self.assertIs(open_state(self.sheet), False, "the sheet did not start unmodified")
        self.hash = file_hash(self.sheet)

    def edit(self, op, save=False):
        return tool(main.edit_schematic(None, str(self.sheet), [op], save=save))

    def missing(self):
        return {"op": "place_component", "library": str(self.lib), "symbol": NOT_IN_LIBRARY,
                "designator": "J1", "x": 3000, "y": 3000}

    def test_nothing_applied_leaves_the_sheet_unmodified(self):
        out = self.edit(self.missing())
        self.assertEqual(out.get("applied"), 0, out)
        self.assertFalse(out.get("success"), out)
        self.assertEqual(file_hash(self.sheet), self.hash, "the sheet's file changed")
        self.assertIs(open_state(self.sheet), False,
                      "the sheet is left marked modified, nothing on it changed")

    def test_nothing_applied_leaves_a_modified_sheet_modified(self):
        set_modified(self.sheet, True)
        out = self.edit(self.missing())
        self.assertEqual(out.get("applied"), 0, out)
        self.assertIs(open_state(self.sheet), True, "the user's unsaved change was marked saved")

    def test_an_applied_operation_leaves_the_sheet_modified(self):
        out = self.edit({"op": "place_component", "library": str(self.lib), "symbol": JUMPER,
                         "designator": "J2", "x": 4000, "y": 3000})
        self.assertEqual(out.get("applied"), 1, out)
        self.assertEqual(file_hash(self.sheet), self.hash, "the sheet's file changed without save")
        self.assertIs(open_state(self.sheet), True, "an applied change is not marked modified")

    def test_nothing_applied_with_save_leaves_the_sheet_unmodified(self):
        out = self.edit(self.missing(), save=True)
        self.assertEqual(out.get("applied"), 0, out)
        self.assertIs(open_state(self.sheet), False, "the sheet is left marked modified after save")


if __name__ == "__main__":
    unittest.main()
