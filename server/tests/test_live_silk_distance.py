"""Live test of the distance given for a pair with a text in it (A174).

Altium's PrimPrimDistance measures a text by its box: half a stroke beyond
the ink, one figure for every track on a line below it, and 99999 mil for a
text and a pad. check_silkscreen and which_rule gave that as the distance,
where the DRC gives another for the same violation. The figure is now the
violation's own.

See tests/live_altium.py for how to run it. It works on a copy of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there), its batch DRC given the silkscreen kinds. Beside the board: a
designator in Altium's stroke font with a track on each side, at four
distances from its box, and a pad; one in a TrueType font with three tracks
on one line below it. A third designator is 3 mil inside the board's right
edge. What the figures should be is read by script from the violations a
batch DRC leaves on the board, not from a tool; the edge's is known from
where the designator was put, as that DRC lists none for it.
"""
import asyncio
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, open_board, remove_folder, script,
                               tool)
from tests.test_live_drc import WIFI, add_to_batch
from tests.test_live_silk_vias import top_designators

if LIVE:
    import main
    import win32api

# The objects; ResultText is the stroke text's box, mils from the board origin
OBJECTS = """var
  Board : IPCB_Board;
  O, R  : TCoordRect;
  P     : IPCB_Pad;
  X, Y, I, W, L : Integer;

procedure AddTrack(X1, Y1, X2, Y2 : Integer);
var
  T : IPCB_Track;
begin
  T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
  T.Layer := eTopOverlay; T.Width := W;
  T.x1 := X1; T.y1 := Y1; T.x2 := X2; T.y2 := Y2;
  Board.AddPCBObject(T);
end;

procedure MoveName(Name : String; NewX, NewY : Integer; TrueType : Boolean);
var
  C : IPCB_Component;
begin
  C := Board.GetPcbComponentByRefDes(Name);
  PCBServer.SendMessageToRobots(C.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
  C.NameAutoPosition := eAutoPos_Manual;
  C.Name.Rotation := 0;
  if TrueType then begin C.Name.UseTTFonts := True; C.Name.FontName := 'Arial'; end;
  C.Name.MoveToXY(NewX, NewY);
  PCBServer.SendMessageToRobots(C.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
  R := C.Name.BoundingRectangle;
end;

begin
Board := PCBServer.GetPCBBoardByPath('%(board)s');
O := Board.BoardOutline.BoundingRectangle;
X := O.Right + MilsToCoord(1000);
Y := O.Bottom;
W := MilsToCoord(4);
PCBServer.PreProcess;

MoveName('%(stroke)s', X, Y, False);
ResultText := IntToStr(Round(CoordToMils(R.Left - Board.XOrigin))) + ' ' +
  IntToStr(Round(CoordToMils(R.Bottom - Board.YOrigin))) + ' ' +
  IntToStr(Round(CoordToMils(R.Right - Board.XOrigin))) + ' ' +
  IntToStr(Round(CoordToMils(R.Top - Board.YOrigin)));
AddTrack(R.Left - MilsToCoord(5) - W div 2, R.Bottom, R.Left - MilsToCoord(5) - W div 2, R.Top);
AddTrack(R.Right + MilsToCoord(12) + W div 2, R.Bottom, R.Right + MilsToCoord(12) + W div 2, R.Top);
AddTrack(R.Left, R.Bottom - MilsToCoord(18) - W div 2, R.Right, R.Bottom - MilsToCoord(18) - W div 2);
AddTrack(R.Left, R.Top + MilsToCoord(24) + W div 2, R.Right, R.Top + MilsToCoord(24) + W div 2);
P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);
P.Layer := eTopLayer; P.TopShape := eRectangular; P.HoleSize := 0;
P.TopXSize := MilsToCoord(6); P.TopYSize := MilsToCoord(6);
P.x := (R.Left + R.Right) div 2; P.y := R.Top + MilsToCoord(14);
Board.AddPCBObject(P);

MoveName('%(truetype)s', X, Y + MilsToCoord(500), True);
L := (R.Right - R.Left) div 3;
for I := 0 to 2 do
  AddTrack(R.Left + L * I + W, R.Bottom - MilsToCoord(8) - W div 2,
           R.Left + L * (I + 1) - W, R.Bottom - MilsToCoord(8) - W div 2);

MoveName('%(edge)s', X, (O.Bottom + O.Top) div 2, False);
MoveName('%(edge)s', X + O.Right - MilsToCoord(3) - R.Right, (O.Bottom + O.Top) div 2, False);

PCBServer.PostProcess;
Board.ViewManager_FullUpdate;
end;"""

