"""Live test of the netlist recipe of docs/recipes.md (A54): the script, read
out of the file and filled in, lists every pin of a compiled project with its
net, designator, number and name, in a running Altium Designer.

See tests/live_altium.py for how to run it. The project worked on is a copy of
the "Mini PC" example's WiFi board, which holds two multi-part components; a
second copy is opened after it, and the focused project is not the one read. What the script gave is held against compare_netlist's snapshot (nets)
and get_schematic_pins (names, parts).
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, open_project, remove_folder,
                               script, tool)
from tests.test_recipes import scripts as recipe_scripts

if LIVE:
    import main
    import netlist_diff
    import win32api

SOURCE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi")
FILES = ("WiFi_miniPCIe.PrjPcb", "Connector_WiFi.SchDoc", "WiFi.PcbDoc")
MULTIPART = ("U2", "Y1")


def recipe(project):
    return script(recipe_scripts()["A54"].replace("<project>", project)).strip()


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SOURCE.exists(), "Altium's examples are not there")
class LiveNetlistRecipeTest(unittest.TestCase):
    """The tests run in order: the first needs the project not yet open."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="netrecipe_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        for folder in ("read", "front"):
            (cls.tmp / folder).mkdir()
            for name in FILES:
                shutil.copyfile(SOURCE / name, cls.tmp / folder / name)
        cls.project = str(cls.tmp / "read" / FILES[0])
        cls.sheet = str(cls.tmp / "read" / FILES[1])

    def test_1_a_project_not_open_is_said_so(self):
        self.assertEqual(recipe(self.project), "NOT OPEN")

    def test_2_the_lines_are_the_compiled_netlist_with_the_pin_names(self):
        compiled = tool(main.get_erc_violations(None, project_path=self.project))
        self.assertEqual(compiled["project_path"], self.project)
        front = str(self.tmp / "front" / FILES[0])
        open_project(front)
        self.assertNotEqual(script("ResultText := GetWorkspace.DM_FocusedProject.DM_ProjectFullPath;").strip(),
                            self.project)

        head, *lines = recipe(self.project).splitlines()
        rows = [line.split("|", 3) for line in lines]
        nets = {f"{des}-{pin}": net for net, des, pin, _ in rows}
        names = {f"{des}-{pin}": name for _, des, pin, name in rows}
        self.assertEqual(head, f"pins {len(rows)}")
        self.assertEqual(len(nets), len(rows), "a pin listed twice")

        # compare_netlist compiles and saves its own reading of the project
        snapshot = netlist_diff.snapshot_path(main.EXCHANGE_DIR / "netlists", self.project, "a54recipe")
        self.addCleanup(snapshot.unlink, missing_ok=True)
        reply = tool(main.compare_netlist(None, project_path=self.project, against="", save_as="a54recipe"))
        saved = netlist_diff.load(snapshot, reply["project_path"])["pins"]
        # '?' is Altium's name for no net, which the snapshot keeps as ""
        nets = {pin: netlist_diff.net_name(net) for pin, net in nets.items()}
        self.assertEqual(nets, saved)
        self.assertEqual(len({n for n in nets.values() if n}), reply["nets"])

        sheet = tool(main.get_schematic_pins(None, self.sheet))["pins"]
        self.assertEqual(names, {f"{p['designator']}-{p['pin']}": p["name"] for p in sheet})
        for designator in MULTIPART:
            self.assertEqual({p["part"] for p in sheet if p["designator"] == designator}, {1, 2}, designator)


if __name__ == "__main__":
    unittest.main()
