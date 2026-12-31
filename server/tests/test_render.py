"""Unit tests for render (pure Python, no Altium needed).

Run from server/:  python -m unittest tests.test_render -v
"""
import io
import math
import os
import struct
import sys
import unittest
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from PIL import Image, ImageChops, ImageDraw, ImageFont  # noqa: E402

import render  # noqa: E402
import schdoc_reader  # noqa: E402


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

    # A193: where Altium has a text, measured on its own print and screen, in
    # ems from the anchor: a line is the font's ascent and descent high, and
    # the letters stand on its descent. An H is 0.662 high (Courier New 0.571)
    FACES = {"Times New Roman": (0.891, 0.216, 0.662), "Arial": (0.905, 0.212, 0.716),
             "Courier New": (0.833, 0.300, 0.571)}

    def letter(self, text, turn=0, just=0, name="Times New Roman", size=30, **font):
        """A red text on its own, a pixel a mil: its ink, [l, b, r, t] from its anchor."""
        records = [{"RECORD": "31", "FONTIDCOUNT": "1", "SIZE1": str(size), "FONTNAME1": name, **font},
                   {"RECORD": "4", "LOCATION.X": "50", "LOCATION.Y": "50", "ORIENTATION": str(turn),
                    "JUSTIFICATION": str(just), "COLOR": "255", "TEXT": text}]
        l, b, r, t = self.box(render.render_sheet(records, [0, 0, 1200, 1000], dpi=1000)[0], self.RED)
        return [l + 500, b - 500, r + 500, t - 500]                               # box() counts from (1000, 1000)

    def test_a_text_stands_on_its_anchor_as_in_altium(self):
        for name, (ascent, descent, capital) in self.FACES.items():
            for size in (10, 30):
                em = size * 9.03
                for turn in range(4):
                    for just in range(9):
                        low = [descent, descent - (ascent + descent) / 2, -ascent][just // 3] * em
                        high = low + capital * em
                        got = self.letter("H", turn, just, name, size=size)
                        # low and high across the way the text runs
                        want, seen = {0: ((low, high), (got[1], got[3])), 1: ((-high, -low), (got[0], got[2])),
                                      2: ((-high, -low), (got[1], got[3])), 3: ((low, high), (got[0], got[2]))}[turn]
                        self.assertLessEqual(max(abs(a - b) for a, b in zip(want, seen)), 2,
                                             f"{name} {size}, turn {turn}, justification {just}: {seen}, not {want}")

    def test_a_text_set_to_the_right_ends_with_its_ink(self):
        # Not with the space the font leaves after its last letter
        for name in self.FACES:
            left, middle, right = (self.letter("Hg", just=j, name=name) for j in range(3))
            self.assertAlmostEqual(right[2], 0, delta=1.5, msg=name)
            self.assertAlmostEqual(middle[2], left[2] / 2, delta=1.5, msg=name)

    def test_a_text_at_180_is_upside_down(self):
        # An L's foot is on the line it stands on, its stem where it starts
        for turn in range(4):
            records = [{"RECORD": "31", "FONTIDCOUNT": "1", "SIZE1": "30", "FONTNAME1": "Arial"},
                       {"RECORD": "4", "LOCATION.X": "100", "LOCATION.Y": "100", "ORIENTATION": str(turn),
                        "JUSTIFICATION": "4", "COLOR": "255", "TEXT": "L"}]
            image, _ = render.render_sheet(records, [0, 0, 2000, 2000], dpi=1000)
            l, b, r, t = self.box(image, self.RED)
            corners = [(l + 5, b + 5), (r - 5, b + 5), (r - 5, t - 5), (l + 5, t - 5)]
            ink = [px(image, [0, 0, 2000, 2000], 1000 + x, 1000 + y, 1000) == self.RED for x, y in corners]
            empty = (2 + turn) % 4                       # upright: the top right one
            self.assertEqual(ink, [i != empty for i in range(4)], f"turn {turn}")

    def test_bold_italic_and_courier_are_drawn_in_their_own_face(self):
        files = {"Times New Roman": ("times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf"),
                 "Arial": ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"),
                 "Courier New": ("cour.ttf", "courbd.ttf", "couri.ttf", "courbi.ttf")}
        for name, faces in files.items():
            for i, face in enumerate(faces):
                font = {k: "T" for k, on in (("BOLD1", i % 2), ("ITALIC1", i // 2)) if on}
                image, _ = render.render_sheet(
                    [{"RECORD": "31", "FONTIDCOUNT": "1", "SIZE1": "30", "FONTNAME1": name, **font},
                     {"RECORD": "4", "LOCATION.X": "10", "LOCATION.Y": "20", "COLOR": "0", "TEXT": "Hag"}],
                    [0, 0, 800, 600], dpi=1000)
                got = ImageChops.invert(image.convert("L")).point([0] * 128 + [255] * 128)
                want = Image.new("L", (800, 600))
                ImageDraw.Draw(want).text((400, 300), "Hag", fill=255, font=ImageFont.truetype(face, 271), anchor="mm")
                want = want.point([0] * 128 + [255] * 128)
                got, want = got.crop(got.getbbox()), want.crop(want.getbbox())
                self.assertLessEqual(max(abs(p - q) for p, q in zip(got.size, want.size)), 1, face)
                off = ImageChops.difference(got, want.resize(got.size)).histogram()[255]
                self.assertLess(off / got.histogram()[255], 0.05, face)

    def test_pin_numbers_and_the_names_of_ports_and_power_ports(self):
        em, line, descent, capital = 90.3, 1.107 * 90.3, 0.216 * 90.3, 0.662 * 90.3
        font = {"RECORD": "31", "FONTIDCOUNT": "1", "SIZE1": "10", "FONTNAME1": "Times New Roman"}
        box = [0, 0, 2000, 2000]

        def ink(record, area):
            """What is as dark as text in area, [l, b, r, t]."""
            image, _ = render.render_sheet([font, record], box, dpi=1000)
            l, b, r, t = area
            part = image.crop((l, 2000 - t, r, 2000 - b)).convert("L").point([255] * 100 + [0] * 156)
            x1, y1, x2, y2 = part.getbbox()
            return [l + x1, t - y2, l + x2, t - y1]

        # A number stands on its pin, level or upright, no space between, and
        # starts 80 off the body, or ends there on a pin to the left or down
        pin = {"RECORD": "2", "LOCATION.X": "100", "LOCATION.Y": "100", "PINLENGTH": "40", "NAME": "", "DESIGNATOR": "H"}
        got = ink({**pin, "PINCONGLOMERATE": "16"}, (1050, 1007, 1350, 1200))
        self.assertAlmostEqual(got[1] - 1000, descent, delta=2)
        self.assertAlmostEqual(got[0], 1080, delta=4)
        got = ink({**pin, "PINCONGLOMERATE": "17"}, (800, 1050, 993, 1350))
        self.assertAlmostEqual(1000 - got[2], descent, delta=2)
        self.assertAlmostEqual(got[1], 1080, delta=4)
        for number in ("H", "HH"):
            got = ink({**pin, "DESIGNATOR": number, "PINCONGLOMERATE": "18"}, (610, 1007, 990, 1200))
            self.assertAlmostEqual(got[2], 920, delta=2)
            got = ink({**pin, "DESIGNATOR": number, "PINCONGLOMERATE": "19"}, (800, 610, 993, 990))
            self.assertAlmostEqual(got[3], 920, delta=2)
        # A power port's name: 20 past the symbol when level, at its end when
        # not; past the power ground's 200, whose last bar is at 190
        for style, end in ((2, 100), (4, 200), (5, 200)):
            port = {"RECORD": "17", "LOCATION.X": "100", "LOCATION.Y": "100", "STYLE": str(style), "TEXT": "H",
                    "SHOWNETNAME": "T"}
            got = ink({**port, "ORIENTATION": "0"}, (1000 + end + 7, 900, 1500, 1100))
            self.assertAlmostEqual(got[0], 1000 + end + 20, delta=4, msg=f"style {style}")
            self.assertAlmostEqual(got[1], 1000 + descent - line / 2, delta=2, msg=f"style {style}")
            got = ink({**port, "ORIENTATION": "1"}, (900, 1000 + end + 7, 1100, 1500))
            self.assertAlmostEqual(got[1], 1000 + end + descent, delta=2, msg=f"style {style}")
            got = ink({**port, "ORIENTATION": "3"}, (900, 500, 1100, 1000 - end - 7))
            self.assertAlmostEqual(got[3], 1000 - end - (line - descent - capital), delta=2, msg=f"style {style}")
        # A port's name is 100 off the end ALIGNMENT says, or in the middle (no
        # ALIGNMENT); on an upright port it reads upwards, 1 is the upper end.
        # On an autosized one it is off the left or the lower end
        port = {"RECORD": "18", "LOCATION.X": "50", "LOCATION.Y": "50", "WIDTH": "90", "HEIGHT": "10", "NAME": "HHH"}
        for style, align, auto, side in (
                (3, None, "F", 1), (3, "1", "F", 0), (3, "2", "F", 2), (7, None, "F", 1), (7, "1", "F", 2),
                (7, "2", "F", 0), (3, None, "T", 0), (3, "2", "T", 0), (7, "1", "T", 0)):
            more = {"AUTOSIZE": auto, **({} if align is None else {"ALIGNMENT": align})}
            upright = style > 3
            area = (462, 560, 538, 1340) if upright else (560, 462, 1340, 538)      # between its points
            got = ink({**port, "STYLE": str(style), **more}, area)
            start, end = (got[1], got[3]) if upright else (got[0], got[2])
            place, want = {0: (start, 600), 1: ((start + end) / 2, 950), 2: (end, 1300)}[side]
            self.assertAlmostEqual(place, want, delta=4, msg=f"style {style}, alignment {align}")
            # across it, the letters stand on the middle rule's line
            across, stands = (got[2], 500 + line / 2 - descent) if upright else (got[1], 500 - line / 2 + descent)
            self.assertAlmostEqual(across, stands, delta=2, msg=f"style {style}")

    # A harness's objects are in the file's second stream, whose OWNERINDEX
    # counts from its own first record
    PAPER, ENTRY = render.SCH_BACKGROUND, (0, 58, 112)

    def harness(self, *more, box=(0, 0, 1000, 1000), main=()):
        """A picture, a pixel a mil, of the second stream's records."""
        font = {"RECORD": "31", "FONTIDCOUNT": "2", "SIZE1": "10", "FONTNAME1": "Times New Roman", "SIZE2": "20",
                "FONTNAME2": "Times New Roman"}
        return render.render_sheet([font, *main], list(box), 1000, additional=[None, *more])[0]

    def over(self, under, colour):
        """A harness's colour, half see-through, over another."""
        return tuple(u + (c - u) * 125 / 255 for u, c in zip(under, colour))

    def near(self, image, x, y, colour, msg=""):
        got = px(image, (0, 0, 1000, 1000), x, y, 1000)
        self.assertLessEqual(max(abs(a - b) for a, b in zip(got, colour)), 2, f"{msg} {(x, y)}: {got}, not {colour}")

    def test_a_harness_connector_on_each_side(self):
        # 300 deep, 400 along, its primary 100 along: the bracket's arcs have a
        # radius of 50, and its tip is on the side HARNESSCONNECTORSIDE names
        r = 50 * math.sqrt(0.5)
        for side in range(4):
            w, h = (300, 400) if side < 2 else (400, 300)
            more = {"HARNESSCONNECTORSIDE": str(side)} if side else {}        # the file leaves a 0 out
            image = self.harness({"RECORD": "215", "LOCATION.X": "30", "LOCATION.Y": "70", "XSIZE": str(w // 10),
                                  "YSIZE": str(h // 10), "LINEWIDTH": "1", "COLOR": "255", "AREACOLOR": "16711680",
                                  "PRIMARYCONNECTIONPOSITION": "10", **more})

            def at(u, v):
                """u from the side across from the tip, v from the top or the left."""
                return ((600 - u, 700 - v), (300 + u, 700 - v), (300 + v, 400 + u), (300 + v, 700 - u))[side]
            for u, v in ((297, 100), (250, 250), (250, 340), (200 + r, 50 - r), (200 + r, 350 + r), (300 - r, 50 + r),
                         (300 - r, 150 - r)):
                self.near(image, *at(u, v), self.RED, f"side {side}, bracket")
            for u, v in ((10, 10), (190, 390), (240, 200), (270, 100)):
                self.near(image, *at(u, v), self.over(self.PAPER, (0, 0, 255)), f"side {side}, fill")
            for u, v in ((-4, 200), (296, 10), (270, 200), (290, 60), (290, 140), (310, 100)):
                self.near(image, *at(u, v), self.PAPER, f"side {side}, outside")

    def test_a_brackets_radius_width_and_default_colour(self):
        # Half the shorter part, at most 100, however shallow the connector
        for (w, h, primary), radius in (((300, 200, 50), 25), ((500, 700, 200), 100), ((300, 400, 380), 10),
                                        ((100, 400, 200), 100)):
            for line, wide in ((None, 1), ("1", 10), ("2", 30), ("3", 50)):
                # No COLOR in the file is black
                image = self.harness({"RECORD": "215", "LOCATION.X": "30", "LOCATION.Y": "90", "XSIZE": str(w // 10),
                                      "YSIZE": str(h // 10), "HARNESSCONNECTORSIDE": "1", "AREACOLOR": "16777215",
                                      "PRIMARYCONNECTIONPOSITION": str(primary // 10),
                                      **({} if line is None else {"LINEWIDTH": line})})
                l, t, r, b = image.convert("L").point([255] * 60 + [0] * 196).getbbox() or (0, 0, 0, 0)
                tip = 300 + w
                for got, want in ((l, tip - 2 * radius - wide / 2), (r, tip + wide / 2), (t, 100 - wide / 2),
                                  (b, 100 + h + wide / 2)):
                    self.assertAlmostEqual(got, want, delta=2, msg=f"{w} x {h}, {primary}, LINEWIDTH {line}")

    def test_harness_entries_are_on_their_sides(self):
        body = {"RECORD": "215", "LOCATION.X": "30", "LOCATION.Y": "70", "XSIZE": "40", "YSIZE": "40", "COLOR": "255",
                "AREACOLOR": "16777215", "PRIMARYCONNECTIONPOSITION": "20"}
        # The tip is on the other side than the entries
        for side, tip in ((0, "1"), (1, None), (2, "3"), (3, "2")):
            entry = {"RECORD": "216", "OWNERINDEX": "1", "DISTANCEFROMTOP": "1", "NAME": "HH", "TEXTFONTID": "1",
                     "COLOR": "255", "TEXTCOLOR": "7354880", **({"SIDE": str(side)} if side else {})}
            image = self.harness({"RECORD": "217", "ISHIDDEN": "T", "TEXT": "HH", "LOCATION.X": "10", "LOCATION.Y": "10"},
                                 {**body, **({"HARNESSCONNECTORSIDE": tip} if tip else {})}, entry,
                                 {**entry, "DISTANCEFROMTOP": "2", "DISTANCEFROMTOP_FRAC1": "500000", "NAME": ""})
            x, y = ((300, 600), (700, 600), (400, 700), (400, 300))[side]
            for dx, dy in ((0, 0), (8, 0), (-8, 0), (0, 8), (0, -8)):
                self.near(image, x + dx, y + dy, self.ENTRY, f"side {side}, dot")
            self.near(image, *((x, 450) if side < 2 else (550, y)), self.ENTRY, f"side {side}, the dot at 250")
            # The name, 50 in, upwards on the top and the bottom
            l, b, r, t = ((320, 540, 500, 660), (500, 540, 680, 660), (340, 500, 460, 680), (340, 320, 460, 500))[side]
            part = image.crop((l, 1000 - t, r, 1000 - b))
            ink = ImageChops.invert(ImageChops.difference(part, Image.new("RGB", part.size, self.ENTRY)).convert("L"))
            x1, y1, x2, y2 = ink.point([0] * 253 + [255] * 3).getbbox()
            got = [l + x1, t - y2, l + x2, t - y1]
            place = (got[0] - 350, 650 - got[2], 650 - got[3], got[1] - 350)[side]
            self.assertAlmostEqual(place, 0, delta=3, msg=f"side {side}: {got}")
            # Across, the letters stand 30.5 under the middle
            self.assertAlmostEqual(got[1] if side < 2 else got[2], 569.5 if side < 2 else 430.5, delta=2,
                                   msg=f"side {side}: {got}")

    def test_a_harness_type_is_drawn_where_it_is_and_not_when_hidden(self):
        name = {"RECORD": "217", "LOCATION.X": "50", "LOCATION.Y": "50", "TEXT": "HH", "FONTID": "2", "COLOR": "255",
                "NOTAUTOPOSITION": "T"}
        self.assertEqual(self.harness({**name, "ISHIDDEN": "T"}).getcolors(), [(1000 * 1000, self.PAPER)])
        self.assertGreater(len(self.harness(name).getcolors(1 << 20)), 1, "nothing is drawn")
        got = [v + 500 for v in self.box(self.harness(name, box=(0, 0, 2000, 2000)), self.RED)]
        for have, want in zip(got, (3, 39, 257, 159)):
            self.assertAlmostEqual(have, want, delta=4, msg=got)
        turned = self.harness({**name, "ORIENTATION": "1", "JUSTIFICATION": "2"}, box=(0, 0, 2000, 2000))
        got = [v + 500 for v in self.box(turned, self.RED)]
        self.assertAlmostEqual(got[2], -39, delta=2)
        self.assertAlmostEqual(got[3], 0, delta=2)

    def test_a_signal_harness_by_width_and_colour(self):
        # The band is lighter than the colour, by 90 in a dark one, by 30 else
        lighter = {(255, 0, 0): (255, 90, 90), (0, 128, 0): (90, 218, 90), (173, 188, 231): (203, 218, 255),
                   (100, 100, 100): (130, 130, 130), (90, 90, 90): (180, 180, 180), (255, 60, 0): (255, 90, 30),
                   (0, 0, 0): (90, 90, 90)}
        for width, wide in ((None, 20), (1, 30), (2, 50), (3, 70)):
            for colour, light in lighter.items():
                more = {} if width is None else {"LINEWIDTH": str(width)}
                if any(colour):                                          # the file leaves black out
                    more["COLOR"] = str(colour[0] + 256 * colour[1] + 65536 * colour[2])
                image = self.harness({"RECORD": "218", "LOCATIONCOUNT": "2", "X1": "20", "Y1": "50", "X2": "80",
                                      "Y2": "50", **more})
                msg, band = f"LINEWIDTH {width}, {colour}", self.over(self.PAPER, light)
                self.near(image, 200 - wide / 2 + 2, 500, band, msg)
                self.near(image, 290, 500 + wide / 2 - 2, band, msg)
                for y in (500 + wide / 2 + 2, 500 - wide / 2 - 2):
                    self.near(image, 290, y, self.PAPER, msg)
                line = self.over(band, colour)
                self.near(image, 290, 500, line, msg)
                # The end has one more disc of each, the start none
                self.near(image, 800 + wide / 2 - 2, 500, self.over(band, light), msg)
                self.near(image, 800, 500, self.over(self.over(line, light), colour), msg)

    def test_a_signal_harnesss_ticks(self):
        # One each 100, from 20 to 60 along (40 to 80 on a slant), counted from
        # the left end, or the lower one: down to the right, whichever way it runs
        band = self.over(self.PAPER, (255, 90, 90))
        tick, s = self.over(band, self.RED), math.sqrt(0.5)
        wire = {"RECORD": "218", "LOCATIONCOUNT": "2", "LINEWIDTH": "2", "COLOR": "255"}
        for (x, y), first, u, n in (((25, 0), 20, (1, 0), (0, 1)), ((0, 25), 20, (0, 1), (1, 0)),
                                    ((18, 18), 40, (s, s), (-s, s)), ((18, -18), 40, (s, -s), (s, s))):
            for a, b in (((50, 50), (50 + x, 50 + y)), ((50 + x, 50 + y), (50, 50))):
                image = self.harness({**wire, "X1": str(a[0]), "Y1": str(a[1]), "X2": str(b[0]), "Y2": str(b[1])})
                for i in (100, 0):
                    for along, across, want in ((first + i, 17, tick), (first + 40 + i, -17, tick),
                                                (first + 5 + i, -17, band), (first + 40 + i, 17, band)):
                        self.near(image, 500 + along * u[0] + across * n[0], 500 + along * u[1] + across * n[1], want,
                                  f"{a} to {b}, {along} along, {across} across")
        # None that would not end on it
        image = self.harness({**wire, "X1": "20", "Y1": "50", "X2": "25", "Y2": "50"})
        self.near(image, 221, 517, band)

    def test_harnesses_in_the_sheets_order_and_in_its_bounds(self):
        wire = {"RECORD": "27", "LOCATIONCOUNT": "2", "X1": "50", "Y1": "30", "X2": "50", "Y2": "70", "INDEXINSHEET": "7"}
        unplaced = {"RECORD": "29", "INDEXINSHEET": "-1", "LOCATION.X": "10", "LOCATION.Y": "10"}
        harness = {"RECORD": "218", "LOCATIONCOUNT": "2", "LINEWIDTH": "2", "COLOR": "255", "X1": "20", "Y1": "50",
                   "X2": "80", "Y2": "50"}
        for at, wire_on_top in (("6", True), ("8", False)):
            image = self.harness({**harness, "INDEXINSHEET": at}, main=(wire, unplaced))
            got = px(image, (0, 0, 1000, 1000), 500, 515, 1000)
            self.assertNotEqual(got, self.PAPER)
            self.assertEqual(got == render.WIRE, wire_on_top, at)
        _, info = render.render_sheet([{"RECORD": "31"}], additional=[None, {
            "RECORD": "215", "LOCATION.X": "30", "LOCATION.Y": "70", "XSIZE": "40", "YSIZE": "20",
            "PRIMARYCONNECTIONPOSITION": "10"}, harness])
        l, b, r, t = info["bbox"]
        self.assertTrue(l <= 200 and b <= 500 and r >= 800 and t >= 700, info["bbox"])

    BLANKET = {"RECORD": "225", "LOCATIONCOUNT": "5", "X1": "10", "Y1": "10", "X2": "50", "Y2": "10", "X3": "50",
               "Y3": "20", "X4": "40", "Y4": "30", "X5": "10", "Y5": "30", "AREACOLOR": "255"}

    def blanket(self, box=(0, 0, 600, 400), **more):
        wire = {"RECORD": "27", "LOCATIONCOUNT": "2", "X1": "5", "Y1": "15", "X2": "55", "Y2": "15"}
        return render.render_sheet([None, {"RECORD": "31"}, wire], box, 1000, additional=[None, {**self.BLANKET, **more}])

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

    def test_port_arrows_follow_the_io_type(self):
        left, right, none = (True, False), (False, True), (False, False)
        for io, wired, want in ((0, none, right), (1, none, right), (2, none, right), (3, none, (True, True)),
                                (0, left, none), (0, right, none),       # unspecified: a plain box once wired
                                (1, left, right), (1, right, left),      # output: away from its wire
                                (2, left, left), (2, right, right)):     # input: at its wire
            self.assertEqual(render.port_arrows(io, False, False, wired), want, (io, wired))
        self.assertEqual(render.port_arrows(0, True, False, right), (True, True))   # harness
        self.assertEqual(render.port_arrows(2, False, True, none), (True, False))   # vertical: down

    def test_port_pointed_at_its_wire(self):
        port = {"RECORD": "18", "LOCATION.X": "10", "LOCATION.Y": "20", "WIDTH": "50", "HEIGHT": "10",
                "IOTYPE": "2", "AREACOLOR": "8454143"}
        wire = {"RECORD": "27", "LOCATIONCOUNT": "2", "X1": "60", "Y1": "20", "X2": "80", "Y2": "20"}
        box = [0, 0, 1000, 400]
        image, _ = render.render_sheet([port, wire], box, dpi=1000)
        self.assertEqual(px(image, box, 120, 235, 1000), (255, 255, 128))        # square at the left
        self.assertEqual(px(image, box, 590, 240, 1000), render.SCH_BACKGROUND)  # cut off at the right


class PictureTest(unittest.TestCase):
    BOX = [0, 0, 1000, 400]
    PIC = {"RECORD": "30", "LOCATION.X": "10", "LOCATION.Y": "10", "CORNER.X": "50", "CORNER.Y": "30",
           "EMBEDIMAGE": "T", "FILENAME": "C:\\docs\\Block.PNG"}

    @staticmethod
    def bmp():
        """White at the left, red at the right."""
        im = Image.new("RGB", (40, 20), (255, 255, 255))
        im.paste((255, 0, 0), (20, 0, 40, 20))
        buf = io.BytesIO()
        im.save(buf, format="BMP")
        return buf.getvalue()

    def draw(self, records, pictures=None, box=BOX, dpi=1000):
        return render.render_sheet(records, box, dpi, pictures)

    def test_storage_stream(self):
        name, data = b"C:\\docs\\block.png", zlib.compress(self.bmp())
        body = b"\xd0" + bytes([len(name)]) + name + struct.pack("<I", len(data)) + data
        head = b"|HEADER=Icon storage|WEIGHT=2\0"
        broken = b"\xd0\x01x" + struct.pack("<I", 4) + b"nope"
        stream = struct.pack("<I", len(head)) + head
        for b in (broken, body):
            stream += struct.pack("<I", len(b) | 1 << 24) + b
        self.assertEqual(schdoc_reader.parse_pictures(stream),
                         {schdoc_reader.picture_key(self.PIC["FILENAME"]): self.bmp()})

    def test_picture_drawn_and_listed(self):
        line = {"RECORD": "13", "LOCATION.X": "10", "LOCATION.Y": "20", "CORNER.X": "50", "CORNER.Y": "20",
                "COLOR": "0"}
        key = schdoc_reader.picture_key(self.PIC["FILENAME"])
        image, info = self.draw([line, self.PIC], {key: self.bmp()})
        self.assertEqual(px(image, self.BOX, 400, 150, 1000), (255, 0, 0))
        self.assertEqual(px(image, self.BOX, 200, 200, 1000), (0, 0, 0))    # not hidden by the white
        self.assertEqual(info["pictures"], [{"file": "Block.PNG", "box": [100, 100, 500, 300], "drawn": True}])
        # Far zoomed in, only the part in view is scaled
        image, _ = self.draw([self.PIC], {key: self.bmp()}, [399, 199, 400, 200], 1000000)
        self.assertEqual(image.getpixel((500, 500)), (255, 0, 0))
        self.assertEqual(self.draw([self.PIC], {}, [600, 0, 700, 100])[1]["pictures"], [])   # out of view

    def test_a_picture_not_drawn_says_why(self):
        key = schdoc_reader.picture_key(self.PIC["FILENAME"])
        for record, pictures, why in ((self.PIC, {}, "missing"), (self.PIC, {key: b"BM junk"}, "cannot be read"),
                                      ({**self.PIC, "EMBEDIMAGE": "F"}, {}, "linked")):
            image, info = self.draw([record], pictures)
            self.assertFalse(info["pictures"][0]["drawn"])
            self.assertIn(why, info["pictures"][0]["problem"])
            self.assertEqual(px(image, self.BOX, 300, 200, 1000), render.MISSING)    # the crossed frame

    def test_what_is_left_out_is_counted(self):
        at = {"LOCATION.X": "10", "LOCATION.Y": "10"}
        _, info = self.draw([{"RECORD": "211", **at}, {"RECORD": "211", **at}, {"RECORD": "4", "TEXT": "=Title", **at},
                             {"RECORD": "4", "TEXT": "drawn", **at}, {"RECORD": "999", **at},
                             {"RECORD": "211", "LOCATION.X": "500", "LOCATION.Y": "10"}])
        self.assertEqual(info["not_drawn"], {"compile masks": 2, "record type 999": 1,
                                             "special strings (texts such as =Title)": 1})

    def test_see_through_rectangle(self):
        below = {"RECORD": "14", "LOCATION.X": "10", "LOCATION.Y": "10", "CORNER.X": "30", "CORNER.Y": "30",
                 "ISSOLID": "T", "AREACOLOR": "0"}
        above = {**below, "CORNER.X": "50", "AREACOLOR": "65535", "TRANSPARENT": "T"}
        image, _ = self.draw([below, above])
        r, g, b = px(image, self.BOX, 200, 200, 1000)
        self.assertTrue(100 < r < 156 and 100 < g < 156 and b == 0, (r, g, b))

    def test_note_sheet_entry_and_bus_entry(self):
        note = {"RECORD": "209", "LOCATION.X": "10", "LOCATION.Y": "10", "CORNER.X": "50", "CORNER.Y": "30",
                "ISSOLID": "T", "AREACOLOR": "255", "TEXT": "one two~1three", "WORDWRAP": "T", "ALIGNMENT": "1"}
        image, info = self.draw([note])
        self.assertEqual(px(image, self.BOX, 480, 120, 1000), (255, 0, 0))
        self.assertIn(render.TEXT, image.crop((100, 100, 500, 300)).getdata())
        symbol = {"RECORD": "15", "LOCATION.X": "10", "LOCATION.Y": "30", "XSIZE": "50", "YSIZE": "20",
                  "AREACOLOR": "65280"}
        entry = {"RECORD": "16", "OWNERINDEX": "0", "DISTANCEFROMTOP": "1", "NAME": "", "AREACOLOR": "255"}
        bus = {"RECORD": "37", "LOCATION.X": "70", "LOCATION.Y": "10", "CORNER.X": "80", "CORNER.Y": "20",
               "COLOR": "255"}
        # records[0] is the sheet header: OWNERINDEX 0 is records[1]
        image, info = self.draw([{"RECORD": "31"}, symbol, entry, bus])
        self.assertEqual(px(image, self.BOX, 130, 200, 1000), (255, 0, 0))
        self.assertEqual(px(image, self.BOX, 750, 150, 1000), (255, 0, 0))
        self.assertEqual(info["not_drawn"], {})


if __name__ == "__main__":
    unittest.main()
