"""Live test of the connection lines after a part is moved by a tool (A94),
and of the board's copper, which the move must not split (A180).

A part moved by move_components, set_component_position or place_components
kept its connection lines (the ratsnest) at its old place: the connection
objects' end points stayed at the pads' old centres until the part was
nudged by hand.

See tests/live_altium.py for how to run it. It works on copies of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there): one net's track is deleted, which leaves one connection object from
R14-1 to DS1-2, and R14 is moved; the connection's ends are read from Altium
by script against the pads' centres.

The second class works on a copy of the routed SpiritLevel-SL1 example: the
tools ran Board.CleanNet on the nets of the parts they moved, which split
those nets' tracks. Its four parts share no net, as CleanNet splits a net's
tracks only the first time.
"""
import math
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_board,
                               remove_folder, script, tool)

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1\SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc")

# A 2-pad net routed by one track, R14-1 to DS1-2
NET = "NetDS1_2"
PART = "R14"
PADS = ("R14-1", "DS1-2")


def ends_and_pads(board, net, pads):
    """The connection objects of net, each as its two ends, and the centres of
    pads ("R14-1"), all in mils from the board origin, read by script."""
    wanted = ",".join(pads)
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eConnectionObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if (P.Net <> nil) and (UpperCase(P.Net.Name) = UpperCase('{net}')) then
        S := S + 'C|' + IntToStr(Round(CoordToMils(P.X1 - Board.XOrigin))) + '|'
               + IntToStr(Round(CoordToMils(P.Y1 - Board.YOrigin))) + '|'
               + IntToStr(Round(CoordToMils(P.X2 - Board.XOrigin))) + '|'
               + IntToStr(Round(CoordToMils(P.Y2 - Board.YOrigin))) + #13#10;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePadObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if (P.Component <> nil) and
       (Pos(',' + P.Component.Name.Text + '-' + P.Name + ',', ',{wanted},') > 0) then
        S := S + 'P|' + P.Component.Name.Text + '-' + P.Name + '|'
               + IntToStr(Round(CoordToMils(P.X - Board.XOrigin))) + '|'
               + IntToStr(Round(CoordToMils(P.Y - Board.YOrigin))) + #13#10;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
    conns, centres = [], {}
    for line in out.splitlines():
        f = line.strip().split("|")
        if f[0] == "C":
            x1, y1, x2, y2 = map(int, f[1:])
            conns.append({(x1, y1), (x2, y2)})
        elif f[0] == "P":
            centres[f[1]] = (int(f[2]), int(f[3]))
    return conns, centres


def part_xy(board, designator):
    """A part's position in mils from the board origin, read by script."""
    out = script(f"""var
    Board : IPCB_Board;
    C : IPCB_Component;
Board := PCBServer.GetPCBBoardByPath('{board}');
C := Board.GetPcbComponentByRefDes('{designator}');
ResultText := FloatToStr(CoordToMils(C.X - Board.XOrigin)) + '|' + FloatToStr(CoordToMils(C.Y - Board.YOrigin));""")
    x, y = out.strip().replace(",", ".").split("|")
    return float(x), float(y)


