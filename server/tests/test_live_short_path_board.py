"""Live test of a board open under its short (8.3) path, in a running Altium
Designer (A36): a tool given that path, in either form, or the same path with
forward slashes, works on the board that is open and does not open it a
second time.

The count is read through Altium by script (every open document whose file is
that board, its name put through long_path to compare), never from a tool's
result. See tests/live_altium.py for how to run it. It works on a copy of the
small WiFi board of the "Mini PC" example Altium installs (skipped when it is
not there) in a temporary folder, closed unsaved at the end.
"""
import ctypes
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")

OPEN_FILES = """var
    I, J : Integer;
    M : IServerModule;
    S : String;
begin
    S := '';
    for I := 0 to Client.Count - 1 do
    begin
        M := Client.ServerModule[I];
        for J := 0 to M.DocumentCount - 1 do
            S := S + M.Documents[J].FileName + '|';
    end;
    ResultText := S;
end;"""


def short_path(path):
    buf = ctypes.create_unicode_buffer(32768)
    n = ctypes.windll.kernel32.GetShortPathNameW(str(path), buf, len(buf))
    return buf.value if 0 < n < len(buf) else str(path)


def open_copies(board):
    """The open documents whose file is board, as Altium names them."""
    want = os.path.normcase(main.long_path(board))
    names = [n for n in script(OPEN_FILES).strip().split("|") if n]
    return [n for n in names if os.path.normcase(main.long_path(n)) == want]


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveShortPathBoardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="shortpath_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        cls.board = str(cls.tmp / "ShortPathBoard.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        cls.short = short_path(cls.board)
        # A document open under the short name is not found by the long one
        cls.addClassCleanup(close_all_under, short_path(cls.tmp))
        if os.path.normcase(cls.short) == os.path.normcase(cls.board):
            raise unittest.SkipTest("the temporary folder has no short form on this machine")
        # Altium opens the board under the short path, as a user, an earlier
        # call or another program may have it open
        script(f"Obj1 := Client.OpenDocument('PCB', '{cls.short}');\n"
               "Client.ShowDocument(Obj1);\nResultText := Obj1.FileName;")
        assert len(open_copies(cls.board)) == 1, open_copies(cls.board)

    def test_a_tool_given_the_short_path_does_not_open_a_second_copy(self):
        out = tool(main.get_unrouted_connections(None, nets=["NetDS1_2"], board_path=self.short))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(len(open_copies(self.board)), 1,
                         f"the board is open {len(open_copies(self.board))} times: {open_copies(self.board)}")

    def test_a_tool_given_the_long_path_does_not_open_a_second_copy(self):
        out = tool(main.get_unrouted_connections(None, nets=["NetDS1_2"], board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(len(open_copies(self.board)), 1,
                         f"the board is open {len(open_copies(self.board))} times: {open_copies(self.board)}")

    def test_a_tool_given_forward_slashes_does_not_open_a_second_copy(self):
        out = tool(main.get_unrouted_connections(None, nets=["NetDS1_2"],
                                                 board_path=self.board.replace("\\", "/")))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(len(open_copies(self.board)), 1,
                         f"the board is open {len(open_copies(self.board))} times: {open_copies(self.board)}")

    # The same comparison in the sandbox's SaveDoc (A36, "met again")
    def saves(self, spelling):
        before = os.stat(self.board).st_mtime_ns
        time.sleep(0.1)
        script(f"SaveDoc('{spelling}');\nResultText := 'ran';")
        return os.stat(self.board).st_mtime_ns != before

    def test_sandbox_savedoc_finds_the_board_by_its_short_path(self):
        self.assertTrue(self.saves(self.short), "SaveDoc did not find the open board by its short path")

    def test_sandbox_savedoc_finds_the_board_by_its_long_path(self):
        self.assertTrue(self.saves(self.board), "SaveDoc did not find the open board by its long path")

    def test_sandbox_savedoc_finds_the_board_by_forward_slashes(self):
        self.assertTrue(self.saves(self.board.replace("\\", "/")),
                        "SaveDoc did not find the open board by a path with forward slashes")

    def test_sandbox_savedoc_finds_the_board_by_a_mixed_path(self):
        # The user's folder short, the rest long: what a path built from %TEMP% looks like
        home = win32api.GetLongPathName(str(Path.home()))
        self.assertTrue(self.board.startswith(home), (self.board, home))
        mixed = short_path(home) + self.board[len(home):]
        self.assertNotEqual(mixed, self.board, "the user's folder has no short form on this machine")
        self.assertTrue(self.saves(mixed), f"SaveDoc did not find the open board by {mixed}")


if __name__ == "__main__":
    unittest.main()
