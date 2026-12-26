"""Live test: run_altium_script snapshots a document whose path the script
joins from parts, and rollback_altium_script restores it (A145).

With Altium Designer open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_snapshot_paths -v

The sheet is a copy of an Altium example's, closed unsaved; what the script
and the rollback did is read from the file's hash.
"""
import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, remove_folder, tool

if LIVE:
    import main
    import win32api

SHEET = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\Connector_WiFi.SchDoc")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@unittest.skipUnless(LIVE, SKIP_REASON)
class JoinedPathSnapshotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        if not SHEET.is_file():
            raise unittest.SkipTest(f"no example sheet: {SHEET}")

    def test_joined_path_is_snapshotted_and_rolled_back(self):
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="joined_path_live_")))
        self.addCleanup(remove_folder, tmp)
        sheet = tmp / "Sheet.SchDoc"
        shutil.copy2(SHEET, sheet)
        before = digest(sheet)
        out = tool(main.run_altium_script(None, f"""var
    P : String;
    Doc, L : IDispatch;
P := '{tmp}\\';
Doc := OpenSchDoc(P + 'Sheet.SchDoc');
L := SchServer.SchObjectFactory(eLabel, eCreate_Default);
L.Location := Point(MilsToCoord(100), MilsToCoord(100));
L.Text := 'A145';
SchServer.ProcessControl.PreProcess(Doc, '');
Doc.RegisterSchObjectInContainer(L);
SchServer.ProcessControl.PostProcess(Doc, '');
SaveDoc(P + 'Sheet' + '.SchDoc');
ResultText := 'saved';""", 120))
        self.assertTrue(out.get("success"), out)
        self.assertNotEqual(digest(sheet), before, "the script did not change the sheet")
        self.assertEqual(out["snapshot"]["files"], [str(sheet)], out["snapshot"])
        back = tool(main.rollback_altium_script(None, out["snapshot"]["run_id"]))
        self.assertTrue(back.get("success"), back)
        self.assertEqual(digest(sheet), before)


if __name__ == "__main__":
    unittest.main()
