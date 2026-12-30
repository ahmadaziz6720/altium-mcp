"""Unit tests for hidden_desktop.py (no Altium needed). A few make a real
Windows desktop and start a small Python there.

Run from server/:  python -m unittest tests.test_hidden_desktop -v
"""
import asyncio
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


class ServerThereTest(unittest.TestCase):
    def test_a_screenshot_says_why_there_is_none(self):
        with mock.patch.object(main, "_desktop_denied", return_value=True), \
                mock.patch.object(hidden_desktop, "is_hidden", return_value=True):
            reply = json.loads(asyncio.run(main.get_screenshot(None)))
        self.assertFalse(reply["success"])
        self.assertIn("hidden desktop", reply["error"])
        self.assertIn("render_pcb", reply["error"])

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
