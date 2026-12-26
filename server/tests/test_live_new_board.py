"""Live test of live_altium.new_board() itself, in a running Altium Designer:
the project in focus, which may be the user's, is left as it was found, not
modified and without the new board in its list.

See tests/live_altium.py for how to run it. The focused project is one of the
test's own, with one sheet, in a temporary folder; the test does not run when
it cannot be put in focus. All is closed unsaved at the end.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under, modified,
                               new_board, script, tool)

if LIVE:
    import main
    import win32api


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveNewBoardTest(unittest.TestCase):
    def setUp(self):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="newboard_live_")))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.addCleanup(close_all_under, str(tmp))
        self.project = tmp / "Own.PrjPcb"
        sheet = tmp / "Own.SchDoc"
        # A project closed before its sheet stays listed in the workspace
        self.addCleanup(close_all_under, str(sheet))
        self.assertTrue(tool(main.create_project(None, str(self.project))).get("success"))
        out = tool(main.add_project_document(None, str(self.project), str(sheet), create=True))
        self.assertTrue(out.get("success"), out)
        # The sheet add_project_document made is in front already, shown while it
        # was a free document: showing it again leaves Free Documents focused.
        # Closed (it is saved) and opened again, it focuses its project
        close_all_under(str(sheet))
        script(f"Obj1 := Client.OpenDocument('SCH', '{sheet}');\n"
               "Client.ShowDocument(Obj1);\nResultText := 'shown';")
        focused = script("ResultText := GetWorkspace.DM_FocusedProject.DM_ProjectFullPath;").strip()
        if focused.lower() != str(self.project).lower():
            self.fail(f"not run: the focused project is not the test's: {focused}")
        self.assertFalse(modified(str(self.project)), "the test's project is modified before the test")

    def listed(self):
        return script(f"""var
    P : IProject;
    I : Integer;
    S : String;
begin
P := GetWorkspace.DM_GetProjectFromPath('{self.project}');
S := '';
for I := 0 to P.DM_LogicalDocumentCount - 1 do
    S := S + P.DM_LogicalDocuments(I).DM_FullPath + '|';
ResultText := S;
end;""").strip().lower()

    def test_the_focused_project_is_left_as_found(self):
        before = self.listed()
        name = new_board()
        self.addCleanup(close, name)
        self.assertTrue(name.lower().endswith(".pcbdoc"), name)
        self.assertEqual((modified(str(self.project)), self.listed()), (False, before),
                         "the focused project is not as it was found (modified, its documents)")


if __name__ == "__main__":
    unittest.main()
