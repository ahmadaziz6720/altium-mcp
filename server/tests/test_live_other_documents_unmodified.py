"""Live test that adding, changing or removing an object on one board leaves
every other open PCB document and footprint library unmodified (A147), in a
running Altium Designer.

PCBServer.SendMessageToRobots with PCBM_BoardRegisteration, sent for an object
added to a board, also marks the PCB document or library in front modified,
and with none in front (a schematic is) every open one: a "save all", or a
save question answered Yes, then rewrites files nobody edited. The recipes of
docs/recipes.md took their board by its path and left another document in
front. The server's own scripts send the same notice, but each tool brings its
board in front first; the tests here hold them to it.

See tests/live_altium.py for how to run it. The board worked on is a copy of
the "SpiritLevel-SL1" example's; the witnesses are a copy of the small WiFi
board of the "Mini PC" example and of a library of "Harness Demo MB". Each
call starts with the three marked unmodified and a schematic in front, the
worst case, and their flags are read after it.

With the fault in place a call marks every open board and library, so the
class is skipped while one is open that is not its own: close them first.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool

if LIVE:
    import main
    import win32api
    from tests.test_live_footprint_body_placement import MODEL, embedded_step
    from tests.test_recipes import scripts as recipe_scripts

EXAMPLES = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples")
SL1 = EXAMPLES / "SpiritLevel-SL1" / "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"
WIFI = EXAMPLES / "Mini PC" / "Mini PC - WiFi" / "WiFi.PcbDoc"
LIB = EXAMPLES / "Harness Demo MB" / "Libs" / "PCB2.PcbLib"
SHEET = EXAMPLES / "SpiritLevel-SL1" / "SL_Config_2E.SchDoc"

EACH_DOCUMENT = """var
    I, J : Integer;
    M : IServerModule;
    D : IServerDocument;
    S : String;
begin
S := '';
for I := 0 to Client.Count - 1 do
begin
  M := Client.ServerModule[I];
  for J := 0 to M.DocumentCount - 1 do
  begin
    D := M.Documents[J];
    if (UpperCase(D.Kind) = 'PCB') or (UpperCase(D.Kind) = 'PCBLIB') then
    begin
      @DO@
    end;
  end;
end;
ResultText := S;
end;"""


def pcb_documents():
    """{path: modified} of every open PCB document and footprint library."""
    out = script(EACH_DOCUMENT.replace("@DO@", "S := S + BoolToStr(D.Modified, True) + '|' + D.FileName + #13#10;"))
    return {path: flag == "True" for flag, path in (line.split("|", 1) for line in out.splitlines() if "|" in line)}


def start(folder, sheet):
    """The folder's documents marked unmodified, and the sheet in front."""
    script(EACH_DOCUMENT.replace(
        "@DO@", f"if Pos(UpperCase('{folder}'), UpperCase(D.FileName)) > 0 then D.SetModified(False);").replace(
        "ResultText := S;", f"Client.ShowDocument(Client.GetDocumentByPath('{sheet}'));\nResultText := S;"))


def square(x, y, size=100):
    return [[x, y], [x + size, y], [x + size, y + size], [x, y + size]]


def count(board, kind):
    """How many objects of a kind (a PCB object constant) the board holds."""
    return int(script(f"""var
    B : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    N : Integer;
begin
B := PCBServer.GetPCBBoardByPath('{board}');
N := 0;
It := B.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet({kind}));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
  N := N + 1;
  P := It.NextPCBObject;
end;
B.BoardIterator_Destroy(It);
ResultText := IntToStr(N);
end;"""))


