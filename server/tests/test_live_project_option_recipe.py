"""Live test of the project option recipes of docs/recipes.md (A62): the
scripts, read out of the file and filled in, open a project by its path and
change one of its options, the project left open, in a running Altium Designer.

See tests/live_altium.py for how to run it. The project worked on is a copy of
the "SpiritLevel-SL1" example's sheets. Every net of the example has a label,
so the option that names a net after a port changes nothing there: the labels
are taken off the copy first. (The one for sheet entries renamed nothing on it,
labels or not: of that one only the file and Altium's own reading are tested.)
What the script did is read from the saved .PrjPcb, from the next compile's
nets, and from Altium after the project was closed and opened again.
"""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, modified,
                               open_documents, remove_folder, script, tool)
from tests.test_recipes import scripts as recipe_scripts

if LIVE:
    import main
    import win32api
    from schdoc_reader import read_schdoc

SOURCE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
PROJECT = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PrjPcb"
OPTION = "AllowPortNetNames"
OPTIONS = (OPTION, "AllowSheetEntryNetNames", "AppendSheetNumberToLocalNets")


def remove_labels(sheet):
    """Take every net label off a sheet and save it."""
    return script(f"""var
    Doc, It, O : IDispatch;
    N, I : Integer;
begin
Doc := OpenSchDoc('{sheet}');
N := 0;
It := Doc.SchIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetLabel));
O := It.FirstSchObject;
while O <> nil do
begin
    N := N + 1;
    O := It.NextSchObject;
end;
Doc.SchIterator_Destroy(It);
SchServer.ProcessControl.PreProcess(Doc, '');
for I := 1 to N do
begin
    It := Doc.SchIterator_Create;
    It.AddFilter_ObjectSet(MkSet(eNetLabel));
    O := It.FirstSchObject;
    Doc.SchIterator_Destroy(It);
    Doc.RemoveSchObject(O);
    SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, O.I_ObjectAddress);
end;
SchServer.ProcessControl.PostProcess(Doc, '');
SaveDoc('{sheet}');
ResultText := IntToStr(N);
end;""").strip()


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SOURCE.exists(), "Altium's examples are not there")
class LiveProjectOptionRecipeTest(unittest.TestCase):
    """The tests run in order: the first needs the project not yet open."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="optionrecipe_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        cls.sheets = []
        for source in sorted(SOURCE.glob("*.SchDoc")):
            cls.sheets.append(cls.tmp / source.name)
            shutil.copyfile(source, cls.sheets[-1])
        cls.project = cls.tmp / PROJECT
        shutil.copyfile(SOURCE / PROJECT, cls.project)

    def set_option(self, option, on):
        text = recipe_scripts()["A62 (2)"].replace("<project>", str(self.project))
        return script(text.replace("<option>", option).replace("<on>", str(on))).strip()

    def lines(self):
        """The project file's lines, whichever line ends it has."""
        return self.project.read_bytes().decode("utf-8-sig").splitlines()

    def saved(self, option):
        return [line for line in self.lines() if line.startswith(option + "=")]

    def compiled_nets(self):
        """The nets of a new compile, by the pins on each: {pins: net}."""
        self.assertEqual(tool(main.get_erc_violations(None, project_path=str(self.project)))["project_path"],
                         str(self.project))
        out = {}
        for line in script(recipe_scripts()["A54"].replace("<project>", str(self.project))).strip().splitlines()[1:]:
            net, designator, pin, _ = line.split("|", 3)
            out.setdefault(net, set()).add(f"{designator}-{pin}")
        return {frozenset(pins): net for net, pins in out.items() if net}

    def test_1_a_project_not_open_is_said_so(self):
        before = self.project.read_bytes()
        self.assertEqual(self.set_option(OPTION, True), "NOT OPEN")
        self.assertEqual(self.project.read_bytes(), before)

    def test_2_the_option_is_in_the_file_and_in_the_next_compiles_nets(self):
        opened = script(recipe_scripts()["A62 (1)"].replace("<project>", str(self.project))).strip()
        self.assertEqual(opened, str(self.project))
        for sheet in self.sheets:
            remove_labels(sheet)
            self.assertFalse([r for r in read_schdoc(sheet) if r and r.get("RECORD") == "25"], sheet.name)
        # The first save writes the example in this Altium's own way
        script(f"SaveDoc('{self.project}');\nResultText := 'saved';")
        before = self.lines()
        self.assertEqual(self.saved(OPTION), [f"{OPTION}=0"])
        off = self.compiled_nets()

        self.assertEqual(self.set_option(OPTION, True), "False|True")
        self.assertEqual(self.lines(), [f"{OPTION}=1" if line == f"{OPTION}=0" else line for line in before])
        on = self.compiled_nets()
        self.assertEqual(set(on), set(off), "the option changed what is connected, not only the names")
        renamed = {on[pins] for pins in on if on[pins] != off[pins]}
        ports = {r.get("NAME") for sheet in self.sheets for r in read_schdoc(sheet)
                 if r and r.get("RECORD") == "18"}
        self.assertTrue(renamed, "no net has another name")
        # A name two nets would share gets a number: CLK_BRD, CLK_BRD_1
        self.assertEqual({n for n in renamed if n not in ports and re.sub("_[0-9]+$", "", n) not in ports}, set())

        self.assertEqual(self.set_option(OPTION, False), "True|False")
        self.assertEqual(self.lines(), before)
        self.assertEqual(self.compiled_nets(), off)

    def test_3_each_option_named_is_saved_and_an_unsaved_sheet_is_left_as_it_is(self):
        sheet = self.sheets[0]
        on_disk = sheet.read_bytes()
        script(f"Obj1 := Client.GetDocumentByPath('{sheet}');\nObj1.SetModified(True);\nResultText := 'set';")
        for option in OPTIONS:
            with self.subTest(option):
                before = self.lines()
                self.assertEqual(self.set_option(option, True), "False|True")
                self.assertEqual(self.lines(), [f"{option}=1" if line == f"{option}=0" else line for line in before])
                self.assertEqual(self.saved(option), [f"{option}=1"])
        self.assertTrue(modified(str(sheet)))
        self.assertEqual(sheet.read_bytes(), on_disk)

    def test_4_a_project_with_unsaved_changes_is_not_touched(self):
        before = self.project.read_bytes()
        script(f"Obj1 := Client.GetDocumentByPath('{self.project}');\nObj1.SetModified(True);\nResultText := 'set';")
        self.assertEqual(self.set_option(OPTION, False), "PROJECT NOT SAVED")
        self.assertEqual(self.project.read_bytes(), before)
        self.assertTrue(modified(str(self.project)))

    def test_5_the_project_opened_again_has_the_options(self):
        close_all_under(self.tmp)
        self.assertNotIn(str(self.project), open_documents())
        self.assertEqual(self.set_option(OPTION, True), "NOT OPEN")
        script(recipe_scripts()["A62 (1)"].replace("<project>", str(self.project)))
        for option in OPTIONS:
            with self.subTest(option):
                self.assertEqual(self.saved(option), [f"{option}=1"])
                said = script(f"Obj1 := GetWorkspace.DM_GetProjectFromPath('{self.project}');\n"
                              f"ResultText := BoolToStr(Obj1.DM_Get{option}, True);").strip()
                self.assertEqual(said, "True")


if __name__ == "__main__":
    unittest.main()
