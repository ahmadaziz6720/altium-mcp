"""Unit tests for hidden_desktop.py (no Altium needed). A few make a real
Windows desktop and start a small Python there.

Run from server/:  python -m unittest tests.test_hidden_desktop -v
"""
import asyncio
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

SERVER = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, SERVER)

import hidden_desktop  # noqa: E402
import main  # noqa: E402
import script_bundle  # noqa: E402
import win_processes  # noqa: E402
from PIL import Image  # noqa: E402

DESKTOP = f"altium-mcp-test-{os.getpid()}"
CLI = os.path.join(SERVER, "hidden_desktop.py")


def window(pid, desktop):
    return hidden_desktop.Window(desktop, 1, pid, "TDocumentForm", "Altium Designer")


class WantedTest(unittest.TestCase):
    def test_only_when_asked(self):
        for value, expected in (("1", True), ("true", True), (" On ", True), ("0", False), ("", False),
                                ("no", False)):
            with self.subTest(value=value):
                self.assertEqual(hidden_desktop.wanted({hidden_desktop.ENV: value}), expected)
        self.assertFalse(hidden_desktop.wanted({}))


class AltiumPidsTest(unittest.TestCase):
    def pids(self, here, running, windows):
        with mock.patch.object(win_processes, "pids_by_name", return_value=running), \
                mock.patch.object(hidden_desktop, "windows_of", return_value=windows), \
                mock.patch.object(hidden_desktop, "current", return_value=here):
            return hidden_desktop.altium_pids()

    def test_the_altium_of_another_desktop_is_not_ours(self):
        both = [window(1, "Default"), window(2, "altium-mcp")]
        self.assertEqual(self.pids("Default", [1, 2], both), [1])
        self.assertEqual(self.pids("altium-mcp", [1, 2], both), [2])

    def test_one_with_no_window_yet_counts(self):
        self.assertEqual(self.pids("Default", [1, 3], [window(1, "altium-mcp")]), [3])

    def test_a_desktop_not_read_leaves_every_altium(self):
        self.assertEqual(self.pids("", [1], [window(1, "altium-mcp")]), [1])


class ExchangeFolderTest(unittest.TestCase):
    def test_a_folder_of_its_own_on_a_hidden_desktop_only(self):
        base = Path("C:/x")
        with mock.patch.object(hidden_desktop, "current", return_value="Default"):
            self.assertEqual(hidden_desktop.exchange_dir(base), base)
        with mock.patch.object(hidden_desktop, "current", return_value="altium-mcp"):
            self.assertEqual(hidden_desktop.exchange_dir(base), base / "desktop-altium-mcp")

    def test_the_scripts_are_given_that_folder(self):
        units = script_bundle.project_units(main.DEFAULT_SCRIPT_PATH)
        plain = script_bundle.bundle_text(units)
        folder = "C:\\Users\\Public\\altium_mcp\\desktop-altium-mcp"
        with mock.patch.object(script_bundle, "exchange_folder", folder):
            moved = script_bundle.bundle_text(units)
        literal = "'" + script_bundle.UNITS_FOLDER + "\\"
        count = plain.count(literal)
        self.assertGreaterEqual(count, 4)
        self.assertEqual(moved.count("'" + folder + "\\"), count)
        self.assertEqual(moved.replace(folder, script_bundle.UNITS_FOLDER), plain)


