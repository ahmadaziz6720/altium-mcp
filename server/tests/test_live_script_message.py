"""Live tests: a message a run_altium_script script puts up (A32).

One with choices is left open and named, the call ending at once; a call made
meanwhile is not run; once the message is answered with answer_altium_message
the script's own result, or its own error, is read back. One with a lone OK is
closed, as before.

With Altium Designer open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_script_message -v

Altium is read through Win32 and a probe run, never from the tool's own
result. The second class opens a copy of an Altium example board (skipped when
it is not there) whose saved rule scope does not compile, closed unsaved.

The last class stops a script by an access violation in Altium's scripting
system (a mask expansion set on a pad not yet on a board), which leaves Altium
usable but costs it about 80 MB each time, so it does so once a test.
"""
import asyncio
import json
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_board,
                               tool)
from tests.test_live_drc import WIFI
from tests.test_live_query_compiler_dialog import BOARD, bad_scope_board, cancel_compiler_boxes
from tests.test_live_windows import message_windows

if LIVE:
    import main
    import win32gui

WM_CLOSE = 0x0010


def asking(tag, var="I1"):
    """Statements that put up a Yes/No message and keep its answer."""
    return (f"SandboxLog('before {tag}');\n"
            f"{var} := MessageDlg('altium-mcp A32 live test: {tag}', mtConfirmation, MkSet(mbYes, mbNo), 0);\n"
            f"SandboxLog('after {tag}');\n")


ANSWER = "ResultText := 'answer ' + IntToStr(I1);"


class _ScriptMessageCase(unittest.TestCase):
    QUICK = 15      # a call that meets a message must end within it

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        if message_windows():
            self.skipTest(f"Altium shows a message already: {message_windows()}")

    def tearDown(self):
        # By Win32, not by the tool under test: a message left open holds
        # Altium for every test after it
        for _ in range(20):
            left = message_windows()
            if not left:
                break
            win32gui.PostMessage(left[0][0], WM_CLOSE, 0, 0)
            time.sleep(0.5)
        main.altium_bridge._waiting = None
        if not main._sandbox().probe(15):
            main._sandbox().recover()
        main._clear_script_stuck()

    def run_script(self, body, timeout=60):
        start = time.monotonic()
        out = json.loads(asyncio.run(main.run_altium_script(None, body, timeout, snapshot=[])))
        return out, time.monotonic() - start

    def answer(self, button="Yes", **kw):
        return tool(main.answer_altium_message(None, button=button, **kw))

    def check_left_open(self, out, took):
        dump = json.dumps(out, indent=1)
        self.assertEqual([t for _, t in message_windows()], ["Confirm"],
                         f"the message was closed; the call took {took:.0f} s: {dump}")
        self.assertLess(took, self.QUICK, dump)
        self.assertFalse(out["success"], dump)
        for words in ("'Confirm'", "Yes, No", "left open", "answer_altium_message", "script waits on it"):
            self.assertIn(words, out["error"])
        message = out["altium_messages"][0]
        self.assertEqual(message["buttons"], ["Yes", "No"], dump)
        self.assertTrue(message["picture"] and Path(message["picture"]).exists(), dump)
        self.assertEqual(out["dialogs_dismissed"], 0, dump)
        self.assertFalse(out.get("executor_wedged"), dump)
        self.assertNotIn("recovery", out, dump)

    def check_free(self):
        """Nothing of the run is left: no message, no reply kept, and a
        bridge call and a script both run and give their own results."""
        self.assertEqual(message_windows(), [])
        self.assertNotIn("reply", tool(main.answer_altium_message(None)))
        bridge = asyncio.run(main.altium_bridge.execute_command("get_project_info", {}))
        self.assertNotIn("not run", bridge.get("error", "").lower())
        self.assertNotIn("did not start", bridge.get("error", ""))
        out, _ = self.run_script("SandboxLog('next');\nResultText := 'the next run';", 30)
        self.assertTrue(out["success"], out)
        self.assertEqual(out["result"], "the next run", out)
        self.assertNotIn("before one", out["steps"])


