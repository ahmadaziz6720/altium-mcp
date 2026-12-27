"""Live test of rules switched off in the rules editor (A171). The checkbox
is IPCB_Rule.DRCEnabled; Enabled is True on a rule switched off too, and the
scripts read that: get_pcb_rules listed such a rule as on, and its limit was
used by the silkscreen tools, the auto placer's distance to the board edge
and the reach of check_objects_drc.

A rule switched off is not the dominant one: Altium's FindDominantRuleForObject
and ...ForObjectPair give the next one that is on, which is the one its DRC
applies, and none when every rule of the kind is off. An object check then
had nothing to test with, and said "No violations.".

With every rule off, the query engine answers True to the first question a
new rule is asked, whatever the object (A172): query_objects gave one object
too many, and a scope that matches nothing was counted as matching one.

See tests/live_altium.py for how to run it. It works on a copy of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there), with two tracks and two vias beside the board and, at priority 1, a
rule of each kind with a limit far above the board's own, all switched off;
their scope is one new net, or Altium's online check takes a minute a rule.
Whether a rule is on is read by script, not from the tools.
"""
import asyncio
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, open_board, remove_folder, script,
                               tool)

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")

# Two tracks 20 mil apart and two vias 80 mil apart, of two new nets, right of
# the board; ResultText is their corner, mils from the board origin
OBJECTS = """var
  Board : IPCB_Board;
  Net   : IPCB_Net;
  T     : IPCB_Track;
  V     : IPCB_Via;
  X, Y, I : Integer;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
X := Board.BoardOutline.BoundingRectangle.Right + MilsToCoord(1000);
Y := Board.YOrigin + MilsToCoord(1000);
PCBServer.PreProcess;
for I := 0 to 1 do
begin
  Net := PCBServer.PCBObjectFactory(eNetObject, eNoDimension, eCreate_Default);
  Net.Name := 'LIVE_' + IntToStr(I);
  Board.AddPCBObject(Net);
  T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
  T.x1 := X; T.x2 := X + MilsToCoord(300);
  T.y1 := Y + MilsToCoord(30 * I); T.y2 := T.y1;
  T.Layer := eTopLayer; T.Width := MilsToCoord(10); T.Net := Net;
  Board.AddPCBObject(T);
  V := PCBServer.PCBObjectFactory(eViaObject, eNoDimension, eCreate_Default);
  V.x := X + MilsToCoord(100 * I); V.y := Y + MilsToCoord(500);
  V.LowLayer := eTopLayer; V.HighLayer := eBottomLayer;
  V.Size := MilsToCoord(20); V.HoleSize := MilsToCoord(12); V.Net := Net;
  Board.AddPCBObject(V);
end;
PCBServer.PostProcess;
Board.ViewManager_FullUpdate;
ResultText := IntToStr(Round(CoordToMils(X - Board.XOrigin))) + ' ' + IntToStr(Round(CoordToMils(Y - Board.YOrigin)));
end;"""

# A Board Outline Clearance rule (create_pcb_rule has no such kind)
EDGE_RULE = """var
  Board : IPCB_Board;
  R     : IPCB_Rule;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
PCBServer.PreProcess;
R := PCBServer.PCBRuleFactory(eRule_BoardOutlineClearance);
R.Name := 'Off_edge';
R.Scope1Expression := 'InNet(''LIVE_0'')';
R.Gap := MilsToCoord(%d);
Board.AddPCBObject(R);
PCBServer.PostProcess;
ResultText := IntToStr(Round(CoordToMils(R.GetClearance(eObjectClearanceID_Text, eObjectClearanceID_OutlineEdge))));
end;"""

# The text to edge distance of the board's own rule of that kind, in mils: its
# table's, not its Gap (0)
OWN_EDGE = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  R     : IPCB_Rule;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eRuleObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
R := Iter.FirstPCBObject;
while R <> nil do
begin
  if R.Name = 'BoardOutlineClearance' then
    ResultText := FloatToStr(CoordToMils(R.GetClearance(eObjectClearanceID_Text, eObjectClearanceID_OutlineEdge)));
  R := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