# Objects 60 to 102 mil from the stroke designator's box: a silk track, a pad,
# and a pad whose copper is just over 100 mil away, its mask opening within it
FAR = """var
  Board : IPCB_Board;
  R     : TCoordRect;
  T     : IPCB_Track;

procedure AddPad(CX, CY : Integer);
var
  P : IPCB_Pad;
begin
  P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);
  P.Layer := eTopLayer; P.TopShape := eRectangular; P.HoleSize := 0;
  P.TopXSize := MilsToCoord(6); P.TopYSize := MilsToCoord(6);
  P.x := CX; P.y := CY;
  Board.AddPCBObject(P);
end;

begin
Board := PCBServer.GetPCBBoardByPath('%(board)s');
R := Board.GetPcbComponentByRefDes('%(stroke)s').Name.BoundingRectangle;
PCBServer.PreProcess;
T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
T.Layer := eTopOverlay; T.Width := MilsToCoord(4);
T.x1 := R.Left - MilsToCoord(62); T.y1 := R.Bottom; T.x2 := T.x1; T.y2 := R.Top;
Board.AddPCBObject(T);
AddPad(R.Right + MilsToCoord(73), (R.Bottom + R.Top) div 2);
AddPad((R.Left + R.Right) div 2, R.Bottom - MilsToCoord(105));
PCBServer.PostProcess;
Board.ViewManager_FullUpdate;
end;"""

# A designator's box, mils from the board origin
BOX = """var
  Board : IPCB_Board;
  R     : TCoordRect;
begin
Board := PCBServer.GetPCBBoardByPath('%(board)s');
R := Board.GetPcbComponentByRefDes('%(text)s').Name.BoundingRectangle;
ResultText := IntToStr(Round(CoordToMils(R.Left - Board.XOrigin))) + ' ' +
  IntToStr(Round(CoordToMils(R.Bottom - Board.YOrigin))) + ' ' +
  IntToStr(Round(CoordToMils(R.Right - Board.XOrigin))) + ' ' +
  IntToStr(Round(CoordToMils(R.Top - Board.YOrigin)));
end;"""

# The descriptor of each violation on the board
VIOLATIONS = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  V     : IPCB_Violation;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eViolationObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
V := Iter.FirstPCBObject;
while V <> nil do
begin
  ResultText := ResultText + V.Descriptor + '^';
  V := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
