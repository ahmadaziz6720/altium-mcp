"""Offline tests of get_screenshot calls sent together (A175): each switches
the document in front, copies the screen and brings the earlier document back,
and no other call may come between. Altium, its windows and the screen are
faked; what happened, in its order, is in Fake.log."""
import asyncio
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import main  # noqa: E402
from PIL import Image  # noqa: E402
from screenshot_target import Win  # noqa: E402

KINDS = {".SchDoc": "SCH", ".PcbDoc": "PCB"}


class Fake:
    """An Altium that shows one document, and is asked by the bridge."""
    def __init__(self):
        self.front, self.log, self.running = "Mine.SchDoc", [], 0
        self.grab_fails = False

    async def answer(self, command, params, timeout=0, handled=None, picked_up=None):
        self.running += 1
        try:
            await asyncio.sleep(params.get("seconds", 0.02))
        finally:
            self.running -= 1
        before = self.front
        if command == "focus_document":
            self.front = params["path"] or before
        elif command == "take_view_screenshot":
            self.front = "Any.SchDoc" if params["view_type"] == "sch" else "Any.PcbDoc"
        self.log.append((command, self.front))
        kind = KINDS.get(os.path.splitext(self.front)[1], "")
        return {"success": True, "result": {"previous_document": before, "focused_document": self.front,
                                            "focused_kind": kind, "focused_path": before}}

    def views(self, hwnd):
        return [Win(2, "TViewComponent", self.front, (0, 0, 400, 300), "TdxTabSheet")]

    def grab(self, *_):
        self.log.append(("copy", self.front))
        if self.grab_fails:
            self.grab_fails = False
            raise RuntimeError("no copy")
        img = Image.new("RGB", (400, 300), "white")
        img.putpixel((0, 0), (0, 0, 0))     # not blank
        return img


