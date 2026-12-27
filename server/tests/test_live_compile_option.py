"""Live test of the tools that compile a project, each the first call after a
project option was changed by the recipe of docs/recipes.md (A62, A188), in a
running Altium Designer.

Altium's project compile keeps its last result until something tells it of a
change, and a changed option does not: with no sheet of the project open
get_erc_violations and get_project_components, and with any open
compare_netlist and preview_eco, went on with the old net names and reported
success.

See tests/live_altium.py for how to run it. The project worked on is a copy of
the "SpiritLevel-SL1" example. Its net labels are taken off, so that nets are
named by nothing but their port, and its power sheet is cleared: a sheet with
nothing on it to announce, as a cover page has. The names to come are read
from the project closed and opened again with the option in its file; what a
tool compiled is read by the netlist recipe's script, which does not compile.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_project,
                               remove_folder, script, tool)
from tests.test_live_project_option_recipe import OPTION, PROJECT, SOURCE, remove_labels
from tests.test_recipes import scripts as recipe_scripts

if LIVE:
    import main
    import netlist_diff
    import win32api

BOARD = Path(PROJECT).with_suffix(".PcbDoc").name
BLANK = "SL_Power.SchDoc"
SNAPSHOT = "optiontest"

# Every document open in Altium with its modified flag, the one in front and
# the focused project
STATE = """var
    I, J : Integer;
    M : IServerModule;
    S : String;
begin
S := '';
for I := 0 to Client.Count - 1 do
begin
    M := Client.ServerModule[I];
    for J := 0 to M.DocumentCount - 1 do
        S := S + M.Documents[J].FileName + ' ' + BoolToStr(M.Documents[J].Modified, True) + #10;
end;
ResultText := S + 'front ' + Client.CurrentView.OwnerDocument.FileName + #10 +
    'focused ' + GetWorkspace.DM_FocusedProject.DM_ProjectFullPath;
end;"""


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SOURCE.exists(), "Altium's examples are not there")
class LiveCompileAfterOptionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="compileoption_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        for source in [*SOURCE.glob("*.SchDoc"), SOURCE / PROJECT, SOURCE / BOARD]:
            shutil.copyfile(source, cls.tmp / source.name)
        cls.sheets = [str(p) for p in sorted(cls.tmp.glob("*.SchDoc"))]
        cls.project = str(cls.tmp / PROJECT)
        cls.snapshot = netlist_diff.snapshot_path(main.EXCHANGE_DIR / "netlists", cls.project, SNAPSHOT)
        cls.addClassCleanup(cls.snapshot.unlink, missing_ok=True)
        open_project(cls.project)
        for sheet in cls.sheets:
            if not sheet.endswith(BLANK):
                remove_labels(sheet)
        script(recipe_scripts()["A52 (2)"].replace("<sheet>", str(cls.tmp / BLANK)))
        # The names each value of the option gives, from a project just opened
        cls.names = {}
        for on in (True, False):
            cls.set_option(on)
            close_all_under(cls.tmp)
            open_project(cls.project)
            tool(main.get_erc_violations(None, project_path=cls.project))
            cls.names[on] = cls.last = cls.compiled()
        cls.renamed = {(cls.names[False][pin], cls.names[True][pin]) for pin in cls.names[True]
                       if cls.names[False][pin] != cls.names[True][pin]}

    @classmethod
    def set_option(cls, on):
        text = recipe_scripts()["A62 (2)"].replace("<project>", cls.project)
        out = script(text.replace("<option>", OPTION).replace("<on>", str(on))).strip()
        if not out.endswith(f"|{on}"):
            raise AssertionError(f"the option was not set: {out}")

    @classmethod
    def compiled(cls):
        """{pin: net} of the last compile, read with no compile of its own."""
        lines = script(recipe_scripts()["A54"].replace("<project>", cls.project)).strip().splitlines()[1:]
        rows = [line.split("|", 3) for line in lines]
        return {f"{designator}-{pin}": net for net, designator, pin, _ in rows}

    def get_erc_violations(self):
        self.assertIn("groups", tool(main.get_erc_violations(None, project_path=self.project)))

    def get_project_components(self):
        self.assertIn("components", tool(main.get_project_components(None, project_path=self.project)))

    def compare_netlist(self):
        reply = tool(main.compare_netlist(None, project_path=self.project, against=SNAPSHOT, save_as=""))
        self.assertGreaterEqual(reply["summary"].get("nets_renamed", 0), 2, reply.get("note"))

    def preview_eco(self):
        self.assertIn("summary", tool(main.preview_eco(None, project_path=self.project)))

    def each_tool_first(self):
        """The option changed from what is compiled now, then the tool."""
        self.assertGreaterEqual(len(self.renamed), 2, "the option renames no two nets of the example")
        before = script(STATE)
        for name in ("get_erc_violations", "get_project_components", "compare_netlist", "preview_eco"):
            with self.subTest(name):
                on = self.last != self.names[True]
                netlist_diff.save(self.snapshot, self.project, self.names[not on], "before")
                self.set_option(on)
                try:
                    getattr(self, name)()
                finally:
                    got = type(self).last = self.compiled()
                self.assertEqual(got.keys(), self.names[on].keys())
                self.assertEqual(sum(got[pin] != self.names[on][pin] for pin in got), 0,
                                 "pins with the net names from before the change")
        self.assertEqual(script(STATE), before, "the calls left the open documents otherwise")

    def open_sheets(self, *sheets):
        script("".join(f"Client.OpenDocument('SCH', '{sheet}');\n" for sheet in sheets) + "ResultText := 'open';")

    # The compile that follows the change also runs on in the background: read
    # too early, the violations were none, some or all of them, or stopped
    # the script (1 call of 20 to 35)
    def test_0_the_violations_are_whole_every_time(self):
        counts = set()
        for _ in range(30):
            reply = tool(main.get_erc_violations(None, project_path=self.project))
            counts.add((reply.get("total"), reply.get("suppressed")))
        self.assertEqual(len(counts), 1, counts)
        self.assertGreater(counts.pop()[0], 0)

    # These run in this order: sheets are opened, none is closed
    def test_1_no_sheet_open(self):
        self.each_tool_first()

    def test_2_only_a_sheet_with_nothing_on_it_open(self):
        self.open_sheets(self.tmp / BLANK)
        self.each_tool_first()

    def test_3_every_sheet_open_and_one_modified(self):
        self.open_sheets(*self.sheets)
        script(f"Obj1 := Client.GetDocumentByPath('{self.sheets[0]}');\nObj1.SetModified(True);\n"
               "ResultText := 'set';")
        self.each_tool_first()


if __name__ == "__main__":
    unittest.main()
