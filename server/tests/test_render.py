"""Unit tests for render (pure Python, no Altium needed).

Run from server/:  python -m unittest tests.test_render -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from PIL import ImageChops  # noqa: E402

import render  # noqa: E402


def px(image, cv_box, x, y, dpi):
    """The pixel at board/sheet point (x, y) of an image drawn for cv_box."""
    k = dpi / 1000.0
    return image.getpixel((int((x - cv_box[0]) * k), int((cv_box[3] - y) * k)))


class PcbTest(unittest.TestCase):
    BOX = [0, 0, 400, 200]
    OBJECTS = [
        {"kind": "track", "layer": "Top Layer", "x1": 20, "y1": 100, "x2": 380, "y2": 100, "width": 20},
        {"kind": "track", "layer": "Mid Layer 1", "x1": 200, "y1": 0, "x2": 200, "y2": 200, "width": 20},
        {"kind": "region", "layer": "Bottom Layer", "bounds": [0, 0, 100, 60], "contours": [
            {"hole": False, "points": [(0, 0), (100, 0), (100, 60), (0, 60)]},
            {"hole": True, "points": [(40, 20), (60, 20), (60, 40), (40, 40)]}]},
        {"kind": "via", "x": 300, "y": 150, "size": 30, "hole": 12, "low_layer": "Top Layer",
         "high_layer": "Bottom Layer"},
        {"kind": "pad", "layer": "Multi Layer", "x": 350, "y": 40, "x_size": 60, "y_size": 60, "shape": "round",
         "hole": 30, "rotation": 0},
        {"kind": "text", "layer": "Top Overlay", "x": 10, "y": 180, "height": 20, "rotation": 0, "text": "U1",
         "hidden": True},
        {"kind": "polygon", "layer": "Top Layer", "bounds": [0, 0, 400, 200]},
    ]

    def test_layers_drawn_in_colour(self):
        image, info = render.render_pcb(self.OBJECTS, self.BOX, dpi=1000)
        self.assertEqual(info["size_px"], [400, 200])
        self.assertEqual(px(image, self.BOX, 100, 100, 1000), (190, 0, 0))     # top track, see-through on black
        self.assertEqual(px(image, self.BOX, 10, 10, 1000)[2] > 100, True)     # bottom pour, blue
        self.assertEqual(px(image, self.BOX, 50, 30, 1000), (0, 0, 0))        # the hole in it
        self.assertEqual(px(image, self.BOX, 300, 150, 1000), render.HOLE_COLOUR)
        self.assertEqual(px(image, self.BOX, 300, 163, 1000), render.VIA_COLOUR)
        self.assertEqual(px(image, self.BOX, 370, 40, 1000), (192, 192, 192))  # Multi Layer pad ring
        self.assertEqual(info["drawn"]["multi layer"], 1)
        # mid layers are not drawn unless asked; hidden text and polygons never
        self.assertEqual(px(image, self.BOX, 200, 30, 1000), (0, 0, 0))
        self.assertEqual(info["drawn"]["texts"], 0)
        image, info = render.render_pcb(self.OBJECTS, self.BOX, layers=["Mid Layer 1"], dpi=1000)
        self.assertNotEqual(px(image, self.BOX, 200, 30, 1000), (0, 0, 0))
        self.assertIn("mid layer 1", info["drawn"])

    def test_multi_layer_by_any_spelling(self):
        pad = dict(self.OBJECTS[4])
        for asked in (["Multi Layer"], ["multi-layer"], ["MultiLayer"], ["Bottom Layer"]):
            image, info = render.render_pcb([pad], self.BOX, layers=asked, dpi=1000)
            self.assertEqual(px(image, self.BOX, 370, 40, 1000), (192, 192, 192), asked)
        # not with an overlay alone
        image, info = render.render_pcb([pad], self.BOX, layers=["Top Overlay"], dpi=1000)
        self.assertEqual(px(image, self.BOX, 370, 40, 1000), (0, 0, 0))
        self.assertEqual(render.layer_colour("multi-layer"), render.layer_colour("Multi Layer"))

    def test_vias_only_on_layers_they_span(self):
        stack = ["Top Layer", "Mid Layer 1", "Mid Layer 2", "Bottom Layer"]
        blind = {"kind": "via", "x": 100, "y": 100, "size": 30, "hole": 12, "low_layer": "Top Layer",
                 "high_layer": "Mid Layer 1"}
        through = dict(blind, x=300, low_layer="Top Layer", high_layer="Bottom Layer")
        image, info = render.render_pcb([blind, through], self.BOX, layers=["Bottom Layer"], dpi=1000, stack=stack)
        self.assertEqual(info["drawn"]["vias"], 1)
        self.assertEqual(px(image, self.BOX, 100, 113, 1000), (0, 0, 0))
        self.assertEqual(px(image, self.BOX, 300, 113, 1000), render.VIA_COLOUR)
        _, info = render.render_pcb([blind, through], self.BOX, layers=["Mid Layer 1"], dpi=1000, stack=stack)
        self.assertEqual(info["drawn"]["vias"], 2)
        # without the stack the span is not known: drawn with any copper layer
        _, info = render.render_pcb([blind], self.BOX, layers=["Bottom Layer"], dpi=1000)
        self.assertEqual(info["drawn"]["vias"], 1)
        _, info = render.render_pcb([blind, through], self.BOX, layers=["Top Overlay"], dpi=1000, stack=stack)
        self.assertNotIn("vias", info["drawn"])

    def test_arc_width_centred_on_its_radius(self):
        arc = {"kind": "arc", "layer": "Top Layer", "cx": 200, "cy": 100, "radius": 50, "start_angle": 0,
               "end_angle": 180, "width": 20}
        image, _ = render.render_pcb([arc], self.BOX, dpi=1000)
        self.assertEqual(px(image, self.BOX, 200, 157, 1000), (190, 0, 0))    # r + w/2 - 3
        self.assertEqual(px(image, self.BOX, 200, 143, 1000), (190, 0, 0))    # r - w/2 + 3
        self.assertEqual(px(image, self.BOX, 200, 165, 1000), (0, 0, 0))
        self.assertEqual(px(image, self.BOX, 200, 135, 1000), (0, 0, 0))

    def test_outline_arcs_box_and_direction(self):
        # a round board of two semicircles: the box is the circle's, not 1 mil high
        circle = [{"x": 0, "y": 0, "kind": 1, "cx": 500, "cy": 0, "radius": 500, "start_angle": 180,
                   "end_angle": 0},
                  {"x": 1000, "y": 0, "kind": 1, "cx": 500, "cy": 0, "radius": 500, "start_angle": 0,
                   "end_angle": 180}]
        box = render.outline_box(circle)
        self.assertAlmostEqual(box[1], -500, delta=1)
        self.assertAlmostEqual(box[3], 500, delta=1)
        self.assertAlmostEqual(box[2] - box[0], 1000, delta=1)
        # a 270 degree arc goes the long way round, as its angles say
        notch = [{"x": 100, "y": 0, "kind": 1, "cx": 0, "cy": 0, "radius": 100, "start_angle": 0,
                  "end_angle": 270},
                 {"x": 0, "y": -100, "kind": 0, "cx": 0, "cy": 0, "radius": 0}]
        box = render.outline_box(notch)
        self.assertAlmostEqual(box[0], -100, delta=1)
        self.assertAlmostEqual(box[3], 100, delta=1)
        # walked from its end angle, the same arc turns clockwise
        back = [{"x": 0, "y": -100, "kind": 1, "cx": 0, "cy": 0, "radius": 100, "start_angle": 0,
                 "end_angle": 270},
                {"x": 100, "y": 0, "kind": 0, "cx": 0, "cy": 0, "radius": 0}]
        self.assertAlmostEqual(render.outline_box(back)[0], -100, delta=1)
        # without angles, the short way
        short = [dict(notch[0]), notch[1]]
        del short[0]["start_angle"], short[0]["end_angle"]
        self.assertGreater(render.outline_box(short)[0], -1)

    def test_a_region_that_is_not_copper_is_left_out(self):
        cutout = {"kind": "region", "layer": "Multi Layer", "bounds": self.BOX, "region_kind": "board_cutout"}
        image, info = render.render_pcb(self.OBJECTS, self.BOX, dpi=1000)
        with_it, with_info = render.render_pcb(self.OBJECTS + [cutout], self.BOX, dpi=1000)
        self.assertEqual(with_it.tobytes(), image.tobytes())
        self.assertEqual(with_info["drawn"], info["drawn"])

    def test_copper_inside_a_pour_hole_shows(self):
        pour = {"kind": "region", "layer": "Top Layer", "bounds": [0, 0, 400, 200], "contours": [
            {"hole": False, "points": [(0, 0), (400, 0), (400, 200), (0, 200)]},
            {"hole": True, "points": [(100, 50), (300, 50), (300, 150), (100, 150)]}]}
        # a pad and a track of another net in the cut-out, drawn before or after the pour
        pad = {"kind": "pad", "layer": "Top Layer", "x": 150, "y": 100, "x_size": 40, "y_size": 40,
               "shape": "rectangle", "hole": 0, "rotation": 0}
        track = {"kind": "track", "layer": "Top Layer", "x1": 220, "y1": 100, "x2": 280, "y2": 100, "width": 20}
        for objects in ([pour, pad, track], [pad, track, pour]):
            image, _ = render.render_pcb(objects, self.BOX, dpi=1000)
            self.assertEqual(px(image, self.BOX, 150, 100, 1000), (190, 0, 0))   # pad
            self.assertEqual(px(image, self.BOX, 250, 100, 1000), (190, 0, 0))   # track
            self.assertEqual(px(image, self.BOX, 200, 130, 1000), (0, 0, 0))     # the cut-out around them
            self.assertEqual(px(image, self.BOX, 50, 100, 1000), (190, 0, 0))    # the pour
        # a hole of one region does not cut another region of the layer
        other = {"kind": "region", "layer": "Top Layer", "bounds": [180, 80, 220, 120], "contours": [
            {"hole": False, "points": [(180, 80), (220, 80), (220, 120), (180, 120)]}]}
        image, _ = render.render_pcb([other, pour], self.BOX, dpi=1000)
        self.assertEqual(px(image, self.BOX, 200, 100, 1000), (190, 0, 0))

    def test_dpi_capped_and_outline(self):
        image, info = render.render_pcb([], [0, 0, 100000, 1000], dpi=1000,
                                        outline=[{"x": 0, "y": 0, "kind": 0, "cx": 0, "cy": 0, "radius": 0},
                                                 {"x": 100000, "y": 0, "kind": 0, "cx": 0, "cy": 0, "radius": 0},
                                                 {"x": 100000, "y": 1000, "kind": 0, "cx": 0, "cy": 0, "radius": 0}])
        self.assertEqual(max(info["size_px"]), render.MAX_PIXELS)
        self.assertLess(info["dpi"], 1000)
        self.assertIn(render.OUTLINE_COLOUR, [c for _, c in image.getcolors(1 << 16)])

    def test_layer_colours_and_order(self):
        self.assertEqual(render.layer_colour("Top Layer"), (255, 0, 0))
        self.assertEqual(render.layer_colour("Mid Layer 2"), render.MID_COLOURS[1])
        self.assertEqual(render.layer_colour("Mechanical 13"), render.MECH_COLOUR)
        order = sorted(["Top Overlay", "Top Layer", "Mid Layer 1", "Bottom Layer"], key=render.layer_order)
        self.assertEqual(order, ["Bottom Layer", "Mid Layer 1", "Top Layer", "Top Overlay"])


class SheetTest(unittest.TestCase):
    # Coordinates as a SchDoc stores them: in units of 10 mil
    RECORDS = [
        {"RECORD": "31", "FONTIDCOUNT": "1", "SIZE1": "10", "FONTNAME1": "Times New Roman"},
        {"RECORD": "1", "CURRENTPARTID": "1", "DISPLAYMODE": "0", "LOCATION.X": "10", "LOCATION.Y": "10"},
        {"RECORD": "14", "OWNERINDEX": "0", "OWNERPARTID": "1", "LOCATION.X": "10", "LOCATION.Y": "10",
         "CORNER.X": "20", "CORNER.Y": "20", "ISSOLID": "T", "AREACOLOR": "11599871", "COLOR": "128"},
        # the same body for part 2 of the component: not shown
        {"RECORD": "14", "OWNERINDEX": "0", "OWNERPARTID": "2", "LOCATION.X": "30", "LOCATION.Y": "10",
         "CORNER.X": "40", "CORNER.Y": "20", "ISSOLID": "T", "AREACOLOR": "255"},
        {"RECORD": "2", "OWNERINDEX": "0", "OWNERPARTID": "1", "LOCATION.X": "20", "LOCATION.Y": "15",
         "PINLENGTH": "3", "PINCONGLOMERATE": "56", "NAME": "IN", "DESIGNATOR": "1"},
        {"RECORD": "27", "LOCATIONCOUNT": "2", "X1": "23", "Y1": "15", "X2": "50", "Y2": "15"},
        {"RECORD": "29", "LOCATION.X": "50", "LOCATION.Y": "15"},
        {"RECORD": "25", "LOCATION.X": "40", "LOCATION.Y": "16", "TEXT": "NET1"},
        {"RECORD": "39"},
        {"RECORD": "13", "OWNERINDEX": "7", "LOCATION.X": "0", "LOCATION.Y": "0", "CORNER.X": "300",
         "CORNER.Y": "300"},
    ]

    def test_records_drawn(self):
        box = [0, 0, 1000, 400]
        image, info = render.render_sheet(self.RECORDS, box, dpi=1000)
        self.assertEqual(info["size_px"], [1000, 400])
        self.assertEqual(px(image, box, 150, 120, 1000), (255, 255, 176))      # part 1 body
        self.assertEqual(px(image, box, 350, 120, 1000), render.SCH_BACKGROUND)  # part 2: not drawn
        self.assertEqual(px(image, box, 350, 150, 1000), render.WIRE)
        self.assertEqual(px(image, box, 500, 150, 1000), render.JUNCTION)
        self.assertEqual(px(image, box, 215, 150, 1000), render.TEXT)          # the pin
        # the template's line (owned by record 39) is left out
        self.assertEqual(px(image, box, 700, 700 - 400, 1000), render.SCH_BACKGROUND)

    def dark(self, image, bbox, area, dpi):
        """Is anything drawn in area (l, b, r, t)?"""
        k = dpi / 1000
        l, b, r, t = area
        crop = image.crop((int((l - bbox[0]) * k), int((bbox[3] - t) * k), int((r - bbox[0]) * k), int((bbox[3] - b) * k)))
        return any(sum(c) < 300 for _, c in crop.getcolors(10 ** 6))

    def test_names_and_ports_where_altium_draws_them(self):
        records = [self.RECORDS[0], self.RECORDS[1]] + [
            {"RECORD": "2", "OWNERINDEX": "0", "OWNERPARTID": "1", "LOCATION.X": "100", "LOCATION.Y": y, "PINLENGTH": "10",
             "PINCONGLOMERATE": c, "NAME": "VDD", "DESIGNATOR": "1"} for y, c in (("100", "9"), ("20", "11"))] + [
            {"RECORD": "17", "LOCATION.X": "160", "LOCATION.Y": "50", "ORIENTATION": "3", "STYLE": "4", "TEXT": "GND",
             "SHOWNETNAME": "T"}]
        box = [0, 0, 2000, 1200]
        image, _ = render.render_sheet(records, box, dpi=500)
        # a top pin's name runs down into the body, a bottom pin's up, 70 mil in
        self.assertTrue(self.dark(image, box, (960, 740, 1040, 930), 500))
        self.assertFalse(self.dark(image, box, (960, 940, 1040, 990), 500))
        self.assertTrue(self.dark(image, box, (960, 270, 1040, 460), 500))
        self.assertFalse(self.dark(image, box, (960, 210, 1040, 260), 500))
        # a power ground: its first bar 200 wide at 100, its last at 190, then the net name
        self.assertTrue(self.dark(image, box, (1510, 390, 1530, 410), 500))
        self.assertTrue(self.dark(image, box, (1550, 220, 1650, 280), 500))

    def test_auto_bounds_cover_drawing(self):
        image, info = render.render_sheet(self.RECORDS, dpi=100)
        x0, y0, x1, y1 = info["bbox"]
        self.assertLessEqual(x0, 100)
        self.assertGreaterEqual(x1, 500)
        self.assertLess(x1, 2000)          # the template's 3000 mil line does not count

    # A144: the symbols and distances are those of Altium's own picture
    RED = (255, 0, 0)
    SHADE = (209, 163, 161)

    def one_set(self, turn=0, child=None, **more):
        """A 2000 x 2000 mil picture, a pixel a mil, of a parameter set at its middle."""
        records = [{"RECORD": "31", "FONTIDCOUNT": "2", "SIZE1": "30", "FONTNAME1": "Arial", "SIZE2": "10",
                    "FONTNAME2": "Times New Roman", "SYSTEMFONT": "2"},
                   {"RECORD": "43", "LOCATION.X": "100", "LOCATION.Y": "100", "ORIENTATION": str(turn),
                    "COLOR": "255", "NAME": "HHHH", **more}]
        if child:
            records.append({"RECORD": "41", "OWNERINDEX": "0", "ISHIDDEN": "T", "NAME": child[0], "TEXT": child[1]})
        return render.render_sheet(records, [0, 0, 2000, 2000], dpi=1000)[0]

    def at(self, image, turn, u, v):
        """The pixel u along the way the set points, v to the left of that."""
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
        return px(image, [0, 0, 2000, 2000], 1000 + u * c - v * s, 1000 + u * s + v * c, 1000)

    def box(self, image, colour):
        """What is drawn in a colour, [l, b, r, t] from the set's point."""
        mask = image.point([255 if v == c else 0 for c in colour for v in range(256)]).convert("RGB")
        r, g, b = mask.split()
        l, top, right, bottom = ImageChops.multiply(ImageChops.multiply(r, g), b).getbbox()
        return [l - 1000, 1000 - bottom, right - 1000, 1000 - top]

    def test_a_parameter_set_is_drawn_as_it_is_turned(self):
        for turn in range(4):
            with self.subTest(turn=turn):
                image = self.one_set(turn)
                # its stem, both sides of its circle, nothing inside or behind
                for u, v in ((5, 0), (50, 0), (60, 0), (180, 0), (120, 60), (120, -60)):
                    self.assertEqual(self.at(image, turn, u, v), self.RED, (u, v))
                for u, v in ((-20, 0), (30, 20), (80, 0), (160, 0), (190, 0)):
                    self.assertEqual(self.at(image, turn, u, v), render.SCH_BACKGROUND, (u, v))
        # the name, upright at every turn, 200 off: right, above, left, below.
        # Its capitals are 60 high; four of them in the system font are 260 wide
        for turn, want in ((0, [200, -65, 462, 65]), (1, [-130, -5, 131, 280]), (2, [-461, -65, 5, 65]),
                           (3, [-130, -281, 131, 5])):
            got = self.box(self.one_set(turn), self.RED)
            for side in {0: (2,), 1: (0, 2, 3), 2: (0,), 3: (0, 1, 2)}[turn]:
                self.assertAlmostEqual(got[side], want[side], delta=6, msg=f"turn {turn}: {got}")

    def test_a_tiny_set_has_a_small_circle_and_no_name(self):
        for turn in range(4):
            image = self.one_set(turn, STYLE="1")
            for u, v in ((10, 0), (20, 0), (60, 0), (40, 20), (40, -20)):
                self.assertEqual(self.at(image, turn, u, v), self.RED, (turn, u, v))
            self.assertEqual(self.at(image, turn, 40, 0), render.SCH_BACKGROUND)
        self.assertLess(self.box(self.one_set(0, STYLE="1"), self.RED)[2], 65)

    def test_a_differential_pair_set_has_the_pairs_symbol(self):
        for turn in range(4):
            for more in ({}, {"STYLE": "1"}):
                image = self.one_set(turn, ("differentialpair", "true"), **more)
                for u, v in ((25, 25), (70, 50), (130, 30), (200, 50), (70, 75), (130, 95), (200, 75)):
                    self.assertEqual(self.at(image, turn, u, v), self.RED, (turn, u, v))
                self.assertEqual(self.at(image, turn, 130, 62), render.SCH_BACKGROUND)
                self.assertEqual(self.at(image, turn, 260, 0), render.SCH_BACKGROUND)      # no name
            # the shadow falls right and down on the sheet at every turn
            u, v = ((130, 85), (130, 20), (130, 105), (130, 105))[turn]
            self.assertEqual(self.at(image, turn, u, v), self.SHADE, turn)
        # the parameter says it, not the set's name
        image = self.one_set(0, ("DifferentialPair", "False"), NAME="DIFFPAIR")
        self.assertEqual(self.at(image, 0, 120, 60), self.RED)

    def test_a_set_with_no_colour_in_the_file_is_black(self):
        records = [{"RECORD": "43", "LOCATION.X": "10", "LOCATION.Y": "10"}]
        image, _ = render.render_sheet(records, [0, 0, 400, 200], dpi=1000)
        self.assertEqual(px(image, [0, 0, 400, 200], 130, 100, 1000), render.TEXT)

    def test_a_parameter_that_shows_its_name(self):
        def wide(**more):
            r = {"RECORD": "41", "OWNERINDEX": "0", "LOCATION.X": "10", "LOCATION.Y": "10", "COLOR": "255",
                 "NAME": "ClassName", "TEXT": "HV", **more}
            of = {"RECORD": "43", "LOCATION.X": "10", "LOCATION.Y": "10"}
            image, info = render.render_sheet([None, of, r], dpi=1000)
            self.assertGreaterEqual(info["bbox"][2], 100 + self.box(image, self.RED)[2] - self.box(image, self.RED)[0])
            return self.box(image, self.RED)[2] - self.box(image, self.RED)[0]
        self.assertGreater(wide(SHOWNAME="T"), 3 * wide())

    def test_a_parameter_altium_does_not_show(self):
        # As Altium's own picture has them (A190): the pair's parameter of a set
        # not, by its name in any case, whatever it says; nor any of the sheet's
        def drawn(owner, name, text="True"):
            r = {"RECORD": "41", "LOCATION.X": "10", "LOCATION.Y": "10", "COLOR": "255", "NAME": name, "TEXT": text,
                 "SHOWNAME": "T", **({} if owner is None else {"OWNERINDEX": "0"})}
            holder = {"RECORD": owner or "31", "LOCATION.X": "60", "LOCATION.Y": "60", "CURRENTPARTID": "1"}
            image, info = render.render_sheet([None, holder, r], [0, 0, 1000, 300], dpi=1000)
            mask = image.point([255 if v == c else 0 for c in self.RED for v in range(256)]).convert("RGB")
            r, g, b = mask.split()
            return ImageChops.multiply(ImageChops.multiply(r, g), b).getbbox() is not None
        for name, text in (("DifferentialPair", "True"), ("DifferentialPair", "False"), ("DifferentialPair", "x"),
                           ("DIFFERENTIALPAIR", "True"), ("differentialpair", "x")):
            self.assertFalse(drawn("43", name, text), (name, text))
        self.assertTrue(drawn("43", "ClassName"))
        self.assertTrue(drawn("43", "DifferentialPairs"))
        self.assertTrue(drawn("15", "DifferentialPair"))                           # on a sheet symbol,
        self.assertTrue(drawn("1", "DifferentialPair"))                            # and on a part
        self.assertFalse(drawn(None, "DifferentialPair"))
        self.assertFalse(drawn(None, "Note"))

    BLANKET = {"RECORD": "225", "LOCATIONCOUNT": "5", "X1": "10", "Y1": "10", "X2": "50", "Y2": "10", "X3": "50",
               "Y3": "20", "X4": "40", "Y4": "30", "X5": "10", "Y5": "30", "AREACOLOR": "255"}

    def blanket(self, box=(0, 0, 600, 400), **more):
        wire = {"RECORD": "27", "LOCATIONCOUNT": "2", "X1": "5", "Y1": "15", "X2": "55", "Y2": "15"}
        return render.render_sheet([None, {"RECORD": "31"}, wire], box, 1000, [None, {**self.BLANKET, **more}])

    def test_a_blanket_is_its_outline_only(self):
        box = [0, 0, 600, 400]
        image, _ = self.blanket(LINEWIDTH="1")
        for x, y in ((300, 100), (500, 130), (450, 250), (200, 300), (100, 200)):
            self.assertEqual(px(image, box, x, y, 1000), render.TEXT, (x, y))      # no COLOR in the file: black
        self.assertEqual(px(image, box, 300, 200, 1000), render.SCH_BACKGROUND)    # its fill is left out
        self.assertEqual(px(image, box, 300, 150, 1000), render.WIRE)
        self.assertEqual(px(image, box, 490, 290, 1000), render.SCH_BACKGROUND)    # the corner it does not have
        image, _ = self.blanket(COLOR="255")                                       # a hairline
        column = [px(image, box, 300, y, 1000) for y in range(60, 140)]
        self.assertEqual(column.count(self.RED), 1)

    def test_a_blankets_line_styles(self):
        box = [0, 0, 600, 400]

        def drawn(**more):
            image, _ = self.blanket(**more)
            return [px(image, box, x, 100, 1000) == render.TEXT for x in range(120, 480)]
        self.assertTrue(all(drawn(LINEWIDTH="1")))
        # dashes 20 long and 20 apart, their round ends 5 more: 30 of every 40; dots 10 of every 20
        dashed = drawn(LINEWIDTH="1", LINESTYLE="1", LINESTYLEEXT="1")
        dotted = drawn(LINEWIDTH="1", LINESTYLE="2", LINESTYLEEXT="2")
        self.assertAlmostEqual(sum(dashed) / len(dashed), 0.75, delta=0.05)
        self.assertAlmostEqual(sum(dotted) / len(dotted), 0.5, delta=0.08)
        self.assertEqual(drawn(LINEWIDTH="1", LINESTYLEEXT="3"), dotted)           # dash-dot, drawn dotted
        self.assertAlmostEqual(sum(drawn(LINESTYLE="1")) / 360, 0.75, delta=0.05)  # and as a hairline
        self.assertAlmostEqual(sum(drawn(LINESTYLE="2")) / 360, 0.5, delta=0.05)

    def test_where_a_collapsed_blankets_box_is(self):
        # Each as Altium's own picture has it (A190); 100 added to every coordinate
        def rect(w, h):
            return [(0, 0), (w, 0), (w, h), (0, h)]
        cases = [
            (rect(300, 200), (0, 100, 100, 200)), (rect(60, 300), (0, 200, 100, 300)),        # high: the top left
            (rect(300, 150), (220, 20, 280, 80)), (rect(800, 150), (720, 20, 780, 80)),       # low: the bottom right
            (rect(300, 60), (220, 20, 280, 80)), (rect(60, 150), (-20, 20, 40, 80)),
            (rect(240, 179), (160, 20, 220, 80)), (rect(240, 180), (0, 80, 100, 180)),        # where it changes
            (rect(300, 150)[::-1], (220, 20, 280, 80)), (rect(300, 300)[2:] + rect(300, 300)[:2], (0, 200, 100, 300)),
            (rect(50, 150), (0, 50, 100, 150)),
            # a corner cut off, and shapes that are no rectangle
            ([(0, 0), (300, 0), (300, 300), (100, 300), (0, 200)], (100, 200, 200, 300)),
            ([(0, 0), (300, 0), (300, 300), (250, 300), (0, 50)], (250, 200, 350, 300)),
            ([(0, 0), (300, 0), (300, 300), (200, 300), (0, 200)], (120, 200, 180, 300)),
            ([(0, 0), (300, 0), (300, 200), (200, 300), (0, 300)], (220, 220, 280, 280)),
            ([(0, 0), (200, 0), (300, 100), (300, 300), (0, 300)], (0, 200, 100, 300)),
            ([(0, 0), (200, 0), (300, 100), (300, 150), (0, 150)], (120, 20, 180, 80)),
            ([(0, 0), (300, 0), (300, 300), (150, 300), (150, 150), (0, 150)], (150, 200, 250, 300)),
            ([(0, 0), (300, 0), (150, 300)], (220, 20, 280, 80)),
            ([(150, 0), (300, 150), (150, 300), (0, 150)], (220, 170, 280, 230)),
            ([(260, 120), (70, 100), (20, 140), (80, 140), (130, 190)], (50, 90, 110, 190)),
            ([(110, 180), (90, 220), (40, 150), (0, 160), (0, 60), (110, 0)], (30, 20, 90, 80))]
        # no room for its middle anywhere: at the origin of the sheet
        cases += [(p, (-110, -110, -90, -90)) for p in (rect(40, 300), rect(240, 50), rect(50, 50),
                                                        [(0, 0), (120, 70), (60, 110)])]
        box = [-100, -100, 1100, 600]
        for points, want in cases:
            more = {"LOCATIONCOUNT": str(len(points)), "COLLAPSED": "T", "COLOR": "255"}
            for i, (x, y) in enumerate(points, 1):
                more.update({f"X{i}": str(x // 10 + 10), f"Y{i}": str(y // 10 + 10),
                             f"X{i}_FRAC": str(x % 10 * 10000), f"Y{i}_FRAC": str(y % 10 * 10000)})
            image, _ = self.blanket(box, **more)
            mask = image.point([255 if v == c else 0 for c in self.RED for v in range(256)]).convert("RGB")
            r, g, b = mask.split()
            l, t, right, bottom = ImageChops.multiply(ImageChops.multiply(r, g), b).getbbox()
            got = (l - 200, 500 - bottom, right - 200, 500 - t)
            self.assertLessEqual(max(abs(a - b) for a, b in zip(got, want)), 1, f"{points}: {got}, not {want}")

    def test_a_collapsed_blanket_and_the_bounds(self):
        box = [0, 0, 600, 400]
        image, _ = self.blanket(LINEWIDTH="1", COLLAPSED="T")
        for x, y in ((450, 280), (480, 250), (450, 220), (420, 250)):              # by its cut corner's lower end
            self.assertEqual(px(image, box, x, y, 1000), render.TEXT, (x, y))
        self.assertEqual(px(image, box, 300, 100, 1000), render.SCH_BACKGROUND)
        # what a blanket and a set reach is inside the picture of everything
        _, info = self.blanket(box=None)
        self.assertLessEqual(info["bbox"][1], 100)
        self.assertGreaterEqual(info["bbox"][3], 300)
        records = [{"RECORD": "43", "LOCATION.X": "100", "LOCATION.Y": "100", "ORIENTATION": "1", "NAME": "ABCDEFGH"}]
        _, info = render.render_sheet(records)
        self.assertLessEqual(info["bbox"][0], 760)
        self.assertGreaterEqual(info["bbox"][3], 1300)


if __name__ == "__main__":
    unittest.main()
