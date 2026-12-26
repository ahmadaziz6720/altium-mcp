"""Live test of modify_pcb_objects' new_net on vias, kept after a save and reopen.

A115: new_net given to two vias with no net reported changed 2, and a script
read them on the new net at once; after a save, close and reopen, they were on
no net again. Setting a primitive's Net alone is not saved: the net must hold
the primitive (IPCB_Net.AddPCBObject), as it does for one made on a net.

See tests/live_altium.py for how to run it. It works on a copy of the
SpiritLevel-SL1 example Altium installs (skipped when it is not there): six
vias placed by script, four touching nothing and two on a track of a net; the
four with no net given that net by the tool, one made on the net moved to
another net, one made on the net taken off it; the board saved (SaveDoc), its
project closed and opened again (DM_OpenProject), and the vias' nets read back
through Altium by script, never from the tool's result. Closed unsaved.
"""
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_project,
                               remove_folder, script, tool)

if LIVE:
    import main
    import win32api

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
PROJECT = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PrjPcb"
BOARD = "SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc"

# Six vias of a size no example via has: four touching nothing (no copper nor
# text within 2 mm on any layer: the example is poured on both sides, so above
# the board), the first two on no net and the last two made on the net of a
# long top-layer track; then two on that track, on no net. Returns the vias as
# "x|y;" in mils from the board origin, the track's net and another net.
PLACE = """var
    Board, It, P, V, TrackNet : IDispatch;
    MinX, MinY, MaxX, MaxY, Gx, Gy, X, Y, Len, Best, Found : Integer;
    TX1, TY1, TX2, TY2 : Integer;
    Pts, NetName, Other : String;

function SpotFree(AX, AY : Integer) : Boolean;
var
    SIt, Q : IDispatch;
begin
    SIt := Board.SpatialIterator_Create;
    SIt.AddFilter_ObjectSet(MkSet(eTrackObject, eArcObject, eViaObject, ePadObject, eFillObject, eRegionObject,
                                  eTextObject));
    SIt.AddFilter_LayerSet(AllLayers);
    SIt.AddFilter_Area(AX - MM(2), AY - MM(2), AX + MM(2), AY + MM(2));
    Q := SIt.FirstPCBObject;
    Result := (Q = nil);
    Board.SpatialIterator_Destroy(SIt);
end;

procedure AddVia(AX, AY : Integer; OnNet : Boolean);
begin
    V := PCBServer.PCBObjectFactory(eViaObject, eNoDimension, eCreate_Default);
    V.X := AX;
    V.Y := AY;
    V.LowLayer := eTopLayer;
    V.HighLayer := eBottomLayer;
    V.Size := MM(0.7111);
    V.HoleSize := MM(0.3111);
    if OnNet then V.Net := TrackNet;
    Board.AddPCBObject(V);
    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, V.I_ObjectAddress);
    Pts := Pts + IntToStr((AX - Board.XOrigin) div 10000) + '|' + IntToStr((AY - Board.YOrigin) div 10000) + ';';
end;

Board := PCBServer.GetPCBBoardByPath('{path}');
MinX := 2000000000; MinY := 2000000000; MaxX := -2000000000; MaxY := -2000000000;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePadObject));
It.AddFilter_LayerSet(AllLayers);
P := It.FirstPCBObject;
while P <> nil do
begin
    if P.X < MinX then MinX := P.X;
    if P.X > MaxX then MaxX := P.X;
    if P.Y < MinY then MinY := P.Y;
    if P.Y > MaxY then MaxY := P.Y;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);

Best := 0;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject));
It.AddFilter_LayerSet(MkSet(eTopLayer));
P := It.FirstPCBObject;
while P <> nil do
begin
    if (P.Net <> nil) and (not P.InComponent) and (not P.InPolygon) then
    begin
        Len := Abs(P.X2 - P.X1) + Abs(P.Y2 - P.Y1);
        if Len > Best then
        begin
            Best := Len;
            TX1 := P.X1; TY1 := P.Y1; TX2 := P.X2; TY2 := P.Y2;
            NetName := P.Net.Name;
            TrackNet := P.Net;
        end;
    end;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);

Other := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetObject));
P := It.FirstPCBObject;
while P <> nil do
begin
    if (Other = '') and (P.Name <> NetName) then Other := P.Name;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);

Pts := '';
PCBServer.PreProcess;
Found := 0;
for Gx := 1 to 29 do
    for Gy := 1 to 29 do
        if Found < 4 then
        begin
            // whole mils, so the area given to the tool is exact
            X := Board.XOrigin + ((MinX - Board.XOrigin + (MaxX - MinX) div 30 * Gx) div 10000) * 10000;
            Y := Board.YOrigin + ((MaxY - Board.YOrigin) div 10000 + 400 + 20 * Gy) * 10000;
            if SpotFree(X, Y) then
            begin
                AddVia(X, Y, Found >= 2);
                Found := Found + 1;
            end;
        end;
X := Board.XOrigin + ((TX1 + (TX2 - TX1) div 3 - Board.XOrigin) div 10000) * 10000;
Y := Board.YOrigin + ((TY1 + (TY2 - TY1) div 3 - Board.YOrigin) div 10000) * 10000;
AddVia(X, Y, False);
X := Board.XOrigin + ((TX1 + (TX2 - TX1) * 2 div 3 - Board.XOrigin) div 10000) * 10000;
Y := Board.YOrigin + ((TY1 + (TY2 - TY1) * 2 div 3 - Board.YOrigin) div 10000) * 10000;
AddVia(X, Y, False);
PCBServer.PostProcess;
ResultText := Pts + NetName + ';' + Other;"""

