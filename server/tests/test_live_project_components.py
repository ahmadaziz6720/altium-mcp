"""Live test of get_project_components (see live_altium.py for how to run it).

Works on a copy of Altium's SpiritLevel-SL1 example, closed unsaved. Parts
alike in every field returned are one entry, so the designators over all the
pages are read back against the compiled project's own, by script.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, remove_folder, script, tool

if LIVE:
    import win32api

    import main

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")

DESIGNATORS = """var
    Proj : IProject;
    Flat : IDocument;
    I : Integer;
    S : String;
begin
Proj := GetWorkspace.DM_GetProjectFromPath('%s');
Proj.DM_Compile;
Flat := Proj.DM_DocumentFlattened;
S := '';
for I := 0 to Flat.DM_ComponentCount - 1 do
    S := S + Flat.DM_Components(I).DM_PhysicalDesignator + '|';
ResultText := S;
end;"""


@unittest.skipUnless(LIVE, SKIP_REASON)
class ProjectComponentsLiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="components_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        folder = tmp / "SL1"
        shutil.copytree(SL1, folder)
        cls.project = str(next(folder.glob("*.PrjPcb")))

    def pages(self, **arguments):
        entries, offset, first = [], 0, None
        while offset is not None:
            reply = tool(main.get_project_components(None, project_path=self.project, offset=offset,
                                                     limit=10, **arguments))
            self.assertIn("components", reply, reply)
            self.assertEqual(reply["returned"], len(reply["components"]))
            first = first or reply
            entries += reply["components"]
            offset = reply["next_offset"]
        return first, entries

    def test_each_part_once_over_the_pages(self):
        for arguments in ({}, {"parameter_names": ["Comment", "Manufacturer"]}):
            with self.subTest(arguments=arguments):
                reply, entries = self.pages(**arguments)
                expected = [d for d in script(DESIGNATORS % self.project).strip().split("|") if d]
                got = [d for e in entries for d in e.get("designators", [e.get("designator")])]
                self.assertEqual(sorted(got), sorted(expected))
                self.assertEqual((reply["component_count"], reply["matched"]), (len(expected),) * 2)
                self.assertLess(len(entries), len(expected), "no parts alike are one entry")


if __name__ == "__main__":
    unittest.main()
