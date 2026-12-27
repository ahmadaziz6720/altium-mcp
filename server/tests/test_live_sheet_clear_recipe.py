"""Live test of the sheet clearing and sheet removal recipes of docs/recipes.md
(A52): the scripts, read out of the file and filled in, clear a sheet and take
a sheet out of its project, in a running Altium Designer.

See tests/live_altium.py for how to run it. The project worked on is a copy of
the "SpiritLevel-SL1" example's sheets. What the scripts did is read from the
saved files, from the next compile and, for a part placed after the clear, from
edit_schematic's saved sheet.
"""
import re
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under,
                               modified, open_project, remove_folder, script, tool)
from tests.test_recipes import scripts as recipe_scripts

if LIVE:
    import main
    import win32api
    from schdoc_reader import read_schdoc

SOURCE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
PROJECT = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PrjPcb"
LIBRARY = SOURCE / "Libraries" / "SpiritLevel_2E.SchLib"
CLEARED = "SL_Power.SchDoc"
REMOVED = "SL_Config_2E.SchDoc"
# Records the clear keeps: text string, text frame, template, parameter, note
KEPT = {"4", "28", "39", "41", "209"}


def top_level(records):
    """The sheet's own objects, the sheet's settings record left out."""
    return [r for r in records[2:] if r and "RECORD" in r and "OWNERINDEX" not in r]


def kept_objects(records):
    """The objects the clear keeps: {what each is, where and its text: count}."""
    return Counter(tuple((k, r.get(k, "")) for k in ("RECORD", "NAME", "TEXT", "LOCATION.X", "LOCATION.Y"))
                   for r in top_level(records) if r["RECORD"] in KEPT)


def designators(records):
    return {r["TEXT"] for r in records if r and r.get("RECORD") == "34"}


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SOURCE.exists(), "Altium's examples are not there")
class LiveSheetClearRecipeTest(unittest.TestCase):
    """The tests run in order: the first needs the project not yet open."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="clearrecipe_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        for source in [*SOURCE.glob("*.SchDoc"), SOURCE / PROJECT, LIBRARY]:
            shutil.copyfile(source, cls.tmp / source.name)
        cls.project = cls.tmp / PROJECT

    def recipe(self, key, sheet):
        text = recipe_scripts()[key].replace("<project>", str(self.project))
        return script(text.replace("<sheet>", str(sheet))).strip()

    def documents(self):
        """[(section number, DocumentPath)] of the saved project file."""
        text = self.project.read_bytes().decode("utf-8-sig")
        return [(int(n), path) for n, path in
                re.findall(r"(?m)^\[Document(\d+)\]\r?\nDocumentPath=([^\r\n]*)", text)]

    def parts(self):
        """The designators of a new compile."""
        out = tool(main.get_project_components(None, project_path=str(self.project)))
        self.assertIn("components", out, out)
        return {d for c in out["components"] for d in c["designators"]}

    def test_1_a_project_not_open_is_said_so(self):
        before = self.project.read_bytes()
        self.assertEqual(self.recipe("A52 (3)", self.tmp / REMOVED), "NOT OPEN")
        self.assertEqual(self.project.read_bytes(), before)

    def test_2_a_cleared_sheet_keeps_parameters_and_notes_and_takes_a_new_part(self):
        sheet = self.tmp / CLEARED
        open_project(str(self.project))
        # A free note for the sheet, which the example's power sheet has none
        # of; the save also writes the sheet in this Altium's own way
        script(f"""var
    Doc, N : IDispatch;
