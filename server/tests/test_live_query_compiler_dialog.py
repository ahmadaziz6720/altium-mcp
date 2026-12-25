"""Live test: Altium's query compiler raising its box while a script opens a
board (A32 (f)).

A rule scope Altium cannot compile, such as `(HoleSize > 2mm)`, is compiled
when the board loads, and the compiler's error comes up as the same "...
Continue execution?" box a script error does. Its "Line:N, Char:C" counts in
the scope's query, not in the script, so the result must name the query
compiler and not point into the script or the sandbox template.

With Altium Designer open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_query_compiler_dialog -v

The board is a copy of the SpiritLevel-SL1 example's (skipped when it is not
there), given the rule by a script of this test with a scope that compiles
(a number with no unit) and saved, then closed; the saved scope is then made
`(HoleSize > <n>mm)` in the file, its length kept, as adding a rule with a bad
scope raises the box already (AD25). The script under test only opens the
board. Altium compiles a scope text's error once a session, so each run takes
a fresh one. Altium is read through Win32, a probe
run and a script on the board, never from the tool's own result. The copy is
closed unsaved at the end.

A138: the same box met by run_drc, on a copy of the small WiFi board of the
"Mini PC" example. run_drc answers it with Cancel, finishes its check and its
filter, and warns that a rule scope did not compile.
"""
import asyncio
import json
import random
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, listing,
                               open_board, script, tool)
from tests.test_live_drc import WIFI, report_documents

if LIVE:
    import drc
    import main
    import resident
    import win32api
    import win32con
    import win32gui
    import win32process

EXAMPLES = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples")
BOARD = EXAMPLES / "SpiritLevel-SL1" / "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"
RULE = "A32f_scope"


def altium_dialogs():
    """Altium's open dialogs, its resident bridge forms left out, by Win32."""
    frame, _ = main._altium_main_window()
    pid = win32process.GetWindowThreadProcessId(frame)[1]
    return [w for w in main._altium_window_list(frame, pid)
            if w["kind"] == "dialog" and not resident.parse_caption(w["title"])]


def rule_scope(board):
    """The test rule's scope as the open board holds it, '' when it has none."""
    return script("var\n    B : IPCB_Board;\n    It : IPCB_BoardIterator;\n    R : IPCB_Rule;\nbegin\n"
                  f"B := PCBServer.GetPCBBoardByPath('{board}');\n"
                  "ResultText := '';\nif B = nil then Exit;\n"
                  "It := B.BoardIterator_Create;\n"
                  "It.AddFilter_ObjectSet(MkSet(eRuleObject));\n"
                  "It.AddFilter_LayerSet(AllLayers);\n"
                  "It.AddFilter_Method(eProcessAll);\n"
                  "R := It.FirstPCBObject;\n"
                  "while R <> nil do\nbegin\n"
                  f"    if R.Name = '{RULE}' then ResultText := R.Scope1Expression;\n"
                  "    R := It.NextPCBObject;\nend;\n"
                  "B.BoardIterator_Destroy(It);\nend;").strip()


def bad_scope_board(source, folder):
    """(board, scope): a copy of source under folder, saved with the test's
    hole-size rule, whose scope Altium's query compiler cannot compile; left
    closed. The scope is fresh each run, so that no earlier compile of the
    same text counts: Altium does not raise its error every time."""
    board = Path(folder) / "scope_board.PcbDoc"
    shutil.copy2(source, board)
    n = random.randint(10000, 99999)
    good, bad = f"(HoleSize > {n})", f"(HoleSize > {n // 100}mm)"
    open_board(str(board))
    # Adding a rule compiles its scope (a box for a bad one, AD25), so the
    # rule is added with a scope that compiles and saved...
    script("var\n    B : IPCB_Board;\n    R : IPCB_Rule;\nbegin\n"
           f"B := PCBServer.GetPCBBoardByPath('{board}');\n"
           "R := PCBServer.PCBRuleFactory(eRule_MaxMinHoleSize);\n"
           f"R.Name := '{RULE}';\n"
           f"R.Scope1Expression := '{good}';\n"
           "R.MinLimit := MilsToCoord(1);\nR.MaxLimit := MilsToCoord(400);\n"
           "PCBServer.PreProcess;\nB.AddPCBObject(R);\nPCBServer.PostProcess;\n"
           f"SaveDoc('{board}');\n"
           "ResultText := 'added';\nend;")
    close_all_under(board.parent.name)
    # ...then made the bad one in the saved file, its length kept, so only
    # what is done with the board after compiles it
    data = board.read_bytes()
    patched = data
    for enc in ("ascii", "utf-16-le"):
        patched = patched.replace(good.encode(enc), bad.encode(enc))
    if patched == data:
        raise unittest.SkipTest("the rule's scope is not stored whole in the saved file")
    board.write_bytes(patched)
    return board, bad


