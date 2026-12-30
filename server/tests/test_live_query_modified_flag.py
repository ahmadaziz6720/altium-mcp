"""Live test of the modified mark of a board around the calls that keep it and
put it back (A194), in a running Altium Designer.

QueryModifiedFlag and QueryPutModifiedFlag read IServerDocument.Modified in a
condition, which reads False in a script whatever the mark is (A62): the mark
kept before was always "not modified", and putting that back cleared it, so a
query, a count of a rule's scopes or a route taken off left a board with
unsaved changes marked unmodified.

See tests/live_altium.py for how to run it. It works on a copy of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there), with two new nets and a track of the second beside the board. The mark
is set, and read, by this test's own scripts.
"""
import asyncio
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, modified, open_board,
                               remove_folder, script, tool)

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")

# Two new nets and a vertical track of the second beside the board, saved;
# ResultText is the point, mils from the board origin, where a route of the
# first starts to cross that track 150 mil on
SETUP = """var
  Board : IPCB_Board;
  Net   : IPCB_Net;
  T     : IPCB_Track;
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
end;
T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
T.x1 := X + MilsToCoord(150); T.x2 := T.x1;
T.y1 := Y - MilsToCoord(100); T.y2 := Y + MilsToCoord(100);
T.Layer := eTopLayer; T.Width := MilsToCoord(10); T.Net := Net;
Board.AddPCBObject(T);
PCBServer.PostProcess;
Board.ViewManager_FullUpdate;
Client.GetDocumentByPath(Board.FileName).DoFileSave('');
ResultText := IntToStr(Round(CoordToMils(X - Board.XOrigin))) + ' ' + IntToStr(Round(CoordToMils(Y - Board.YOrigin)));
end;"""

# How many tracks the first net has on the board
TRACKS_OF_FIRST = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  T     : IPCB_Track;
  N     : Integer;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
N := 0;
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eTrackObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
T := Iter.FirstPCBObject;
while T <> nil do
begin
  if T.Net <> nil then
    if T.Net.Name = 'LIVE_0' then N := N + 1;
  T := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
ResultText := IntToStr(N);
end;"""


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveQueryModifiedFlagTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="modified_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "mark.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        open_board(cls.board)
        cls.x, cls.y = (int(v) for v in script(SETUP % cls.board).split())

    def keeps_the_mark(self, call):
        """call() on a board not modified before it and on one that was: the
        mark after it is the mark before it."""
        for before in (False, True):
            with self.subTest(modified_before=before):
                script(f"Client.GetDocumentByPath('{self.board}').SetModified({before});\nResultText := 'set';")
                self.assertEqual(modified(self.board), before, "the case was not set up")
                call()
                self.assertEqual(modified(self.board), before, "the mark after the call")

    def test_query_objects_keeps_the_mark(self):
        def call():
            out = tool(main.query_objects(None, "IsVia", limit=0, board_path=self.board))
            self.assertGreater(out["matched"], 0, out)
        self.keeps_the_mark(call)

    def test_counting_a_rules_scopes_keeps_the_mark(self):
        def call():
            # create_pcb_rule's count alone: the rule it then adds marks the board by itself
            out, error = asyncio.run(main._run_query("count_rule_scopes", {
                "scope1": "IsVia", "scope2": "IsPad", "rule_kind": "clearance", "rule_name": "A194_Live",
                "replace": "false", "priority": 0, "board_path": self.board}))
            self.assertEqual(error, "")
            self.assertGreater(out["scope1"], 0, out)
        self.keeps_the_mark(call)

    def test_a_route_taken_off_keeps_the_mark(self):
        def call():
            out = tool(main.route_path(None, "LIVE_0", [self.x, self.y], [[self.x + 300, self.y]],
                                       layer="Top Layer", width=10, undo_on_violation=True, board_path=self.board))
            self.assertTrue(out.get("removed_again"), out)
            self.assertEqual(script(TRACKS_OF_FIRST % self.board).strip(), "0")
        self.keeps_the_mark(call)


if __name__ == "__main__":
    unittest.main()
