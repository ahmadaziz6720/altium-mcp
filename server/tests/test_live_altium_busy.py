"""Live tests: what a session can still learn of an Altium it cannot use.

Over the memory limit, list_open_documents still says what is unsaved while
every other call is refused (A81). While a script holds Altium,
get_server_status says it is not responding (A106).

With Altium Designer open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_altium_busy -v

The project is a copy of the SpiritLevel-SL1 example (skipped when it is not
there), closed unsaved at the end. The unsaved flags are read through Altium
by a script of the test's before the limit is lowered.
"""
import asyncio
import json
import shutil
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under,
                               modified, open_board, open_project, script, tool)

if LIVE:
    import main
    import sandbox

EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
BOARD = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"


@unittest.skipUnless(LIVE, SKIP_REASON)
class UnsavedReadOverMemoryLimitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (EXAMPLE / BOARD).is_file():
            raise unittest.SkipTest(f"{EXAMPLE / BOARD} not found")
        check_scripts_are_this_checkouts()
        cls.dir = Path(tempfile.mkdtemp(prefix="a81_"))
        shutil.copytree(EXAMPLE, cls.dir / "p")
        cls.project = str(next((cls.dir / "p").glob("*.PrjPcb")))
        cls.board = str(cls.dir / "p" / BOARD)
        cls.addClassCleanup(shutil.rmtree, cls.dir, True)
        cls.addClassCleanup(close_all_under, cls.dir.name)
        open_project(cls.project)
        open_board(cls.board)

    def mark(self, path, unsaved):
        script(f"Obj1 := Client.GetDocumentByPath('{path}');\n"
               f"Obj1.SetModified({unsaved});\nResultText := 'ok';")
        self.assertEqual(modified(path), unsaved)

    def listed(self):
        out = tool(main.list_open_documents(None))
        self.assertIn("documents", out, out)
        return {Path(d["path"]).name: d["modified"] for d in out["documents"]
                if self.dir.name.lower() in d["path"].lower()}

    def test_list_gives_each_flag_over_the_memory_limit(self):
        self.mark(self.board, True)
        self.mark(self.project, False)
        with mock.patch.object(main, "MEMORY_SHARE_LIMIT", 0.0):
            first = self.listed()
        self.mark(self.board, False)
        self.mark(self.project, True)
        with mock.patch.object(main, "MEMORY_SHARE_LIMIT", 0.0):
            second = self.listed()
        project = Path(self.project).name
        self.assertEqual((first[BOARD], first[project]), (True, False))
        self.assertEqual((second[BOARD], second[project]), (False, True))

    def test_other_calls_are_refused_and_name_the_list(self):
        with mock.patch.object(main, "MEMORY_SHARE_LIMIT", 0.0):
            run = tool(main.run_altium_script(None, "ResultText := 'ran';", 30))
            info = tool(main.get_project_info(None))
        for out in (run, info):
            self.assertFalse(out.get("success", False), out)
            self.assertIn("memory", out["error"])
            self.assertIn("list_open_documents", out["error"])

    def test_the_handle_limit_refuses_the_list_too(self):
        with mock.patch.object(main, "USER_OBJECT_RESERVE", 10 ** 9):
            out = tool(main.list_open_documents(None))
        self.assertFalse(out["success"], out)
        self.assertIn("window handles", out["error"])
        self.assertNotIn("list_open_documents still", out["error"])


@unittest.skipUnless(LIVE, SKIP_REASON)
class StatusWhileHeldTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def test_status_says_whether_altium_responds(self):
        async def run():
            held = asyncio.create_task(main.run_altium_script(
                None, "Sleep(20000);\nResultText := 'slept';", 60))
            end = time.monotonic() + 30
            while not await asyncio.to_thread(sandbox.altium_hung):
                self.assertLess(time.monotonic(), end, "the script never held Altium")
                self.assertFalse(held.done(), "the script ended before Altium read as hung")
                await asyncio.sleep(0.5)
            start = time.monotonic()
            during = json.loads(await main.get_server_status(None))
            took = time.monotonic() - start
            return during, took, json.loads(await held), json.loads(await main.get_server_status(None))

        during, took, result, after = asyncio.run(run())
        self.assertTrue(result["success"], result)
        self.assertIs(during["altium_responding"], False, during)
        self.assertLess(took, 3, "get_server_status waited on Altium")
        self.assertIs(after["altium_responding"], True, after)