end;"""

# Switches the rules that match a condition on or off; ResultText their number
SWITCH = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  R     : IPCB_Rule;
  Found : TInterfaceList;
  I     : Integer;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Found := TInterfaceList.Create;
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eRuleObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
R := Iter.FirstPCBObject;
while R <> nil do
begin
  if %s then Found.Add(R);
  R := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
PCBServer.PreProcess;
for I := 0 to Found.Count - 1 do
begin
  R := Found.Items[I];
  PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
  R.DRCEnabled := %s;
  PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
end;
PCBServer.PostProcess;
ResultText := IntToStr(Found.Count);
Found.Free;
end;"""

# Each rule's name and checkbox
CHECKBOXES = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  R     : IPCB_Rule;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eRuleObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
R := Iter.FirstPCBObject;
while R <> nil do
begin
  ResultText := ResultText + R.Name + '~' + BoolToStr(R.DRCEnabled, True) + '^';
  R := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
end;"""

# The tracks of a net, by their own properties: kind, net and corner in mils
TRACKS = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  T     : IPCB_Track;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eTrackObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
T := Iter.FirstPCBObject;
while T <> nil do
begin
  if T.Net <> nil then
    if T.Net.Name = '%s' then
      ResultText := ResultText + 'track~' + T.Net.Name + '~'
        + IntToStr(Round(CoordToMils(T.BoundingRectangle.Left - Board.XOrigin))) + '^';
  T := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
end;"""

OFF = {"clearance": {"gap_mils": 500}, "hole_to_hole": {"gap_mils": 600}, "silk_to_silk": {"gap_mils": 300},
       "silk_to_solder_mask": {"gap_mils": 310}, "width": {"min_mils": 90, "max_mils": 100, "preferred_mils": 95},
       "hole_size": {"min_mils": 90, "max_mils": 100}}