class OnADesktopTest(unittest.TestCase):
    """A real desktop, which Windows removes with the last process on it."""

    def test_input_output_exit_code_and_desktop(self):
        # hidden_desktop.call hands on this process's own standard handles, so
        # it runs in one whose handles are pipes
        child = ("import hidden_desktop as h, subprocess, sys\n"
                 "print(h.current(), h.is_hidden(), sys.stdin.read(), flush=True)\n"
                 "subprocess.call([sys.executable, '-c', 'import hidden_desktop as h; print(h.current())'],"
                 " stdout=sys.stdout)\n"
                 "print('err', file=sys.stderr)\nsys.exit(7)")
        parent = ("import hidden_desktop as h, sys\n"
                  f"sys.exit(h.call([sys.executable, '-c', sys.argv[1]], name={DESKTOP!r}))")
        r = subprocess.run([sys.executable, "-c", parent, child], input="hello", capture_output=True,
                           text=True, timeout=60, env=dict(os.environ, PYTHONPATH=SERVER))
        self.assertEqual(r.stdout.split(), [DESKTOP, "True", "hello", DESKTOP], r.stderr)
        self.assertIn("err", r.stderr)
        self.assertEqual(r.returncode, 7)

    def test_the_environment_given_is_the_one_it_has(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "out.txt")
            code = f"import os; open(r'{out}', 'w').write(os.environ['PROBE'])"
            env = dict(os.environ, PROBE="a=b c")
            self.assertEqual(hidden_desktop.call([sys.executable, "-c", code], env=env, name=DESKTOP), 0)
            self.assertEqual(Path(out).read_text(), "a=b c")

    def test_a_program_not_there_is_an_error(self):
        with self.assertRaises(OSError):
            hidden_desktop.call(["no-such-program-7f3a.exe"], name=DESKTOP)

    def test_a_start_that_ends_at_once_is_told_at_once(self):
        with mock.patch.object(hidden_desktop, "_altium_on", return_value=[]):
            t = time.monotonic()
            self.assertFalse(hidden_desktop.start_altium("rundll32.exe", name=DESKTOP, timeout=30))
            self.assertLess(time.monotonic() - t, 20)

    def test_a_program_still_busy_is_waited_for(self):
        # (processor seconds read once a second: loading, one pause, loading, done)
        reads = iter([0, 1, 1, 2, 3, 3, 3, 3])
        with mock.patch.object(hidden_desktop, "_cpu_seconds", lambda pid: next(reads)), \
                mock.patch.object(hidden_desktop.time, "sleep") as slept:
            hidden_desktop._settle(1, 60, quiet_for=3)
        self.assertEqual(slept.call_count, 7)
        self.assertGreater(hidden_desktop._cpu_seconds(os.getpid()), 0)

    def test_the_desktop_lasts_until_its_program_is_up(self):
        # A program that writes the desktop it is on, seen as Altium's window
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "out.txt"
            code = f"import hidden_desktop as h; open(r'{out}', 'w').write(h.current())"
            started = hidden_desktop.popen
            with mock.patch.dict(os.environ, PYTHONPATH=SERVER), \
                    mock.patch.object(hidden_desktop, "popen",
                                      lambda cmd, **kw: started([sys.executable, "-c", code], **kw)), \
                    mock.patch.object(hidden_desktop, "_altium_on",
                                      lambda name: [window(1, name)] if out.exists() else []), \
                    mock.patch.object(hidden_desktop, "_settle"):
                self.assertTrue(hidden_desktop.start_altium("X2.EXE", name=DESKTOP, timeout=30))

    def test_this_process_stays_on_the_users(self):
        self.assertFalse(hidden_desktop.is_hidden())
        self.assertIn(hidden_desktop.current(), hidden_desktop.desktops())

    def test_usage(self):
        r = subprocess.run([sys.executable, CLI, "nothing"], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2)
        self.assertIn("run <command...>", r.stdout)


FRAME = (0, 0, 400, 300)
VIEW = (100, 50, 300, 250)
CANVAS = (100, 50, 300, 210)
WINDOW, BAR, DRAWN = (40, 40, 40), (90, 90, 90), (255, 0, 0)


