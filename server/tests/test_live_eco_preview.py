"""Live test of preview_eco on a multi-part component whose part that the
board's component is linked to was deleted (A197), in a running Altium
Designer.

A multi-part component is compiled as one, under the unique id of one of its
parts, and the board's component carries that id. With that part deleted the
component was listed both to remove ("not in the schematic") and to add, its
pins not compared. Altium's own Engineering Change Order, read once on such a
copy, keeps it (it asks first to match by designator) and only takes the
deleted part's pins off their nets.

See tests/live_altium.py for how to run it. The project worked on is a copy of
the "SpiritLevel-SL1" example. Which part the board is linked to and which
pins that part has are read from the sheet's file, not from the tool.
"""
import asyncio
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_project,
                               remove_folder, script, tool)
from tests.test_live_project_option_recipe import PROJECT, SOURCE

if LIVE:
    import main
    import win32api
    from schdoc_reader import read_schdoc
    from schematic_check import Sheet

SHEET, PART = "SL_FPGA_Auto_2E.SchDoc", "U1"


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SOURCE.exists(), "Altium's examples are not there")
class LiveEcoPreviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="ecopreview_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        for source in [*SOURCE.glob("*.SchDoc"), SOURCE / PROJECT, (SOURCE / PROJECT).with_suffix(".PcbDoc")]:
            shutil.copyfile(source, cls.tmp / source.name)
        cls.project = str(cls.tmp / PROJECT)
        cls.addClassCleanup(close_all_under, cls.tmp)
        open_project(cls.project)

    def preview(self):
        return tool(main.preview_eco(None, project_path=self.project, max_per_kind=500))

    def linked_part(self, board):
        """The number of the part whose unique id the board's component
        carries, and that part's pins."""
        target, error = asyncio.run(main._bridge_json("get_eco_target", {"pcb_path": board}))
        self.assertFalse(error)
        ids = [c.split("|")[0].split("\\")[-1] for c in target["components"] if c.split("|")[1] == PART]
        records = read_schdoc(self.tmp / SHEET)
        parts = {r["UNIQUEID"]: int(r["CURRENTPARTID"]) for r in records
                 if r.get("RECORD") == "1" and r.get("UNIQUEID") in ids}
        self.assertEqual(len(parts), 1, f"{ids} on the board, in the sheet: {parts}")
        part = parts[ids[0]]
        pins = [p["name"] for c in Sheet(records).components.values()
                if (c["designator"], c["part"]) == (PART, part) for p in c["pins"]]
        return part, pins

    def test_deleted_part_the_board_is_linked_to(self):
        before = self.preview()
        self.assertNotIn("relink_components", before)
        self.assertNotIn("change_pin_nets", before)
        part, pins = self.linked_part(before["pcb_path"])
        script(f"Client.OpenDocument('SCH', '{self.tmp / SHEET}');\nResultText := 'open';")
        reply = tool(main.edit_schematic(None, str(self.tmp / SHEET), [
            {"op": "delete_component", "designator": PART, "part": part}], save=True))
        self.assertTrue(reply.get("success"), reply)
        after = self.preview()
        # As Altium lists it: the component stays, the part's pins leave their nets
        self.assertEqual(after["add_components"], before["add_components"])
        self.assertNotIn("remove_components", after)
        self.assertEqual(after["relink_components"], [PART])
        self.assertEqual(sorted(c["pin"] for c in after["change_pin_nets"]), sorted(f"{PART}-{p}" for p in pins))
        self.assertEqual({c["to"] for c in after["change_pin_nets"]}, {""})


if __name__ == "__main__":
    unittest.main()