EDGE = 3000    # wider than the board
IS_OFF = "Pos('Off_', R.Name) = 1"


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveDisabledRulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="rules_off_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "rules_off.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        open_board(cls.board)
        x, y = (int(v) for v in script(OBJECTS % cls.board).split())
        cls.box = [x - 10, y - 10, x + 310, y + 520]
        for kind, values in OFF.items():
            cls.rule(kind, "Off_" + kind, values, scope1="InNet('LIVE_0')")
        assert script(EDGE_RULE % (cls.board, EDGE)).strip() == str(EDGE)
        cls.switch(IS_OFF, False, len(OFF) + 1)

    @classmethod
    def rule(cls, kind, name, values, **more):
        out = tool(main.create_pcb_rule(None, kind, name, values, board_path=cls.board, **more))
        assert out.get("success"), out

    @classmethod
    def switch(cls, which, on, count=None):
        done = int(script(SWITCH % (cls.board, which, on)))
        assert done and count in (None, done), f"{done} rules switched, not {count}"

    def test_1_rules_are_listed_by_their_checkbox(self):
        boxes = dict(r.strip().split("~") for r in script(CHECKBOXES % self.board).split("^") if r.strip())
        self.assertEqual(sorted(n for n, on in boxes.items() if on == "False"),
                         sorted(["Off_edge"] + ["Off_" + kind for kind in OFF]))
        listed = {r["name"]: str(r["enabled"]) for r in tool(main.get_pcb_rules(None))}
        self.assertEqual({n: on for n, on in listed.items() if on != boxes.get(n)}, {})

    def test_2_the_silkscreen_tools_do_not_use_their_limits(self):
        # The board's own rules: 10 mil, 10 mil and the edge rule's
        own = float(script(OWN_EDGE % self.board).replace(",", "."))
        self.assertLess(own, EDGE)
        board = asyncio.run(main._silk_board(refresh=True))
        self.assertEqual((round(board.s2s, 2), round(board.s2m, 2), round(board.edge, 2)), (10, 10, round(own, 2)))

    def test_3_the_object_check_does_not_reach_by_their_gap(self):
        # Twice the board's 10 mil hole to hole gap, and 11 mil
        out = tool(main.check_objects_drc(None, bbox=self.box, board_path=self.board))
        self.assertEqual(out["objects_checked"], 4, out)
        self.assertEqual(out["search_margin"], 31, out)

    def test_4_the_auto_placer_does_not_keep_their_distance(self):
        def placed():
            out = tool(main.auto_place_silkscreen(None, designators=parts, failed_action="restore",
                                                  second_pass=False, use_saved_settings=False))
            self.assertIn("placed_count", out)
            return out["placed_count"]
        board = asyncio.run(main._silk_board(refresh=True))
        parts = sorted(d for d, c in board.components.items() if c.visible)[:4]
        # The case: with the rule on, no label can keep 3000 mil to the edge
        self.switch("R.Name = 'Off_edge'", True, 1)
        try:
            self.assertEqual(placed(), 0)
        finally:
            self.switch("R.Name = 'Off_edge'", False, 1)
        self.assertGreater(placed(), 0)

    def test_5_the_rule_below_is_the_one_applied(self):
        self.rule("clearance", "Live_Tracks", {"gap_mils": 50}, scope1="IsTrack", scope2="IsTrack", priority=2)
        out = tool(main.which_rule(None, "IsTrack And InNet('LIVE_0')", "IsTrack And InNet('LIVE_1')",
                                   area_a=self.box, area_b=self.box, board_path=self.board))
        self.assertEqual((out["rule"], out["enabled"], out["passes"]), ("Live_Tracks", True, False), out)
        out = tool(main.check_objects_drc(None, bbox=self.box, board_path=self.board))
        self.assertEqual([v["rule"] for v in out["violations"]], ["Live_Tracks"], out)
        self.assertNotIn("kinds_not_checked", out)

    def test_6_a_kind_switched_off_whole_is_not_given_as_clean(self):
        self.switch("(R.RuleKind = eRule_Clearance) or (R.RuleKind = eRule_SilkToSilkClearance)", False)
        out = tool(main.check_objects_drc(None, bbox=self.box, board_path=self.board))
        self.assertEqual(out["violations"], [], out)
        self.assertEqual(out.get("kinds_not_checked"), ["clearance"], out)
        self.assertNotEqual(out["note"], "No violations.")
        x, y = self.box[0], self.box[1] - 500
        out = tool(main.route_path(None, "LIVE_0", [x, y], [[x + 100, y]], layer="Top Layer", width=10,
                                   board_path=self.board))
        self.assertTrue(out["success"], out)
        self.assertEqual(out.get("kinds_not_checked"), ["clearance"], out)
        silk = tool(main.check_silkscreen(None))
        self.assertEqual(silk.get("drc_not_checked"), ["silk_to_silk"], silk)

    def test_7_a_query_with_every_rule_off_gives_only_what_matches(self):
        self.switch("True", False)
        tracks = [tuple(t.strip().split("~")) for t in script(TRACKS % (self.board, "LIVE_0")).split("^") if t.strip()]
        self.assertTrue(tracks)
        with self.subTest("query_objects"):
            out = tool(main.query_objects(None, "IsTrack And InNet('LIVE_0')", board_path=self.board))
            self.assertEqual(sorted((o["kind"], o["net"], str(round(o["left"]))) for o in out["objects"]),
                             sorted(tracks), out)
        with self.subTest("a net that is not there"):
            out = tool(main.query_objects(None, "InNet('LIVE_NONE')", board_path=self.board))
            self.assertEqual(out["matched"], 0, out)
        # The vias, one a net: test_6 routes a second track of LIVE_0. No area,
        # which would leave out the object given too many
        for attempt in range(5):
            with self.subTest("which_rule", attempt=attempt):
                out = tool(main.which_rule(None, "IsVia And InNet('LIVE_0')", "IsVia And InNet('LIVE_1')",
                                           board_path=self.board))
                self.assertTrue(out.get("success"), out)
                self.assertEqual([(out[o]["kind"], out[o]["net"]) for o in ("object_a", "object_b")],
                                 [("via", "LIVE_0"), ("via", "LIVE_1")], out)
        with self.subTest("a name Altium does not know is still refused"):
            out = tool(main.query_objects(None, "InPad('Z')", board_path=self.board))
            self.assertIn("InPad", out.get("error", ""), out)

    def test_8_a_scope_that_matches_nothing_is_counted_so_with_every_rule_off(self):
        self.switch("True", False)
        out = tool(main.create_pcb_rule(None, "width", "Live_None",
                                        {"min_mils": 5, "max_mils": 50, "preferred_mils": 10},
                                        scope1="InNet('LIVE_NONE')", board_path=self.board))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(out["scope_matches"].split()[0], "0", out)


if __name__ == "__main__":
    unittest.main()
