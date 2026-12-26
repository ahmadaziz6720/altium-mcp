"""Live test of how a live test cleans up after itself (remove_folder and
close_made in tests/live_altium.py), in a running Altium Designer: its folder
goes with a library left open and modified in it, and with an integrated
library Altium has just placed a part from; a board of its own with no path
is closed, and one that is not its own stays open.

See tests/live_altium.py for how to run it. The libraries are copies of the
"SpiritLevel-SL1" example's and of the "Atmel QTouch" one Altium ships.
"""
import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from tests import live_altium
from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_made, new_board,
                               open_documents, remove_folder, script, tool)

if LIVE:
    import main
    import win32api

QTOUCH = Path(r"C:\Users\Public\Documents\Altium\AD25\Library\QTouch\Atmel QTouch.IntLib")
SCHLIB = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1\Libraries\SpiritLevel_2E.SchLib")


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveCleanupTest(unittest.TestCase):
    def setUp(self):
        check_scripts_are_this_checkouts()
        self.before = sorted(open_documents())

    def folder(self):
        folder = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="cleanup_live_")))
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        return folder

    def assert_removed(self, folder):
        said = io.StringIO()
        with contextlib.redirect_stderr(said):
            remove_folder(folder)
        self.assertFalse(folder.exists(), said.getvalue())
        self.assertNotIn("LEFT BEHIND", said.getvalue())

    @unittest.skipUnless(SCHLIB.exists(), f"{SCHLIB} is not installed")
    def test_a_library_left_open_and_modified(self):
        folder = self.folder()
        lib = folder / "Parts.SchLib"
        shutil.copyfile(SCHLIB, lib)
        script(f"Obj1 := Client.OpenDocument('SCHLIB', '{lib}');\nClient.ShowDocument(Obj1);\n"
               "Obj1.SetModified(True);\nResultText := 'open';")
        self.assertIn(str(lib).lower(), [n.lower() for n in open_documents()])
        self.assert_removed(folder)
        self.assertEqual(sorted(open_documents()), self.before)

    @unittest.skipUnless(QTOUCH.exists(), f"{QTOUCH} is not installed")
    def test_an_integrated_library_placed_from(self):
        folder = self.folder()
        lib = folder / "QTouch.IntLib"
        shutil.copyfile(QTOUCH, lib)
        out = tool(main.build_schematic(None, [{"designator": "S1", "symbol_library": str(lib),
                                                "symbol": "QTouchButton", "x": 3000, "y": 2000}]))
        self.assertTrue(out.get("success"), out)
        close(out["sheet"])
        # What the clean-up did before leaves it: Altium still holds the library
        shutil.rmtree(folder, ignore_errors=True)
        self.assertTrue(lib.exists(), "the set-up did not hold: Altium no longer holds the library")
        self.assert_removed(folder)

    def test_a_board_of_the_tests_own_is_closed_and_another_stays(self):
        other = new_board()
        # Not known as the test's: it stands for one of the user's
        live_altium._made.discard(other)
        self.addCleanup(close, other)
        made = new_board()
        close_made()
        now = open_documents()
        self.assertNotIn(made, now)
        self.assertIn(other, now)


if __name__ == "__main__":
    unittest.main()
