"""Live test of check_placement in a running Altium Designer (A97).

A pair whose boxes overlap at more than the clearance was counted as a
violation, no violation said which objects were too close, and with nothing
named or selected no part was checked.

See tests/live_altium.py for how to run it. The pairs are on a new board,
their parts made by script; the whole-board check also runs on a copy of the
SpiritLevel-SL1 example Altium installs (skipped when it is not there).
"""
import functools
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under, new_board,
                               open_board, script, tool)

if LIVE:
    import main
    import win32api

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1\SL1 Xilinx Spartan-IIE PQ208 Rev1.02.PcbDoc")

# Each part: its 20 mil square pads' centres, and a 4 mil track on
# Mechanical 15 (its courtyard's edge) or None; mils from the board origin.
# OVA is an L whose box holds OVB, 130 mil away; CLA and CLB have pads 4 mil
# apart, their boxes overlapping by the solder mask; CYA and CYB have pads 76 mil apart and
# courtyards 2 mil; BXA is an L whose box holds BXB, 3 mil away.
PARTS = {
    "OVA": ([(0, 0), (0, 300), (300, 300)], None),
    "OVB": ([(150, 150)], None),
    "CLA": ([(1000, 0)], None),
    "CLB": ([(1024, 0)], None),
    "CYA": ([(2000, 0)], (2045, -50, 2045, 50)),
    "CYB": ([(2096, 0)], (2051, -50, 2051, 50)),
    "BXA": ([(3000, 0), (3000, 300), (3300, 300)], None),
    "BXB": ([(3023, 0), (3100, 100)], None),
}
PAIRS = [("BXA", "BXB"), ("CLA", "CLB"), ("CYA", "CYB")]


def make_parts():
    body = ["var", "    Board : IPCB_Board;", "    C : IPCB_Component;", "    P : IPCB_Pad;", "    T : IPCB_Track;",
            "Board := PCBServer.GetCurrentPCBBoard;", "PCBServer.PreProcess;"]
    for name, (pads, edge) in PARTS.items():
        body += ["C := PCBServer.PCBObjectFactory(eComponentObject, eNoDimension, eCreate_Default);",
                 "C.Layer := eTopLayer;",
                 f"C.X := Board.XOrigin + MilsToCoord({pads[0][0]});",
                 f"C.Y := Board.YOrigin + MilsToCoord({pads[0][1]});",
                 f"C.Name.Text := '{name}';"]
        for x, y in pads:
            body += ["P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);",
                     f"P.X := Board.XOrigin + MilsToCoord({x});", f"P.Y := Board.YOrigin + MilsToCoord({y});",
                     "P.Layer := eTopLayer;", "P.HoleSize := 0;", "P.TopShape := eRectangular;",
                     "P.TopXSize := MilsToCoord(20);", "P.TopYSize := MilsToCoord(20);", "C.AddPCBObject(P);"]
        if edge:
            body += ["T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);",
                     "T.Layer := ILayer.MechanicalLayer(15);", "T.Width := MilsToCoord(4);",
                     f"T.X1 := Board.XOrigin + MilsToCoord({edge[0]});", f"T.Y1 := Board.YOrigin + MilsToCoord({edge[1]});",
                     f"T.X2 := Board.XOrigin + MilsToCoord({edge[2]});", f"T.Y2 := Board.YOrigin + MilsToCoord({edge[3]});",
                     "C.AddPCBObject(T);"]
        body.append("Board.AddPCBObject(C);")
    script("\n".join(body + ["PCBServer.PostProcess;", "ResultText := 'made';"]))


def measured(a, b):
    """The two parts' distance in mils and whether their boxes overlap, by
    script: every primitive but text against every other."""
    out = script(f"""var
    Board : IPCB_Board;
    A, B : IPCB_Component;
    IA, IB : IPCB_GroupIterator;
    P, Q : IPCB_Primitive;
    RA, RB : TCoordRect;
    D, M : Integer;
Board := PCBServer.GetCurrentPCBBoard;
A := Board.GetPcbComponentByRefDes('{a}');
B := Board.GetPcbComponentByRefDes('{b}');
M := 2147483647;
IA := A.GroupIterator_Create;
P := IA.FirstPCBObject;
while P <> nil do
begin
    IB := B.GroupIterator_Create;
    Q := IB.FirstPCBObject;
    while Q <> nil do
    begin
        if (P.ObjectId <> eTextObject) and (Q.ObjectId <> eTextObject) then
        begin
            D := Board.PrimPrimDistance(P, Q);
            if D < M then M := D;
        end;
        Q := IB.NextPCBObject;
    end;
    B.GroupIterator_Destroy(IB);
    P := IA.NextPCBObject;
end;
A.GroupIterator_Destroy(IA);
RA := A.BoundingRectangleNoNameComment;
RB := B.BoundingRectangleNoNameComment;
ResultText := FloatToStr(CoordToMils(M)) + '|' + BoolToStr((RA.Left < RB.Right) and (RB.Left < RA.Right)
    and (RA.Bottom < RB.Top) and (RB.Bottom < RA.Top), True);""").strip().replace(",", ".").split("|")
    return round(float(out[0]), 2), out[1] == "True"


