"""Live test of route_connections' layers, vias and track ends (A89).

Given layers ["Top Layer"], route_connections routed on the board's other
signal layers too, through vias; on two layers it put vias inside pads; and
each track met its pad centre through a stub of a mil or two (the grid's
snap). Now a connection the layers given cannot carry fails, named; no via
touches a pad; a track's run ends on the pad's centre.

See tests/live_altium.py for how to run it. It works on copies of the
SpiritLevel-SL1 example Altium installs (skipped when it is not there): the
copper of 16 nets from its 0.5 mm pitch PQ208 to the LEDs and a header is
deleted, and they are routed again. A dry run's planned tracks are the
tool's own output and are checked as such; the board after a real run is
read from Altium by script.
"""
import math
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, modified, open_board, script, tool

if LIVE:
    import main
    import win32api

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1\SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc")
NETS = ["LEDS0", "LEDS1", "LEDS2", "LEDS3", "LEDS4", "LEDS5",
        "HA2", "HA3", "HA4", "HA5", "HA6", "HA7", "HA8", "HA9", "HA10", "HA11"]
TOP, BOT = "Top Layer", "Bottom Layer"
GRID = 2.5


def copper_of(board, nets):
    """The tracks (net, layer) and vias (net, x, y) of nets on the board,
    read by script, in mils from the board origin."""
    wanted = ",".join(nets)
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject, eViaObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if (P.Net <> nil) and (Pos(',' + UpperCase(P.Net.Name) + ',', UpperCase(',{wanted},')) > 0) then
        if P.ObjectId = eViaObject then
            S := S + 'V|' + P.Net.Name + '|' + FloatToStr(CoordToMils(P.X - Board.XOrigin)) + '|'
                   + FloatToStr(CoordToMils(P.Y - Board.YOrigin)) + #13#10
        else
            S := S + 'T|' + P.Net.Name + '|' + Layer2String(P.Layer) + #13#10;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
    tracks, vias = [], []
    for line in out.splitlines():
        f = line.strip().split("|")
        if f[0] == "T":
            tracks.append((f[1], f[2]))
        elif f[0] == "V":
            vias.append((f[1], float(f[2].replace(",", ".")), float(f[3].replace(",", "."))))
    return tracks, vias


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SL1.exists(), f"Altium's example board is not at {SL1}")
class LiveRouteLayersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="route_live_")))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.board = str(tmp / "route.PcbDoc")
        shutil.copyfile(SL1, self.board)
        open_board(self.board)
        self.addCleanup(close_all_under, str(tmp))
        for net in NETS:
            out = tool(main.delete_pcb_objects(None, kinds=["track", "arc", "via"], net=net, board_path=self.board))
            self.assertTrue(out.get("success"), out)
        tracks, vias = copper_of(self.board, NETS)
        self.assertEqual((tracks, vias), ([], []), "the nets' copper was not deleted")
        lay = tool(main.get_layout(None, area=[-20000, -20000, 20000, 20000], include_pads=True,
                                   board_path=self.board))
        self.pads = lay["pads"]

    def route(self, layers, dry_run=True):
        return tool(main.route_connections(None, nets=NETS, layers=layers, width_mils=8, grid_mils=GRID,
                                           dry_run=dry_run, board_path=self.board))

    def assert_no_stub_at_a_pad(self, out):
        centres = {(round(p["x"], 3), round(p["y"], 3)) for p in self.pads}
        stubs = []
        for t in out["track_list"]:
            ends = {(round(t["start"][0], 3), round(t["start"][1], 3)), (round(t["end"][0], 3), round(t["end"][1], 3))}
            if ends & centres and math.dist(t["start"], t["end"]) < GRID - 1e-6:
                stubs.append(t)
        self.assertEqual(stubs, [], "tracks meet a pad centre through a stub")

    def test_dry_run_on_top_layer_only(self):
        out = self.route([TOP])
        self.assertTrue(out.get("success"), out)
        self.assertGreater(out["routed"], 0, out)
        off = sorted({t["layer"] for t in out["track_list"]} - {TOP})
        self.assertEqual(off, [], f"tracks planned on layers not given: {off}")
        self.assertEqual(out["via_list"], [], "vias planned with one layer given")
        self.assertTrue(all(f["net"] in NETS and f["why"] for f in out["failed"]), out["failed"])
        self.assert_no_stub_at_a_pad(out)
        # every routed connection's tracks reach both of its pad centres
        ends = {(round(x, 3), round(y, 3)) for t in out["track_list"] for x, y in (t["start"], t["end"])}
        for c in out["failed"]:
            ends.discard((round(c["from"][0], 3), round(c["from"][1], 3)))
        centres = {(round(p["x"], 3), round(p["y"], 3)) for p in self.pads if p["net"] in NETS}
        self.assertGreater(len(ends & centres), out["routed"], "tracks do not end at the pads' centres")

    def test_routed_on_top_layer_only(self):
        out = self.route([TOP], dry_run=False)
        self.assertTrue(out.get("success"), out)
        self.assertGreater(out["routed"], 0, out)
        tracks, vias = copper_of(self.board, NETS)
        self.assertEqual(len(tracks), out["tracks"], "the board holds other tracks than the result counts")
        off = sorted({layer for _, layer in tracks} - {TOP})
        self.assertEqual(off, [], f"tracks on the board on layers not given: {off}")
        self.assertEqual(vias, [], "vias on the board with one layer given")

    def test_two_layers_no_via_on_a_pad(self):
        out = self.route([TOP, BOT])
        self.assertTrue(out.get("success"), out)
        self.assertGreater(len(out["via_list"]), 0, "the case needs vias")
        on_pads = []
        for v in out["via_list"]:
            r = v["diameter"] / 2
            for p in self.pads:
                sx, sy = p["size"]
                if p["rotation"] % 180 == 90:
                    sx, sy = sy, sx
                if p["shape"] == "round" and abs(sx - sy) < 1e-6:
                    gap = math.dist((v["x"], v["y"]), (p["x"], p["y"])) - sx / 2
                else:
                    gap = math.hypot(max(abs(v["x"] - p["x"]) - sx / 2, 0), max(abs(v["y"] - p["y"]) - sy / 2, 0))
                if gap < r:
                    on_pads.append((v["net"], v["x"], v["y"], p["designator"], p["pad"], round(gap, 2)))
        self.assertEqual(on_pads, [], "vias touch pads")
        # (a stub at a pad may stay here: where moving the run onto the centre
        # would break the clearance, the grid's step at the pad is kept)