def free_nets(board):
    """The nets of the via and the track placed off the board's right edge
    (x over 1400 mils), by kind, read by script ("" for no net)."""
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    S, N : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eViaObject, eTrackObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if P.ObjectId = eViaObject then N := 'via' else N := 'track';
    if CoordToMils(P.BoundingRectangle.Left - Board.XOrigin) > 1400 then
        if P.Net <> nil then S := S + N + '|' + P.Net.Name + #13#10
        else S := S + N + '|' + #13#10;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
    return dict(line.strip().split("|", 1) for line in out.splitlines() if line.strip())


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveMoveRatsnestTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="ratsnest_live_")))
        self.addCleanup(remove_folder, tmp)
        self.board = str(tmp / "ratsnest.PcbDoc")
        shutil.copyfile(WIFI, self.board)
        open_board(self.board)
        self.addCleanup(close_all_under, str(tmp))
        out = tool(main.delete_pcb_objects(None, kinds=["track", "arc", "via"], net=NET, board_path=self.board))
        self.assertGreater(out.get("deleted", 0), 0, out)
        conns, centres = ends_and_pads(self.board, NET, PADS)
        self.assertEqual(conns, [{centres[p] for p in PADS}], "one connection, pad to pad, before the move")
        self.before = centres

    def assert_follows(self, moved_by):
        conns, centres = ends_and_pads(self.board, NET, PADS)
        old = self.before[PADS[0]]
        self.assertEqual(centres[PADS[0]], (old[0] + moved_by[0], old[1] + moved_by[1]),
                         "the part did not move as asked")
        self.assertEqual(conns, [{centres[p] for p in PADS}],
                         f"the connection's ends are not at the pads' centres after the move "
                         f"(pads now {centres}, before {self.before})")

    def test_move_components(self):
        out = tool(main.move_components(None, [PART], 0, -300))
        self.assertEqual(out["result"]["moved_count"], 1, out)
        self.assert_follows((0, -300))

    def test_set_component_position(self):
        x, y = part_xy(self.board, PART)
        out = tool(main.set_component_position(None, PART, x + 250, y))
        self.assertTrue(out.get("success", True), out)
        self.assert_follows((250, 0))

    def test_place_components(self):
        x, y = part_xy(self.board, PART)
        out = tool(main.place_components(None, [{"designator": PART, "x": x - 200, "y": y + 100}],
                                          board_path=self.board))
        self.assertTrue(out.get("success", True), out)
        self.assert_follows((-200, 100))

    def test_free_copper_keeps_its_net(self):
        # A via given the net afterwards (as modify_pcb_objects does) and a
        # track of the net, both touching none of its pads, off the board's
        # edge where nothing else is: the move must leave them on the net
        out = tool(main.place_copper(None, vias=[{"net": "", "x": 1500, "y": 300, "diameter": 24, "hole": 12}],
                                     tracks=[{"net": NET, "layer": "Top Layer", "width": 10,
                                              "start": [1500, 500], "end": [1700, 500]}],
                                     board_path=self.board))
        self.assertTrue(out.get("success"), out)
        out = tool(main.modify_pcb_objects(None, kinds=["via"], area=[1450, 250, 1550, 350], new_net=NET,
                                           board_path=self.board))
        self.assertEqual(out.get("changed"), 1, out)
        self.assertEqual(free_nets(self.board), {"via": NET, "track": NET}, "before the move")
        out = tool(main.move_components(None, [PART], 0, -300))
        self.assertEqual(out["result"]["moved_count"], 1, out)
        # The free copper joins the ratsnest: no end at the pad's old place
        conns, centres = ends_and_pads(self.board, NET, PADS)
        ends = set().union(*conns)
        self.assertNotIn(self.before[PADS[0]], ends, f"a connection still ends at the old place: {conns}")
        self.assertIn(centres[PADS[0]], ends, f"no connection ends at the moved pad: {conns}")
        self.assertEqual(free_nets(self.board), {"via": NET, "track": NET},
                         "the move took the net off copper that touches none of its pads")


def copper(board):
    """Every track, arc and via of the board that is in no component (a
    part's own silkscreen moves with it), read by script, in internal units
    from the board origin."""
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    L : TStringList;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
L := TStringList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject, eArcObject, eViaObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if P.Component = nil then
    begin
        if P.ObjectId = eTrackObject then
            S := 'track|' + IntToStr(P.X1 - Board.XOrigin) + '|' + IntToStr(P.Y1 - Board.YOrigin) + '|'
               + IntToStr(P.X2 - Board.XOrigin) + '|' + IntToStr(P.Y2 - Board.YOrigin) + '|' + IntToStr(P.Width)
        else if P.ObjectId = eArcObject then
            S := 'arc|' + IntToStr(P.XCenter - Board.XOrigin) + '|' + IntToStr(P.YCenter - Board.YOrigin) + '|'
               + IntToStr(P.Radius) + '|' + FloatToStr(P.StartAngle) + '|' + FloatToStr(P.EndAngle)
        else
            S := 'via|' + IntToStr(P.X - Board.XOrigin) + '|' + IntToStr(P.Y - Board.YOrigin) + '|' + IntToStr(P.Size);
        if P.Net <> nil then S := S + '|' + P.Net.Name;
        L.Add(S + '|' + Layer2String(P.Layer));
    end;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := L.Text;