class ScreenshotThereTest(unittest.TestCase):
    """get_screenshot there, Altium's windows and its answers faked: a frame
    of 400 x 300 with a view, whose canvas is black, a toolbar over it."""

    def setUp(self):
        Win = main.screenshot_target.Win
        self.tops = []
        self.title, self.kind, self.state = "[2] A.SchDoc *", "SCH", "Left=100|Right=300|Top=200|Bottom=40"
        self.path = "C:\\p\\A.SchDoc"
        self.rendered = []
        image = Image.new("RGB", (400, 300), WINDOW)
        image.paste((0, 0, 0), CANVAS)
        image.paste(BAR, (180, 55, 220, 65))
        children = lambda hwnd: [  # noqa: E731
            Win(2, "TViewComponent", self.title, VIEW, "TdxTabSheet"),
            Win(3, "SchView", "", CANVAS, "TSCHView_GraphicalForm"),
            Win(4, "TDxpSideBar", "", (180, 55, 220, 65), "TViewComponent"),
            Win(5, "TViewComponent", "Projects", (0, 50, 90, 250), "TXPExtPanel")]

        async def bridge(command, params, **kw):
            self.assertEqual((command, params["path"]), ("focus_document", ""))
            return {"focused_document": self.path, "focused_kind": self.kind, "view_state": self.state}, ""

        async def render_sheet(ctx, path, bbox, dpi):
            self.rendered.append((path, bbox, dpi))
            buf = io.BytesIO()
            Image.new("RGB", (200, 160), DRAWN).save(buf, format="PNG")
            return [json.dumps({}), main.MCPImage(data=buf.getvalue(), format="png")]

        for target, name, value in (
                (hidden_desktop, "is_hidden", lambda: True), (main, "_desktop_denied", lambda: True),
                (main, "_altium_main_window", lambda: (1, "Altium")),
                (main.win32process, "GetWindowThreadProcessId", lambda h: (0, 7)),
                (main.win32gui, "IsWindowEnabled", lambda h: True), (main.win32gui, "IsIconic", lambda h: False),
                (main.win32gui, "IsChild", lambda a, b: False),
                (main, "_win", lambda h: Win(1, "TDocumentForm", "Altium", FRAME)),
                (main, "_visible_children", children), (main, "_altium_top_windows", lambda pid: list(self.tops)),
                (main, "_print_window", lambda h: image.copy()),
                (main, "_bridge_json", bridge), (main, "render_sheet", render_sheet),
                (main.screenshot_target, "save_capture", lambda *a: "saved")):
            patch = mock.patch.object(target, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def shot(self, **args):
        reply = asyncio.run(main.get_screenshot(None, **args))
        if isinstance(reply, str):
            return json.loads(reply), None
        return json.loads(reply[0]), Image.open(io.BytesIO(reply[1].data)).convert("RGB")

    def test_the_canvas_is_drawn_into_the_window(self):
        info, image = self.shot()
        self.assertEqual((info["width"], info["height"], image.size), (400, 300, (400, 300)))
        self.assertEqual([image.getpixel(p) for p in ((50, 20), (110, 60), (299, 209), (200, 60), (200, 230))],
                         [WINDOW, DRAWN, DRAWN, BAR, WINDOW])
        # The area shown, 2000 mil over 200 pixels
        self.assertEqual(self.rendered, [(self.path, [1000, 400, 3000, 2000], 100)])
        self.assertEqual(info["canvas"]["document"], "A.SchDoc")
        self.assertIn("not captured", info["canvas"]["note"])
        self.assertIn("edits not saved", info["canvas"]["note"])
        self.assertEqual((info["captured_document"], info["view_type"]), ("A.SchDoc", "sch"))

    def test_a_document_and_a_region_are_parts_of_it(self):
        info, image = self.shot(target="document")
        self.assertEqual((info["rect"], image.size), (list(VIEW), (200, 200)))
        self.assertEqual((image.getpixel((5, 5)), image.getpixel((5, 190))), (DRAWN, WINDOW))
        info, image = self.shot(target="region:90,40,30,30")
        self.assertEqual((image.getpixel((5, 5)), image.getpixel((15, 15))), (WINDOW, DRAWN))
        info, _ = self.shot(target="region:390,40,30,30")
        self.assertIn("not inside", info["error"])

    def test_nothing_is_drawn_where_no_canvas_is_seen(self):
        for target in ("panel:Projects", "region:0,0,50,50"):
            info, image = self.shot(target=target)
            self.assertTrue(info["success"])
            self.assertNotIn("canvas", info)
        self.assertEqual(self.rendered, [])

    def test_a_canvas_not_drawn_is_said(self):
        for change, why in (({"kind": "SCHLIB"}, "SCHLIB"), ({"state": "Left=x"}, "which area"),
                            ({"path": "C:\\p\\B.SchDoc"}, "B.SchDoc focused")):
            with self.subTest(change), mock.patch.multiple(self, **change):
                info, image = self.shot(target="document")
                self.assertFalse(info["success"])
                self.assertIn(why, info["error"])
                info, image = self.shot()
                self.assertTrue(info["success"])
                self.assertIn(why, info["warnings"][0])
                self.assertIn("black", info["warnings"][0])
                self.assertEqual(image.getpixel((110, 60)), (0, 0, 0))

    def test_what_an_argument_cannot_do_is_said(self):
        self.tops = [main.screenshot_target.Win(9, "TClientBarControl", "Messages", (150, 100, 380, 280))]
        info, _ = self.shot(hide_hud=True)
        self.assertIn("'Messages'", info["warnings"][0])
        self.assertIn("not in the picture", info["warnings"][0])
        self.assertIn("hide_hud", info["warnings"][1])
        info, _ = self.shot(hide_floating_panels=True)
        self.assertEqual(info["hidden_panels"], ["Messages"])
        self.assertNotIn("warnings", info)

    def test_dialogs(self):
        Win = main.screenshot_target.Win
        info, _ = self.shot(target="dialog")
        self.assertEqual(info["error"], "No Altium dialog is open")
        # Over the area it refuses the capture, as on the user's desktop;
        # elsewhere the canvas cannot be read while Altium waits on it
        for rect, said in (((150, 100, 380, 280), "lies over"), ((1000, 0, 1300, 200), "waits on its dialog 'Ask'")):
            self.tops = [Win(9, "TForm", "Ask", rect)]
            with mock.patch.object(main.win32gui, "IsWindowEnabled", lambda h: False):
                info, _ = self.shot(target="document")
            self.assertIn(said, info["error"])
        info, _ = self.shot(target="dialog")
        self.assertEqual((info["window_title"], info["rect"]), ("Ask", [1000, 0, 1300, 200]))


class PrintWindowTest(unittest.TestCase):
    def test_a_window_drawn_at_another_scale_comes_in_its_own_size(self):
        # 100 x 50 on the monitor, drawn by the window as 125 x 63; no border
        asked = []

        def grab(hwnd, width, height, printed=False):
            asked.append((width, height, printed))
            return Image.new("RGB", (width, height), DRAWN)
        with mock.patch.object(main.win32gui, "GetWindowRect", lambda h: (-100, 0, 0, 50)), \
                mock.patch.object(main, "_window_surface_rect", lambda h: (-125, 0, 0, 63)), \
                mock.patch.object(main, "_window_frame", lambda h: None), \
                mock.patch.object(main, "_visible_rect", lambda h: (-100, 0, 0, 50)), \
                mock.patch.object(main, "_grab_window_image", grab):
            image = main._print_window(1)
        self.assertEqual((asked, image.size), ([(125, 63, True)], (100, 50)))


class ServerThereTest(unittest.TestCase):

    def test_no_file_dialog_is_opened_there(self):
        bridge = main.altium_bridge
        with mock.patch.object(bridge.config, "discover_altium", return_value=False), \
                mock.patch.object(bridge.config, "verify_paths") as asked, \
                mock.patch.object(bridge, "_asked_for_paths", False), \
                mock.patch.object(hidden_desktop, "is_hidden", return_value=True):
            problem = asyncio.run(bridge.ensure_paths())
        self.assertIn("Altium Designer was not found", problem)
        asked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