def copper_snapshot(board):
    """Every track, arc and via of the board, with its net and place, read by
    script."""
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    N : String;
    L : TStringList;
Board := PCBServer.GetPCBBoardByPath('{board}');
L := TStringList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject, eArcObject, eViaObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    N := '';
    if P.Net <> nil then N := P.Net.Name;
    L.Add(IntToStr(P.ObjectId) + '|' + N + '|' + IntToStr(P.BoundingRectangle.Left) + '|'
          + IntToStr(P.BoundingRectangle.Bottom) + '|' + IntToStr(P.BoundingRectangle.Right) + '|'
          + IntToStr(P.BoundingRectangle.Top));
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := L.Text;
L.Free;""")
    return sorted(line.strip() for line in out.splitlines() if line.strip())


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SL1.exists(), f"Altium's example board is not at {SL1}")
class LiveRouteViaHoleTest(unittest.TestCase):
    """route_path refuses a via whose hole is not smaller than its diameter,
    nothing left on the board (A122)."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="route_via_live_")))
        cls.addClassCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cls.board = str(tmp / "via.PcbDoc")
        shutil.copyfile(SL1, cls.board)
        cls.addClassCleanup(close_all_under, str(tmp))
        open_board(cls.board)
        # every routing via style rule of the copy prefers a hole as large as its via
        out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    R : IPCB_Rule;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{cls.board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRuleObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
R := It.FirstPCBObject;
while R <> nil do
begin
    if R.RuleKind = eRule_RoutingViaStyle then
    begin
        R.BeginModify;
        R.MaxHoleWidth := R.PreferedWidth;
        R.PreferedHoleWidth := R.PreferedWidth;
        R.EndModify;
        S := S + IntToStr(R.PreferedWidth) + '|' + IntToStr(R.PreferedHoleWidth) + #13#10;
    end;
    R := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
        rules = [line.strip().split("|") for line in out.splitlines() if line.strip()]
        if not rules or any(d != h for d, h in rules):
            raise AssertionError(f"the copy has no via style rule with hole = diameter: {out}")
        cls.rule_mils = int(rules[0][0]) / 10000

    def route(self, **kw):
        return tool(main.route_path(None, "GND", [-3000, 1000], [[-2900, 1000, "Bottom Layer"], [-2800, 1000]],
                                    layer="Top Layer", width=10, board_path=self.board, **kw))

    def refused(self, *sources, **kw):
        before = copper_snapshot(self.board)
        out = self.route(**kw)
        after = copper_snapshot(self.board)
        self.assertEqual((len(after), after), (len(before), before), f"the board's copper changed: {out}")
        self.assertFalse(out.get("success"), out)
        self.assertIn("not smaller than", out["error"])
        for source in sources:
            self.assertIn(source, out["error"])

    def test_hole_and_diameter_from_the_rule(self):
        self.refused("routing via style rule")

    def test_diameter_from_the_argument_hole_from_the_rule(self):
        self.refused("routing via style rule", "via_size argument", via_size=self.rule_mils - 1)

    def test_z_a_normal_via_is_placed(self):
        before = copper_of(self.board, ["GND"])[1]
        out = self.route(via_size=24, via_hole=12)
        self.assertTrue(out.get("success"), out)
        vias = copper_of(self.board, ["GND"])[1]
        self.assertEqual(len(vias) - len(before), 1, out)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SL1.exists(), f"Altium's example board is not at {SL1}")
