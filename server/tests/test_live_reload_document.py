"""Live test of reload_document's save and discard, in a running Altium Designer.

A88: no tool saved a board or a library, and a script's DoFileSave('PCB')
once wrote nothing, so the close after it dropped a session's work.
reload_document(save=True) saves the document the way that wrote (SaveDoc),
checks the file's time and size moved, and only then closes and opens it
again; a document it could not save is left open and modified.

Also A88: reload_document(discard_changes=True) on a sheet of an open project
reported success and kept the edits. Altium keeps a closed sheet of an open
project in memory and opens that copy again unless the file's time changed.
Opened again so, the sheet has the dropped edits and is not marked modified
(A196).

See tests/live_altium.py for how to run it. It works on copies of the
SpiritLevel-SL1 example Altium installs (skipped when it is not there), each
closed unsaved. Every edit is read back through Altium by script after the
reload, and the file's time from disk, never from the tool's result.
"""
import asyncio
import json
import os
import shutil
import stat
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, remove_folder, script, tool

if LIVE:
    import main
    import win32api

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
BOARD = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"
PCBLIB = SL1 / "Libraries" / "Spirit_Level_Project.PcbLib"
MARK = "A88TEST"

# A track on the top overlay of a width no example track has, at the origin
ADD_TRACK = """Obj1 := PCBServer.GetPCBBoardByPath('{path}');
PCBServer.PreProcess;
Obj2 := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
Obj2.X1 := Obj1.XOrigin + MM(1);
Obj2.Y1 := Obj1.YOrigin + MM(1);
Obj2.X2 := Obj1.XOrigin + MM(3);
Obj2.Y2 := Obj1.YOrigin + MM(1);
Obj2.Layer := eTopOverlay;
Obj2.Width := MM(0.1234);
Obj1.AddPCBObject(Obj2);
PCBServer.SendMessageToRobots(Obj1.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, Obj2.I_ObjectAddress);
PCBServer.PostProcess;
Obj3 := Client.GetDocumentByPath('{path}');
Obj3.SetModified(True);
ResultText := 'added';"""

COUNT_TRACKS = """Obj1 := PCBServer.GetPCBBoardByPath('{path}');
I1 := 0;
Obj2 := Obj1.BoardIterator_Create;
Obj2.AddFilter_ObjectSet(MkSet(eTrackObject));
Obj2.AddFilter_LayerSet(MkSet(eTopOverlay));
Obj3 := Obj2.FirstPCBObject;
while Obj3 <> nil do
begin
    if Obj3.Width = MM(0.1234) then I1 := I1 + 1;
    Obj3 := Obj2.NextPCBObject;
end;
Obj1.BoardIterator_Destroy(Obj2);
ResultText := IntToStr(I1);"""

# The first footprint's name and description; SET_DESC changes the description
LIB_FIRST = """Obj1 := PCBServer.GetCurrentPCBLibrary;
Obj2 := Obj1.GetComponent(0);
ResultText := Obj2.Name + '=' + Obj2.Description;"""

SET_DESC = """Obj1 := PCBServer.GetCurrentPCBLibrary;
Obj2 := Obj1.GetComponent(0);
Obj2.Description := '{mark}';
Obj3 := Client.GetDocumentByPath('{path}');
Obj3.SetModified(True);
ResultText := Obj2.Description;"""

LIB_DESC_OF = """Obj1 := PCBServer.GetCurrentPCBLibrary;
S1 := '(none)';
for I1 := 0 to Obj1.ComponentCount - 1 do
    if Obj1.GetComponent(I1).Name = '{name}' then S1 := Obj1.GetComponent(I1).Description;
ResultText := S1;"""

# The first part of a sheet as designator=comment; SET_COMMENT changes it
SHEET_FIRST = """Obj1 := OpenSchDoc('{path}');
Obj2 := Obj1.SchIterator_Create;
Obj2.AddFilter_ObjectSet(MkSet(eSchComponent));
Obj3 := Obj2.FirstSchObject;
Obj1.SchIterator_Destroy(Obj2);
ResultText := Obj3.Designator.Text + '=' + Obj3.Comment.Text;"""