def compiler_boxes():
    """Altium's open "... Continue execution?" boxes, by Win32, apart from the
    code under test."""
    found = []

    def top(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "#32770":
            texts = []
            win32gui.EnumChildWindows(hwnd, lambda c, _: texts.append(win32gui.GetWindowText(c)), None)
            if any(s.strip().endswith("Continue execution?") for s in texts):
                found.append(hwnd)
    win32gui.EnumWindows(top, None)
    return found


def cancel_compiler_boxes():
    """Never leave Altium blocked behind the boxes a failing test left, or
    behind the Design Rule Checker dialog that comes after them."""
    quiet = 0
    while quiet < 6:
        boxes = compiler_boxes()
        for hwnd in boxes:
            win32gui.PostMessage(hwnd, 0x0111, 2, 0)    # WM_COMMAND IDCANCEL
        dialog = drc.find_dialog()
        if dialog is not None:
            win32gui.PostMessage(dialog, win32con.WM_CLOSE, 0, 0)
        quiet = 0 if boxes or dialog else quiet + 1
        time.sleep(0.5)


@unittest.skipUnless(LIVE, SKIP_REASON)
class QueryCompilerDialogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BOARD.is_file():
            raise unittest.SkipTest(f"{BOARD} not found")
        check_scripts_are_this_checkouts()
        cls.dir = Path(tempfile.mkdtemp(prefix="a32f_"))
        cls.board, cls.scope = bad_scope_board(BOARD, cls.dir)

    @classmethod
    def tearDownClass(cls):
        close_all_under(cls.dir.name)
        shutil.rmtree(cls.dir, ignore_errors=True)

    def test_compiler_box_at_open_is_named_not_the_script(self):
        out = json.loads(asyncio.run(main.run_altium_script(
            None, f"Obj1 := Client.OpenDocument('PCB', '{self.board}');\n"
                  "Client.ShowDocument(Obj1);\nResultText := Obj1.FileName;", 60)))
        # Altium, read apart from the result: no box left, a script runs, and
        # the board holds the scope the box came from
        left = [w["title"] for w in altium_dialogs()]
        free = main._sandbox().probe(20)
        held = rule_scope(self.board)
        dump = json.dumps(out, indent=1)
        self.assertEqual(held, self.scope, "the board does not hold the test's scope")
        self.assertEqual(left, [], "a dialog is still open")
        self.assertTrue(free, "Altium does not run a script after the call")
        self.assertFalse(out["success"], dump)
        self.assertIn(") expected", out.get("altium_message", ""), dump)
        self.assertEqual((out.get("location") or {}).get("where"),
                         "Altium's query compiler, on a rule scope of the board, not this script", dump)
        self.assertNotIn("statement at 'location' failed", out.get("diagnosis", ""), dump)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class DrcCompilerBoxTest(unittest.TestCase):
    """A138: run_drc on a board whose saved rule scope does not compile."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.dir = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="a138_")))
        cls.addClassCleanup(shutil.rmtree, cls.dir, ignore_errors=True)
        cls.addClassCleanup(close_all_under, cls.dir.name)
        cls.board, cls.scope = bad_scope_board(WIFI, cls.dir)

    def test_the_box_is_cancelled_and_the_rule_warned_of(self):
        self.addCleanup(cancel_compiler_boxes)
        before = listing(self.dir)
        out = tool(main.run_drc(None, board_path=str(self.board), rules=["Hole Size"]))
        dump = json.dumps(out, indent=1)
        self.assertEqual(compiler_boxes(), [], f"the compiler's box was left up: {dump}")
        self.assertTrue(out["success"], dump)
        self.assertTrue(out["ran"], dump)
        self.assertIn(") expected", out.get("scope_warning", ""), dump)
        self.assertNotIn("Continue execution", out["scope_warning"], dump)
        # The filter, the report and its files, as in any other call
        self.assertIn("matching_count", out, dump)
        self.assertEqual({v["kind"] for v in out["violations"]} - {"Hole Size Constraint"}, set(), dump)
        self.assertIs(out["report"].get("deleted"), True, dump)
        self.assertEqual(listing(self.dir), before, "the call left files beside the board")
        self.assertEqual(report_documents(str(self.dir)), [], "the report is still open in Altium")
        self.assertEqual(rule_scope(self.board), self.scope, "the board does not hold the test's scope")


if __name__ == "__main__":
    unittest.main()