class ScreenshotTurnsTest(unittest.TestCase):
    def setUp(self):
        self.altium = fake = Fake()
        bridge, pause = main.altium_bridge, main.time.sleep

        async def nothing(*_, **__):
            return None
        exchange = mock.Mock()
        exchange.acquire = mock.AsyncMock(return_value=True)
        gui = mock.Mock()
        gui.GetForegroundWindow.return_value = 1
        gui.GetWindowRect.return_value = (0, 0, 400, 300)
        process = mock.Mock()
        process.GetWindowThreadProcessId.return_value = (1, 4)
        # A lock a call waited on belongs to that asyncio.run's loop: new ones per test
        for where, name, new in (
                (bridge, "_command_lock", asyncio.Lock()), (bridge, "_capture_lock", asyncio.Lock()),
                (bridge, "_exchange_lock", exchange), (bridge, "ensure_paths", nothing),
                (bridge, "not_run_behind_messages", nothing), (bridge, "_execute_command_locked", fake.answer),
                (main.sandbox, "altium_hung", lambda: False), (main.foreground, "ForegroundGuard", mock.MagicMock()),
                (main, "win32gui", gui), (main, "win32process", process),
                (main.win_processes, "pids_by_name", lambda _: [4]),
                (main.window_capture, "pick_main_frame", lambda *_: {"handle": 1, "title": "", "class_name": ""}),
                (main, "_desktop_denied", lambda: False), (main, "_altium_main_window", lambda: (1, "Altium")),
                (main, "_win", lambda h: Win(h, "TDocumentForm", "Altium", (0, 0, 400, 300))),
                (main, "_virtual_screen", lambda: (0, 0, 1920, 1080)), (main, "_visible_children", fake.views),
                (main, "_altium_window_list", lambda *_: []), (main, "_windows_above", lambda *_: []),
                (main, "_window_surface_rect", lambda _: None), (main, "_window_frame", lambda _: None),
                (main, "_bring_to_front", lambda _: None), (main, "_return_foreground", lambda _: None),
                (main, "_grab_screen_rect", fake.grab), (main, "_grab_window_image", fake.grab),
                (main, "_save_debug_screenshot", lambda *_: None),
                (main.screenshot_target, "save_capture", lambda *_: ""),
                (main.time, "sleep", lambda s: pause(s / 20))):
            patch = mock.patch.object(where, name, new, create=name == "_capture_lock")
            patch.start()
            self.addCleanup(patch.stop)

    @staticmethod
    def together(*calls):
        async def run():
            return await asyncio.wait_for(asyncio.gather(*calls), 20)
        return asyncio.run(run())

    def captured(self, shot):
        self.assertIsInstance(shot, list, shot)
        meta = json.loads(shot[0])
        return meta["captured_document"], meta.get("active_document_view", meta["captured_document"])

    def test_two_documents_are_captured_one_after_the_other(self):
        sheet, board = self.together(main.get_screenshot(None, target="document:A.SchDoc"),
                                     main.get_screenshot(None, target="document:B.PcbDoc"))
        self.assertEqual(self.altium.log, [
            ("focus_document", "A.SchDoc"), ("copy", "A.SchDoc"), ("focus_document", "Mine.SchDoc"),
            ("focus_document", "B.PcbDoc"), ("copy", "B.PcbDoc"), ("focus_document", "Mine.SchDoc")])
        self.assertEqual(self.captured(sheet), ("A.SchDoc", "A.SchDoc"))
        self.assertEqual(self.captured(board), ("B.PcbDoc", "B.PcbDoc"))

    def test_the_document_in_front_is_not_the_other_calls(self):
        _, front = self.together(main.get_screenshot(None, target="document:B.PcbDoc"),
                                 main.get_screenshot(None, target="document"))
        self.assertEqual(self.captured(front), ("Mine.SchDoc", "Mine.SchDoc"))

    def test_view_type_waits_too(self):
        by_type, by_name = self.together(main.get_screenshot(None, view_type="sch"),
                                         main.get_screenshot(None, target="document:B.PcbDoc"))
        self.assertEqual(self.altium.log, [
            ("take_view_screenshot", "Any.SchDoc"), ("copy", "Any.SchDoc"),
            ("focus_document", "B.PcbDoc"), ("copy", "B.PcbDoc"), ("focus_document", "Any.SchDoc")])
        self.assertEqual(self.captured(by_type)[0], "Any.SchDoc")
        self.assertEqual(self.captured(by_name)[0], "B.PcbDoc")

    def test_a_capture_that_fails_lets_the_next_one_run(self):
        self.altium.grab_fails = True

        async def failing():
            with self.assertRaisesRegex(RuntimeError, "no copy"):
                await main.get_screenshot(None, target="document:A.SchDoc")
        _, board = self.together(failing(), main.get_screenshot(None, target="document:B.PcbDoc"))
        self.assertEqual(self.captured(board), ("B.PcbDoc", "B.PcbDoc"))
        self.assertEqual([d for c, d in self.altium.log if c == "focus_document"],
                         ["A.SchDoc", "Mine.SchDoc", "B.PcbDoc", "Mine.SchDoc"])

    def test_a_cancelled_capture_brings_its_document_back_first(self):
        async def run():
            first = asyncio.create_task(main.get_screenshot(None, target="document:A.SchDoc"))
            waiting = asyncio.create_task(main.get_screenshot(None, target="document:C.SchDoc"))
            while self.altium.front != "A.SchDoc":
                await asyncio.sleep(0.005)
            waiting.cancel()
            for _ in range(40):     # as a cancelled request is: at every wait it comes to
                first.cancel()
                await asyncio.sleep(0.001)
            return await asyncio.wait_for(main.get_screenshot(None, target="document:B.PcbDoc"), 20)
        self.assertEqual(self.captured(asyncio.run(run())), ("B.PcbDoc", "B.PcbDoc"))
        # The one that only waited never touched Altium
        self.assertEqual([d for c, d in self.altium.log if c == "focus_document"],
                         ["A.SchDoc", "Mine.SchDoc", "B.PcbDoc", "Mine.SchDoc"])

    def test_another_tools_command_does_not_come_between(self):
        shot, _ = self.together(main.get_screenshot(None, target="document:A.SchDoc"),
                                main.altium_bridge.execute_command("focus_document", {"path": "Other.PcbDoc"}))
        self.assertEqual(self.captured(shot), ("A.SchDoc", "A.SchDoc"))
        self.assertEqual(self.altium.log, [
            ("focus_document", "A.SchDoc"), ("copy", "A.SchDoc"), ("focus_document", "Mine.SchDoc"),
            ("focus_document", "Other.PcbDoc")])

    def test_a_script_does_not_come_between(self):
        async def script():
            out = json.loads(await main.run_altium_script(None, "ResultText := 'ran';"))
            self.altium.log.append(("script", self.altium.front))
            return out
        with mock.patch.object(main, "altium_limit_problem", lambda: "not run, only its turn counts here"):
            _, out = self.together(main.get_screenshot(None, target="document:A.SchDoc"), script())
        self.assertIn("only its turn", out["error"])
        self.assertEqual(self.altium.log[-2:], [("focus_document", "Mine.SchDoc"), ("script", "Mine.SchDoc")])

    def test_a_capture_that_switches_nothing_does_not_wait_for_a_command(self):
        # A dialog a running command shows is captured while it runs
        async def shot():
            await asyncio.sleep(0.05)
            out = await main.get_screenshot(None, target="current")
            return out, self.altium.running
        _, (out, running) = self.together(main.altium_bridge.execute_command("run_drc", {"seconds": 1}), shot())
        self.captured(out)
        self.assertEqual(running, 1, "the capture waited for the command to end")


if __name__ == "__main__":
    unittest.main()