# The test vias as "x|y=net;...", net '' for none
NETS = """Obj1 := PCBServer.GetPCBBoardByPath('{path}');
S1 := '';
Obj2 := Obj1.BoardIterator_Create;
Obj2.AddFilter_ObjectSet(MkSet(eViaObject));
Obj2.AddFilter_LayerSet(AllLayers);
Obj3 := Obj2.FirstPCBObject;
while Obj3 <> nil do
begin
    if (Abs(Obj3.Size - MM(0.7111)) < 100) and (Abs(Obj3.HoleSize - MM(0.3111)) < 100) then
    begin
        S2 := '';
        if Obj3.Net <> nil then S2 := Obj3.Net.Name;
        S1 := S1 + IntToStr((Obj3.X - Obj1.XOrigin) div 10000) + '|' + IntToStr((Obj3.Y - Obj1.YOrigin) div 10000)
              + '=' + S2 + ';';
    end;
    Obj3 := Obj2.NextPCBObject;
end;
Obj1.BoardIterator_Destroy(Obj2);
ResultText := S1;"""


def run(body, **kw):
    return script(body.replace("{path}", kw["path"])).strip()


def nets(path):
    out = {}
    for part in run(NETS, path=path).split(";"):
        if part:
            where, net = part.split("=", 1)
            out[where] = net
    return out


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless((SL1 / BOARD).exists(), f"Altium's example is not in {SL1}")
class LiveViaNetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="vianet_live_")))
        self.addCleanup(remove_folder, tmp)
        self.folder = tmp / "SL1"
        shutil.copytree(SL1, self.folder)
        self.addCleanup(close_all_under, str(self.folder))

    def open(self):
        open_project(str(self.folder / PROJECT))
        board = str(self.folder / BOARD)
        script(f"Obj1 := Client.OpenDocument('PCB', '{board}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := Obj1.FileName;")
        return board

    def modify(self, board, where, new_net):
        x, y = (int(v) for v in where.split("|"))
        out = tool(main.modify_pcb_objects(None, kinds=["via"], area=[x - 40, y - 40, x + 40, y + 40],
                                           new_net=new_net, board_path=board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual((out.get("matched"), out.get("changed")), (1, 1), out)

    def test_new_net_on_vias_kept_after_save_and_reopen(self):
        board = self.open()
        placed = run(PLACE, path=board).split(";")
        other = placed.pop()
        net = placed.pop()
        self.assertEqual(len(placed), 6, placed)
        self.assertTrue(net and other, "no top-layer track with a net, or no second net, found")
        free, on_net, on_track = placed[:2], placed[2:4], placed[4:]
        self.assertEqual(nets(board), {**{p: "" for p in free + on_track}, **{p: net for p in on_net}})

        for p in free + on_track:
            self.modify(board, p, net)
        moved, cleared = on_net
        self.modify(board, moved, other)
        self.modify(board, cleared, "")
        want = {**{p: net for p in free + on_track}, moved: other, cleared: ""}
        self.assertEqual(nets(board), want, "not on the nets given before the save")

        before = os.stat(board).st_mtime_ns
        self.assertEqual(run("SaveDoc('{path}');\nResultText := 'saved';", path=board), "saved")
        self.assertNotEqual(os.stat(board).st_mtime_ns, before, "the board's file was not written")
        close_all_under(str(self.folder))

        board = self.open()
        after = nets(board)
        self.assertEqual({p: after.get(p) for p in placed}, want,
                         f"nets not kept after the reopen: touching nothing {free}, on the track {on_track}, "
                         f"moved to {other} {moved}, taken off {cleared}")


if __name__ == "__main__":
    unittest.main()