SET_COMMENT = """Obj1 := OpenSchDoc('{path}');
Obj2 := Obj1.SchIterator_Create;
Obj2.AddFilter_ObjectSet(MkSet(eSchComponent));
Obj3 := Obj2.FirstSchObject;
Obj1.SchIterator_Destroy(Obj2);
SchServer.ProcessControl.PreProcess(Obj1, '');
Obj3.Comment.Text := '{mark}';
SchServer.ProcessControl.PostProcess(Obj1, '');
Obj4 := Client.GetDocumentByPath('{path}');
Obj4.SetModified(True);
ResultText := Obj3.Designator.Text + '=' + Obj3.Comment.Text;"""

MODIFIED = """Obj1 := Client.GetDocumentByPath('{path}');
if Obj1 = nil then ResultText := 'closed'
else ResultText := BoolToStr(Obj1.Modified, True);"""


def run(body, **kw):
    return script(body.format(**kw)).strip()


def file_state(path):
    st = os.stat(path)
    return st.st_mtime_ns, st.st_size


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless((SL1 / BOARD).exists() and PCBLIB.exists(), f"Altium's example is not in {SL1}")
class LiveReloadDocumentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        self.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="reload_live_")))
        self.addCleanup(remove_folder, self.tmp)

    def copy(self, src, name=None):
        dst = self.tmp / (name or Path(src).name)
        shutil.copyfile(src, dst)
        return str(dst)

    def open_doc(self, kind, path):
        run("Obj1 := Client.OpenDocument('{kind}', '{path}');\nClient.ShowDocument(Obj1);\n"
            "ResultText := Obj1.FileName;", kind=kind, path=path)

    def open_sheet_of_project(self):
        from tests.test_live_compile_refresh import SHEET, one_sheet_project
        project = str(one_sheet_project(self.tmp))
        sheet = str(self.tmp / SHEET)
        run("Obj1 := GetWorkspace.DM_OpenProject('{project}', True);\nObj2 := OpenSchDoc('{sheet}');\n"
            "ResultText := 'open';", project=project, sheet=sheet)
        return sheet

    def reload(self, path, **kw):
        return tool(main.reload_document(None, path, **kw))

    def test_save_board(self):
        board = self.copy(SL1 / BOARD, "Reload.PcbDoc")
        self.open_doc("PCB", board)
        self.assertEqual(run(COUNT_TRACKS, path=board), "0")
        run(ADD_TRACK, path=board)
        before = file_state(board)
        out = self.reload(board, save=True)
        self.assertTrue(out.get("success"), out)
        self.assertIs(out.get("saved"), True, out)                       # A124
        self.assertNotEqual(file_state(board), before, "the board's file was not written")
        self.assertEqual(run(COUNT_TRACKS, path=board), "1", "the edit did not come back after the reload")
        self.assertEqual(run(MODIFIED, path=board), "False")

    def test_save_library(self):
        lib = self.copy(PCBLIB, "Reload.PcbLib")
        self.open_doc("PCBLIB", lib)
        name = run(LIB_FIRST).split("=", 1)[0]
        self.assertEqual(run(SET_DESC, mark=MARK, path=lib), MARK)
        before = file_state(lib)
        out = self.reload(lib, save=True)
        self.assertTrue(out.get("success"), out)
        self.assertNotEqual(file_state(lib), before, "the library's file was not written")
        self.assertEqual(run(LIB_DESC_OF, name=name), MARK, "the edit did not come back after the reload")
        self.assertEqual(run(MODIFIED, path=lib), "False")

    def test_save_sheet_of_open_project(self):
        sheet = self.open_sheet_of_project()
        part = run(SHEET_FIRST, path=sheet).split("=", 1)[0]
        self.assertEqual(run(SET_COMMENT, mark=MARK, path=sheet), f"{part}={MARK}")
        before = file_state(sheet)
        out = self.reload(sheet, save=True)
        self.assertTrue(out.get("success"), out)
        self.assertNotEqual(file_state(sheet), before, "the sheet's file was not written")
        self.assertEqual(run(SHEET_FIRST, path=sheet), f"{part}={MARK}")
        self.assertEqual(run(MODIFIED, path=sheet), "False")

    def test_save_not_written_fails_and_keeps_the_document(self):
        # A read-only file cannot be written: the call fails naming the
        # document, which stays open with its unsaved edit
        sheet = self.open_sheet_of_project()
        part = run(SHEET_FIRST, path=sheet).split("=", 1)[0]
        run(SET_COMMENT, mark=MARK, path=sheet)
        os.chmod(sheet, stat.S_IREAD)
        self.addCleanup(os.chmod, sheet, stat.S_IREAD | stat.S_IWRITE)
        before = file_state(sheet)
        out = self.reload(sheet, save=True)
        self.assertFalse(out.get("success"), out)
        self.assertIn(Path(sheet).name, out.get("error", ""))
        self.assertEqual(file_state(sheet), before)
        self.assertEqual(run(MODIFIED, path=sheet), "True", "the document was closed or marked saved")
        self.assertEqual(run(SHEET_FIRST, path=sheet), f"{part}={MARK}", "the unsaved edit was lost")

    def test_discard_sheet_of_open_project(self):
        sheet = self.open_sheet_of_project()
        original = run(SHEET_FIRST, path=sheet)
        part = original.split("=", 1)[0]
        self.assertEqual(run(SET_COMMENT, mark=MARK, path=sheet), f"{part}={MARK}")
        before = open(sheet, "rb").read()
        out = self.reload(sheet, discard_changes=True)
        self.assertTrue(out.get("success"), out)
        self.assertEqual(open(sheet, "rb").read(), before, "the file's content changed")
        self.assertEqual(run(SHEET_FIRST, path=sheet), original, "the discarded edit is still there")
        self.assertEqual(run(MODIFIED, path=sheet), "False")

    def test_discard_sheet_opened_again_with_dropped_edits(self):
        sheet = self.open_sheet_of_project()
        original = run(SHEET_FIRST, path=sheet)
        part = original.split("=", 1)[0]
        run(SET_COMMENT, mark=MARK, path=sheet)
        # With no snapshot the run does not move the file's time (A196)
        closed = json.loads(asyncio.run(main.run_altium_script(
            None, f"Obj1 := Client.GetDocumentByPath('{sheet}');\nObj1.SetModified(False);\n"
                  "Client.CloseDocument(Obj1);\nResultText := 'closed';", 60, snapshot=[])))
        self.assertTrue(closed.get("success"), closed)
        self.open_doc("SCH", sheet)
        self.assertEqual(run(SHEET_FIRST, path=sheet), f"{part}={MARK}", "Altium read the file: nothing to test")
        self.assertEqual(run(MODIFIED, path=sheet), "False")
        before = open(sheet, "rb").read()
        out = self.reload(sheet, discard_changes=True)
        self.assertTrue(out.get("success"), out)
        self.assertEqual(run(SHEET_FIRST, path=sheet), original, "the discarded edit is still there")
        self.assertEqual(open(sheet, "rb").read(), before, "the file's content changed")

    def test_modified_refused_naming_save(self):
        # A124: the refusal names both ways out, and closes nothing
        board = self.copy(SL1 / BOARD, "Reload.PcbDoc")
        self.open_doc("PCB", board)
        run(ADD_TRACK, path=board)
        out = self.reload(board)
        self.assertFalse(out.get("success"), out)
        self.assertIn("save=true", out.get("error", ""))
        self.assertIn("discard_changes=true", out.get("error", ""))
        self.assertEqual(run(MODIFIED, path=board), "True")

    def test_save_and_discard_together_refused(self):
        board = self.copy(SL1 / BOARD, "Reload.PcbDoc")
        out = self.reload(board, save=True, discard_changes=True)
        self.assertFalse(out.get("success"), out)


if __name__ == "__main__":
    unittest.main()
