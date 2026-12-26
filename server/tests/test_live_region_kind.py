"""Live test of regions that are not copper (A121) and of a differential pair
in query_objects (A125), in a running Altium Designer.

render_pcb painted such a region as copper, so a board cutout region the size
of the outline left one flat colour; objects_in_area gave a region no kind;
query_objects counted a differential pair as "object 18" and a class as "object 15".

See tests/live_altium.py for how to run it. Everything is on a new board,
closed unsaved, made by script.
"""
import asyncio
import io
import json
import unittest

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, new_board, script, tool)

if LIVE:
    import main
    from PIL import Image

# name: (layer, kind, keepout, x1, y1, x2, y2), mils from the board origin
COPPER = {
    "top": ("eTopLayer", 0, False, 100, 100, 500, 400),
    "bottom": ("eBottomLayer", 0, False, 600, 100, 900, 400),
}
# The board cutout covers everything else
NOT_COPPER = {
    "board_cutout": ("eMultiLayer", 3, False, 0, 0, 2000, 950),
    "cutout": ("eTopLayer", 1, False, 100, 600, 500, 900),
    "named_region": ("eTopLayer", 2, False, 600, 600, 900, 900),
    "cavity": ("eTopLayer", 4, False, 1000, 600, 1300, 900),
    "keepout": ("eTopLayer", 0, True, 1400, 600, 1700, 900),
}
# Under the region a new board has of its own, which starts at 1000, 1000
BOX = [0, 0, 2000, 950]


def add_regions(regions):
    body = ["var", "    Board : IPCB_Board;", "    R : IPCB_Region;", "    C : IPCB_Contour;",
            "Board := PCBServer.GetCurrentPCBBoard;", "PCBServer.PreProcess;"]
    for layer, kind, keepout, x1, y1, x2, y2 in regions.values():
        body.append("C := PCBServer.PCBContourFactory;")
        for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
            body.append(f"C.AddPoint(Board.XOrigin + MilsToCoord({x}), Board.YOrigin + MilsToCoord({y}));")
        body += ["R := PCBServer.PCBObjectFactory(eRegionObject, eNoDimension, eCreate_Default);",
                 "R.SetOutlineContour(C);", f"R.Layer := {layer};", f"R.Kind := {kind};"]
        if keepout:
            body.append("R.IsKeepout := True;")
        body.append("Board.AddPCBObject(R);")
    script("\n".join(body + ["PCBServer.PostProcess;", "ResultText := 'made';"]))


def regions_on_board():
    """Each region's kind, keepout flag and lower left corner, by script."""
    out = script("""var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Primitive;
    R : TCoordRect;
    S : String;
Board := PCBServer.GetCurrentPCBBoard;
S := '';
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRegionObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    R := P.BoundingRectangle;
    S := S + IntToStr(P.Kind) + ',' + BoolToStr(P.IsKeepout, True) + ',' +
         IntToStr(Round(CoordToMils(R.Left - Board.XOrigin))) + ',' +
         IntToStr(Round(CoordToMils(R.Bottom - Board.YOrigin))) + ';';
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
ResultText := S;""").strip()
    found = (item.split(",") for item in out.split(";") if item)
    return sorted((int(k), keep == "True", int(x), int(y)) for k, keep, x, y in found)


def picture():
    """render_pcb of BOX: its info and each colour's pixel count."""
    info, image = asyncio.run(main.render_pcb(None, bbox=BOX, dpi=100))
    pixels = Image.open(io.BytesIO(image.data)).convert("RGB")
    colours = {rgb: n for n, rgb in pixels.getcolors(pixels.size[0] * pixels.size[1])}
    return json.loads(info), colours


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveRegionKindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.board = new_board()
        cls.addClassCleanup(close, cls.board)
        add_regions(COPPER)
        script("""var
    Board : IPCB_Board;
    D : IPCB_DifferentialPair;
Board := PCBServer.GetCurrentPCBBoard;
PCBServer.PreProcess;
D := PCBServer.PCBObjectFactory(eDifferentialPairObject, eNoDimension, eCreate_Default);
D.Name := 'DPAIR';
Board.AddPCBObject(D);
PCBServer.PostProcess;
ResultText := 'made';""")
        cls.copper_only = picture()
        add_regions(NOT_COPPER)
        cls.made = regions_on_board()

    def test_1_the_board_holds_the_regions_of_each_kind(self):
        wanted = sorted((kind, keep, x1, y1) for _, kind, keep, x1, y1, _, _ in {**COPPER, **NOT_COPPER}.values())
        self.assertEqual([r for r in self.made if r[2:] != (1000, 1000) or r[1]], wanted, self.made)

    def test_a_region_that_is_not_copper_is_not_drawn(self):
        info, colours = picture()
        before_info, before = self.copper_only
        self.assertEqual({k: n for k, n in before_info["drawn"].items() if n}, {"bottom layer": 1, "top layer": 1})
        self.assertEqual(colours, before, info)
        self.assertEqual(info["drawn"], before_info["drawn"])

    def test_objects_in_area_names_the_kind_of_a_region_that_is_not_copper(self):
        out = tool(main.objects_in_area(None, BOX, kinds=["region"]))
        found = {(o["layer"], o["bounds"][0], o["bounds"][1]): o.get("region_kind") for o in out["objects"]}
        for name, (layer, _, _, x1, y1, _, _) in {**COPPER, **NOT_COPPER}.items():
            key = ({"eTopLayer": "Top Layer", "eBottomLayer": "Bottom Layer", "eMultiLayer": "Multi Layer"}[layer],
                   x1, y1)
            self.assertIn(key, found, out)
            self.assertEqual(found[key], None if name in COPPER else name, (name, out))

    def test_query_objects_names_a_differential_pair(self):
        out = tool(main.query_objects(None, "All", limit=1000))
        self.assertEqual(out["by_kind"].get("differential pair"), 1, out)
        # A161: by its name
        self.assertEqual([o.get("name") for o in out["objects"] if o["kind"] == "differential pair"], ["DPAIR"], out)
        # and the board's classes, which were "object 15"
        self.assertEqual([k for k in out["by_kind"] if k.startswith("object ")], [], out)
        self.assertIn("class", out["by_kind"], out)


if __name__ == "__main__":
    unittest.main()