def recipe_arc(board):
    """The centre, in mils from the board's origin, of the board's 2.5 mil arc."""
    out = script(f"""var
    B : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Arc;
begin
B := PCBServer.GetPCBBoardByPath('{board}');
It := B.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eArcObject));
It.AddFilter_LayerSet(MkSet(eTopOverlay));
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
  if P.Radius = MilsToCoord(2.5) then
    ResultText := IntToStr(P.XCenter - B.XOrigin) + '|' + IntToStr(P.YCenter - B.YOrigin);
  P := It.NextPCBObject;
end;
B.BoardIterator_Destroy(It);
end;""")
    return tuple(int(v) / 10000 for v in out.strip().split("|"))


def run_process(board, process):
    """Run a PCB editor process (PCB:Undo, PCB:Redo) on the board, in front."""
    script(f"Client.ShowDocument(Client.GetDocumentByPath('{board}'));\n"
           f"ResetParameters;\nRunProcess('{process}');\nResultText := 'ran';")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(all(p.exists() for p in (SL1, WIFI, LIB, SHEET)), "Altium's examples are not there")
class LiveOtherDocumentsUnmodifiedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        others = sorted(pcb_documents())
        if others:
            raise unittest.SkipTest("the fault under test marks every open board and library modified; "
                                    f"close these first: {others}")
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="others_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        cls.board = str(cls.tmp / "Worked.PcbDoc")
        cls.witnesses = [str(cls.tmp / "Witness.PcbDoc"), str(cls.tmp / "Witness.PcbLib")]
        cls.sheet = str(cls.tmp / "Front.SchDoc")
        for source, copy, kind in ((WIFI, cls.witnesses[0], "PCB"), (LIB, cls.witnesses[1], "PCBLIB"),
                                   (SL1, cls.board, "PCB"), (SHEET, cls.sheet, "SCH")):
            shutil.copyfile(source, copy)
            script(f"Client.ShowDocument(Client.OpenDocument('{kind}', '{copy}'));\nResultText := 'open';")
        assert set(pcb_documents()) == {*cls.witnesses, cls.board}, pcb_documents()

    def setUp(self):
        self.start()

    def start(self):
        start(self.tmp, self.sheet)

    def only_the_board_is_modified(self, worked=None):
        self.assertEqual([p for p, flag in pcb_documents().items() if flag], [worked or self.board],
                         "the documents marked modified are not the one worked on alone")

    def check(self, coro):
        out = tool(coro)
        self.assertTrue(out.get("success"), out)
        self.only_the_board_is_modified()
        return out

    # The server's tools

    def test_place_vias(self):
        self.check(main.place_vias(None, [[-1000, -1000]], 24, 12, board_path=self.board))

    def test_place_copper_each_kind(self):
        top = {"net": "", "layer": "Top Layer"}
        for kind, entry in {
            "tracks": {**top, "width": 10, "start": [-2000, 0], "end": [-1900, 0]},
            "arcs": {**top, "width": 10, "center": [-2000, 200], "radius": 50, "start_angle": 0, "end_angle": 90},
            "vias": {"net": "", "x": -2000, "y": 400, "diameter": 24, "hole": 12},
            "fills": {**top, "corner1": [-2000, 600], "corner2": [-1900, 700], "rotation": 0},
            "regions": {**top, "outline": square(-2000, 800)},
            "cutouts": {"layer": "Top Layer", "outline": square(-2000, 1000)},
            "pours": {**top, "outline": square(-2000, 1200)},
        }.items():
            with self.subTest(kind):
                self.start()
                self.check(main.place_copper(None, **{kind: [entry]}, board_path=self.board))

    def test_place_polygon_pour(self):
        self.check(main.place_polygon_pour(None, square(-3000, 0), "Top Layer", board_path=self.board))

    def test_place_cutout(self):
        self.check(main.place_cutout(None, square(-3000, 400), layer="Top Layer", board_path=self.board))

    def test_route_track(self):
        # It takes no path: with a sheet in front it goes to the board a PCB
        # tool last ran on, which the vias make this one
        self.check(main.place_vias(None, [[-3000, 900]], 24, 12, board_path=self.board))
        self.start()
        self.check(main.route_track(None, "GND", "Top Layer", 10, [[-3000, 800], [-2900, 800]]))

    def test_route_path(self):
        self.check(main.route_path(None, "GND", [-3000, 1000], [[-2900, 1000, "Bottom Layer"], [-2800, 1000]],
                                   layer="Top Layer", width=10, via_size=24, via_hole=12, board_path=self.board))

    def test_create_pcb_rule_added_and_replaced_at_a_lower_priority(self):
        for replace in (False, True):
            with self.subTest(replace=replace):
                self.start()
                self.check(main.create_pcb_rule(None, "clearance", "A147_Gap", {"gap_mils": 7}, replace=replace,
                                                priority=2, board_path=self.board))

    def test_modify_and_delete_pcb_objects(self):
        area = [-4010, -10, -3890, 10]
        self.check(main.place_copper(None, tracks=[{"net": "", "layer": "Top Layer", "width": 10,
                                                    "start": [-4000, 0], "end": [-3900, 0]}], board_path=self.board))
        for call in (main.modify_pcb_objects(None, ["track"], area=area, width_mils=12, board_path=self.board),
                     main.delete_pcb_objects(None, ["track"], area=area, board_path=self.board)):
            with self.subTest(call.__name__):
                self.start()
                self.check(call)

    def test_a_body_added_to_the_footprint_shown_in_a_library(self):
        # Goes through the library's board, not its footprint
        lib = self.witnesses[1]
        step = self.tmp / MODEL
        embedded_step(lib, MODEL, step)
        shown = script(f"ResultText := PCBServer.GetPCBLibraryByPath('{lib}').CurrentComponent.Name;").strip()
        spec = self.tmp / "body.txt"
        spec.write_text(f"FPLIB|{lib}\nEDITFOOTPRINT|{shown}\nMODEL3D|{step}|Mechanical Layer 13|0|0|0|0\n",
                        encoding="utf-8")
        self.start()
        out = tool(main.create_footprints_batch(None, str(spec)))
        self.assertEqual(out.get("models_added"), 1, out)
        self.only_the_board_is_modified(lib)

    # The recipes of docs/recipes.md

    def recipe(self, code, **values):
        text = recipe_scripts()[code].replace("<board>", self.board)
        for mark, value in values.items():
            text = text.replace(f"<{mark}>", value)
        return script(text).strip()

    def test_recipe_an_arc_added(self):
        before = count(self.board, "eArcObject")
        self.assertEqual(self.recipe("A100 (g)", layer="eTopOverlay"), "added")
        self.only_the_board_is_modified()
        self.assertEqual(count(self.board, "eArcObject"), before + 1)
        self.assertEqual(recipe_arc(self.board), (1000, 1000))
        # One undo step: the board must be in front when it is made
        run_process(self.board, "PCB:Undo")
        self.assertEqual(count(self.board, "eArcObject"), before, "one Undo did not take the arc back")
        run_process(self.board, "PCB:Redo")
        self.assertEqual(count(self.board, "eArcObject"), before + 1, "Redo did not bring the arc back")

    def test_recipe_a_rules_net_scope_changed(self):
        out = tool(main.create_pcb_rule(None, "clearance", "A147_Scope", {"gap_mils": 8}, board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.start()
        self.assertIn("A147_Scope", self.recipe("A114 (a)", rule="A147_Scope"))
        self.only_the_board_is_modified()

    def test_recipe_a_rule_deleted(self):
        out = tool(main.create_pcb_rule(None, "clearance", "A147_Delete", {"gap_mils": 9}, board_path=self.board))
        self.assertTrue(out.get("success"), out)
        before = count(self.board, "eRuleObject")
        self.start()
        self.assertNotIn("A147_Delete", self.recipe("A114 (b)", rule="A147_Delete"))
        self.only_the_board_is_modified()
        self.assertEqual(count(self.board, "eRuleObject"), before - 1)


if __name__ == "__main__":
    unittest.main()