end;"""


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveSilkDistanceTest(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="silk_distance_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "silk_distance.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        kinds = script("ResultText := IntToStr(eRule_SilkToSilkClearance) + ' ' + "
                       "IntToStr(eRule_SilkToSolderMaskClearance);")
        add_to_batch(cls.board, {int(k) for k in kinds.split()})
        open_board(cls.board)
        cls.stroke, cls.truetype, cls.edge = (d for d, _, _ in top_designators(cls.board)[:3])
        cls.box = [int(v) for v in script(OBJECTS % {"board": cls.board, "stroke": cls.stroke,
                                                     "truetype": cls.truetype, "edge": cls.edge}).split()]
        for text in (cls.stroke, cls.truetype):
            cls.rule("silk_to_silk", "Live_Silk_" + text, 30, f"InComponent('{text}')")
        cls.rule("silk_to_solder_mask", "Live_Mask", 30, f"InComponent('{cls.stroke}')")
        cls.read_drc()

    @classmethod
    def rule(cls, kind, name, gap, scope):
        out = tool(main.create_pcb_rule(None, kind, name, {"gap_mils": gap}, scope1=scope, board_path=cls.board,
                                        priority=1, replace=True))
        assert out.get("success"), out

    @classmethod
    def read_drc(cls):
        assert tool(main.run_drc(None, cls.board)).get("ran")
        cls.found = {" ".join(v.split()) for v in script(VIOLATIONS % cls.board).split("^") if v.strip()}

    def drc(self, kind, text):
        """The figures in mils, to 2 decimals, of the DRC's violations of
        this kind with this text; None for a collision."""
        figures = []
        for v in self.found:
            if v.startswith(kind) and f'Text "{text}"' in v:
                m = re.search(r": \((?:Collision|([\d.]+)(mm|mil))\b", v)
                self.assertTrue(m, v)
                figures.append(m.group(1) and round(float(m.group(1)) / (0.0254 if m.group(2) == "mm" else 1), 2))
        return sorted(figures, key=lambda f: f or 0)

    def silk(self, text, rule):
        """The figures of check_silkscreen's lines of this rule for a text."""
        lines = [line for line in tool(main.check_silkscreen(None, designators=[text]))["drc"].get(text, [])
                 if line.startswith(rule + ":")]
        figures = [re.search(r"\(([\d.]+) mil\)", line) for line in lines]
        return sorted((m and float(m.group(1)) for m in figures), key=lambda f: f or 0)

    def test_1_four_tracks_at_four_distances(self):
        expected = self.drc("Silk To Silk", self.stroke)
        self.assertEqual(len(set(expected)), 4, self.found)
        self.assertEqual(self.silk(self.stroke, "silk_to_silk"), expected)

    def test_2_tracks_on_one_line_have_their_own_distance(self):
        expected = self.drc("Silk To Silk", self.truetype)
        self.assertEqual((len(expected), len(set(expected)) > 1), (3, True), self.found)
        self.assertEqual(self.silk(self.truetype, "silk_to_silk"), expected)

    def test_3_the_board_edge(self):
        # Altium itself measures to the box here, which the setup put 3 mil in
        found = self.silk(self.edge, "board_edge")
        self.assertEqual(len(found), 1, found)
        self.assertAlmostEqual(found[0], 3, delta=0.05)
        # Off the board: a collision to Altium, not a distance to the edge
        self.assertEqual(self.silk(self.stroke, "board_edge"), [None])

    def which(self, text, other, area, kind):
        return tool(main.which_rule(None, f"IsText And IsDesignator And InComponent('{text}')", other, kind,
                                    area_b=area, board_path=self.board))

    def test_4_which_rule(self):
        x1, y1, x2, y2 = self.box
        left = [x1 - 8, y1, x1 - 6, y2]
        out = self.which(self.stroke, "IsTrack", left, "silk_to_silk")
        self.assertFalse(out["passes"], out)
        self.assertEqual(round(out["distance_mils"], 2), self.drc("Silk To Silk", self.stroke)[0], out)
        out = self.which(self.stroke, "IsPad", [x1, y2 + 1, x2, y2 + 30], "silk_to_mask")
        self.assertFalse(out["passes"], out)
        self.assertEqual([round(out["distance_mils"], 2)], self.drc("Silk To Solder Mask", self.stroke), out)
        # A pair that passes has no violation to read: the box's, said so
        out = self.which(self.edge, "IsTrack", left, "silk_to_silk")
        self.assertTrue(out["passes"], out)
        self.assertNotIn("distance_mils", out)
        self.assertGreater(out["distance_to_text_box_mils"], 900, out)

    def test_5_a_limit_of_100_mil(self):
        for text in (self.stroke, self.truetype):
            self.rule("silk_to_silk", "Live_Silk_" + text, 100, f"InComponent('{text}')")
        self.read_drc()
        for text, count in ((self.stroke, 4), (self.truetype, 3)):
            expected = self.drc("Silk To Silk", text)
            self.assertEqual(len(expected), count, self.found)
            self.assertEqual(self.silk(text, "silk_to_silk"), expected)

    def test_6_pairs_beyond_30_mil(self):
        # The limits set here, so the test stands without test_5
        for text in (self.stroke, self.truetype):
            self.rule("silk_to_silk", "Live_Silk_" + text, 100, f"InComponent('{text}')")
        # The text alone: with all of its part in scope, the mask pairs fill the
        # DRC's limit of violations and it lists no silk pair
        self.rule("silk_to_solder_mask", "Live_Mask", 100, f"IsDesignator And InComponent('{self.stroke}')")
        script(FAR % {"board": self.board, "stroke": self.stroke})
        self.read_drc()
        silk = self.drc("Silk To Silk", self.stroke)
        mask = self.drc("Silk To Solder Mask", self.stroke)
        self.assertTrue(any(f and 30 < f < 100 for f in silk), self.found)
        self.assertTrue(any(f and 30 < f < 100 for f in mask), self.found)
        self.assertEqual(self.silk(self.stroke, "silk_to_silk"), silk)
        self.assertEqual(len(self.silk(self.stroke, "silk_to_mask")), len(mask), (mask, self.found))
        # A label block's line, 60 mil above the same designator
        x1, _, x2, y2 = self.text_box(self.stroke)
        out = main.altium_bridge.execute_command("edit_silk_graphics", {
            "items": [f"+T|T|{x1}|{y2 + 62}|{x2}|{y2 + 62}|4"], "board": self.board.replace("\\", "/")})
        out = asyncio.run(out)
        self.assertTrue(out.get("success"), out)
        result = out["result"]
        result = json.loads(result) if isinstance(result, str) else result
        self.assertEqual(result["created_count"], 1, result)
        self.assertIn(("silk_to_silk", self.stroke),
                      [(v["rule"], v["detail"]) for v in result["violations"]], result)

    def text_box(self, text):
        """A designator's box, mils from the board origin."""
        return [float(v) for v in script(BOX % {"board": self.board, "text": text}).split()]


if __name__ == "__main__":
    unittest.main()
