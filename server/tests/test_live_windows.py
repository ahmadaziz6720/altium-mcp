"""Live tests: how a call meets Altium's windows (A22: the foreground; A24:
Altium's messages; A29: answering them).

With Altium Designer open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_windows -v

Nothing may be typed on the machine while they run: the test window must
keep the foreground for the test to mean anything.
"""
import asyncio
import ctypes
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, new_board, open_documents,
                               open_project, remove_folder, tool)

if LIVE:
    import altium_messages
    import foreground
    import main
    import sandbox
    import win32gui


# How long Altium may hold the foreground per call: the guard gives it back
# within milliseconds of the switch; before it, Altium kept it for the whole
# call and after (about 0.8 s and more)
MAX_ALTIUM_FRONT = 0.05


class _Watch:
    """Times how long Altium's windows were in front while a call ran: what is
    in front is read every 5 ms and at each foreground change event. The
    window an event names is not taken for the one in front: Altium's main
    window was in front for 2.2 s with no event, and an event can come once
    the foreground has been given back (A31)."""

    def __init__(self):
        self.changes = []
        self._lock = threading.Lock()
        self._stop = threading.Event()

    def _look(self, *event):
        with self._lock:
            front = ctypes.windll.user32.GetForegroundWindow() or 0
            altium = bool(front) and foreground.is_altium_window(front)
            if not self.changes or self.changes[-1][1] != altium:
                self.changes.append((time.perf_counter(), altium))

    def _run(self):
        while not self._stop.is_set():
            self._look()
            time.sleep(0.005)

    def __enter__(self):
        self._events = foreground.ForegroundEvents(self._look).__enter__()
        self._poll = threading.Thread(target=self._run, daemon=True)
        self._poll.start()
        return self

    def __exit__(self, *exc):
        self.end = time.perf_counter()
        self._stop.set()
        self._poll.join()
        self._events.__exit__(None, None, None)

    @property
    def altium_seconds(self):
        total, since = 0.0, None
        for when, altium in self.changes:
            if altium and since is None:
                since = when
            elif not altium and since is not None:
                total, since = total + when - since, None
        if since is not None:
            total += self.end - since
        return total

    @property
    def altium_times(self):
        return sum(1 for _, altium in self.changes if altium)


class _FrontCase(unittest.TestCase):
    """A test with a window of another process in front, as the user's."""

    def setUp(self):
        check_scripts_are_this_checkouts()
        # The window in front belongs to another process, as the user's
        # program does: a process may hand the foreground to the ones it
        # starts, so a window of the test's own would not show the fault
        self.window = subprocess.Popen(
            [sys.executable, "-c",
             "import tkinter; r = tkinter.Tk(); r.title('altium-mcp A22 foreground test'); "
             "r.geometry('420x120+60+60'); r.update(); print(int(r.wm_frame(), 16), flush=True); "
             "r.mainloop()"],
            stdout=subprocess.PIPE, text=True)
        self.hwnd = int(self.window.stdout.readline())
        self.in_front()

    def in_front(self):
        for _ in range(10):
            main._bring_to_front(self.hwnd)
            time.sleep(0.1)
            if ctypes.windll.user32.GetForegroundWindow() == self.hwnd:
                break
        else:
            self.window.kill()
            self.skipTest("the test window could not take the foreground")

    def tearDown(self):
        self.window.kill()
        self.window.wait()

    def check(self, watch):
        front = ctypes.windll.user32.GetForegroundWindow()
        self.assertLess(watch.altium_seconds, MAX_ALTIUM_FRONT,
                        f"Altium had the foreground for {watch.altium_seconds * 1000:.0f} ms during "
                        f"the call ({watch.altium_times} time(s)); keys typed then go to Altium")
        self.assertEqual(front, self.hwnd,
                         f"after the call the foreground is {sandbox._window_text(front)!r} "
                         f"of {sandbox._process_name(front)}, not the test window")