@unittest.skipUnless(LIVE, SKIP_REASON)
class ScriptMessageTest(_ScriptMessageCase):
    def test_yes_is_answered_and_the_scripts_result_read(self):
        out, took = self.run_script(asking("one") + ANSWER)
        self.check_left_open(out, took)
        self.assertEqual(out["last_step_reached"], "before one", out)
        said = self.answer()
        self.assertEqual((said["outcome"], said["command"]), ("replied", "run_altium_script"), said)
        self.assertEqual(said["reply"]["result"], "answer 6", said)      # mrYes
        self.assertTrue(said["reply"]["success"], said)
        self.assertIn("after one", said["reply"]["steps"], said)
        self.check_free()

    def test_with_a_short_timeout_answered_after_it(self):
        # The loop after the message runs past the loop guard's deadline: the
        # wait for the answer is not the loop's
        out, took = self.run_script(
            asking("one") + "I2 := 0;\nwhile I2 < 3 do I2 := I2 + 1;\n"
            "ResultText := 'answer ' + IntToStr(I1) + ' loops ' + IntToStr(I2);", 4)
        self.check_left_open(out, took)
        time.sleep(8)
        said = self.answer("No")
        self.assertEqual(said["outcome"], "replied", said)
        self.assertEqual(said["reply"].get("result"), "answer 7 loops 3", said)
        self.assertTrue(said["reply"]["success"], said)
        self.check_free()

    def test_calls_made_while_it_is_open_are_not_run(self):
        first, took = self.run_script(asking("one") + ANSWER)
        self.check_left_open(first, took)
        second, took = self.run_script("ResultText := 'second';")
        self.assertEqual(len(message_windows()), 1, second)
        self.assertLess(took, 5, second)
        self.assertIn("Not run: 'run_altium_script'", second["error"])
        self.assertIn("'Confirm'", second["error"])
        self.assertNotIn("run_file", second)
        bridge = asyncio.run(main.altium_bridge.execute_command("get_pcb_layers", {}))
        self.assertIn("Not run: 'get_pcb_layers'", bridge["error"])
        listed = tool(main.answer_altium_message(None))
        self.assertEqual([m.get("command_waiting") for m in listed["messages"]], ["run_altium_script"], listed)
        said = self.answer()
        self.assertEqual(said["reply"]["result"], "answer 6", said)
        self.check_free()

    def test_a_run_behind_a_message_already_open_is_refused(self):
        # The message of a script no call of the tool waits on
        sb = main._sandbox()
        files = sb.new_run_files("Probe")
        sb.write(files, asking("one") + ANSWER)
        sb.launch(files)
        end = time.monotonic() + 20
        while not message_windows():
            self.assertLess(time.monotonic(), end, "the script's message did not come up")
            time.sleep(0.2)
        out, took = self.run_script("ResultText := 'second';")
        self.assertEqual([t for _, t in message_windows()], ["Confirm"],
                         f"the message was closed; the call took {took:.0f} s: {json.dumps(out, indent=1)}")
        self.assertLess(took, 5, out)
        self.assertIn("Not run: 'run_altium_script'", out["error"])
        said = self.answer()
        self.assertEqual(said["outcome"], "no_command_waiting", said)
        time.sleep(1)
        self.assertEqual(files.result.read_text(encoding="utf-8-sig").strip(), "answer 6")
        self.check_free()

    def test_a_second_message_is_named_and_answered_too(self):
        out, took = self.run_script(asking("one") + asking("two", "I2") +
                                    "ResultText := IntToStr(I1) + ' ' + IntToStr(I2);")
        self.check_left_open(out, took)
        said = self.answer()
        self.assertEqual(said["outcome"], "another_message", said)
        self.assertEqual(said["altium_messages"][0]["title"], "Confirm", said)
        self.assertEqual([t for _, t in message_windows()], ["Confirm"], said)
        said = self.answer("No")
        self.assertEqual((said["outcome"], (said.get("reply") or {}).get("result")), ("replied", "6 7"), said)
        self.check_free()

    def test_the_scripts_own_error_after_the_answer(self):
        out, took = self.run_script(asking("one") + "Obj1 := nil;\nObj1.NoSuchCall;\nResultText := 'not reached';")
        self.check_left_open(out, took)
        said = self.answer()
        self.assertEqual(said["outcome"], "replied", said)
        reply = said["reply"]
        self.assertFalse(reply["success"], said)
        self.assertEqual((reply["error"], reply["last_step_reached"]), ("script error", "after one"), said)
        self.assertIn("reported failure: script error", said["note"])
        self.check_free()

    def test_answered_in_altium_and_the_result_read_after(self):
        out, took = self.run_script(asking("one") + ANSWER)
        self.check_left_open(out, took)
        win32gui.PostMessage(message_windows()[0][0], WM_CLOSE, 0, 0)
        time.sleep(3)
        listed = tool(main.answer_altium_message(None))
        self.assertEqual(listed.get("command"), "run_altium_script", listed)
        self.assertEqual(listed["reply"]["result"], "answer 2", listed)     # its close box: mrCancel
        self.check_free()


