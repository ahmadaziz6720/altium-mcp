"""Live test of get_schematic_data's "No schematic data found" in a running
Altium Designer (A67 (g)), and of the project its result names (A142).
The tool reads the sheets of the focused project,
and with a library (or a document outside a project) in front there are none,
so it answered a bare "No schematic data found" for designators that are on
sheets of a project open in Altium. The message now says which project it read,
how many schematic sheets that project has and how many were open, and that the
project must be focused or its sheets open.

The test reads Altium's own state by script (the focused project, a sheet's
open state, the sheet's component) and checks the message against it. See
tests/live_altium.py for how to run it. It works on copies of Altium's example
sheet and library in a temp folder (skipped when they are not there), closed
unsaved.
"""
import asyncio
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under,
                               open_board, open_project, script)

if LIVE:
    import main
    import win32api

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
SHEET = SL1 / "SL_Power.SchDoc"
LIBRARY = SL1 / "Libraries" / "SpiritLevel_2E.SchLib"
# A top sheet of sheet symbols: no component on it
TOP_SHEET = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Bluetooth Sentinel\Host_Controller.SchDoc")
BOARD = SL1 / "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"
DESIGNATOR = "R13"


def focused_project():
    """The project Altium has focused, read by script."""
    return script("ResultText := GetWorkspace.DM_FocusedProject.DM_ProjectFullPath;").strip()


def is_open(path):
    """Whether Altium has the document open, read by script."""
    return script(f"ResultText := BoolToStr(Client.GetDocumentByPath('{path}') <> nil, True);").strip() == "True"


def front_document():
    return script("ResultText := '';\nif Client.CurrentView <> nil then "
                  "ResultText := Client.CurrentView.OwnerDocument.FileName;").strip()


def show_again(path):
    """Bring the document that was in front back, if it is still open."""
    script(f"Obj1 := Client.GetDocumentByPath('{path}');\n"
           "if Obj1 <> nil then Client.ShowDocument(Obj1);\nResultText := 'shown';")


def close_project(path):
    script(f"GetWorkspace.DM_CloseProject('{path}');\nResultText := 'closed';")


def get_data(designators):
    return json.loads(asyncio.run(main.get_schematic_data(None, designators)))


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SHEET.exists() and LIBRARY.exists() and TOP_SHEET.exists() and BOARD.exists(),
                     "Altium's example files are not there")
class LiveSchematicDataMessageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        self.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="sch_data_live_")))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.addCleanup(close_all_under, str(self.tmp))
        self.sheet = str(self.tmp / "SL_Power.SchDoc")
        self.library = str(self.tmp / "Parts.SchLib")
        shutil.copyfile(SHEET, self.sheet)
        shutil.copyfile(LIBRARY, self.library)

    def project(self, name, sheets):
        path = self.tmp / name
        path.write_text("[Design]\r\nVersion=1.0\r\n\r\n" + "".join(
            f"[Document{n}]\r\nDocumentPath={sheet}\r\n\r\n" for n, sheet in enumerate(sheets, start=1)),
            encoding="latin-1")
        return str(path)

    def compile(self, project):
        erc = json.loads(asyncio.run(main.get_erc_violations(None, project_path=project)))
        self.assertTrue(erc.get("compiled"), erc)
        if erc.get("full_list"):
            self.addCleanup(Path(erc["full_list"]).unlink, missing_ok=True)

    def test_a_library_in_front_is_named_with_what_the_call_read(self):
        # The project is compiled with its sheet closed, then a library is
        # shown: the focused "project" is Free Documents and has no sheet
        self.compile(self.project("Power.PrjPcb", ["SL_Power.SchDoc"]))
        self.assertFalse(is_open(self.sheet), "the fixture left the sheet open")
        script(f"Obj1 := Client.OpenDocument('SCHLIB', '{self.library}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := Obj1.FileName;")
        focused = focused_project()
        self.assertNotIn(self.tmp.name, focused, "the fixture left the project focused")

        out = get_data([DESIGNATOR])
        message = out.get("error", "")
        self.assertTrue(message.startswith("No schematic data found"), out)
        self.assertIn(focused, message, f"the message does not name the project it read ({focused}): {message}")
        self.assertEqual(out.get("project_path"), focused, out)
        self.assertIn("0 schematic sheets", message, message)
        self.assertIn("focus", message.lower(), message)
        self.assertIn("open", message.lower(), message)

        # What the message says to do works: the project's sheet shown, its
        # project focused, the designator is read
        script(f"Obj1 := Client.OpenDocument('SCH', '{self.sheet}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := Obj1.FileName;")
        self.assertIn(self.tmp.name, focused_project())
        found = get_data([DESIGNATOR])
        self.assertEqual([c["designator"] for c in found.get("components", [])], [DESIGNATOR], found)

    def test_a_focused_project_of_sheets_with_no_component_says_how_many_were_open(self):
        # A project of one sheet with no component, compiled and left focused:
        # the sheet counts and gives nothing. With no schematic in front the
        # call opens the project's sheet to focus it before it reads, so
        # Altium holds that one open when it reads (1 of 1). It is closed
        # again after the read (A61)
        sheet = str(self.tmp / "Top.SchDoc")
        shutil.copyfile(TOP_SHEET, sheet)
        # The project's board in front focuses it: a compile alone does not
        # when a document of another project is in front (A142)
        board = str(self.tmp / "Board.PcbDoc")
        shutil.copyfile(BOARD, board)
        project = self.project("Top.PrjPcb", ["Top.SchDoc", "Board.PcbDoc"])
        self.addCleanup(show_again, front_document())
        self.addCleanup(close_project, project)
        self.addCleanup(close_all_under, str(self.tmp))
        open_project(project)
        open_board(board)
        self.compile(project)
        self.assertEqual(focused_project().lower(), project.lower())
        self.assertFalse(is_open(sheet), "the fixture left the sheet open")

        message = get_data([DESIGNATOR]).get("error", "")
        self.assertFalse(is_open(sheet), "the call left the sheet it opened open")
        self.assertTrue(message.startswith("No schematic data found"), message)
        self.assertIn(focused_project(), message, message)
        self.assertIn("with 1 schematic sheet, 1 of them open", message, message)
        # The project was focused and its sheet read: no advice to focus it (A132)
        self.assertNotIn("focus the project", message, message)
        self.assertIn("hold no component", message, message)

    def test_two_empty_sheets_one_open_gives_no_advice_to_focus(self):
        # A132: a new project of two sheets with no component, one open and in
        # front: the project is focused and both sheets were read, so the
        # empty read says so and does not say to focus the project
        sheets = []
        for name in ("Top.SchDoc", "Top2.SchDoc"):
            sheets.append(str(self.tmp / name))
            shutil.copyfile(TOP_SHEET, sheets[-1])
        project = self.project("Two.PrjPcb", ["Top.SchDoc", "Top2.SchDoc"])
        self.compile(project)
        for sheet in sheets:
            close(sheet)
        script(f"Obj1 := Client.OpenDocument('SCH', '{sheets[0]}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := Obj1.FileName;")
        self.assertEqual(focused_project().lower(), project.lower())
        self.assertFalse(is_open(sheets[1]), "the fixture left the second sheet open")

        message = get_data([DESIGNATOR]).get("error", "")
        self.assertTrue(message.startswith("No schematic data found"), message)
        self.assertIn("with 2 schematic sheets, 1 of them open", message, message)
        self.assertNotIn("focus the project", message, message)
        self.assertIn("hold no component", message, message)

    def test_the_result_names_the_project_read_not_the_one_compiled(self):
        # A142: two projects open that share a designator, the second one
        # compiled with the first one's board in front. The call reads the
        # focused project, and the result must say which one that was
        projects, sheets = [], []
        for name in ("a", "b"):
            folder = self.tmp / name
            folder.mkdir()
            sheets.append(str(folder / "SL_Power.SchDoc"))
            shutil.copyfile(SHEET, sheets[-1])
            documents = ["SL_Power.SchDoc"]
            if name == "a":
                board = str(folder / "Board.PcbDoc")
                shutil.copyfile(BOARD, board)
                documents.append("Board.PcbDoc")
            projects.append(self.project(str(Path(name) / f"{name.upper()}.PrjPcb"), documents))
        before = front_document()
        # Cleanups run last first: documents, then projects, then the front
        self.addCleanup(show_again, before)
        for project in projects:
            self.addCleanup(close_project, project)
        self.addCleanup(close_all_under, str(self.tmp))
        open_project(projects[0])
        open_board(board)
        self.compile(projects[1])
        focused = focused_project()
        self.assertEqual(focused.lower(), projects[0].lower(), "the first project is not the focused one")

        out = get_data([DESIGNATOR, "NOSUCH1"])
        self.assertEqual(out.get("project_path", "").lower(), focused.lower(),
                         f"the result does not name the project read: its keys are {list(out)}")
        self.assertEqual(list(out)[0], "project_path")
        self.assertEqual([c["sheet"].lower() for c in out["components"]], [sheets[0].lower()], out)
        self.assertEqual(out["missing_designators"], ["NOSUCH1"])
        # None of the designators found: the project is still named
        out = get_data(["NOSUCH1"])
        self.assertEqual(out["components"], [], out)
        self.assertEqual(out.get("project_path", "").lower(), focused.lower(), out)


if __name__ == "__main__":
    unittest.main()