begin
Doc := OpenSchDoc('{sheet}');
SchServer.ProcessControl.PreProcess(Doc, '');
N := SchServer.SchObjectFactory(eNote, eCreate_Default);
N.Location := Point(MilsToCoord(500), MilsToCoord(500));
N.Text := 'A52 free note';
Doc.RegisterSchObjectInContainer(N);
SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, N.I_ObjectAddress);
SchServer.ProcessControl.PostProcess(Doc, '');
SaveDoc('{sheet}');
ResultText := 'added';
end;""")
        before = read_schdoc(sheet)
        gone = designators(before)
        types = {r["RECORD"] for r in top_level(before)}
        self.assertTrue(gone)
        self.assertLessEqual({"1", "4", "27", "41", "209"}, types)
        compiled = self.parts()
        self.assertLessEqual(gone, compiled)

        said = self.recipe("A52 (2)", sheet)
        self.assertRegex(said, r"^removed [1-9]\d*$")
        saved = read_schdoc(sheet)
        self.assertEqual({r["RECORD"] for r in top_level(saved)} - KEPT, set(), said)
        self.assertEqual(kept_objects(saved), kept_objects(before))
        self.assertEqual(designators(saved), set())
        self.assertFalse(modified(str(sheet)))
        self.assertEqual(self.parts(), compiled - gone, "the compile still holds a removed part")

        out = tool(main.edit_schematic(None, str(sheet), [
            {"op": "place_component", "library": str(self.tmp / LIBRARY.name), "symbol": "RES",
             "designator": "R952", "x": 2000, "y": 2000}], save=True))
        self.assertEqual(out.get("applied"), 1, out)
        self.assertEqual(designators(read_schdoc(sheet)), {"R952"})
        self.assertEqual(self.parts(), (compiled - gone) | {"R952"})

    def test_3_a_project_with_unsaved_changes_and_a_sheet_not_in_it_are_left(self):
        before = self.project.read_bytes()
        script(f"Obj1 := Client.GetDocumentByPath('{self.project}');\nObj1.SetModified(True);\nResultText := 'set';")
        self.assertEqual(self.recipe("A52 (3)", self.tmp / REMOVED), "PROJECT NOT SAVED")
        self.assertEqual(self.project.read_bytes(), before)
        script(f"SaveDoc('{self.project}');\nResultText := 'saved';")
        before = self.project.read_bytes()
        self.assertEqual(self.recipe("A52 (3)", self.tmp / "Nowhere.SchDoc"), "NOT IN PROJECT")
        self.assertEqual(self.project.read_bytes(), before)

    def drop_stale_section(self, removed):
        """The step the section leaves to the session: the highest [DocumentN]
        section, which AD25's save left stale, cut from the project file."""
        documents = self.documents()
        number, path = max(documents)
        self.assertTrue(path == removed or [p for _, p in documents].count(path) == 2,
                        f"section {number} is not a stale one: {documents}")
        data = self.project.read_bytes()
        head = re.search(rb"(?m)^\[Document%d\]\r?$" % number, data)
        following = re.search(rb"(?m)^\[", data[head.end():])
        end = head.end() + following.start() if following else len(data)
        self.project.write_bytes(data[:head.start()] + data[end:])

    def test_4_the_sheet_has_no_section_left_and_no_other_is_doubled(self):
        compiled = self.parts()
        listed = [path for _, path in self.documents()]
        # One from the middle of the list, then the one listed last
        for name in (REMOVED, listed[-1]):
            with self.subTest(name):
                sheet = self.tmp / name
                on_disk = sheet.read_bytes()
                script(f"Obj1 := OpenSchDoc('{sheet}');\nObj1 := Client.GetDocumentByPath('{sheet}');\n"
                       "Obj1.SetModified(True);\nResultText := 'set';")
                gone = designators(read_schdoc(sheet))
                self.assertTrue(gone)
                before = [path for _, path in self.documents()]
                self.assertEqual(before.count(name), 1)

                self.assertEqual(self.recipe("A52 (3)", sheet), "removed")
                self.drop_stale_section(name)
                after = self.documents()
                self.assertEqual(sorted(path for _, path in after), sorted(p for p in before if p != name))
                self.assertEqual([n for n, _ in after], list(range(1, len(before))), "the sections' numbers")
                self.assertEqual(sheet.read_bytes(), on_disk, "the sheet's file was written")
                self.assertTrue(modified(str(sheet)), "the sheet's unsaved change was lost")
                compiled -= gone
                self.assertEqual(self.parts(), compiled)

        # The file deleted afterwards, and the project opened again
        after = self.documents()
        close_all_under(self.tmp)
        (self.tmp / REMOVED).unlink()
        open_project(str(self.project))
        self.assertEqual(self.parts(), compiled)
        self.assertEqual(self.documents(), after)


if __name__ == "__main__":
    unittest.main()