@unittest.skipUnless(LIVE, SKIP_REASON)
class ForegroundTest(_FrontCase):
    """A22: a call must not take the foreground (and with it the keyboard)
    from the window the user is working in."""

    def test_a_read_leaves_the_foreground_where_it_was(self):
        with _Watch() as watch:
            response = asyncio.run(main.altium_bridge.execute_command("get_pcb_layers", {}))
        self.assertNotIn("did not start the command", str(response.get("error", "")),
                         f"the call never reached Altium: {response}")
        self.check(watch)

    def test_a_sandbox_script_leaves_the_foreground_where_it_was(self):
        with _Watch() as watch:
            out = json.loads(asyncio.run(main.run_altium_script(None, "ResultText := 'ok';", 60)))
        self.assertTrue(out.get("success"), out)
        self.check(watch)


@unittest.skipUnless(LIVE, SKIP_REASON)
class ProjectForegroundTest(_FrontCase):
    """A31: a script that closes one project and opens another keeps Altium
    busy after it took the foreground."""

    EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        folder = Path(tempfile.mkdtemp(prefix="a31_"))
        cls.addClassCleanup(remove_folder, folder)
        cls.projects = []
        for name in ("one", "two"):
            shutil.copytree(cls.EXAMPLE, folder / name)
            cls.projects.append(str(next((folder / name).glob("*.PrjPcb"))))
        open_project(cls.projects[0])

    def test_closing_one_project_and_opening_another(self):
        for old, new in (self.projects, self.projects[::-1]):
            self.in_front()
            with _Watch() as watch:
                out = json.loads(asyncio.run(main.run_altium_script(
                    None, f"Obj1 := Client.GetDocumentByPath('{old}');\n"
                          "Client.CloseDocument(Obj1);\n"
                          f"Obj1 := GetWorkspace.DM_OpenProject('{new}', True);\n"
                          "ResultText := Obj1.DM_ProjectFullPath;", 60)))
            self.assertEqual(out.get("result", "").strip().lower(), new.lower(), out)
            self.check(watch)
            self.assertNotIn(old.lower(), [n.lower() for n in open_documents()])


# A script in place of the bridge's: it takes the request as the bridge
# does, puts up an Altium message, and answers once the message is closed,
# echoing the request's request_id as the bridge does
MESSAGE_SCRIPT = """procedure Run;
var
    Reply, Request : TStringList;
    Answer, P : Integer;
    Rid : String;
begin
    Request := TStringList.Create;
    Request.LoadFromFile('{request}');
    P := Pos('"request_id": "', Request.Text);
    Rid := Copy(Request.Text, P + 15, 12);
    Request.Free;
    DeleteFile('{request}');
    Answer := MessageDlg('altium-mcp A24 live test: {what}', {kind}, {buttons}, 0);
    Reply := TStringList.Create;
    Reply.Text := '{{"success": true, "request_id": "' + Rid + '", "result": "answered ' + IntToStr(Answer) + '"}}';
    Reply.SaveToFile('{response}');
    Reply.Free;
end;
"""


