"""Offline tests of how the bridge treats Altium's messages (A24, A29): which it
presses, which it leaves, and what the call then says. No window is touched."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import altium_messages as am  # noqa: E402


def message(hwnd=1, title="Information", buttons=("OK",), cls="TMessageForm", text="", picture=None):
    return am.Message(hwnd, cls, title, text, list(buttons), picture)


class SafeToPressTest(unittest.TestCase):
    def test_a_single_ok_or_close(self):
        self.assertTrue(message(buttons=["OK"]).safe_to_press)
        self.assertTrue(message(buttons=["&OK"]).safe_to_press)
        self.assertTrue(message(buttons=["Close"]).safe_to_press)

    def test_choices_are_not(self):
        self.assertFalse(message(buttons=["Yes", "No"]).safe_to_press)
        self.assertFalse(message(buttons=["OK", "Cancel"]).safe_to_press)

    def test_another_single_button_is_not(self):
        # Altium's exception form: sending a report is not an answer to give
        self.assertFalse(message(cls="TShowException", buttons=["Send and Close"]).safe_to_press)

    def test_no_button_found_is_not(self):
        self.assertFalse(message(buttons=[]).safe_to_press)


class DescribeTest(unittest.TestCase):
    def test_names_title_class_buttons_and_text(self):
        d = message(cls="#32770", title="Altium", buttons=["&Yes", "No"], text="Save changes?").describe()
        self.assertEqual(d, "'Altium' (#32770, buttons: Yes, No): Save changes?")

    def test_points_to_the_picture_when_the_text_cannot_be_read(self):
        d = message(picture="C:/x/dialog_1.png").describe()
        self.assertIn("see the picture C:/x/dialog_1.png", d)

    def test_says_when_no_button_was_found(self):
        self.assertIn("buttons: none found", message(buttons=[]).describe())


class WatchTest(unittest.TestCase):
    def test_a_message_is_due_after_the_grace_once(self):
        w = am.Watch(grace=1.0)
        m = message(hwnd=7)
        self.assertEqual(w.due([m], 10.0), [])
        self.assertEqual(w.due([m], 10.5), [])
        self.assertEqual(w.due([m], 11.0), [m])
        self.assertEqual(w.due([m], 12.0), [])

    def test_a_message_gone_and_back_starts_again(self):
        w = am.Watch(grace=1.0)
        m = message(hwnd=7)
        w.due([m], 10.0)
        w.due([], 10.5)
        self.assertEqual(w.due([m], 11.0), [])
        self.assertEqual(w.due([m], 12.0), [m])

    def test_a_new_window_is_a_new_message(self):
        w = am.Watch(grace=0.0)
        self.assertEqual(len(w.due([message(hwnd=1)], 1.0)), 1)
        self.assertEqual(len(w.due([message(hwnd=2)], 2.0)), 1)


class FailureTest(unittest.TestCase):
    def test_pressed_and_the_command_went_on(self):
        out = am.failure("get_x", [message()], None, {"success": True, "result": "r"}, False)
        self.assertFalse(out["success"])
        self.assertIn("closed with its only button", out["error"])
        self.assertIn("went on and reported success", out["error"])
        self.assertEqual(out["reply_after_message"], {"success": True, "result": "r"})
        self.assertEqual(out["altium_messages"][0]["buttons"], ["OK"])

    def test_pressed_and_the_command_failed_after(self):
        out = am.failure("get_x", [message()], None, {"success": False, "error": "no board"}, False)
        self.assertIn("reported failure: no board", out["error"])

    def test_a_mutating_command_says_to_check_the_design(self):
        out = am.failure("place_x", [message()], None, {"success": True}, True)
        self.assertIn("check the design before running it again", out["error"])

    def test_left_open(self):
        out = am.failure("get_x", [], message(title="Confirm", buttons=["Yes", "No"]), None, False)
        self.assertIn("left open", out["error"])
        self.assertIn("'Confirm'", out["error"])
        self.assertNotIn("reply_after_message", out)
        self.assertEqual(len(out["altium_messages"]), 1)

    def test_back_after_each_press_is_said_so(self):
        out = am.failure("get_x", [message(hwnd=1), message(hwnd=2)], message(hwnd=3), None, False)
        self.assertIn("came back", out["error"])
        self.assertEqual(len(out["altium_messages"]), 3)

    def test_left_open_names_the_tool_that_answers_it(self):
        out = am.failure("get_x", [], message(title="Confirm", buttons=["Yes", "No"]), None, False)
        self.assertIn("answer_altium_message", out["error"])
        self.assertIn("or in Altium", out["error"])

    def test_left_open_by_a_script(self):
        choice = message(title="Confirm", buttons=["Yes", "No"])
        out = am.failure("run_altium_script", [], choice, None, False, who="script")
        self.assertIn("The script waits on it", out["error"])
        self.assertIn("then reads its result", out["error"])
        # A lone OK still open as the call's time was up was never pressed
        out = am.failure("run_altium_script", [], message(), None, False, who="script")
        self.assertIn("left open, as the call's time was up", out["error"])
        self.assertNotIn("came back", out["error"])

    def test_refusal(self):
        out = am.refusal("get_x", [message(title="Confirm", buttons=["Yes", "No"])])
        self.assertFalse(out["success"])
        self.assertTrue(out["error"].startswith("Not run"))
        self.assertIn("'Confirm'", out["error"])
        self.assertIn("Answer it with answer_altium_message", out["error"])


class CloseLoneTest(unittest.TestCase):
    """A33: messages already open when a call begins."""

    def run_with(self, *stack, sticks=(), again=None):
        """close_lone over stack (topmost first): (closed, left, the handles
        pressed in order). A handle in sticks does not close; again(hwnd) is
        the message a press brings up, or None."""
        stack, pressed = list(stack), []

        def press(m):
            pressed.append(m.hwnd)
            if m.hwnd in sticks:
                return False
            stack.remove(m)
            new = again(m.hwnd) if again else None
            if new is not None:
                stack.insert(0, new)
            return True

        with mock.patch.object(am, "find", lambda handled=None: list(stack)), \
                mock.patch.object(am, "press", press):
            closed, left = am.close_lone(picture=lambda m: f"{m.hwnd}.png")
        return closed, left, pressed

    def test_nothing_open(self):
        self.assertEqual(self.run_with(), ([], [], []))

    def test_the_topmost_first_each_with_its_picture(self):
        closed, left, pressed = self.run_with(message(hwnd=1), message(hwnd=2, title="Warning"))
        self.assertEqual(pressed, [1, 2])
        self.assertEqual([m.picture for m in closed], ["1.png", "2.png"])
        self.assertEqual(left, [])
        out = am.not_run("get_x", closed, left)
        self.assertFalse(out["success"])
        self.assertTrue(out["error"].startswith("Not run: 'get_x' met 2 messages already open"), out)
        self.assertLess(out["error"].index("'Information'"), out["error"].index("'Warning'"))
        self.assertTrue(out["error"].endswith("Call it again."), out)
        self.assertEqual([m["picture"] for m in out["altium_messages"]], ["1.png", "2.png"])

    def test_choices_open_too_and_nothing_is_pressed(self):
        choice = message(hwnd=2, title="Confirm", buttons=["Yes", "No"])
        for stack in ([message(hwnd=1), choice], [choice, message(hwnd=1)]):
            closed, left, pressed = self.run_with(*stack)
            self.assertEqual((closed, left, pressed), ([], [choice], []))
            self.assertEqual(am.not_run("get_x", closed, left), am.refusal("get_x", left))

    def test_a_message_with_choices_that_follows_is_left_and_named(self):
        choice = message(hwnd=2, title="Confirm", buttons=["Yes", "No"])
        closed, left, pressed = self.run_with(message(hwnd=1), again=lambda h: choice)
        self.assertEqual((pressed, left), ([1], [choice]))
        error = am.not_run("get_x", closed, left)["error"]
        self.assertIn("'Information'", error)
        self.assertIn("'Confirm'", error)
        self.assertIn("Answer it with answer_altium_message", error)
        self.assertNotIn("Call it again", error)

    def test_one_that_does_not_close_is_pressed_once_and_said_open(self):
        closed, left, pressed = self.run_with(message(hwnd=1), message(hwnd=2), sticks=[1])
        self.assertEqual((closed, pressed), ([], [1]))
        self.assertEqual([m.hwnd for m in left], [1, 2])
        self.assertIn("still open after its only button was pressed", am.not_run("get_x", closed, left)["error"])

    def test_one_that_comes_back_is_not_pressed_for_ever(self):
        closed, left, pressed = self.run_with(message(hwnd=1), again=lambda h: message(hwnd=h + 1))
        self.assertEqual(len(pressed), 1 + am.MAX_PRESSES)
        self.assertEqual(len(left), 1)
        self.assertIn("Still open: ", am.not_run("get_x", closed, left)["error"])


class PicturesTest(unittest.TestCase):
    """A29: one picture per message window, not one per refusal."""

    def setUp(self):
        self.taken, self.alive = [], {1, 2}
        self.pictures = am.Pictures(self.take, alive=lambda h: h in self.alive, exists=lambda p: True)

    def take(self, m):
        self.taken.append(m.hwnd)
        return f"pic_{m.hwnd}_{len(self.taken)}.png"

    def test_the_same_window_keeps_its_first_picture(self):
        m = message(hwnd=1, buttons=["Yes", "No"])
        first = self.pictures.get(m)
        self.assertEqual(self.pictures.get(message(hwnd=1, buttons=["Yes", "No"])), first)
        self.assertEqual(self.taken, [1])

    def test_another_window_gets_its_own(self):
        self.pictures.get(message(hwnd=1))
        self.pictures.get(message(hwnd=2))
        self.assertEqual(self.taken, [1, 2])

    def test_a_handle_given_to_another_message_is_a_new_picture(self):
        self.pictures.get(message(hwnd=1, title="Confirm", buttons=["Yes", "No"]))
        self.pictures.get(message(hwnd=1, title="Information", buttons=["OK"]))
        self.assertEqual(self.taken, [1, 1])

    def test_a_window_gone_and_its_handle_back_is_a_new_picture(self):
        m = message(hwnd=1)
        self.pictures.get(m)
        self.alive.discard(1)
        self.pictures.get(message(hwnd=2))   # any reading drops the gone window
        self.alive.add(1)
        self.pictures.get(m)
        self.assertEqual(self.taken, [1, 2, 1])

    def test_a_picture_deleted_since_is_taken_again(self):
        pictures = am.Pictures(self.take, alive=lambda h: True, exists=lambda p: False)
        pictures.get(message(hwnd=1))
        pictures.get(message(hwnd=1))
        self.assertEqual(self.taken, [1, 1])

    def test_no_picture_is_not_kept(self):
        pictures = am.Pictures(lambda m: None, alive=lambda h: True)
        self.assertIsNone(pictures.get(message(hwnd=1)))


class PickTest(unittest.TestCase):
    """A29: which open message the tool answers."""

    def test_the_only_one_open(self):
        m = message(hwnd=1, title="Confirm")
        self.assertEqual(am.pick([m]), (m, ""))

    def test_by_title_in_any_case(self):
        a, b = message(hwnd=1, title="Confirm"), message(hwnd=2, title="Information")
        self.assertEqual(am.pick([a, b], "confirm")[0], a)

    def test_none_open(self):
        m, why = am.pick([])
        self.assertIsNone(m)
        self.assertIn("No Altium message is open", why)

    def test_several_open_and_no_title_asks_for_one(self):
        m, why = am.pick([message(hwnd=1, title="Confirm"), message(hwnd=2, title="Information")])
        self.assertIsNone(m)
        self.assertIn("Give the title", why)
        self.assertIn("'Confirm'", why)
        self.assertIn("'Information'", why)

    def test_a_title_none_has(self):
        m, why = am.pick([message(hwnd=1, title="Confirm")], "Warning")
        self.assertIsNone(m)
        self.assertIn("titled 'Warning'", why)
        self.assertIn("'Confirm'", why)

    def test_two_with_the_title_are_not_guessed(self):
        m, why = am.pick([message(hwnd=1, title="Confirm"), message(hwnd=2, title="Confirm")], "Confirm")
        self.assertIsNone(m)
        self.assertIn("cannot be told", why)


class ButtonTest(unittest.TestCase):
    def test_matched_without_the_mark_in_any_case(self):
        m = message(buttons=["&Yes", "&No"])
        self.assertEqual(am.matching_button(m, "no"), "&No")
        self.assertEqual(am.matching_button(m, "&YES"), "&Yes")

    def test_a_caption_it_has_not(self):
        m = message(title="Confirm", buttons=["&Yes", "&No"])
        self.assertIsNone(am.matching_button(m, "Cancel"))
        out = am.no_such_button(m, "Cancel")
        self.assertFalse(out["success"])
        self.assertIn("its buttons are Yes, No", out["error"])
        self.assertIn("Nothing was pressed", out["error"])


class ReplyForTest(unittest.TestCase):
    def test_the_waiting_commands_reply(self):
        self.assertEqual(am.reply_for('{"success": true, "request_id": "ab", "result": "r"}', "ab"),
                         {"success": True, "request_id": "ab", "result": "r"})

    def test_another_requests_reply_is_not_it(self):
        self.assertIsNone(am.reply_for('{"success": true, "request_id": "cd"}', "ab"))

    def test_a_reply_without_request_id_is_not_it(self):
        self.assertIsNone(am.reply_for('{"success": true}', "ab"))

    def test_half_written_or_not_json(self):
        self.assertIsNone(am.reply_for('{"success": tr', "ab"))
        self.assertIsNone(am.reply_for("", "ab"))
        self.assertIsNone(am.reply_for("[1]", "ab"))


class AfterAnswerTest(unittest.TestCase):
    def setUp(self):
        self.m = message(hwnd=1, title="Confirm", buttons=["&Yes", "&No"], picture="p.png")

    def test_replied(self):
        out = am.after_answer(self.m, "&No", "get_x", {"success": True, "result": "r"}, None, 1, False)
        self.assertTrue(out["success"])
        self.assertEqual(out["outcome"], "replied")
        self.assertEqual(out["answered"]["button"], "No")
        self.assertEqual(out["answered"]["picture"], "p.png")
        self.assertEqual(out["reply"]["result"], "r")
        self.assertIn("went on and reported success", out["note"])

    def test_replied_failure_of_a_mutating_command(self):
        out = am.after_answer(self.m, "No", "place_x", {"success": False, "error": "e"}, None, 1, True)
        self.assertIn("reported failure: e", out["note"])
        self.assertIn("check what it did", out["note"])

    def test_no_command_waiting(self):
        out = am.after_answer(self.m, "No", None, None, None, 0, False)
        self.assertEqual(out["outcome"], "no_command_waiting")
        self.assertIsNone(out["command"])
        self.assertNotIn("reply", out)

    def test_another_message(self):
        nxt = message(hwnd=2, title="Warning", buttons=["OK", "Cancel"])
        out = am.after_answer(self.m, "No", "get_x", None, nxt, 2, False)
        self.assertEqual(out["outcome"], "another_message")
        self.assertEqual(out["altium_messages"][0]["title"], "Warning")
        self.assertIn("answer_altium_message", out["note"])

    def test_no_reply_yet_is_said(self):
        out = am.after_answer(self.m, "No", "place_x", None, None, 60, True)
        self.assertEqual(out["outcome"], "no_reply_yet")
        self.assertNotIn("reply", out)
        self.assertIn("no reply within 60 s", out["note"])
        self.assertIn("changing the design", out["note"])


class KeptCallTest(unittest.TestCase):
    """A169: a call left waiting on a message, answered in Altium since, stays
    readable whatever way a next command ends without having run in Altium, and
    is dropped once one has started. Altium is faked by its files."""

    KINDS = ("command", "script")

    def setUp(self):
        import tempfile
        from pathlib import Path
        import main
        self.main, self.bridge = main, main.altium_bridge
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.addCleanup(setattr, self.bridge, "_waiting", None)
        self.request, self.response = self.dir / "request.json", self.dir / "response.json"

        async def nothing(*args, **kw):
            return None

        async def acquired(timeout):
            return True
        self.launch = lambda: True
        for target, name, value in (
                (main, "REQUEST_FILE", self.request), (main, "RESPONSE_FILE", self.response),
                (main, "PROGRESS_FILE", self.dir / "progress"), (main, "STUCK_MARKER", self.dir / "stuck"),
                (main, "START_TIMEOUT", 0.4), (main, "RESIDENT_TAKE_TIMEOUT", 0.1),
                (main, "altium_limit_problem", lambda command=None: None),
                (main, "_dismiss_altium_dialogs", lambda message_boxes_only=False: []),
                (main, "_message_picture", lambda m: "p.png"),
                (main.foreground, "ForegroundGuard", lambda f: mock.MagicMock()),
                (main.sandbox, "altium_hung", lambda: False), (am, "find", lambda handled=None: []),
                (am, "_is_window", lambda hwnd: False),
                (self.bridge, "_exchange_lock", mock.Mock(acquire=acquired, release=lambda: None)),
                (self.bridge, "ensure_paths", nothing), (self.bridge, "_altium_running", lambda: True),
                (self.bridge, "_route", lambda running: ("launch", "a test")),
                (self.bridge, "resident", mock.Mock(taken=lambda: False, reclaim=lambda: True)),
                (self.bridge, "last_route", None), (self.bridge, "run_altium_script", self.launched),
                (self.bridge, "stop_script_debugger", nothing), (main.subprocess, "Popen", mock.Mock())):
            patch = mock.patch.object(target, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    async def launched(self):
        return self.launch()

    def keep(self, kind):
        """A call kept as its message was gone; end() has it end."""
        for f in self.dir.iterdir():
            f.unlink()
        self.launch = lambda: True
        if kind == "command":
            self.bridge._waiting = {"command": "kept", "request_id": "ab", "mutating": False, "hwnd": 1,
                                    "finish": None, "answered": []}
            self.end = lambda: self.reply("ab")
            return
        ended = []

        async def result():
            return {"success": True, "result": "of ab"}
        run = mock.Mock(ended=lambda hwnd: bool(ended), result=result)
        self.bridge._waiting = {"command": "kept", "run": run, "mutating": False, "hwnd": 1, "answered": []}
        self.end = lambda: ended.append(1)

    def reply(self, rid):
        import json
        self.response.write_text(json.dumps({"success": True, "request_id": rid, "result": f"of {rid}"}))

    def take(self):
        """What the bridge script does with a request."""
        import json
        rid = json.loads(self.request.read_text())["request_id"]
        self.request.unlink()
        self.reply(rid)
        return True

    def call(self):
        import asyncio
        return asyncio.run(self.bridge.execute_command("next", {}))

    def listed(self):
        import asyncio
        return asyncio.run(self.bridge.answer_message())

    def assert_kept(self, ended=False):
        if not ended:
            out = self.listed()
            self.assertNotIn("reply", out)
            self.assertIn("'kept', which waited on one, has given no reply yet", out["note"])
            self.end()
        out = self.listed()
        self.assertEqual((out.get("command"), (out.get("reply") or {}).get("result")), ("kept", "of ab"), out)
        self.assertEqual(self.listed()["note"], "No Altium message is open.")

    def not_run(self):
        """Each way a command ends without having run: (name, the patch that
        makes it so, what it says)."""
        def fail(*args):
            raise OSError("no")
        choices = message(title="Confirm", buttons=["&Yes", "&No"])
        patch = mock.patch.object
        return (
            ("never picked up", mock.patch.dict({}), "(not executed)"),
            ("resident and launch", patch(self.bridge, "_route", lambda r: ("resident", "a test")), "(not executed)"),
            ("resident not started", patch(self.bridge, "_route", lambda r: ("start", "a test")), "(not executed)"),
            ("no launch", patch(self, "launch", lambda: False), "Failed to run"),
            ("a route that fails", patch(self.bridge, "_route", fail), "no"),
            ("hung", patch(self.main.sandbox, "altium_hung", lambda: True), "not responding"),
            ("over a limit", patch(self.main, "altium_limit_problem", lambda command=None: "full"), "full"),
            ("behind a message", patch(am, "find", lambda handled=None: [choices]), "Not run: 'next'"))

    def test_kept_after_each_way_a_command_did_not_run(self):
        for kind in self.KINDS:
            for ended in (False, True):
                for i in range(len(self.not_run())):
                    self.keep(kind)
                    name, way, says = self.not_run()[i]
                    with self.subTest(name, kind=kind, ended=ended):
                        if ended:
                            self.end()
                        with way:
                            out = self.call()
                        self.assertIn(says, out["error"], out)
                        self.assertFalse(self.request.exists(), "a later launch would run the command")
                        self.assert_kept(ended)

    def test_the_kept_reply_coming_in_does_not_start_the_next_command(self):
        for rid in ("ab", "one given up on"):
            with self.subTest(rid):
                self.keep("command")
                self.launch = lambda: self.reply(rid) or True
                self.assertIn("(not executed)", self.call()["error"])
                if rid == "ab":
                    self.assert_kept(ended=True)

    def test_a_cancelled_call_does_not_run_later(self):
        import asyncio

        async def cancelled():
            task = asyncio.ensure_future(self.bridge.execute_command("next", {}))
            while not self.request.exists():
                await asyncio.sleep(0.01)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task
        for kind in self.KINDS:
            with self.subTest(kind):
                self.keep(kind)
                asyncio.run(cancelled())
                self.assertFalse(self.request.exists())
                self.assert_kept()

    def test_dropped_once_a_command_started(self):
        for kind in self.KINDS:
            with self.subTest(kind):
                self.keep(kind)
                self.end()
                self.launch = self.take
                self.assertTrue(self.call()["success"])
                self.assertIsNone(self.bridge._waiting)
                self.assertEqual(self.listed()["note"], "No Altium message is open.")

    def test_a_request_taken_at_the_last_moment_has_started(self):
        # Gone between the last look and taking it back: it runs
        self.keep("script")
        with mock.patch.object(self.bridge, "_request_taken", lambda: self.take() and False
                               if self.request.exists() else False):
            out = self.call()
        self.assertTrue(out["success"], out)
        self.assertIsNone(self.bridge._waiting)

    def test_a_button_with_no_message_open_points_to_the_reply(self):
        import asyncio
        self.keep("command")
        out = asyncio.run(self.bridge.answer_message("Yes"))
        self.assertIn("'kept' had waited on one", out["error"])
        self.assert_kept()


if __name__ == "__main__":
    unittest.main()
