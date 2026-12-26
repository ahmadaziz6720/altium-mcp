"""Offline tests of the limits refusal (A81), the hung message and
get_server_status's altium_responding (A106). Altium is faked throughout."""
import asyncio
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import main  # noqa: E402


def resources(user_objects=100, private_mb=1000):
    return lambda: {"user_objects": user_objects, "quota": 10000, "private_mb": private_mb, "ram_mb": 8000}


class LimitTest(unittest.TestCase):
    def test_the_memory_limit_lets_only_the_document_list_through(self):
        with mock.patch.object(main, "altium_resources", resources(private_mb=5000)):
            self.assertIsNone(main.altium_limit_problem("list_open_documents"))
            for command in (None, "get_project_info"):
                self.assertIn("list_open_documents still runs", main.altium_limit_problem(command))

    def test_the_handle_limit_refuses_the_document_list_too(self):
        for private_mb in (1000, 5000):
            with mock.patch.object(main, "altium_resources", resources(9500, private_mb)):
                problem = main.altium_limit_problem("list_open_documents")
                self.assertIn("window handles", problem)
                self.assertNotIn("list_open_documents", problem)

    def test_a_bridge_command_is_checked_by_its_name(self):
        # Refused before anything is written or launched
        seen = []
        with mock.patch.object(main, "altium_limit_problem", lambda command=None: seen.append(command) or "no"):
            out = asyncio.run(main.altium_bridge._execute_command_locked("list_open_documents", {}))
        self.assertFalse(out["success"])
        self.assertEqual(seen, ["list_open_documents"])

    def test_a_script_is_refused_over_the_memory_limit(self):
        with mock.patch.object(main, "altium_resources", resources(private_mb=5000)):
            out = json.loads(asyncio.run(main.run_altium_script(None, "ResultText := 'ran';")))
        self.assertFalse(out["success"])
        self.assertIn("list_open_documents", out["error"])


class RespondingTest(unittest.TestCase):
    def status(self, pids, hung):
        def altium_hung():
            self.assertTrue(pids, "Altium's windows were read with no Altium running")
            return hung
        with mock.patch.object(main.altium_bridge.config, "discover_altium", return_value=False), \
                mock.patch.object(main, "_resident_status", return_value={}), \
                mock.patch.object(main.win_processes, "pids_by_name", return_value=pids), \
                mock.patch.object(main.sandbox, "altium_hung", altium_hung):
            return json.loads(asyncio.run(main.get_server_status(None)))["altium_responding"]

    def test_true_false_or_null(self):
        self.assertIs(self.status([4], False), True)
        self.assertIs(self.status([4], True), False)
        self.assertIsNone(self.status([], False))

    def test_the_hung_message_names_a_start_up(self):
        self.assertIn("still starting", main.ALTIUM_HUNG_ERROR)
        self.assertIn("call again", main.ALTIUM_HUNG_ERROR)


if __name__ == "__main__":
    unittest.main()
