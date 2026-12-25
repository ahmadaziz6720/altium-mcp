"""Live test of edit_schematic's replace_component from a .SchLib, and of the
unique ID a placed part gets, in a running Altium Designer.

- The first part placed from a symbol has a unique ID of its own: not the
  library symbol's, and not that of the same symbol placed on another sheet
  (upstream 0.8.1).
- replace_component keeps the replaced part's unique ID and designator, and
  leaves the .SchLib it opened itself closed and its file unchanged, as
  place_component does (A131).
- A dry run changes nothing: the sheet's file and modified flag stay as they
  were, with a failed operation beside it too (A42).

See tests/live_altium.py for how to run it. The libraries are copies of the
"SpiritLevel-SL1" example's; everything is made in a temporary folder and
closed unsaved at the end.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool
from tests.test_live_edit_nothing_applied import set_modified
from tests.test_live_place_library_state import file_hash, open_state
from tests.test_live_symbol_footprint import JUMPER, SCHLIB

if LIVE:
    import main
    import win32api


def part_ids(path, kind="SCH"):
    """{designator, or symbol name in a library: unique ID} of the parts of
    an open sheet or library, read through Altium."""
    name = "Comp.Designator.Text" if kind == "SCH" else "Comp.LibReference"
    iterator = "SchIterator_Create" if kind == "SCH" else "SchLibIterator_Create"
    out = script("var Doc : ISch_Document; It : ISch_Iterator; Comp : ISch_Component; S : String;\nbegin\n"
                 f"Doc := OpenSchDoc('{path}');\nS := '';\nIt := Doc.{iterator};\n"
                 "It.AddFilter_ObjectSet(MkSet(eSchComponent));\nComp := It.FirstSchObject;\n"
                 "while Comp <> nil do\nbegin\n"
                 f"  S := S + {name} + '|' + Comp.UniqueId + #13#10;\n"
                 "  Comp := It.NextSchObject;\nend;\nDoc.SchIterator_Destroy(It);\nResultText := S;\nend;")
    return dict(line.split("|") for line in out.splitlines() if "|" in line)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists(), "Altium's example library is not there")
class LiveReplaceComponentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="replace_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        cls.lib = cls.tmp / "Parts.SchLib"
        cls.new_lib = cls.tmp / "New.SchLib"
        shutil.copyfile(SCHLIB, cls.lib)
        shutil.copyfile(SCHLIB, cls.new_lib)
        cls.symbol_id = part_ids(cls.lib, "SCHLIB")[JUMPER]
        close_all_under(str(cls.lib))
        project = cls.tmp / "Target.PrjPcb"
        assert tool(main.create_project(None, str(project))).get("success")
        cls.sheets = [cls.tmp / "One.SchDoc", cls.tmp / "Two.SchDoc"]
        for sheet in cls.sheets:
            out = tool(main.add_project_document(None, str(project), str(sheet), create=True))
            assert out.get("success"), out
            # The first and only part placed from the symbol by this call
            out = tool(main.edit_schematic(None, str(sheet), [
                {"op": "place_component", "library": str(cls.lib), "symbol": JUMPER, "designator": "J1",
                 "x": 3000, "y": 3000}], save=True))
            assert out.get("applied") == 1, out

    def replace(self, dry_run, extra=(), save=False, designator="J1"):
        self.assertIsNone(open_state(self.new_lib), "the new part's library was open before the call")
        return tool(main.edit_schematic(None, str(self.sheets[0]), [
            {"op": "replace_component", "designator": designator, "item": JUMPER,
             "library": str(self.new_lib), "dry_run": dry_run}, *extra], save=save))

    def test_a_placed_part_has_a_unique_id_of_its_own(self):
        ids = [part_ids(sheet)["J1"] for sheet in self.sheets]
        self.assertTrue(all(ids), ids)
        self.assertNotIn(self.symbol_id, ids, "a placed part has the library symbol's unique ID")
        self.assertNotEqual(ids[0], ids[1], "the same symbol on two sheets gave two parts one unique ID")

    def test_replace_keeps_the_id_and_leaves_the_library_closed(self):
        before, lib_file = part_ids(self.sheets[0])["J1"], file_hash(self.new_lib)
        out = self.replace(False)
        self.assertEqual(out.get("applied"), 1, out)
        self.assertTrue(out.get("success"), out)
        self.assertIs(out["details"][0]["unique_id"]["kept"], True, out)
        self.assertEqual(part_ids(self.sheets[0]), {"J1": before})
        self.assertIsNone(open_state(self.new_lib), "the library the call opened is left open")
        self.assertEqual(file_hash(self.new_lib), lib_file, "the library's file changed")
        self.assertIs(open_state(self.sheets[0]), True, "the replacement is not marked modified")

    def test_a_dry_run_leaves_the_sheet_and_the_library_as_they_were(self):
        set_modified(self.sheets[0], False)
        before, ids = file_hash(self.sheets[0]), part_ids(self.sheets[0])
        out = self.replace(True, save=True)
        self.assertTrue(out.get("success"), out)
        self.assertIs(out.get("saved"), False, out)
        self.assertEqual(file_hash(self.sheets[0]), before, "a dry run changed the sheet's file")
        self.assertIs(open_state(self.sheets[0]), False, "a dry run marked the sheet modified")
        self.assertEqual(part_ids(self.sheets[0]), ids)
        self.assertIsNone(open_state(self.new_lib), "the library the call opened is left open")

    def test_a_dry_run_beside_a_failed_operation_leaves_the_flag(self):
        set_modified(self.sheets[0], False)
        out = self.replace(True, extra=[{"op": "delete_component", "designator": "NO_SUCH_PART"}])
        self.assertEqual(out.get("applied"), 1, out)
        self.assertFalse(out.get("success"), out)
        self.assertIs(open_state(self.sheets[0]), False, "nothing changed, but the sheet is marked modified")


if __name__ == "__main__":
    unittest.main()
