"""Unit tests for get_schematic_data's answer, the bridge faked: the message
when the script found no component (A67 (g)) and the project named at the
result's top (A142). No Altium.

Run from server/:  python -m unittest tests.test_schematic_data_message -v

What the script reads in Altium (the focused project, its sheets and how many
are open) is checked live in tests/test_live_schematic_data_message.py; here
the result made from what the script reports.
"""
import asyncio
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import main  # noqa: E402


def get(result, designators=("R1",)):
    """The tool's JSON with the bridge answering `result`."""
    async def fake(command, params, timeout=None):
        return {"success": True, "result": result}
    with mock.patch.object(main.altium_bridge, "execute_command", fake):
        return json.loads(asyncio.run(main.get_schematic_data(None, list(designators))))


class NoSchematicDataTest(unittest.TestCase):
    def test_no_sheet_names_the_project_and_what_to_do(self):
        out = get({"project_path": "Free Documents", "schematic_sheets": 0, "sheets_open": 0})
        message = out["error"]
        self.assertTrue(message.startswith("No schematic data found"), message)
        self.assertIn("the focused project is Free Documents, with 0 schematic sheets", message)
        self.assertIn("focus the project, or open one of its sheets", message)

    def test_sheets_with_no_component_say_how_many_were_open(self):
        out = get({"project_path": "C:\\Work\\Top.PrjPcb", "schematic_sheets": 3, "sheets_open": 1})
        self.assertIn("C:\\Work\\Top.PrjPcb, with 3 schematic sheets, 1 of them open, "
                      "and none gave a component", out["error"])
        # The project was focused and its sheets read: no advice to focus it (A132)
        self.assertNotIn("focus the project", out["error"])
        self.assertIn("hold no component", out["error"])

    def test_no_sheet_open_still_advises_focusing(self):
        out = get({"project_path": "P.PrjPcb", "schematic_sheets": 2, "sheets_open": 0})
        self.assertIn("focus the project, or open one of its sheets", out["error"])

    def test_one_sheet_is_not_plural(self):
        out = get({"project_path": "P.PrjPcb", "schematic_sheets": 1, "sheets_open": 0})
        self.assertIn("with 1 schematic sheet, 0 of them open", out["error"])
        self.assertNotIn("1 schematic sheets", out["error"])

    def test_a_script_that_says_nothing_gives_the_bare_message(self):
        for empty in ([], "", None):
            self.assertEqual(get(empty), {"error": "No schematic data found"}, repr(empty))

    def test_an_empty_read_names_the_project_at_the_top(self):
        out = get({"project_path": "P.PrjPcb", "schematic_sheets": 1, "sheets_open": 0})
        self.assertEqual(list(out), ["project_path", "error"])
        self.assertEqual(out["project_path"], "P.PrjPcb")

    def test_components_come_after_the_project_read(self):
        sheet = [{"designator": "R1", "sheet": "A.SchDoc"}, {"designator": "C2", "sheet": "A.SchDoc"}]
        read = {"project_path": "C:\\Work\\A.PrjPcb", "components": sheet}
        for result in (read, json.dumps(read)):
            out = get(result, ("R1", "X9"))
            self.assertEqual(list(out), ["project_path", "components", "missing_designators"])
            self.assertEqual(out["project_path"], read["project_path"])
            self.assertEqual(out["components"], [sheet[0]])
            self.assertEqual(out["missing_designators"], ["X9"])

    def test_no_designator_found_still_names_the_project(self):
        out = get({"project_path": "P.PrjPcb", "components": [{"designator": "R1"}]}, ("X9",))
        self.assertEqual(out, {"project_path": "P.PrjPcb", "components": [], "missing_designators": ["X9"]})


if __name__ == "__main__":
    unittest.main()
