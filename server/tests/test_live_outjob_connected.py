"""Live test of which outputs an OutJob's container runs (A91), in a running
Altium Designer.

It drives Altium, so it is not in the offline set CI runs. With Altium open:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_outjob_connected -v      (from server/)

On a copy of the SpiritLevel-SL1 example project Altium installs, in a
temporary folder, closed unsaved: an OutJob from write_outjob's JLCPCB
preset (Gerber, NC Drill, BOM, pick and place in one container), its file
edited by hand, closed in Altium and run by run_output_jobs. The outputs the
run wrote, read from the output folder, must be the ones get_outjob_settings
reads as connected to the container. Altium (AD25) reads an output's place
in a container from OutputEnabledN_OutputMediumM, and from OutputEnabledN
when the file has no such line: an output whose line was removed still runs
while its OutputEnabledN is 1.
"""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import win32api

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under,
                               open_project, tool)

if LIVE:
    import main  # noqa: E402

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
PROJECT = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PrjPcb"


def written(folder):
    """The output types whose files the run wrote into folder."""
    if not folder.is_dir():
        return set()
    names = [p.name for p in folder.iterdir() if p.is_file()]
    found = set()
    if any(n.upper().endswith(".GTL") for n in names):
        found.add("Gerber")
    if any("Holes" in n and n.upper().endswith(".TXT") for n in names):
        found.add("NC Drill")
    if any(n.startswith("Bill of Materials") for n in names):
        found.add("BOM_PartType")
    if any(n.startswith("Pick Place") for n in names):
        found.add("Pick Place")
    return found


def set_key(text, key, value):
    """Key=value in place; value None removes the line."""
    pat = re.compile(rf"^{re.escape(key)}=.*\r?\n", re.M)
    new, n = pat.subn("" if value is None else f"{key}={value}\r\n", text)
    assert n == 1, (key, n)
    return new


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SL1.exists(), f"Altium's example project is not at {SL1}")
class LiveOutJobConnectedTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="outjob_connected_")))
        cls.tmp = tmp
        cls.folder = tmp / "SL1"
        shutil.copytree(SL1, cls.folder)
        cls.project = str(cls.folder / PROJECT)
        opened = open_project(cls.project)
        assert opened.lower() == cls.project.lower(), opened
        cls.outjob = str(cls.folder / "JLCPCB.OutJob")
        out = tool(main.write_outjob(None, cls.outjob, preset="fab_jlcpcb"))
        assert out.get("success"), out
        cls.container = out["container"]
        added = tool(main.add_project_document(None, cls.project, cls.outjob))
        assert added.get("success"), added
        cls.original = Path(cls.outjob).read_bytes().decode("latin-1")
        cls.n = int(re.search(r"^OutputType(\d+)=Gerber\r?$", cls.original, re.M).group(1))
        cls.out_dir = cls.folder / "JLCPCB"

    @classmethod
    def tearDownClass(cls):
        try:
            close_all_under(str(cls.folder))
        finally:
            shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_edited(self, medium_line, flag, operations=()):
        """The OutJob with the Gerber output's OutputEnabledN_OutputMedium1
        line set to medium_line (None: removed) and OutputEnabledN to flag,
        then the operations by edit_outjob, closed in Altium and run. Returns
        (what get_outjob_settings reads connected, what the run wrote)."""
        close(self.outjob)
        text = set_key(self.original, f"OutputEnabled{self.n}_OutputMedium1", medium_line)
        text = set_key(text, f"OutputEnabled{self.n}", flag)
        Path(self.outjob).write_bytes(text.encode("latin-1"))
        if operations:
            e = tool(main.edit_outjob(None, self.outjob, list(operations)))
            self.assertTrue(e.get("success"), e)
            close(self.outjob)
        s = tool(main.get_outjob_settings(None, self.outjob))
        read = {o["type"] for o in s["outputs"] if self.container in o["connected_containers"]}
        shutil.rmtree(self.out_dir, ignore_errors=True)
        run = tool(main.run_output_jobs(None, [self.container], self.outjob))
        self.assertTrue(run.get("success"), run)
        return read, written(self.out_dir)

    def test_medium_line_removed_flag_on_runs_and_reads_connected(self):
        read, made = self.run_edited(None, "1")
        self.assertIn("Gerber", made, "Altium runs an output with no medium line while OutputEnabledN is 1")
        self.assertEqual(read, made, "get_outjob_settings reads connected what the run wrote")

    def test_medium_line_removed_flag_off_does_not_run(self):
        read, made = self.run_edited(None, "0")
        self.assertNotIn("Gerber", made)
        self.assertEqual(read, made)

    def test_medium_line_wins_over_the_flag(self):
        read, made = self.run_edited("1", "0")
        self.assertIn("Gerber", made, "OutputEnabledN 0 does not stop an output its medium line places")
        self.assertEqual(read, made)

    def test_edit_outjob_takes_out_an_output_with_no_medium_line(self):
        read, made = self.run_edited(None, "1", [
            {"op": "set_output", "output": self.n, "containers": {self.container: False}}])
        self.assertNotIn("Gerber", made, "edit_outjob took the Gerber output out of the container")
        self.assertEqual(read, made)


if __name__ == "__main__":
    unittest.main()
