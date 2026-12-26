"""Live test of what a schematic call leaves in front, selected and open, in a
running Altium Designer (A61): edit_schematic and build_schematic show the
document again that was in front when the call began, also where the call
failed, and leave no part they moved selected; get_schematic_data and
get_schematic_pins close again the sheets they opened themselves, and only
those: a sheet open with an unsaved change before the call keeps it.

What is in front, the open documents with their modified flags, the selection
and a part's place are read through Altium by script, before and after each
call. See tests/live_altium.py for how to run it. The projects are made of
copies of the "SpiritLevel-SL1" example's files (skipped when they are not
there) in a temporary folder, all closed unsaved at the end.
"""
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_board,
                               open_project, script, tool)
from tests.test_live_build_focus import drop_unsaved
from tests.test_live_schematic_data_message import close_project, front_document, show_again

if LIVE:
    import main
    import win32api

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
SCHLIB = SL1 / "Libraries" / "SpiritLevel_2E.SchLib"
BOARD = SL1 / "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"
# Three sheets, a designator on each
CONFIG, LCD, POWER = (SL1 / n for n in ("SL_Config_2E.SchDoc", "SL_LCD_SW_LED_2E.SchDoc", "SL_Power.SchDoc"))
ON_CONFIG, ON_LCD, ON_POWER = "R4", "R1", "R13"
HAVE = all(p.exists() for p in (SCHLIB, BOARD, CONFIG, LCD, POWER))
MISSING = "NO_SUCH_SYMBOL_A61"


def state():
    """(the document in front, the focused project, {open document: modified}),
    read by script, names in lower case; the bridge's own scripts left out."""
    out = script("""var
  I, J : Integer;
  M : IServerModule;
  D : IServerDocument;
  S : String;
begin
S := '';
if Client.CurrentView <> nil then S := Client.CurrentView.OwnerDocument.FileName;
S := S + '|' + GetWorkspace.DM_FocusedProject.DM_ProjectFullPath;
for I := 0 to Client.Count - 1 do
begin
  M := Client.ServerModule[I];
  for J := 0 to M.DocumentCount - 1 do
  begin
    D := M.Documents[J];
    S := S + '|' + D.FileName + '?' + BoolToStr(D.Modified, True);
  end;
end;
ResultText := S;
end;""").strip().lower().split("|")
    documents = dict(d.rsplit("?", 1) for d in out[2:])
    return out[0], out[1], {n: m == "true" for n, m in documents.items() if "altium_mcp" not in n}


def show(path, kind="SCH"):
    script(f"Obj1 := Client.OpenDocument('{kind}', '{path}');\nClient.ShowDocument(Obj1);\nResultText := 'shown';")


def selected(sheet):
    """The designators of the parts selected on an open sheet."""
    out = script(f"""var
  D : ISch_Document;
  I : ISch_Iterator;
  C : ISch_Component;
  S : String;
begin
D := SchServer.GetSchDocumentByPath('{sheet}');
S := '';
I := D.SchIterator_Create;
I.AddFilter_ObjectSet(MkSet(eSchComponent));
C := I.FirstSchObject;
while C <> nil do
begin
  if BoolToStr(C.Selection, True) = 'True' then S := S + C.Designator.Text + '|';
  C := I.NextSchObject;
end;
D.SchIterator_Destroy(I);
ResultText := S;
end;""").strip()
    return [s for s in out.split("|") if s]


def place(sheet, designator, dx=0, select=False):
    """A part's place on an open sheet in mils, moved dx mils first by the
    script as a user's unsaved edit when dx is not 0, or selected."""
    out = script(f"""var
  D : ISch_Document;
  I : ISch_Iterator;
  C : ISch_Component;
  S : String;
begin
D := SchServer.GetSchDocumentByPath('{sheet}');
S := '';
I := D.SchIterator_Create;
I.AddFilter_ObjectSet(MkSet(eSchComponent));
C := I.FirstSchObject;
while C <> nil do
begin
  if C.Designator.Text = '{designator}' then
  begin
    if {dx} <> 0 then C.MoveByXY(MilsToCoord({dx}), 0);
    if {select} then C.Selection := True;
    S := FloatToStr(CoordToMils(C.Location.X)) + '|' + FloatToStr(CoordToMils(C.Location.Y));
  end;
  C := I.NextSchObject;
end;
D.SchIterator_Destroy(I);
if {dx} <> 0 then
begin
  Obj1 := Client.GetDocumentByPath('{sheet}');
  Obj1.SetModified(True);
end;
ResultText := S;
end;""").strip()
    return [round(float(v), 2) for v in out.split("|")]