def deselect():
    script("Client.SendMessage('PCB:DeSelect', 'Scope=All', 255, Client.CurrentView);\nResultText := 'none';")


def pairs(items):
    return {tuple(sorted((i["a"], i["b"]))): i for i in items}


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveCheckPlacementTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.board = new_board()
        cls.addClassCleanup(close, cls.board)
        make_parts()
        cls.real = {p: measured(*p) for p in PAIRS + [("OVA", "OVB")]}

    def test_only_a_pair_under_the_clearance_is_a_violation(self):
        self.assertEqual({p: box for p, (_, box) in self.real.items()},
                         {("BXA", "BXB"): True, ("CLA", "CLB"): True, ("CYA", "CYB"): False, ("OVA", "OVB"): True})
        self.assertGreater(self.real[("OVA", "OVB")][0], 6)
        out = tool(main.check_placement(None, cmp_designators=sorted(PARTS)))
        found = pairs(out["violations"])
        self.assertEqual(sorted(found), PAIRS, out)
        self.assertEqual(out["violation_count"], 3)
        for p, item in found.items():
            self.assertLess(self.real[p][0], 6)
            self.assertAlmostEqual(item["distance_mils"], self.real[p][0], places=2)
        overlaps = pairs(out["box_overlaps"])
        self.assertEqual(sorted(overlaps), [("OVA", "OVB")])
        self.assertAlmostEqual(overlaps[("OVA", "OVB")]["distance_mils"], self.real[("OVA", "OVB")][0], places=2)

    def test_a_violation_names_the_two_nearest_objects(self):
        out = tool(main.check_placement(None, cmp_designators=["CYA", "CLA"]))
        found = pairs(out["violations"])
        self.assertEqual({p: (i.get("a_object"), i.get("b_object")) for p, i in found.items()},
                         {("CLA", "CLB"): ("pad on Top Layer", "pad on Top Layer"),
                          ("CYA", "CYB"): ("track on Mechanical Layer 15", "track on Mechanical Layer 15")})

    def test_nothing_named_or_selected_checks_the_whole_board(self):
        deselect()
        out = tool(main.check_placement(None))
        self.assertEqual(out.get("checked_count"), len(PARTS), out)
        self.assertEqual(out["checked"], "whole board")
        self.assertEqual(sorted(pairs(out["violations"])), PAIRS)

    def test_a_selection_is_still_what_is_checked(self):
        deselect()
        script("PCBServer.GetCurrentPCBBoard.GetPcbComponentByRefDes('CLB').Selected := True;\nResultText := 'one';")
        out = tool(main.check_placement(None))
        self.assertEqual(out.get("checked_count"), 1, out)
        self.assertEqual(sorted(pairs(out["violations"])), [("CLA", "CLB")])
        self.assertEqual(out["checked"], "selection")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SL1.exists(), f"Altium's example board is not at {SL1}")
class LiveWholeBoardTest(unittest.TestCase):
    """115 parts, a PQ208 and an LCD over other parts: about 15 s, which was
    62 s with every designator given."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="placement_live_")))
        cls.addClassCleanup(shutil.rmtree, tmp, ignore_errors=True)
        board = str(tmp / "placement.PcbDoc")
        shutil.copyfile(SL1, board)
        open_board(board)
        cls.addClassCleanup(close_all_under, str(tmp))
        deselect()

    def test_a_large_board_is_checked_past_the_reply_limit(self):
        count = script("""var
    It : IPCB_BoardIterator;
    N : Integer;
N := 0;
It := PCBServer.GetCurrentPCBBoard.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eComponentObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
Obj1 := It.FirstPCBObject;
while Obj1 <> nil do
begin
    N := N + 1;
    Obj1 := It.NextPCBObject;
end;
PCBServer.GetCurrentPCBBoard.BoardIterator_Destroy(It);
ResultText := IntToStr(N);""").strip()
        # A reply limit shorter than the check: its progress keeps the
        # server waiting
        short = functools.partial(main.altium_bridge.execute_command, timeout=8)
        with mock.patch.object(main.altium_bridge, "execute_command", short):
            out = tool(main.check_placement(None))
        self.assertEqual((out.get("checked"), str(out.get("checked_count"))), ("whole board", count), out)
        self.assertEqual(out["violation_count"], len(out["violations"]))
        self.assertTrue(all(v["distance_mils"] < 6 for v in out["violations"]), out)
        self.assertTrue(all(v["distance_mils"] >= 6 for v in out["box_overlaps"]), out)
        for listed, pair in (("violations", ("JP4", "R21")), ("violations", ("LCD1", "U2")),
                             ("box_overlaps", ("LCD1", "R11"))):
            self.assertAlmostEqual(pairs(out[listed])[pair]["distance_mils"], measured(*pair)[0], places=2)


if __name__ == "__main__":
    unittest.main()