@unittest.skipUnless(LIVE, SKIP_REASON)
class KeptResultTest(_ScriptMessageCase):
    """The result of a script whose message was answered in Altium outlives a
    next call that Altium did not start while the script held it (A169)."""

    def left_holding(self, loops):
        """A script past its message, which then holds Altium for a while;
        the file its result goes to."""
        out, took = self.run_script(asking("one") + f"for I9 := 1 to {loops} do I8 := I9 mod 7;\n" + ANSWER)
        self.check_left_open(out, took)
        hwnd = message_windows()[0][0]
        win32gui.PostMessage(hwnd, WM_CLOSE, 0, 0)
        end = time.monotonic() + 5
        while win32gui.IsWindow(hwnd) and time.monotonic() < end:
            time.sleep(0.05)
        self.assertEqual(message_windows(), [])
        script = Path(out["run_file"])
        return script.with_name(script.stem + "_result.txt")

    def check_kept(self, result, took):
        self.assertFalse(result.exists(), f"the script ended before the next call did, {took:.0f} s")
        running = tool(main.answer_altium_message(None))
        end = time.monotonic() + 90
        while not result.exists():
            self.assertLess(time.monotonic(), end, "the script did not end")
            time.sleep(0.5)
        time.sleep(3)       # a launch still queued in Altium runs now
        over = tool(main.answer_altium_message(None))
        self.assertEqual((over.get("command"), (over.get("reply") or {}).get("result")),
                         ("run_altium_script", "answer 2"), over)     # the message's close box: mrCancel
        self.assertNotIn("reply", running)
        self.assertIn("'run_altium_script', which waited on one", running["note"])

    def test_a_bridge_command_that_did_not_start(self):
        result = self.left_holding(75000000)
        start = time.monotonic()
        out = asyncio.run(main.altium_bridge.execute_command("list_open_documents", {}))
        self.assertIn("Altium did not start the command (not executed)", out.get("error", ""), out)
        self.check_kept(result, time.monotonic() - start)
        self.check_free()

    def test_a_script_that_did_not_start_never_runs_later(self):
        result = self.left_holding(50000000)
        out, took = self.run_script("ResultText := 'second';", 4)
        self.assertIn("Altium never started the script", out.get("error", ""), out)
        self.check_kept(result, took)
        second = Path(out["run_file"])
        self.assertFalse(second.with_name(second.stem + "_log.txt").exists(), "it ran after all")
        self.check_free()


@unittest.skipUnless(LIVE, SKIP_REASON)
class LoneOkTest(_ScriptMessageCase):
    """What is still answered for the script, as before A32."""

    def test_a_lone_ok_is_closed_and_counted(self):
        out, _ = self.run_script("ShowMessage('altium-mcp A32 live test');\nResultText := 'went on';")
        self.assertEqual(message_windows(), [], out)
        self.assertTrue(out["success"], out)
        self.assertEqual((out["result"], out["dialogs_dismissed"]), ("went on", 1), out)
        self.assertEqual(len(out["dialog_snapshots"]), 1, out)

    def test_a_script_that_does_not_compile_is_answered_and_recovered(self):
        out, _ = self.run_script("I1 := (1 + ;\nResultText := 'not reached';")
        self.assertEqual(message_windows(), [], out)
        self.assertEqual((out["success"], out["error"]), (False, "compile error"), out)
        self.assertGreaterEqual(out["dialogs_dismissed"], 1, out)
        self.assertTrue(out["recovery"]["recovered"], out)

    def test_a_lone_ok_after_the_answer_is_closed_and_counted(self):
        out, took = self.run_script(asking("one") + "ShowMessage('altium-mcp A32 live test');\n" + ANSWER)
        self.check_left_open(out, took)
        said = self.answer()
        self.assertEqual(said["outcome"], "replied", said)
        self.assertEqual((said["reply"]["result"], said["reply"]["dialogs_dismissed"]), ("answer 6", 1), said)
        self.check_free()

    def test_a_lone_ok_open_at_the_timeout_is_named(self):
        out, took = self.run_script("ShowMessage('altium-mcp A32 live test');\nResultText := 'went on';", 4)
        self.assertEqual(len(message_windows()), 1, out)
        self.assertLess(took, self.QUICK, out)
        self.assertIn("buttons: OK", out["error"], out)
        self.assertNotIn("recovery", out)
        said = self.answer("OK")
        self.assertEqual((said["outcome"], said["reply"]["result"]), ("replied", "went on"), said)
        self.check_free()