class LiveRouteTakenOffTest(unittest.TestCase):
    """A route that leaves nothing on the board leaves the net's other tracks
    and the board's modified flag as they were (A154, A155), and the refusal
    of a via with no ring names the values asked for (A155)."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="route_off_live_")))
        cls.addClassCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cls.board = str(tmp / "off.PcbDoc")
        shutil.copyfile(SL1, cls.board)
        cls.addClassCleanup(close_all_under, str(tmp))
        open_board(cls.board)

    def unmark(self):
        script(f"Client.GetDocumentByPath('{self.board}').SetModified(False);\nResultText := 'ok';")
        self.assertFalse(modified(self.board))

    def gnd(self):
        return [line for line in copper_snapshot(self.board) if line.split("|")[1] == "GND"]

    def route(self, **kw):
        return tool(main.route_path(None, "GND", [-3000, 1000], [[-2900, 1000, "Bottom Layer"], [-2800, 1000]],
                                    layer="Top Layer", board_path=self.board, **kw))

    def rule_sizes(self):
        """The preferred diameter and hole of the board's via style rule, mil."""
        out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    R : IPCB_Rule;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{self.board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRuleObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
R := It.FirstPCBObject;
while R <> nil do
begin
    if (R.RuleKind = eRule_RoutingViaStyle) and R.Enabled then
        S := S + IntToStr(R.PreferedWidth) + '|' + IntToStr(R.PreferedHoleWidth) + #13#10;
    R := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
        rules = {line.strip() for line in out.splitlines() if line.strip()}
        self.assertEqual(len(rules), 1, f"the case needs one via style: {out}")
        size, hole = rules.pop().split("|")
        return int(size) / 10000, int(hole) / 10000

    def assert_refused_naming(self, hole, hole_from, size, size_from, **kw):
        self.unmark()
        before = self.gnd()
        out = self.route(width=10, **kw)
        self.assertFalse(out.get("success"), out)
        found = re.search(r"via_hole ([\d.]+) mil \((.+?)\) is not smaller than its diameter ([\d.]+) mil \((.+?)\):",
                          out["error"])
        self.assertTrue(found, out)
        self.assertAlmostEqual(float(found[1]), hole, 3, out["error"])
        self.assertIn(hole_from, found[2])
        self.assertAlmostEqual(float(found[3]), size, 3, out["error"])
        self.assertIn(size_from, found[4])
        self.assertEqual(self.gnd(), before)
        self.assertFalse(modified(self.board), "the refusal left the board marked modified")

    def test_a_hole_alone_names_the_rules_diameter(self):
        size, _ = self.rule_sizes()
        self.assert_refused_naming(size + 7, "via_hole argument", size, "routing via style rule", via_hole=size + 7)

    def test_b_size_alone_names_the_rules_hole(self):
        _, hole = self.rule_sizes()
        self.assert_refused_naming(hole, "routing via style rule", hole - 2, "via_size argument", via_size=hole - 2)

    def test_c_a_route_taken_off_leaves_the_nets_tracks(self):
        self.unmark()
        before = self.gnd()
        out = self.route(width=1, undo_on_violation=True)
        self.assertTrue(out.get("removed_again"), out)
        after = self.gnd()
        self.assertEqual(len(after), len(before), "the net's copper changed")
        self.assertEqual(after, before, "the net's copper changed")
        self.assertFalse(modified(self.board), "nothing was left, yet the board is marked modified")

    def test_d_a_placed_route_leaves_the_nets_tracks(self):
        before = self.gnd()
        out = self.route(width=10, via_size=24, via_hole=12)
        self.assertTrue(out.get("success"), out)
        after = self.gnd()
        added = len(out["tracks"]) + len(out["vias"])
        lost = [line for line in before if line not in after]
        self.assertEqual((len(after), len(lost)), (len(before) + added, 0), "the net's other copper changed")

    def connections(self, net):
        return int(script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    C : Integer;
Board := PCBServer.GetPCBBoardByPath('{self.board}');
C := 0;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eConnectionObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if (P.Net <> nil) and (P.Net.Name = '{net}') then C := C + 1;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := IntToStr(C);""").strip())

    def test_e_a_placed_route_takes_its_ratsnest_line_away(self):
        net = "LEDS0"
        out = tool(main.delete_pcb_objects(None, kinds=["track", "arc", "via"], net=net, board_path=self.board))
        self.assertTrue(out.get("success"), out)
        script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    N : IPCB_Net;
Board := PCBServer.GetPCBBoardByPath('{self.board}');
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
N := It.FirstPCBObject;
while N <> nil do
begin
    if N.Name = '{net}' then N.Rebuild;
    N := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := 'ok';""")
        lay = tool(main.get_layout(None, area=[-20000, -20000, 20000, 20000], include_pads=True,
                                   board_path=self.board))
        pads = [p for p in lay["pads"] if p["net"] == net]
        before = self.connections(net)
        self.assertGreater(before, 0, pads)
        self.assertEqual(len(pads), 2, pads)
        a, b = (f"{p['designator']}-{p['pad']}" for p in pads)
        out = tool(main.route_path(None, net, a, [b], width=8, board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(self.connections(net), before - 1, f"the line the route connects is still drawn: {out}")


if __name__ == "__main__":
    unittest.main()
