"""Live test of the tools that compile a project, each the first call after a
script closed one of its sheets unsaved (A196), in a running Altium Designer.

Altium keeps a closed sheet of an open project in memory, edits and all, and
the compile went on with that copy: a part deleted and dropped again by the
close was missing from every tool's result, reported as success. Now
run_altium_script moves the time of the file of a sheet it closed unsaved, its
content untouched, and the next compile reads the file.

See tests/live_altium.py for how to run it. The project worked on is a copy of
the "SpiritLevel-SL1" example. What a tool compiled is read back by a script
that does not compile.
"""
import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under,
                               open_project, remove_folder, script, tool)
from tests.test_live_compile_option import STATE
from tests.test_live_project_option_recipe import PROJECT, SOURCE

if LIVE:
    import main
    import netlist_diff
    import win32api

BOARD = Path(PROJECT).with_suffix(".PcbDoc").name
SNAPSHOT = "closedsheet"
# The first sheet of the project's list, and two others
FIRST, POWER, LEDS = "SL_Config_2E.SchDoc", "SL_Power.SchDoc", "SL_LCD_SW_LED_2E.SchDoc"

COMPILED = """var
    Flat : IDocument;
    I : Integer;
    S : String;
begin
Flat := GetWorkspace.DM_GetProjectFromPath('%s').DM_DocumentFlattened;
S := '';
for I := 0 to Flat.DM_ComponentCount - 1 do
    S := S + Flat.DM_Components(I).DM_PhysicalDesignator + '|';
ResultText := S;
end;"""


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SOURCE.exists(), "Altium's examples are not there")
class LiveCompileClosedSheetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="closedsheet_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        for source in [*SOURCE.glob("*.SchDoc"), SOURCE / PROJECT, SOURCE / BOARD]:
            shutil.copyfile(source, cls.tmp / source.name)
        cls.project = str(cls.tmp / PROJECT)
        cls.snapshot = netlist_diff.snapshot_path(main.EXCHANGE_DIR / "netlists", cls.project, SNAPSHOT)
        cls.addClassCleanup(cls.snapshot.unlink, missing_ok=True)
        cls.addClassCleanup(close_all_under, cls.tmp)
        open_project(cls.project)
        # What each tool says of the files, before any edit
        tool(main.compare_netlist(None, project_path=cls.project, against="", save_as=SNAPSHOT))
        cls.whole = {name: getattr(cls, name)() for name in cls.TOOLS}
        cls.parts = cls.compiled()

    TOOLS = ("get_project_components", "compare_netlist", "get_erc_violations", "preview_eco")

    @classmethod
    def get_project_components(cls):
        return tool(main.get_project_components(None, project_path=cls.project))["component_count"]

    @classmethod
    def compare_netlist(cls):
        reply = tool(main.compare_netlist(None, project_path=cls.project, against=SNAPSHOT, save_as=""))
        return reply["summary"]

    @classmethod
    def get_erc_violations(cls):
        reply = tool(main.get_erc_violations(None, project_path=cls.project))
        Path(reply["full_list"]).unlink(missing_ok=True)
        return reply["total"], reply["suppressed"], reply["unsaved_in_altium"]

    @classmethod
    def preview_eco(cls):
        return tool(main.preview_eco(None, project_path=cls.project))["summary"]

    @classmethod
    def compiled(cls):
        """The parts of the last compile, read with no compile of its own."""
        return sorted(d for d in script(COMPILED % cls.project).strip().split("|") if d)

    def delete(self, sheet, designator):
        """Delete a part on a sheet, opened for it, and leave it unsaved."""
        script(f"Client.OpenDocument('SCH', '{self.tmp / sheet}');\nResultText := 'open';")
        reply = tool(main.edit_schematic(None, str(self.tmp / sheet), [
            {"op": "delete_component", "designator": designator}], save=False))
        self.assertTrue(reply.get("success"), reply)

    def compile_plainly(self):
        script(f"Obj1 := GetWorkspace.DM_GetProjectFromPath('{self.project}');\nObj1.DM_Compile;\n"
               "ResultText := 'compiled';")
        return self.compiled()

    def digest(self, sheet):
        return hashlib.sha256((self.tmp / sheet).read_bytes()).hexdigest()

    def missing(self):
        return sorted(set(self.parts) - set(self.compiled()))

    # Another part for each tool, so that each starts from edits of its own
    def test_1_each_tool_first_after_the_close(self):
        for name, part in zip(self.TOOLS, ("C1", "C2", "C3", "C5")):
            with self.subTest(name):
                before = self.digest(POWER)
                self.delete(POWER, part)
                self.assertNotIn(part, self.compile_plainly())
                close(str(self.tmp / POWER))
                state = script(STATE)
                got = getattr(self, name)()
                self.assertEqual(self.missing(), [], "parts in the file, missing from the compile")
                self.assertEqual(got, self.whole[name])
                self.assertEqual(script(STATE), state, "the call left the open documents otherwise")
                self.assertEqual(self.digest(POWER), before)

    def test_2_two_sheets_closed_in_one_script(self):
        self.delete(FIRST, "C4")
        self.delete(LEDS, "LCD1")
        self.compile_plainly()
        # A sheet with edits is not always marked modified
        script(f"Client.GetDocumentByPath('{self.tmp / LEDS}').SetModified(False);\nResultText := 'set';")
        script("".join(f"Obj1 := Client.GetDocumentByPath('{self.tmp / sheet}');\nObj1.SetModified(False);\n"
                       "Client.CloseDocument(Obj1);\n" for sheet in (FIRST, LEDS)) + "ResultText := 'closed';")
        self.assertEqual(self.get_project_components(), len(self.parts))
        self.assertEqual(self.missing(), [])

    def test_3_an_open_sheet_keeps_its_unsaved_edit(self):
        self.delete(LEDS, "S2")
        self.delete(POWER, "C6")
        self.compile_plainly()
        close(str(self.tmp / POWER))
        state = script(STATE)
        self.assertIn(f"{self.tmp / LEDS} True", state)
        for name in self.TOOLS:
            with self.subTest(name):
                getattr(self, name)()
                self.assertIn("S2", self.missing())
                self.assertNotIn("C6", self.missing())
                self.assertEqual(script(STATE), state, "the call left the open documents otherwise")
        close(str(self.tmp / LEDS))


if __name__ == "__main__":
    unittest.main()
