"""Live test: a sandbox script held by one of Altium's own dialogs (A112).

RunProcess('PCB:Zoom') with no parameters opens Altium's "Zoom Value" box
(TStringEditDialog), which the run's watch does not answer: the script waits
on it until the call gives up. The result must name that window, and the
recovery must close it, leaving Altium free.

With Altium Designer open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_script_wedge -v

The board is a copy of the SpiritLevel-SL1 example's (skipped when it is not
there), closed unsaved at the end. Altium is read through Win32 and a probe
run, never from the tool's own result.
"""
import asyncio
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_board

if LIVE:
    import main
    import resident
    import win32process

EXAMPLES = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples")
BOARD = EXAMPLES / "SpiritLevel-SL1" / "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"


def altium_dialogs():
    """Altium's open dialogs, its resident bridge forms left out, by Win32."""
    frame, _ = main._altium_main_window()
    pid = win32process.GetWindowThreadProcessId(frame)[1]
    return [w for w in main._altium_window_list(frame, pid)
            if w["kind"] == "dialog" and not resident.parse_caption(w["title"])]


@unittest.skipUnless(LIVE, SKIP_REASON)
class ScriptHeldByDialogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BOARD.is_file():
            raise unittest.SkipTest(f"{BOARD} not found")
        check_scripts_are_this_checkouts()
        cls.dir = Path(tempfile.mkdtemp(prefix="a112_"))
        cls.board = cls.dir / "wedge_board.PcbDoc"
        shutil.copy2(BOARD, cls.board)
        open_board(str(cls.board))

    @classmethod
    def tearDownClass(cls):
        # The old code left the box open and Altium waiting on it: close it
        # as the owner's dismiss_dialog does, so the board can be closed
        for w in altium_dialogs():
            if w["class"] == "TStringEditDialog":
                asyncio.run(main.dismiss_dialog(None, w["hwnd"]))
        close_all_under(cls.dir.name)
        shutil.rmtree(cls.dir, ignore_errors=True)

    def test_zoom_with_no_parameters_is_named_and_freed(self):
        out = json.loads(asyncio.run(main.run_altium_script(
            None, "SandboxLog('zoom');\nRunProcess('PCB:Zoom');\nResultText := 'after zoom';", 20)))
        self.assertFalse(out["success"])
        # Altium, read apart from the result: the box is gone and a script runs
        left = [w["title"] for w in altium_dialogs()]
        free = main._sandbox().probe(20)
        # Named where Altium was left stuck, or as the dialog the recovery closed
        shown = json.dumps([out.get("altium_windows"), out.get("recovery", {}).get("dialog_closed")])
        self.assertIn("TStringEditDialog", shown, f"the window holding the script is not named: "
                                                  f"{json.dumps(out, indent=1)}")
        self.assertNotIn("altium-mcp resident", shown, "the resident bridge's form is named")
        self.assertEqual(left, [], "the dialog holding the script is still open")
        self.assertTrue(free, "Altium does not run a script after the recovery")
        self.assertTrue(out["recovery"]["recovered"])
        self.assertFalse(out["executor_wedged"])


if __name__ == "__main__":
    unittest.main()