class _MessageCase(unittest.TestCase):
    """A test that has the bridge meet a message its script puts up."""

    LIMIT = 40      # the call's timeout without progress, as a tool's
    QUICK = 20      # the call must end well before it

    def setUp(self):
        check_scripts_are_this_checkouts()
        if sandbox.altium_dialogs():
            self.skipTest("Altium shows a dialog already: "
                          + ", ".join(repr(d.title) for d in sandbox.altium_dialogs()))
        self.folder = Path(tempfile.mkdtemp(prefix="a24_"))

    def tearDown(self):
        # Whatever the outcome, leave Altium as the test found it: no message
        # of the test's open (nor the "busy" box a launch behind it raises),
        # no script of ours waiting, no stuck mark for the next call
        for _ in range(20):
            left = sandbox.altium_dialogs()
            if not left:
                break
            for d in left:
                sandbox.answer_dialog(d)
            time.sleep(0.5)
        main._sandbox().recover()
        main._clear_script_stuck()
        remove_folder(self.folder)

    def run_with_message(self, what, kind, buttons):
        script = self.folder / "message.pas"
        script.write_text(MESSAGE_SCRIPT.format(
            request=main.REQUEST_FILE, response=main.RESPONSE_FILE,
            what=what, kind=kind, buttons=buttons))
        start = time.monotonic()
        # The test's script runs by a launch, in place of the bundle: the
        # resident bridge (A30) would serve the request with the real one
        with mock.patch.object(main.script_bundle, "ensure_bundle", return_value=str(script)), \
                mock.patch.object(main.altium_bridge.config, "resident_bridge", False):
            response = asyncio.run(main.altium_bridge.execute_command(
                "a24_message_test", {}, timeout=self.LIMIT))
        return response, time.monotonic() - start


@unittest.skipUnless(LIVE, SKIP_REASON)
class MessageTest(_MessageCase):
    """A24: a message Altium puts up during a call that no driver of the
    tool knows ends the call, named, instead of holding it until the
    bridge's limit."""

    def test_an_ok_only_message_is_closed_and_named(self):
        response, took = self.run_with_message("an OK-only message", "mtInformation", "MkSet(mbOK)")
        self.assertLess(took, self.QUICK, f"the call waited {took:.0f} s: {response}")
        self.assertFalse(response.get("success"), response)
        error = response.get("error", "")
        self.assertIn("Information", error)
        self.assertIn("OK", error)
        # Closed, so the script went on and answered
        self.assertIn("closed", error)
        self.assertEqual(response.get("reply_after_message", {}).get("result"), "answered 1",
                         response)
        self.assertTrue(response.get("altium_messages", [{}])[0].get("picture"), response)

    def test_a_message_with_choices_is_left_open_and_named(self):
        response, took = self.run_with_message("a message with choices", "mtConfirmation",
                                               "MkSet(mbYes, mbNo)")
        self.assertLess(took, self.QUICK, f"the call waited {took:.0f} s: {response}")
        self.assertFalse(response.get("success"), response)
        error = response.get("error", "")
        self.assertIn("Confirm", error)
        self.assertIn("Yes", error)
        self.assertIn("No", error)
        self.assertIn("left open", error)
        still = [d for d in sandbox.altium_dialogs() if d.title == "Confirm"]
        self.assertTrue(still, "the message with choices was closed by the call")

    def test_a_call_after_a_message_left_open_is_refused_at_once(self):
        self.run_with_message("a message with choices", "mtConfirmation", "MkSet(mbYes, mbNo)")
        start = time.monotonic()
        response = asyncio.run(main.altium_bridge.execute_command("get_pcb_layers", {}))
        took = time.monotonic() - start
        self.assertLess(took, 5, f"the next call waited {took:.0f} s: {response}")
        self.assertFalse(response.get("success"), response)
        self.assertIn("Confirm", response.get("error", ""))
        self.assertIn("not run", response.get("error", "").lower())


