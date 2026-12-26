"""Live test of set_designator_positions with only visible (A123).

A placement with only visible changes nothing but the visibility. A bottom
designator turned to 90 by the tool (not one of the readable 0/270 there) was
turned back to 0 by a hide with only {"designator": ..., "visible": false},
because the default "readable current rotation" was applied to it.

See tests/live_altium.py for how to run it. It works on a copy of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there). The designator's rotation, visibility and box centre are read from
Altium by script, never from the tool's result.
"""
import asyncio
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, open_board,
                               remove_folder, script, tool)

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")


def first_bottom_designator(board):
    """The first visible designator on the bottom overlay, read by script."""
    return script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    C : IPCB_Component;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eComponentObject));
It.AddFilter_LayerSet(MkSet(eBottomLayer));
It.AddFilter_Method(eProcessAll);
C := It.FirstPCBObject;
while (C <> nil) and (S = '') do
begin
    if C.NameOn and (C.Name.Layer = eBottomOverlay) then
        S := C.Name.Text;
    C := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""").strip()


def designator_state(board, des):
    """(rotation, visible, box centre x, y in mils from the origin), by script."""
    out = script(f"""var
    Board : IPCB_Board;
    C : IPCB_Component;
    R : TCoordRect;
Board := PCBServer.GetPCBBoardByPath('{board}');
C := Board.GetPcbComponentByRefDes('{des}');
R := C.Name.BoundingRectangle;
ResultText := FloatToStr(C.Name.Rotation) + '|' + BoolToStr(C.NameOn, True) + '|'
    + FloatToStr(CoordToMils((R.Left + R.Right) / 2 - Board.XOrigin)) + '|'
    + FloatToStr(CoordToMils((R.Bottom + R.Top) / 2 - Board.YOrigin));""")
    f = out.strip().replace(",", ".").split("|")
    return float(f[0]), f[1] == "True", float(f[2]), float(f[3])


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveDesignatorVisibilityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="des_visible_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "des_visible.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        open_board(cls.board)
        cls.addClassCleanup(close_all_under, str(tmp))
        cls.des = first_bottom_designator(cls.board)
        assert cls.des, "no visible bottom designator on the board"
        asyncio.run(main._silk_board(refresh=True))
        out = tool(main.set_designator_positions(None, [{"designator": cls.des, "rotation": 90}], verify=False))
        assert cls.des in out.get("designators", {}), out
        cls.before = designator_state(cls.board, cls.des)
        # Set up as meant: the bottom designator stands at 90, shown
        assert cls.before[0] == 90 and cls.before[1], cls.before

    def test_hide_and_show_with_only_visible(self):
        out = tool(main.set_designator_positions(None, [{"designator": self.des, "visible": False}], verify=False))
        self.assertEqual(out["designators"].get(self.des), {"hidden": True}, out)
        rot, shown, x, y = designator_state(self.board, self.des)
        self.assertFalse(shown, "the hide did not hide it")
        self.assertEqual(rot, 90, f"a placement with only visible turned the bottom designator from 90 to {rot:g}")
        self.assertAlmostEqual(x, self.before[2], delta=1)
        self.assertAlmostEqual(y, self.before[3], delta=1)

        tool(main.set_designator_positions(None, [{"designator": self.des, "visible": True}], verify=False))
        rot, shown, x, y = designator_state(self.board, self.des)
        self.assertTrue(shown, "the show did not show it")
        self.assertEqual(rot, 90, f"a placement with only visible turned the bottom designator from 90 to {rot:g}")
        self.assertAlmostEqual(x, self.before[2], delta=1)
        self.assertAlmostEqual(y, self.before[3], delta=1)


    def test_auto_place_leaves_hidden_designators_out_of_placed_count(self):
        # A105 (e): a hidden designator was counted as placed without a try
        names = [d for d in script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    C : IPCB_Component;
    S : String;
    N : Integer;
Board := PCBServer.GetPCBBoardByPath('{self.board}');
S := '';
N := 0;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eComponentObject));
It.AddFilter_LayerSet(MkSet(eTopLayer, eBottomLayer));
It.AddFilter_Method(eProcessAll);
C := It.FirstPCBObject;
while (C <> nil) and (N < 6) do
begin
    if C.NameOn and (C.Name.Text <> '{self.des}') then
    begin
        S := S + C.Name.Text + '|';
        N := N + 1;
    end;
    C := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""").strip().split("|") if d]
        self.assertEqual(len(names), 6, names)
        hidden = names[:4]
        out = tool(main.set_designator_positions(None, [{"designator": d, "visible": False} for d in hidden],
                                                 verify=False))
        self.assertEqual(set(out.get("designators", {})), set(hidden), out)
        self.assertEqual([designator_state(self.board, d)[1] for d in names], [False] * 4 + [True] * 2)
        out = tool(main.auto_place_silkscreen(None, designators=names, unhide_all=False, auto_hide=[],
                                              use_saved_settings=False))
        self.assertEqual([designator_state(self.board, d)[1] for d in hidden], [False] * 4)
        self.assertEqual(out["placed_count"] + out["failed_count"], 2, out)
        self.assertEqual(out["hidden_count"], 4, out)
        self.assertNotIn("auto_hidden", out)
        checked = tool(main.check_silkscreen(None))
        self.assertGreaterEqual(checked["hidden_count"], 4, checked)
        self.assertNotIn("hidden", checked, "every hidden designator named again")
        asked = tool(main.check_silkscreen(None, designators=names))
        self.assertEqual(asked["hidden"], sorted(hidden), asked)


if __name__ == "__main__":
    unittest.main()
