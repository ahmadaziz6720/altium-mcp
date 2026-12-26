"""Live test of vias whose solder mask a rule closes, in the silk tools (A93).

A via under a solder mask expansion rule with a negative expansion of at
least its radius has no mask opening: Altium tents it. check_silkscreen,
view_silkscreen, get_designator_options and set_designator_positions' verify
still reported it as an open via ("over 1 open via", "... mil from via"),
because the board export ignored a negative expansion and sent the via's
full size as its opening.

See tests/live_altium.py for how to run it. It works on a copy of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there): two vias are placed at the centres of two designators, a 24 mil one
and an 80 mil one, and a rule IsVia at -30 mil is made by create_pcb_rule.
What the board holds is read from Altium by script: the small via's mask is
closed (24 + 2 * -30 < 0), the large one keeps a 20 mil opening. The tools'
results are what is under test, against that.
"""
import asyncio
import json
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
SMALL, LARGE = 24, 80      # via diameters, mils
EXPANSION = -30            # the rule's, mils


def top_designators(board):
    """Each visible top-side designator's text box centre, mils from the
    board origin, read by script, in the board's order."""
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    C : IPCB_Component;
    R : TCoordRect;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eComponentObject));
It.AddFilter_LayerSet(MkSet(eTopLayer));
It.AddFilter_Method(eProcessAll);
C := It.FirstPCBObject;
while C <> nil do
begin
    if C.NameOn and (C.Name.Layer = eTopOverlay) then
    begin
        R := C.Name.BoundingRectangle;
        S := S + C.Name.Text + '|' + IntToStr(Round(CoordToMils((R.Left + R.Right) / 2 - Board.XOrigin))) + '|'
               + IntToStr(Round(CoordToMils((R.Bottom + R.Top) / 2 - Board.YOrigin))) + #13#10;
    end;
    C := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
    found = []
    for line in out.splitlines():
        f = line.strip().split("|")
        if len(f) == 3:
            found.append((f[0], int(f[1]), int(f[2])))
    return found


def via_masks(board, points):
    """For the vias at points ((x, y) in mils from the origin): their size,
    the mask expansion Altium applies to them and whether they are tented on
    top, read by script."""
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eViaObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    S := S + IntToStr(Round(CoordToMils(P.x - Board.XOrigin))) + '|' + IntToStr(Round(CoordToMils(P.y - Board.YOrigin)))
           + '|' + FloatToStr(CoordToMils(P.Size)) + '|' + FloatToStr(CoordToMils(P.SolderMaskExpansion))
           + '|' + BoolToStr(P.IsTenting_Top, True) + #13#10;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
    vias = {}
    for line in out.splitlines():
        f = line.strip().replace(",", ".").split("|")
        if len(f) == 5 and (int(f[0]), int(f[1])) in points:
            vias[(int(f[0]), int(f[1]))] = (float(f[2]), float(f[3]), f[4] == "True")
    return vias


def via_problems(problems):
    return [p for p in problems if "via" in p.lower()]


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveSilkViasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="silk_vias_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "silk_vias.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        open_board(cls.board)
        cls.addClassCleanup(close_all_under, str(tmp))
        tops = top_designators(cls.board)
        assert len(tops) >= 2, tops
        (cls.small, sx, sy), (cls.large, lx, ly) = tops[0], tops[1]
        cls.points = {(sx, sy): SMALL, (lx, ly): LARGE}
        out = tool(main.place_copper(None, vias=[{"net": "", "x": x, "y": y, "diameter": d, "hole": d // 2}
                                                 for (x, y), d in cls.points.items()],
                                     board_path=cls.board))
        assert out.get("success") and out.get("vias") == 2, out
        # Before the rule both vias are open, and the tools say so: the case
        # is set up as meant
        cls.before = tool(main.check_silkscreen(None, designators=[cls.small, cls.large]))
        out = tool(main.create_pcb_rule(None, "solder_mask_expansion", "A93_TentVias",
                                        {"expansion_mils": EXPANSION}, scope1="IsVia", board_path=cls.board))
        assert out.get("success"), out

    def test_1_board_state(self):
        for d in (self.small, self.large):
            self.assertTrue(via_problems(self.before["quality"].get(d, [])),
                            f"{d}: the via under it is not reported before the rule: {self.before}")
        vias = via_masks(self.board, self.points)
        self.assertEqual(len(vias), 2, vias)
        for point, (size, expansion, tented) in vias.items():
            self.assertEqual(size, self.points[point])
            self.assertEqual(expansion, EXPANSION, "the rule does not reach the via")
            self.assertFalse(tented)
        # The small via's mask is closed by the rule, the large one's is not
        self.assertLessEqual(SMALL + 2 * EXPANSION, 0)
        self.assertGreater(LARGE + 2 * EXPANSION, 0)

    def test_2_check_silkscreen(self):
        out = tool(main.check_silkscreen(None, designators=[self.small, self.large]))
        self.assertEqual(via_problems(out["quality"].get(self.small, [])), [],
                         f"check_silkscreen reports a via whose mask the rule closes: {out['quality']}")
        self.assertEqual(via_problems(out["drc"].get(self.small, [])), [], out["drc"])
        self.assertTrue(via_problems(out["quality"].get(self.large, [])),
                        f"the via with a 20 mil opening is no longer reported: {out['quality']}")

    def test_3_view_silkscreen(self):
        info = tool_text(main.view_silkscreen(None, designators=[self.small], refresh=True))
        self.assertEqual(via_problems(info["problems"].get(self.small, [])), [],
                         f"view_silkscreen reports a via whose mask the rule closes: {info['problems']}")

    def test_4_get_designator_options(self):
        out = tool_text(main.get_designator_options(None, [self.small, self.large], count=1, refresh=True))
        cur = out["designators"]
        self.assertEqual(via_problems(cur[self.small]["current"]["problems"]), [],
                         f"get_designator_options reports a via whose mask the rule closes: {cur[self.small]}")
        self.assertTrue(via_problems(cur[self.large]["current"]["problems"]),
                        f"the via with a 20 mil opening is no longer reported: {cur[self.large]}")

    def test_5_set_designator_positions_verify(self):
        asyncio.run(main._silk_board(refresh=True))
        (x, y), = [p for p, d in self.points.items() if d == SMALL]
        out = tool(main.set_designator_positions(None, [{"designator": self.small, "x": x, "y": y}]))
        verdict = out["designators"][self.small]
        self.assertEqual(via_problems(verdict["problems"]), [],
                         f"set_designator_positions' verify reports a via whose mask the rule closes: {verdict}")


def tool_text(coro):
    """A tool that returns its JSON and images: the JSON as a dict."""
    out = asyncio.run(coro)
    if isinstance(out, str):
        return json.loads(out)
    return json.loads(out[0])


if __name__ == "__main__":
    unittest.main()