@unittest.skipUnless(LIVE, SKIP_REASON)
class AnswerTest(_MessageCase):
    """A29: a message left open is answered by the caller through
    answer_altium_message, and what the command waiting on it then answered
    is read back."""

    def left_open(self):
        response, _ = self.run_with_message("a message to answer", "mtConfirmation", "MkSet(mbYes, mbNo)")
        self.assertIn("left open", response.get("error", ""), response)
        return response

    @staticmethod
    def confirm_open():
        return [d for d in sandbox.altium_dialogs() if d.title == "Confirm"]

    def test_with_no_button_the_open_messages_are_listed(self):
        self.left_open()
        out = tool(main.answer_altium_message(None))
        self.assertTrue(out.get("success"), out)
        found = [m for m in out.get("messages", []) if m.get("title") == "Confirm"]
        self.assertEqual(len(found), 1, out)
        self.assertEqual(found[0]["buttons"], ["Yes", "No"], out)
        self.assertTrue(found[0].get("picture") and Path(found[0]["picture"]).exists(), out)
        self.assertTrue(self.confirm_open(), "listing the messages closed one")

    def test_a_button_is_pressed_and_the_reply_read_back(self):
        self.left_open()
        out = tool(main.answer_altium_message(None, button="No"))
        self.assertTrue(out.get("success"), out)
        self.assertFalse(self.confirm_open(), f"the message is still open: {out}")
        # MessageDlg's answer for No is mrNo, 7
        self.assertEqual((out.get("reply") or {}).get("result"), "answered 7", out)
        # Altium is free again: the next call is run
        response = asyncio.run(main.altium_bridge.execute_command("get_pcb_layers", {}))
        self.assertNotIn("not run", response.get("error", "").lower(), response)

    def test_a_button_the_message_has_not_fails_naming_its_buttons(self):
        self.left_open()
        out = tool(main.answer_altium_message(None, button="Cancel"))
        self.assertFalse(out.get("success"), out)
        self.assertIn("Yes", out.get("error", ""), out)
        self.assertIn("No", out.get("error", ""), out)
        self.assertTrue(self.confirm_open(), "the message was closed")

    def test_one_picture_per_message(self):
        pictures = [self.left_open()["altium_messages"][0]["picture"]]
        for _ in range(2):
            time.sleep(1.1)  # a picture's file is named by the second it was taken
            response = asyncio.run(main.altium_bridge.execute_command("get_pcb_layers", {}))
            self.assertIn("not run", response.get("error", "").lower(), response)
            pictures.append(response["altium_messages"][0]["picture"])
        self.assertEqual(len(set(pictures)), 1, f"a new picture per refusal: {pictures}")


def message_windows():
    """Altium's visible message boxes, topmost first, as (handle, title), by
    Win32 and not by the code under test."""
    found = []

    def top(hwnd, _):
        if (win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) in ("TMessageForm", "#32770")
                and sandbox._process_name(hwnd).lower() == "x2.exe"):
            found.append((hwnd, win32gui.GetWindowText(hwnd)))

    win32gui.EnumWindows(top, None)
    return found


def close_message_windows():
    """By Win32, the topmost first: the one under it is disabled."""
    for _ in range(10):
        left = message_windows()
        if not left:
            break
        win32gui.PostMessage(left[0][0], 0x0010, 0, 0)  # WM_CLOSE
        time.sleep(0.5)


def launch_message(case, body, expect):
    """Launch a script and leave it; wait until Altium shows expect boxes."""
    sb = main._sandbox()
    files = sb.new_run_files("Probe")
    sb.write(files, body)
    sb.launch(files)
    end = time.monotonic() + 20
    while len(message_windows()) < expect:
        case.assertLess(time.monotonic(), end, f"Altium shows {message_windows()}")
        time.sleep(0.2)
    time.sleep(0.5)


