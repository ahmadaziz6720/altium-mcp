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

A179: the copper a solder mask opening bares beside a pad (a track into it, a
pour over it) counts against the silk to solder mask rule in the DRC, and
check_silkscreen and a label block's line did not ask about it.
"""
import asyncio
import collections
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

# A pad of 40 x 120 mil at a point, mils from the board origin
PAD = """var
  Board : IPCB_Board;
  P     : IPCB_Pad;
begin
Board := PCBServer.GetPCBBoardByPath('%(board)s');
PCBServer.PreProcess;
P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);
P.Layer := eTopLayer; P.TopShape := eRectangular; P.HoleSize := 0;
P.TopXSize := MilsToCoord(40); P.TopYSize := MilsToCoord(120);
P.x := Board.XOrigin + MilsToCoord(%(x)d); P.y := Board.YOrigin + MilsToCoord(%(y)d);
Board.AddPCBObject(P);
PCBServer.PostProcess;
Board.ViewManager_FullUpdate;
end;"""

# A designator of the example board with a pour over a pad near it
POURED = "C11"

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
        out = tool(main.run_drc(None, cls.board))
        assert out.get("ran"), out
        cls.found = {" ".join(v.split()) for v in script(VIOLATIONS % cls.board).split("^") if v.strip()}
        return out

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
        result = self.edit_silk(f"+T|T|{x1}|{y2 + 62}|{x2}|{y2 + 62}|4")
        self.assertIn(("silk_to_silk", self.stroke),
                      [(v["rule"], v["detail"]) for v in result["violations"]], result)

    def bared(self, silk):
        """How many objects of each kind the DRC's silk to solder mask
        violations name beside this silk object."""
        kinds = collections.Counter()
        for v in self.found:
            if v.startswith("Silk To Solder Mask") and silk in v:
                one, two = v.split(" Between ")[1].split(" [")[0].split(" And ")
                kind = (one if "Overlay" in two else two).split()[0]
                kinds[{"Area": "Fill", "Polygon": "PolyRegion", "Region": "PolyRegion"}.get(kind, kind)] += 1
        return kinds

    def test_7_copper_in_a_mask_opening(self):
        # A pad 60 mil left of a text; over it, on the text's side, a track,
        # an arc, a fill and a region. Beside them copper in no opening and on
        # the other side. A silk line of a label block left of the pad.
        for text in (self.stroke, self.truetype):       # out of the DRC's 30
            self.rule("silk_to_silk", "Live_Silk_" + text, 1, f"InComponent('{text}')")
        x1, y1, x2, y2 = (round(v) for v in self.text_box(self.truetype))
        x, y = x1 - 80, (y1 + y2) // 2
        script(PAD % {"board": self.board, "x": x, "y": y})
        top, bottom = {"net": "", "layer": "Top Layer"}, {"net": "", "layer": "Bottom Layer"}
        out = tool(main.place_copper(
            None, board_path=self.board,
            tracks=[{**top, "width": 6, "start": [x, y], "end": [x1 - 20, y]},
                    {**top, "width": 6, "start": [x1, y], "end": [x2, y]},
                    {**bottom, "width": 6, "start": [x, y], "end": [x1, y]}],
            arcs=[{**top, "width": 6, "center": [x, y + 40], "radius": 15, "start_angle": 0, "end_angle": 180}],
            fills=[{**top, "corner1": [x - 5, y - 30], "corner2": [x + 5, y - 20], "rotation": 0}],
            regions=[{**top, "outline": [[x - 5, y + 10], [x + 5, y + 10], [x + 5, y + 20], [x - 5, y + 20]]}]))
        self.assertTrue(out.get("success"), out)
        line = f"T|T|{x - 60}|{y - 50}|{x - 60}|{y + 50}|5"
        for scope2, expected in (("All", {"Pad": 1, "Track": 1, "Arc": 1, "Fill": 1, "PolyRegion": 1}),
                                 ("IsPad", {"Pad": 1})):
            with self.subTest(scope2=scope2):
                self.mask_rules(scope2)
                drawn = self.edit_silk(*(["-" + line] if scope2 == "IsPad" else []), "+" + line)
                self.assertNotIn("complete", self.read_drc(), self.found)
                self.assertEqual(self.bared(f'Text "{self.truetype}"'), expected, self.found)
                poured = self.bared(f'Text "{POURED}"')
                self.assertEqual(poured["PolyRegion"] > 0, scope2 == "All", self.found)
                missed = {}
                for text, kinds in ((self.truetype, expected), (POURED, poured)):
                    lines = tool(main.check_silkscreen(None, designators=[text]))["drc"].get(text, [])
                    listed = collections.Counter(v.split()[1] for v in lines if v.startswith("silk_to_mask"))
                    if listed != kinds:
                        missed[text] = (dict(listed), dict(kinds))
                # The line, by its x in mm, as this board's DRC writes it
                kinds = self.bared(f"Track ({round((x - 60) * 0.0254, 3):g}mm,")
                self.assertEqual(kinds, expected, self.found)
                listed = collections.Counter(v["object"] for v in drawn["violations"] if v["rule"] == "silk_to_mask")
                if listed != kinds:
                    missed["the line"] = (dict(listed), dict(kinds))
                self.assertEqual(missed, {}, "(listed, the DRC's)")

    def mask_rules(self, scope2):
        """The two texts and the 5 mil line alone in scope: with more, the
        DRC stops at this board's limit of 30 violations."""
        for name, gap, scope1 in (
                ("Live_Mask", 90, f"IsDesignator And InComponent('{self.truetype}')"),
                ("Live_Mask_Line", 90, "IsTrack And OnSilkscreen And Not InAnyComponent And "
                                       "(AsMils(Width) > 4.5) And (AsMils(Width) < 5.5)"),
                ("Live_Mask_Poured", 30, f"IsDesignator And InComponent('{POURED}')")):
            out = tool(main.create_pcb_rule(None, "silk_to_solder_mask", name, {"gap_mils": gap}, scope1=scope1,
                                            scope2=scope2, board_path=self.board, priority=1, replace=True))
            self.assertTrue(out.get("success"), out)

    def edit_silk(self, *items):
        """A label block's silk drawn, or removed and drawn again; the
        script's result."""
        out = asyncio.run(main.altium_bridge.execute_command("edit_silk_graphics", {
            "items": list(items), "board": self.board.replace("\\", "/")}))
        self.assertTrue(out.get("success"), out)
        result = json.loads(out["result"]) if isinstance(out["result"], str) else out["result"]
        self.assertEqual((result["created_count"], result["not_found"]), (1, []), result)
        return result

    def text_box(self, text):
        """A designator's box, mils from the board origin."""
        return [float(v) for v in script(BOX % {"board": self.board, "text": text}).split()]


if __name__ == "__main__":
    unittest.main()
