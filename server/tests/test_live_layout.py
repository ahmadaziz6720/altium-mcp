"""Live test of get_layout(include_touching=true) in a running Altium
Designer (A6): a pour that reaches beyond the area is given by its net,
layer and bounding box, not with its whole outline. And of place_components'
reply (A105 (a)): the parts not as asked, not every part. A part asked for
-90 degrees ends at 270 (A162).

See tests/live_altium.py for how to run it. On a new board it places a
2000 x 2000 mil pour, a small pour and a track, then reads a 200 mil area.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under, new_board,
                               open_board, script, tool)

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")


def parts_by_script(board):
    """{designator: (x, y, rotation)} of the board's parts, mils from the origin."""
    out = script(f"""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    C : IPCB_Component;
    S : String;
Board := PCBServer.GetPCBBoardByPath('{board}');
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eComponentObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
C := It.FirstPCBObject;
while C <> nil do
begin
    S := S + C.Name.Text + '|' + FloatToStr(CoordToMils(C.X - Board.XOrigin)) + '|' +
         FloatToStr(CoordToMils(C.Y - Board.YOrigin)) + '|' + FloatToStr(C.Rotation) + #13#10;
    C := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""")
    rows = [line.strip().replace(",", ".").split("|") for line in out.splitlines() if line.strip()]
    return {r[0]: (float(r[1]), float(r[2]), float(r[3])) for r in rows}


def _square(x1, y1, x2, y2):
    return [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveLayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        self.name = new_board()
        self.addCleanup(close, self.name)
        out = tool(main.place_copper(
            None,
            tracks=[{"net": "", "layer": "Top Layer", "width": 10, "start": [20, 50], "end": [80, 50]}],
            pours=[{"net": "", "layer": "Bottom Layer", "name": "BIG", "outline": _square(-1000, -1000, 1000, 1000)},
                   {"net": "", "layer": "Top Layer", "name": "SMALL", "outline": _square(10, 70, 90, 90)}]))
        self.assertTrue(out.get("success", True) and "error" not in out, out)

    def test_pour_reaching_out_is_given_by_its_box(self):
        out = tool(main.get_layout(None, area=[-50, -50, 150, 150], include_touching=True))
        self.assertTrue(out["success"], out)
        self.assertEqual([p["name"] for p in out["pours"]], ["SMALL"])
        self.assertEqual(len(out["pours"][0]["outline"]), 4)
        self.assertEqual(out["beyond_area"], [{"type": "pour", "name": "BIG", "net": "", "layer": "Bottom Layer",
                                               "bbox": [-1000, -1000, 1000, 1000], "vertices": 4}])
        self.assertEqual(out["counts"]["pours"], 1)
        self.assertEqual(out["counts"]["beyond_area"], 1)
        self.assertEqual(len(out["tracks"]), 1)

    def test_full_outlines_gives_it_whole(self):
        out = tool(main.get_layout(None, area=[-50, -50, 150, 150], include_touching=True, full_outlines=True))
        self.assertTrue(out["success"], out)
        self.assertEqual(sorted(p["name"] for p in out["pours"]), ["BIG", "SMALL"])
        self.assertEqual(out["beyond_area"], [])


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and WIFI.exists(), "Altium's example board is not there")
class LivePlaceReplyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="place_live_")))
        cls.addClassCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cls.board = str(tmp / "place.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        open_board(cls.board)
        cls.addClassCleanup(close_all_under, str(tmp))

    def test_parts_placed_as_asked_are_only_counted_a_negative_rotation_too(self):
        before = parts_by_script(self.board)
        # Three parts not at 270 degrees, so that -90 has to turn the second
        a, b, c = sorted(d for d, p in before.items() if abs(p[2] - 270) > 1)[:3]

        def ask(d, **more):
            return dict({"designator": d, "x": before[d][0] + 10.00004, "y": before[d][1]}, **more)

        out = tool(main.place_components(None, [ask(a), ask(b, rotation=-90), ask(c, rotation=before[c][2] + 360),
                                                {"designator": "NOPART99", "x": 0, "y": 0}],
                                         board_path=self.board))
        after = parts_by_script(self.board)
        for d, turn in ((a, before[a][2]), (b, 270), (c, before[c][2])):
            self.assertAlmostEqual(after[d][0], before[d][0] + 10, delta=0.001)
            self.assertAlmostEqual(after[d][2] % 360, turn % 360, delta=0.001)
        result = out["result"]
        self.assertEqual(result["placed_count"], 3, out)
        self.assertEqual(result["missing_designators"], ["NOPART99"], out)
        self.assertNotIn("components", result, f"{len(json.dumps(out))} characters, every part listed")
        self.assertEqual(result["not_as_asked"], [], out)

    def test_a_designator_given_twice_is_named_and_counted_once(self):
        # A165
        before = parts_by_script(self.board)
        d = sorted(before)[-1]
        x, y = before[d][0], before[d][1]
        out = tool(main.place_components(None, [{"designator": d, "x": x + 20, "y": y},
                                                {"designator": d, "x": x + 40, "y": y}], board_path=self.board))
        self.assertAlmostEqual(parts_by_script(self.board)[d][0], x + 40, delta=0.001)
        result = out["result"]
        self.assertEqual(result.get("given_twice"), [d], out)
        self.assertEqual(result["placed_count"], 1, out)
        self.assertEqual(result["not_as_asked"], [], out)


if __name__ == "__main__":
    unittest.main()