@unittest.skipUnless(LIVE, SKIP_REASON)
class NoWindowInFrontTest(_FrontCase):
    """A31: a box of Altium's, closed, leaves no window in front."""

    def setUp(self):
        if message_windows():
            self.skipTest(f"Altium shows a message already: {message_windows()}")
        self.addCleanup(main._sandbox().recover)
        self.addCleanup(close_message_windows)
        super().setUp()

    def busy_box(self):
        """The box of a launch refused while a script waits on its message,
        over that message, with the test window in front."""
        launch_message(self, "MessageDlg('altium-mcp A31 live test', mtWarning, MkSet(mbOK), 0);", 1)
        launch_message(self, "ResultText := 'not reached';", 2)
        self.in_front()
        return message_windows()[0][0]

    def test_the_foreground_comes_back_after_a_box_the_server_closed(self):
        box = self.busy_box()
        message = next(m for m in altium_messages.find() if m.hwnd == box)
        with foreground.ForegroundGuard(main._bring_to_front):
            self.assertTrue(altium_messages.press(message), "the box did not close")
        self.assertEqual(ctypes.windll.user32.GetForegroundWindow() or 0, self.hwnd,
                         "after the box was closed the test window is not in front")

    def test_a_call_that_starts_with_no_window_in_front(self):
        # The call before, which finds the test window in front
        out = json.loads(asyncio.run(main.run_altium_script(None, "ResultText := 'ok';", 60)))
        self.assertTrue(out.get("success"), out)
        box = self.busy_box()
        win32gui.PostMessage(box, 0x0010, 0, 0)  # WM_CLOSE: the message under it stays
        time.sleep(0.5)
        if ctypes.windll.user32.GetForegroundWindow():
            self.skipTest("a window is in front")
        # The call closes the message, and Altium comes to the front
        with _Watch() as watch:
            out = tool(main.get_board_summary(None))
        self.assertIn("Not run", out.get("error", ""), out)
        self.assertEqual(message_windows(), [])
        self.check(watch)


@unittest.skipUnless(LIVE, SKIP_REASON)
class MessageOpenBeforeTest(_MessageCase):
    """A33: a message with a lone OK already open when a call begins is
    closed and named, the command not run, and the next call runs."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.board = new_board()

    @classmethod
    def tearDownClass(cls):
        close(cls.board)

    def tearDown(self):
        close_message_windows()
        super().tearDown()

    def launch(self, body, expect):
        launch_message(self, body, expect)

    def check_closed_named_and_free(self, titles):
        start = time.monotonic()
        out = tool(main.get_board_summary(None))
        took = time.monotonic() - start
        left = message_windows()
        error = out.get("error", "")
        self.assertEqual(left, [], f"left open after {took:.0f} s: {error}")
        self.assertFalse(out.get("success"), out)
        self.assertLess(took, 15, f"the call waited {took:.0f} s: {error}")
        self.assertIn("Not run", error)
        places = [error.find(f"'{t}'") for t in titles]
        self.assertNotIn(-1, places, error)
        self.assertEqual(places, sorted(places), f"not the topmost first: {error}")
        self.assertEqual(error.count(".png"), len(titles), error)
        self.assertIn("again", error)
        again = tool(main.get_board_summary(None))
        self.assertIn("pcb_path", again, again)

    def test_a_lone_ok_is_closed_and_the_next_call_runs(self):
        self.launch("MessageDlg('altium-mcp A33 live test', mtWarning, MkSet(mbOK), 0);", 1)
        self.check_closed_named_and_free(["Warning"])

    def closed_topmost_first(self, order):
        """Both boxes open, put in order (topmost first) by Win32: which of
        the two Altium leaves on top differs from session to session (A178)."""
        self.launch("MessageDlg('altium-mcp A33 live test', mtWarning, MkSet(mbOK), 0);", 1)
        # Refused while the first script waits: Altium's busy box
        self.launch("ResultText := 'not reached';", 2)
        boxes = {title: hwnd for hwnd, title in message_windows()}
        self.assertEqual(sorted(boxes), sorted(order), message_windows())
        upper, lower = (boxes[title] for title in order)
        # The lower one goes right behind the upper one; no move, size or focus
        win32gui.SetWindowPos(lower, upper, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
        time.sleep(0.5)
        self.assertEqual([t for _, t in message_windows()], order)
        self.check_closed_named_and_free(order)

    def test_the_busy_box_over_it_is_closed_first(self):
        self.closed_topmost_first(["Information", "Warning"])

    def test_it_over_the_busy_box_is_closed_first(self):
        self.closed_topmost_first(["Warning", "Information"])


if __name__ == "__main__":
    unittest.main()