@unittest.skipUnless(LIVE, SKIP_REASON)
class ErrorBoxAfterAnswerTest(_ScriptMessageCase):
    """An error box ("... Continue execution?") that stops the script after
    its message was answered: here the query compiler's, met as the script
    opens a board."""

    @classmethod
    def setUpClass(cls):
        if not BOARD.is_file():
            raise unittest.SkipTest(f"{BOARD} not found")
        super().setUpClass()
        cls.dir = Path(tempfile.mkdtemp(prefix="a32_"))
        cls.addClassCleanup(shutil.rmtree, cls.dir, ignore_errors=True)
        cls.addClassCleanup(close_all_under, cls.dir.name)
        cls.board, cls.scope = bad_scope_board(BOARD, cls.dir)

    def test_it_is_the_scripts_error_and_altium_is_freed(self):
        self.addCleanup(cancel_compiler_boxes)
        out, took = self.run_script(asking("one") + f"Obj1 := Client.OpenDocument('PCB', '{self.board}');\n"
                                                    "ResultText := 'opened';")
        self.check_left_open(out, took)
        said = self.answer()
        self.assertEqual((said["outcome"], said["command"]), ("replied", "run_altium_script"), said)
        reply = said["reply"]
        self.assertFalse(reply["success"], said)
        self.assertEqual(reply["error"], "query compiler error", said)
        self.assertIn(") expected", reply["altium_message"], said)
        self.assertTrue(reply["recovery"]["recovered"], said)
        self.check_free()


@unittest.skipUnless(LIVE, SKIP_REASON)
class DeadScriptTest(_ScriptMessageCase):
    """A script an access violation in Altium stopped (A32 (e)): its box, a
    lone OK, is closed, and no result ever comes. The call ends within
    seconds of it, and never ends a script that lives on after its box."""

    # The pad is made and never added to the board
    CRASH = ("var\n    P : IPCB_Pad;\nbegin\n"
             "P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);\n"
             "P.X := MilsToCoord(1000); P.Y := MilsToCoord(1000);\n"
             "P.TopXSize := MilsToCoord(40); P.TopYSize := MilsToCoord(40);\n"
             "P.HoleSize := 0; P.Layer := eTopLayer;\n"
             "SandboxLog('before the violation');\n"
             "P.SolderMaskExpansion := MilsToCoord(20);\n"
             "SandboxLog('after the violation');\nResultText := 'not reached';\nend;")
    BOX = "SandboxLog('before');\nShowMessage('altium-mcp A32 (e) live test');\nSandboxLog('after');\n"

    @classmethod
    def setUpClass(cls):
        if not WIFI.is_file():
            raise unittest.SkipTest(f"{WIFI} not found")
        super().setUpClass()
        cls.dir = Path(tempfile.mkdtemp(prefix="a32e_"))
        cls.addClassCleanup(shutil.rmtree, cls.dir, ignore_errors=True)
        cls.addClassCleanup(close_all_under, cls.dir.name)
        board = cls.dir / "a32e_board.PcbDoc"
        shutil.copy2(WIFI, board)
        open_board(str(board))

    def check_dead(self, out):
        dump = json.dumps(out, indent=1)
        self.assertEqual((out["success"], out["error"], out["last_step_reached"]),
                         (False, "script stopped", "before the violation"), dump)
        self.assertTrue(out["recovery"]["recovered"], dump)
        self.assertFalse(out["executor_wedged"], dump)

    def test_the_call_ends_soon_after_the_box(self):
        out, took = self.run_script(self.CRASH, 60)
        self.assertLess(took, 35, f"the call took {took:.0f} s: {json.dumps(out, indent=1)}")
        self.check_dead(out)
        self.assertEqual((out["dialogs_dismissed"], len(out["dialog_snapshots"])), (1, 1), out)
        self.check_free()

    def test_a_script_that_lives_on_after_its_box_is_not_ended(self):
        # Each holds or pumps Altium for more than DEAD_AFTER, no step logged
        for what, body in (("a for loop", "for I1 := 1 to 45000000 do I2 := I1 mod 7;\n"),
                           ("pumping", "for I1 := 1 to 160 do begin Application.ProcessMessages; Sleep(100); end;\n")):
            with self.subTest(what):
                start = time.monotonic()
                out, _ = self.run_script(self.BOX + body + "ResultText := 'lived on';")
                self.assertEqual((out["success"], out.get("result"), out["dialogs_dismissed"]),
                                 (True, "lived on", 1), out)
                self.assertGreater(time.monotonic() - start, 6 + main._ScriptRun.DEAD_AFTER, "too short to tell")

    def test_a_dialog_of_altiums_the_script_waits_on_is_not_a_dead_script(self):
        # PCB:Zoom's own box, of a class the watch does not close: the run
        # goes to its timeout, where the box is closed (A112)
        out, took = self.run_script(self.BOX + "ResetParameters;\nRunProcess('PCB:Zoom');\n"
                                    "ResultText := 'zoomed';", 25)
        self.assertNotEqual(out.get("error"), "script stopped", out)
        self.assertEqual(out["last_step_reached"], "after", out)
        self.assertGreater(took, 25, out)


if __name__ == "__main__":
    unittest.main()