L.Free;""")
    return Counter(line.strip() for line in out.splitlines() if line.strip())


def sums(objects):
    """The number of tracks, arcs and vias, and the tracks' length in mils."""
    kinds, length = Counter(), 0.0
    for line, n in objects.items():
        f = line.split("|")
        kinds[f[0]] += n
        if f[0] == "track":
            length += n * math.dist((int(f[1]), int(f[2])), (int(f[3]), int(f[4]))) / 10000
    return kinds["track"], kinds["arc"], kinds["via"], round(length, 1)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SL1.exists(), f"Altium's example board is not at {SL1}")
class LiveMoveKeepsCopperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="ratsnest_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "routed.PcbDoc")
        shutil.copyfile(SL1, cls.board)
        open_board(cls.board)
        cls.addClassCleanup(close_all_under, str(tmp))

    def setUp(self):
        self.before = copper(self.board)
        self.assertGreater(sums(self.before)[0], 1000, "the case needs a routed board")

    def assert_copper_kept(self):
        after = copper(self.board)
        self.assertEqual(sums(after), sums(self.before), "tracks, arcs, vias or the tracks' length changed")
        self.assertEqual((after - self.before, self.before - after), (Counter(), Counter()), "the copper changed")

    def assert_lines_at(self, part, count):
        """Off the board, clear of all copper, each pad has a line of its net."""
        for number in range(1, count + 1):
            pad = f"{part}-{number}"
            net = self.net_of(pad)
            conns, centres = ends_and_pads(self.board, net, [pad])
            ends = set().union(*conns)
            self.assertIn(centres[pad], ends, f"no line of {net} ends at {pad}: {conns}")

    def net_of(self, pad):
        part, number = pad.split("-")
        return script(f"""var
    Board : IPCB_Board;
    G : IPCB_GroupIterator;
    C : IPCB_Component;
    P : IPCB_Primitive;
Board := PCBServer.GetPCBBoardByPath('{self.board}');
C := Board.GetPcbComponentByRefDes('{part}');
G := C.GroupIterator_Create;
G.AddFilter_ObjectSet(MkSet(ePadObject));
P := G.FirstPCBObject;
while P <> nil do
begin
    if (P.Name = '{number}') and (P.Net <> nil) then ResultText := P.Net.Name;
    P := G.NextPCBObject;
end;
C.GroupIterator_Destroy(G);""").strip()

    def test_place_components(self):
        out = tool(main.place_components(None, [{"designator": "R4", "x": -500, "y": 500}], board_path=self.board))
        self.assertEqual(part_xy(self.board, "R4"), (-500, 500), out)
        self.assert_copper_kept()
        self.assert_lines_at("R4", 2)

    def test_move_components(self):
        x, y = part_xy(self.board, "R15")
        out = tool(main.move_components(None, ["R15"], -500 - x, 1000 - y))
        self.assertAlmostEqual(part_xy(self.board, "R15")[0], -500, 2, out)
        self.assert_copper_kept()
        self.assert_lines_at("R15", 2)

    def test_set_component_position(self):
        out = tool(main.set_component_position(None, "R18", -500, 1500))
        self.assertEqual(part_xy(self.board, "R18"), (-500, 1500), out)
        self.assert_copper_kept()
        self.assert_lines_at("R18", 2)

    def test_placed_where_it_is(self):
        x, y = part_xy(self.board, "R10")
        out = tool(main.place_components(None, [{"designator": "R10", "x": x, "y": y}], board_path=self.board))
        self.assertEqual(part_xy(self.board, "R10"), (x, y), out)
        self.assert_copper_kept()
        for net in ("GND", "NetR10_2"):
            self.assertEqual(ends_and_pads(self.board, net, [])[0], [], f"{net} is routed, yet has an open line")


if __name__ == "__main__":
    unittest.main()
