"""Live test of get_component_data's box in a running Altium Designer (A98):
a part's box against the board origin, at the rotation it is placed at.

See tests/live_altium.py for how to run it. It works on a copy of the Mini PC
WiFi example Altium installs (skipped when it is not there), whose parts
include rotated ones, bottom-side ones and ones off-centre on their origin.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, open_board, remove_folder,
                               script, tool)

if LIVE:
    import main
    import win32api

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")

# {designator: (side, rotation)}: each one's box is off-centre on its origin
PARTS = {"U1": ("Top Layer", 180), "DS1": ("Top Layer", 270),
         "DS4": ("Bottom Layer", 180), "P1": ("Top Layer", 0)}


def boxes_by_script(board):
    """{designator: [x1, y1, x2, y2]} of PARTS, mils from the board origin."""
    names = ",".join(PARTS)
    out = script(f"""var
    B : IPCB_Board;
    C : IPCB_Component;
    R : TCoordRect;
    Names : TStringList;
    I : Integer;
    S : String;
B := PCBServer.GetPCBBoardByPath('{board}');
Names := TStringList.Create;
Names.CommaText := '{names}';
S := '';
for I := 0 to Names.Count - 1 do
begin
    C := B.GetPcbComponentByRefDes(Names[I]);
    R := C.BoundingRectangleNoNameComment;
    S := S + Names[I] + '|' + FloatToStr(CoordToMils(R.Left - B.XOrigin)) + '|' +
         FloatToStr(CoordToMils(R.Bottom - B.YOrigin)) + '|' + FloatToStr(CoordToMils(R.Right - B.XOrigin)) + '|' +
         FloatToStr(CoordToMils(R.Top - B.YOrigin)) + #13#10;
end;
Names.Free;
ResultText := S;""")
    rows = [line.strip().replace(",", ".").split("|") for line in out.splitlines() if line.strip()]
    return {r[0]: [float(v) for v in r[1:]] for r in rows}


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveComponentBoxTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="box_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.board = str(tmp / "box.PcbDoc")
        shutil.copyfile(WIFI, cls.board)
        open_board(cls.board)

    def test_a_part_is_given_with_its_box_from_the_board_origin(self):
        parts = tool(main.get_component_data(None, list(PARTS)))["components"]
        given = {p["designator"]: p for p in parts}
        read = boxes_by_script(self.board)
        self.assertEqual(sorted(given), sorted(PARTS))
        for name, (layer, rotation) in PARTS.items():
            part, rect = given[name], read[name]
            self.assertEqual((part["layer"], part["rotation"]), (layer, rotation), name)
            self.assertIn("box", part, name)
            for got, want in zip(part["box"], rect):
                self.assertAlmostEqual(got, want, places=2, msg=f"{name}: {part['box']} against {rect}")
            x1, y1, x2, y2 = part["box"]
            self.assertAlmostEqual(x2 - x1, part["width"], places=2, msg=name)
            self.assertAlmostEqual(y2 - y1, part["height"], places=2, msg=name)
            off = max(abs((x1 + x2) / 2 - part["x"]), abs((y1 + y2) / 2 - part["y"]))
            self.assertGreater(off, 1, f"{name} was meant to be off-centre")

    def test_the_property_tools_give_no_box(self):
        names = tool(main.get_all_component_property_names(None))
        self.assertIn("width", names)
        self.assertNotIn("box", names)
        out = tool(main.get_component_property_values(None, "box"))
        self.assertEqual(out["values"], [], out)


if __name__ == "__main__":
    unittest.main()