class FrontDocumentCase(unittest.TestCase):
    """Two projects: Work, the sheets the calls are about and a board, and
    Other, whose board is in front when a call begins."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="front_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        # Cleanups run last first: documents, then projects, then the front
        cls.addClassCleanup(show_again, front_document())
        cls.lib = cls.tmp / "Parts.SchLib"
        shutil.copyfile(SCHLIB, cls.lib)
        cls.work = cls.project("Work", [CONFIG, LCD, POWER, BOARD])
        cls.other = cls.project("Other", [BOARD])
        cls.config, cls.lcd, cls.power, cls.work_board = (
            str(cls.tmp / "Work" / p.name) for p in (CONFIG, LCD, POWER, BOARD))
        cls.board = str(cls.tmp / "Other" / BOARD.name)
        cls.addClassCleanup(close_all_under, str(cls.tmp))

    @classmethod
    def project(cls, name, documents):
        folder = cls.tmp / name
        folder.mkdir()
        for source in documents:
            shutil.copyfile(source, folder / source.name)
        path = folder / f"{name}.PrjPcb"
        path.write_text("[Design]\r\nVersion=1.0\r\n\r\n" + "".join(
            f"[Document{n}]\r\nDocumentPath={p.name}\r\n\r\n" for n, p in enumerate(documents, start=1)),
            encoding="latin-1", newline="")
        cls.addClassCleanup(close_project, str(path))
        open_project(str(path))
        return str(path)

    def setUp(self):
        for path in (self.config, self.lcd, self.power, self.lib):
            close_all_under(str(path))

    def board_in_front(self, board=None, project=None):
        open_board(board or self.board)
        before = state()
        self.assertEqual(before[:2], ((board or self.board).lower(), (project or self.other).lower()),
                         "the board is not in front")
        return before


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(HAVE, "Altium's example files are not there")
class LiveEditFrontTest(FrontDocumentCase):
    def edit(self, **op):
        return tool(main.edit_schematic(None, self.config, [op]))

    def place_part(self, symbol="RES"):
        return self.edit(op="place_component", library=str(self.lib), symbol=symbol, designator="R901",
                         x=1000, y=1000)

    def test_a_part_from_an_open_library_leaves_the_sheet_in_front(self):
        show(self.lib, "SCHLIB")
        show(self.config)
        before = state()
        out = self.place_part()
        self.assertEqual(out.get("applied"), 1, out)
        after = state()
        self.assertEqual(after[:2], before[:2], "the document in front, or the focused project, changed")
        self.assertEqual(sorted(after[2]), sorted(before[2]), "the open documents changed")

    def test_a_part_from_a_closed_library_with_another_board_in_front(self):
        # The sheet is closed too: the call opens it, and leaves it open with
        # its unsaved edit, but not in front
        before = self.board_in_front()
        out = self.place_part()
        self.assertEqual(out.get("applied"), 1, out)
        after = state()
        self.assertEqual(after[:2], before[:2], "the document in front, or the focused project, changed")
        self.assertEqual({n: m for n, m in after[2].items() if n not in before[2]}, {self.config.lower(): True},
                         "the documents the call left open are not the edited sheet alone")

    def test_a_failed_operation_leaves_the_sheet_in_front(self):
        show(self.lib, "SCHLIB")
        show(self.config)
        before = state()
        out = self.place_part(symbol=MISSING)
        self.assertFalse(out.get("success"), out)
        self.assertEqual(state(), before)

    def test_a_moved_part_is_not_left_selected(self):
        # Selected before the call: a move alone selects nothing. Another part's
        # selection is the user's and stays
        show(self.config)
        x, y = place(self.config, ON_CONFIG, select=True)
        place(self.config, "R5", select=True)
        self.assertEqual(sorted(selected(self.config)), ["R4", "R5"], "the fixture did not select the parts")
        out = self.edit(op="move_component", designator=ON_CONFIG, x=x + 100, y=y)
        self.assertEqual(out.get("applied"), 1, out)
        self.assertEqual(place(self.config, ON_CONFIG), [x + 100, y], "the part did not move")
        self.assertEqual(selected(self.config), ["R5"], "the moved part is left selected")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(HAVE, "Altium's example files are not there")
class LiveBuildFrontTest(FrontDocumentCase):
    def build(self, symbol="RES", **args):
        out = tool(main.build_schematic(None, [{"designator": "R1", "symbol_library": str(self.lib),
                                                "symbol": symbol, "x": 1000, "y": 1000}], **args))
        # A failure's details are JSON inside its error text
        name = re.search(r'"sheet": *"([^"\\/]+)"', json.dumps(out).replace('\\"', '"'))
        if name:
            self.addCleanup(drop_unsaved, name.group(1))
        return out

    def test_a_build_leaves_another_projects_board_in_front(self):
        show(self.lib, "SCHLIB")
        before = self.board_in_front()
        out = self.build()
        self.assertTrue(out.get("success"), out)
        self.assertEqual(state()[:2], before[:2], "the document in front, or the focused project, changed")

    def test_a_build_into_a_project_leaves_the_board_in_front(self):
        before = self.board_in_front()
        built = str(self.tmp / "Work" / "Built.SchDoc")
        out = self.build(project_path=self.work, sheet_path=built)
        self.assertTrue(out.get("success"), out)
        after = state()
        self.assertEqual(after[:2], before[:2], "the document in front, or the focused project, changed")
        self.assertIn(built.lower(), after[2], "the built sheet is not open")

    def test_a_failed_build_leaves_the_board_in_front(self):
        before = self.board_in_front()
        out = self.build(symbol=MISSING)
        self.assertFalse(out.get("success"), out)
        self.assertEqual(state()[:2], before[:2], "the document in front, or the focused project, changed")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(HAVE, "Altium's example files are not there")
class LiveReadFrontTest(FrontDocumentCase):
    def test_the_data_read_closes_its_sheet_and_keeps_an_unsaved_change(self):
        # One sheet open with a change never saved, one open and in front,
        # one closed
        show(self.config)
        moved = place(self.config, ON_CONFIG, dx=300)
        show(self.lcd)
        before = state()
        self.assertEqual([before[2].get(p.lower()) for p in (self.config, self.lcd, self.power)],
                         [True, False, None], "the fixture's sheets are not as meant")
        out = tool(main.get_schematic_data(None, [ON_CONFIG, ON_LCD, ON_POWER]))
        self.assertEqual({c["designator"]: Path(c["sheet"]).name for c in out.get("components", [])},
                         {ON_CONFIG: CONFIG.name, ON_LCD: LCD.name, ON_POWER: POWER.name}, out)
        after = state()
        self.assertEqual(place(self.config, ON_CONFIG), moved, "the unsaved change is lost")
        self.assertEqual(after, before, "the read left the open documents, or the one in front, changed")

    def test_the_data_read_with_every_sheet_closed(self):
        # No sheet is current: the call opens one to focus it before it reads
        before = self.board_in_front(self.work_board, self.work)
        out = tool(main.get_schematic_data(None, [ON_POWER]))
        self.assertEqual([c["designator"] for c in out.get("components", [])], [ON_POWER], out)
        self.assertEqual(state(), before, "the read left the open documents, or the one in front, changed")

    def test_the_pin_read_closes_its_sheet(self):
        before = self.board_in_front()
        out = tool(main.get_schematic_pins(None, self.power, [ON_POWER]))
        self.assertEqual(out.get("count"), 2, out)
        self.assertEqual(state(), before, "the read left the open documents, or the one in front, changed")

    def test_the_pin_read_keeps_an_open_sheet_and_its_unsaved_change(self):
        show(self.config)
        moved = place(self.config, ON_CONFIG, dx=300)
        before = self.board_in_front()
        self.assertIs(before[2].get(self.config.lower()), True)
        out = tool(main.get_schematic_pins(None, self.config, [ON_CONFIG]))
        self.assertEqual(out.get("count"), 2, out)
        self.assertEqual(state(), before, "the read left the open documents, or the one in front, changed")
        self.assertEqual(place(self.config, ON_CONFIG), moved, "the unsaved change is lost")


# Only its subclasses are tests
del FrontDocumentCase


if __name__ == "__main__":
    unittest.main()
