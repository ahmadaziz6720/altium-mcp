"""Pictures of a board area or a schematic sheet, drawn here rather than
captured from Altium's window, so nothing in Altium moves or comes to the
front.

render_pcb draws what objects_in_area returns (with region outlines) and the
board outline. render_sheet reads the .SchDoc file itself (schdoc_reader),
so the sheet need not be open, and shows what is saved on disk.

Pure Python with PIL; the drawing is unit-tested in tests/test_render.py.
"""

import io
import math
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFont

from pcb_geometry import MULTI_LAYER, is_copper_layer, layer_key, via_layers

MAX_PIXELS = 4000          # longest side; dpi is lowered to stay under it

# Colours close to Altium's defaults, on its black background. Layer names
# go through layer_key, so "Multi Layer" and "multi-layer" are one layer.
PCB_BACKGROUND = (0, 0, 0)
PCB_COLOURS = {layer_key(name): colour for name, colour in {
    "Top Layer": (255, 0, 0), "Bottom Layer": (0, 0, 255), "Multi Layer": (192, 192, 192),
    "Top Overlay": (255, 255, 0), "Bottom Overlay": (128, 128, 0), "Keep-Out Layer": (255, 0, 255),
    "Top Paste": (128, 128, 128), "Bottom Paste": (128, 0, 0), "Top Solder": (128, 0, 128),
    "Bottom Solder": (255, 0, 255), "Drill Drawing": (255, 0, 42),
}.items()}
MID_COLOURS = [(188, 142, 0), (112, 219, 250), (0, 204, 102), (153, 51, 255), (0, 255, 255), (128, 128, 255)]
MECH_COLOUR = (196, 112, 230)
VIA_COLOUR = (160, 160, 160)
HOLE_COLOUR = (60, 60, 60)
OUTLINE_COLOUR = (255, 255, 255)
DEFAULT_PCB_LAYERS = ["Top Layer", "Bottom Layer", "Top Overlay", "Multi Layer"]


def _layer_number(key: str, prefix: str) -> Optional[int]:
    rest = key[len(prefix):]
    return int(rest) if key.startswith(prefix) and rest.isdigit() else None


def layer_colour(layer: str) -> Tuple[int, int, int]:
    key = layer_key(layer)
    if key in PCB_COLOURS:
        return PCB_COLOURS[key]
    if key.startswith("midlayer"):
        n = _layer_number(key, "midlayer")
        return MID_COLOURS[(n - 1) % len(MID_COLOURS)] if n else MID_COLOURS[0]
    if key.startswith("mechanical"):
        return MECH_COLOUR
    return (200, 200, 200)


def layer_order(layer: str) -> int:
    """Drawing order: bottom side first, top side last."""
    key = layer_key(layer)
    order = [layer_key(n) for n in ("Bottom Overlay", "Bottom Solder", "Bottom Paste", "Bottom Layer")]
    if key in order:
        return order.index(key)
    if key.startswith("midlayer"):
        n = _layer_number(key, "midlayer")
        return 100 - n if n is not None else 50
    after = [layer_key(n) for n in ("Top Layer", "Multi Layer", "Top Paste", "Top Solder", "Top Overlay",
                                    "Keep-Out Layer")]
    if key in after:
        return 200 + after.index(key)
    return 300


class Canvas:
    """A box in board or sheet units (mils) mapped to pixels, y up."""

    def __init__(self, bbox, dpi: float, background, margin: float = 0.0):
        x1, y1, x2, y2 = bbox
        self.x0, self.y0 = min(x1, x2) - margin, min(y1, y2) - margin
        self.x1, self.y1 = max(x1, x2) + margin, max(y1, y2) + margin
        span = max(self.x1 - self.x0, self.y1 - self.y0, 1e-6)
        self.dpi = float(dpi)
        if span * self.dpi / 1000.0 > MAX_PIXELS:
            self.dpi = MAX_PIXELS * 1000.0 / span
        self.k = self.dpi / 1000.0                     # pixels per mil
        self.size = (max(1, int(round((self.x1 - self.x0) * self.k))),
                     max(1, int(round((self.y1 - self.y0) * self.k))))
        self.image = Image.new("RGB", self.size, background)

    def p(self, x, y) -> Tuple[float, float]:
        return ((x - self.x0) * self.k, (self.y1 - y) * self.k)

    def d(self, v) -> float:
        return v * self.k


def _font(px: float, name: str = "arial.ttf"):
    size = max(6, int(round(px)))
    for candidate in (name, "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _rect_corners(cx, cy, w, h, angle_deg):
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    out = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        out.append((cx + dx * c - dy * s, cy + dx * s + dy * c))
    return out


def _segment(draw, cv: Canvas, x1, y1, x2, y2, width, colour):
    w = max(1, int(round(cv.d(width))))
    a, b = cv.p(x1, y1), cv.p(x2, y2)
    draw.line([a, b], fill=colour, width=w)
    r = w / 2.0
    if w > 2:
        for px, py in (a, b):
            draw.ellipse([px - r, py - r, px + r, py + r], fill=colour)


def _pad(draw, cv: Canvas, o: dict, colour):
    w, h, rot = o["x_size"], o["y_size"], o.get("rotation", 0) % 180
    if o.get("shape") == "round":
        # An oval pad at another angle is drawn upright: close enough to see
        if round(rot) == 90:
            w, h = h, w
        a, b = cv.p(o["x"] - w / 2, o["y"] + h / 2), cv.p(o["x"] + w / 2, o["y"] - h / 2)
        draw.ellipse([a, b], fill=colour)
    elif o.get("shape") == "octagonal":
        cut = min(w, h) * 0.29
        pts = [(-w / 2 + cut, -h / 2), (w / 2 - cut, -h / 2), (w / 2, -h / 2 + cut), (w / 2, h / 2 - cut),
               (w / 2 - cut, h / 2), (-w / 2 + cut, h / 2), (-w / 2, h / 2 - cut), (-w / 2, -h / 2 + cut)]
        a = math.radians(rot)
        draw.polygon([cv.p(o["x"] + x * math.cos(a) - y * math.sin(a), o["y"] + x * math.sin(a) + y * math.cos(a))
                      for x, y in pts], fill=colour)
    else:
        draw.polygon([cv.p(x, y) for x, y in _rect_corners(o["x"], o["y"], w, h, rot)], fill=colour)
    if o.get("hole"):
        r = o["hole"] / 2
        a, b = cv.p(o["x"] - r, o["y"] + r), cv.p(o["x"] + r, o["y"] - r)
        draw.ellipse([a, b], fill=HOLE_COLOUR)


def _arc(draw, cv: Canvas, o: dict, colour):
    w = max(1, int(round(cv.d(o["width"]))))
    # PIL draws the width inward from the box: a box of radius r + w/2 puts
    # the copper from r - w/2 to r + w/2, as Altium has it
    r = o["radius"] + w / cv.k / 2
    a, b = cv.p(o["cx"] - r, o["cy"] + r), cv.p(o["cx"] + r, o["cy"] - r)
    start, end = o["start_angle"], o["end_angle"]
    # PIL measures clockwise on a y-down image; Altium counter-clockwise with y up
    draw.arc([a, b], start=-end, end=-start, fill=colour, width=w)


def _region(sheet: Image.Image, cv: Canvas, contours: List[dict], colour):
    """One region onto sheet: its solid contours less its holes, through a
    mask of the region's own box, so its holes cut nothing else."""
    polys = [(c["hole"], [cv.p(x, y) for x, y in c["points"]]) for c in contours if len(c["points"]) >= 3]
    if not polys:
        return
    xs = [x for _, pts in polys for x, _ in pts]
    ys = [y for _, pts in polys for _, y in pts]
    x0, y0 = max(0, int(math.floor(min(xs)))), max(0, int(math.floor(min(ys))))
    x1, y1 = min(sheet.size[0], int(math.ceil(max(xs))) + 1), min(sheet.size[1], int(math.ceil(max(ys))) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    md = ImageDraw.Draw(mask)
    for hole in (False, True):
        for h, pts in polys:
            if h == hole:
                md.polygon([(x - x0, y - y0) for x, y in pts], fill=0 if hole else 255)
    sheet.paste(tuple(colour) + (255,), (x0, y0, x1, y1), mask)


def _angle_off(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def _arc_sweep(s: dict, nxt: dict) -> Tuple[float, float]:
    """Where an outline arc starts (degrees) and how far it turns (+ is
    counter-clockwise) from its vertex s to the next vertex nxt."""
    a0 = math.degrees(math.atan2(s["y"] - s["cy"], s["x"] - s["cx"]))
    if "start_angle" not in s:
        # Angles not known: the short way round
        a1 = math.degrees(math.atan2(nxt["y"] - s["cy"], nxt["x"] - s["cx"]))
        return a0, (a1 - a0 + 540) % 360 - 180
    # Altium's arc runs counter-clockwise from its start angle to its end
    # angle; the outline walks it from whichever end is this vertex
    ccw = (s["end_angle"] - s["start_angle"]) % 360 or 360
    forward = _angle_off(a0, s["start_angle"]) <= _angle_off(a0, s["end_angle"])
    return a0, ccw if forward else -ccw


def _outline_points(segments: List[dict]) -> List[Tuple[float, float]]:
    """The outline as points, its arcs as short lines."""
    pts = []
    n = len(segments)
    for i, s in enumerate(segments):
        pts.append((s["x"], s["y"]))
        if s["kind"] == 1 and s["radius"] > 0:
            a0, sweep = _arc_sweep(s, segments[(i + 1) % n])
            steps = max(16, int(abs(sweep) / 5))
            for k in range(1, steps):
                a = math.radians(a0 + sweep * k / steps)
                pts.append((s["cx"] + s["radius"] * math.cos(a), s["cy"] + s["radius"] * math.sin(a)))
    return pts


def outline_box(segments: List[dict]) -> Optional[List[float]]:
    """[x1, y1, x2, y2] around the outline, its arcs included."""
    pts = _outline_points(segments)
    if not pts:
        return None
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def _via_wanted(v: dict, wanted: set, copper_wanted: bool, stack: Optional[List[str]]) -> bool:
    """Whether a via reaches one of the wanted layers: a through via any
    copper layer; a blind via the layers it spans, when the board's layer
    stack says which those are, else (span not known) any copper layer."""
    ends = {layer_key(v.get("low_layer")), layer_key(v.get("high_layer"))}
    through = ends == {layer_key("Top Layer"), layer_key("Bottom Layer")}
    if not copper_wanted:
        return through and MULTI_LAYER in wanted
    keys = {layer_key(n) for n in (stack or [])}
    if through or not ends <= keys:
        return True
    return bool({layer_key(n) for n in via_layers(v["low_layer"], v["high_layer"], stack)} & wanted)


def render_pcb(objects: List[dict], bbox, layers: Optional[List[str]] = None, dpi: float = 300,
               outline: Optional[List[dict]] = None, labels: bool = True,
               stack: Optional[List[str]] = None) -> Tuple[Image.Image, dict]:
    """Draw board objects (objects_in_area dicts in mils, with region
    contours) inside bbox [x1, y1, x2, y2] (mils), layer by layer. stack is
    the board's copper layers top to bottom, for the layers a blind via spans."""
    cv = Canvas(bbox, dpi, PCB_BACKGROUND)
    wanted = {layer_key(l) for l in (layers or DEFAULT_PCB_LAYERS)}
    copper_wanted = any(is_copper_layer(l, stack) for l in wanted)
    if copper_wanted:
        wanted.add(MULTI_LAYER)
    by_layer: Dict[str, List[dict]] = {}
    names: Dict[str, str] = {}          # layer key -> Altium's name, for drawn
    vias = []
    texts = []
    for o in objects:
        if o["kind"] == "via":
            if _via_wanted(o, wanted, copper_wanted, stack):
                vias.append(o)
            continue
        # A region that is not copper (region_kind: a cutout, a keepout)
        # would be painted as if it were, over what lies under it
        if o["kind"] in ("polygon", "component") or o.get("hidden") or o.get("region_kind"):
            continue
        layer = layer_key(o.get("layer"))
        if layer not in wanted:
            continue
        names.setdefault(layer, (o.get("layer") or "").lower())
        (texts if o["kind"] == "text" else by_layer.setdefault(layer, [])).append(o)

    drawn = {}
    for key in sorted(by_layer, key=layer_order):
        layer = names[key]
        colour = layer_colour(layer)
        # Pours on an image of their own, each region with its holes cut, and
        # the other copper on top: copper in a pour's cut-out stays visible
        sheet = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        copper = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(copper)
        for o in by_layer[key]:
            k = o["kind"]
            if k == "track":
                _segment(draw, cv, o["x1"], o["y1"], o["x2"], o["y2"], o["width"], colour)
            elif k == "arc":
                _arc(draw, cv, o, colour)
            elif k == "pad":
                _pad(draw, cv, o, colour)
            elif k == "fill":
                cx, cy = (o["x1"] + o["x2"]) / 2, (o["y1"] + o["y2"]) / 2
                w, h = abs(o["x2"] - o["x1"]), abs(o["y2"] - o["y1"])
                draw.polygon([cv.p(x, y) for x, y in _rect_corners(cx, cy, w, h, o.get("rotation", 0))], fill=colour)
            elif k == "region":
                l, b, r, t = o["bounds"]
                _region(sheet, cv, o.get("contours") or [{"hole": False, "points": [(l, b), (r, b), (r, t), (l, t)]}],
                        colour)
            drawn[layer] = drawn.get(layer, 0) + 1
        sheet.alpha_composite(copper)
        # Copper slightly see-through, so the layers below still show
        alpha = 255 if key in (MULTI_LAYER, layer_key("Top Overlay"), layer_key("Bottom Overlay")) else 190
        sheet.putalpha(sheet.getchannel("A").point(lambda v: alpha if v else 0))
        cv.image.paste(sheet, (0, 0), sheet)

    draw = ImageDraw.Draw(cv.image)
    if vias or copper_wanted:
        for v in vias:
            r = v["size"] / 2
            draw.ellipse([cv.p(v["x"] - r, v["y"] + r), cv.p(v["x"] + r, v["y"] - r)], fill=VIA_COLOUR)
            r = v["hole"] / 2
            draw.ellipse([cv.p(v["x"] - r, v["y"] + r), cv.p(v["x"] + r, v["y"] - r)], fill=HOLE_COLOUR)
        drawn["vias"] = len(vias)
    for t in texts:
        colour = layer_colour(t.get("layer", ""))
        font = _font(cv.d(t["height"]) * 1.15)
        x, y = cv.p(t["x"], t["y"])
        rot = round(t.get("rotation", 0)) % 360
        if rot in (0, 360):
            draw.text((x, y), t["text"], fill=colour, font=font, anchor="ls")
        else:
            box = draw.textbbox((0, 0), t["text"], font=font, anchor="ls")
            tile = Image.new("RGBA", (box[2] - box[0] + 2, box[3] - box[1] + 2), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((-box[0] + 1, -box[1] + 1), t["text"], fill=colour, font=font)
            tile = tile.rotate(rot, expand=True)
            cv.image.paste(tile, (int(x), int(y - tile.size[1])), tile)
    drawn["texts"] = len(texts)
    if outline:
        pts = [cv.p(x, y) for x, y in _outline_points(outline)]
        if len(pts) > 1:
            draw.line(pts + [pts[0]], fill=OUTLINE_COLOUR, width=max(1, int(cv.d(5))))
    return cv.image, {"dpi": round(cv.dpi, 1), "size_px": list(cv.size), "drawn": drawn}


# ---------------------------------------------------------------- schematic

SCH_BACKGROUND = (255, 255, 252)
WIRE = (0, 0, 160)
BODY_LINE = (128, 0, 0)
BODY_FILL = (255, 255, 176)
TEXT = (0, 0, 0)
LABEL = (128, 0, 0)
PORT_FILL = (255, 255, 176)
JUNCTION = (0, 0, 160)
POWER = (0, 0, 0)
MISSING = (200, 0, 0)
# Placed objects that are not drawn, by record type, as render_sheet names
# them in "not_drawn"; any other type is listed by its number
NOT_DRAWN = {"3": "IEEE symbols", "9": "pie charts", "211": "compile masks"}

# A parameter set's symbol, measured on Altium's own picture of it: (u, v) in
# mils, u along the way it points and v to the left of that
SET_LARGE = (120, 60, 10)          # its circle: how far off, the radius, the line width
SET_TINY = (40, 20, 3)
SET_NAME_AT = 200
SET_PAIR = [[(50, 50), (90, 50), (110, 30), (150, 30), (170, 50), (210, 50)],
            [(50, 75), (90, 75), (110, 95), (150, 95), (170, 75), (210, 75)]]
SET_PAIR_WIDTH = 10
SET_LETTER_FONT = ("Times New Roman", 10.0, False, False)      # the "i" in the circle, whatever the sheet's fonts
# A sheet's font: its files (regular, bold, italic, both), and how far its
# letters reach over and under the line they stand on, in ems. A line of text
# is the two together high in Altium. A font not here is drawn as Arial
SCH_FONTS = {"times new roman": (("times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf"), 0.891, 0.216),
             "courier new": (("cour.ttf", "courbd.ttf", "couri.ttf", "courbi.ttf"), 0.833, 0.300)}
SCH_ARIAL = (("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"), 0.905, 0.212)
PORT_NAME_INSET = 100              # a port's name off the end its alignment names
PIN_NUMBER_INSET = 80              # a pin's number off the body
LINE_WIDTHS = {0: 0, 1: 10, 2: 30, 3: 50}      # LINEWIDTH in mils; 0 is one pixel
# Harnesses, measured on Altium's own print and screen, in mils
HARNESS_ALPHA = 125                # of 255: a connector's fill, all of a signal harness
BRACKET_RADIUS = 100               # at most: half the shorter part beside the tip
HARNESS_DOT = 10                   # radius of an entry's dot
HARNESS_NAME_INSET = 50            # an entry's name off its side
BAND_WIDTHS = {0: 20, 1: 30, 2: 50, 3: 70}     # a signal harness, by LINEWIDTH
HARNESS_LINE = 10                  # the line along its middle
TICK_WIDTH, TICK_PITCH, TICK_LENGTH = 15, 100, 40


def _colour(value, default):
    """Altium stores colours as BGR integers."""
    try:
        v = int(value)
    except (TypeError, ValueError):
        return default
    return (v & 0xFF, (v >> 8) & 0xFF, (v >> 16) & 0xFF)


def _turned(x, y, d, points):
    """Points (u, v) of a symbol at (x, y) that points along d, on the sheet."""
    return [(x + u * d[0] - v * d[1], y + u * d[1] + v * d[0]) for u, v in points]


def _blend(cv: Canvas, colour, *paths):
    """Paint paths [(points, width)] half see-through over the picture, round
    at their ends, as one coat: where they overlap is no darker."""
    r = max(w for _, w in paths) / 2 + 2 / cv.k
    xs, ys = [q[0] for path, _ in paths for q in path], [q[1] for path, _ in paths for q in path]
    l, t = cv.p(min(xs) - r, max(ys) + r)
    right, b = cv.p(max(xs) + r, min(ys) - r)
    l, t = max(0, int(l)), max(0, int(t))
    size = (min(cv.size[0], int(right) + 1) - l, min(cv.size[1], int(b) + 1) - t)
    if min(size) <= 0:
        return
    mask = Image.new("L", size, 0)
    _round_paths(ImageDraw.Draw(mask), cv, paths, HARNESS_ALPHA, (l, t))
    cv.image.paste(colour, (l, t), mask)


def _round_paths(draw, cv: Canvas, paths, fill, origin=(0, 0)):
    """Lines [(points, width)] with round ends; one point is a disc."""
    for path, width in paths:
        w = max(1, int(round(cv.d(width))))
        at = [(x - origin[0], y - origin[1]) for x, y in (cv.p(*q) for q in path)]
        if len(at) > 1:
            draw.line(at, fill=fill, width=w, joint="curve")
        if w > 2:
            for x, y in (at[0], at[-1]):
                draw.ellipse([x - w / 2, y - w / 2, x + w / 2 - 1, y + w / 2 - 1], fill=fill)


def _harness_bracket(r, coord):
    """(outline, bracket) of a harness connector: the points of its fill, and
    of its bracket alone. The tip is on the side HARNESSCONNECTORSIDE names
    (0 left, 1 right, 2 top, 3 bottom), PRIMARYCONNECTIONPOSITION from the top
    or from the left; two quarter circles lead to it on either side."""
    x, y, w, h = (coord(r, k) for k in ("LOCATION.X", "LOCATION.Y", "XSIZE", "YSIZE"))
    side, tip = int(r.get("HARNESSCONNECTORSIDE", 0) or 0), coord(r, "PRIMARYCONNECTIONPOSITION")
    deep, long = (w, h) if side < 2 else (h, w)
    radius = max(0, min(BRACKET_RADIUS, tip / 2, (long - tip) / 2))
    back = deep - 2 * radius

    # u counts from the side across from the tip, v from the top or the left
    def quarter(u, v, start):
        return [(u + radius * math.cos(math.radians(a)), v + radius * math.sin(math.radians(a)))
                for a in range(start, start + 91, 6)]
    # From the one shoulder to the tip, and from the tip to the other
    bracket = (quarter(back, radius, -90) + quarter(deep, tip - radius, 90)[::-1]
               + quarter(deep, tip + radius, 180)[::-1] + quarter(back, long - radius, 0))

    def at(u, v):
        return ((x + w - u, y - v), (x + u, y - v), (x + v, y - h + u), (x + v, y - u))[side]
    return [at(*q) for q in [(0, 0), *bracket, (0, long)]], [at(*q) for q in bracket]


def _signal_harness(cv: Canvas, points, width, colour):
    """A signal harness: per segment a band in a lighter colour, slanted ticks
    and a line in its own, each half see-through; one more disc of the band
    and the line at its last point."""
    add = 90 if sum(colour) < 285 else 30              # measured: 90 up to a mean of 90, 30 from 100
    light = tuple(min(255, c + add) for c in colour)
    rise = (width - TICK_WIDTH) / 2
    for a, b in zip(points, points[1:]):
        _blend(cv, light, ([a, b], width))
        # Ticks go down to the right, counted from the left end or the lower one
        (x0, y0), (x1, y1) = sorted((a, b))
        long = math.hypot(x1 - x0, y1 - y0)
        if long:
            c, n = (x1 - x0) / long, (y1 - y0) / long
            up = -rise if x0 == x1 else rise
            first = TICK_PITCH * 0.2 if x0 == x1 or y0 == y1 else TICK_PITCH * 0.4
            ticks = []
            while first + TICK_LENGTH <= long:
                ticks.append(([(x0 + u * c - v * n, y0 + u * n + v * c)
                               for u, v in ((first, up), (first + TICK_LENGTH, -up))], TICK_WIDTH))
                first += TICK_PITCH
            if ticks:
                _blend(cv, colour, *ticks)
        _blend(cv, colour, ([a, b], HARNESS_LINE))
    if points:
        _blend(cv, light, ([points[-1]], width))
        _blend(cv, colour, ([points[-1]], HARNESS_LINE))


def _dashes(points, on, off):
    """The pieces (a, b) of the line through points, each on long, off apart."""
    out, left, drawing = [], on, True
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length, at = math.hypot(x2 - x1, y2 - y1), 0.0
        while at < length:
            end = min(length, at + left)
            if drawing:
                out.append(tuple((x1 + (x2 - x1) * t / length, y1 + (y2 - y1) * t / length) for t in (at, end)))
            left -= end - at
            at = end
            if left <= 1e-9:
                drawing = not drawing
                left = on if drawing else off
    return out


def _inside(points, x, y):
    """Whether Altium takes (x, y) as inside the closed polygon points: on a
    left or a level edge is outside, on a right one inside."""
    odd = False
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        if y1 == y2:
            if y == y1 and min(x1, x2) < x < max(x1, x2):
                return False
        elif (y1 >= y) != (y2 >= y) and x > x1 + (x2 - x1) * (y - y1) / (y2 - y1):
            odd = not odd
    return odd


def _collapsed_box(points):
    """The box a collapsed blanket shrinks to, as measured on Altium's own
    picture of 139 of them: it hangs on the highest vertex that has the box's
    middle, 50 to the side and 50 up or down, inside the blanket, a place to
    the left and above counting as 180 higher. So a rectangle under 180 mil
    high has it at its bottom right. To the left, and above, the box is 20
    off the vertex and 60 long; else it starts at the vertex, 100 long."""
    best = None
    for x, y in points:
        for to_x, to_y, more in ((-1, 1, 180), (-1, -1, 0), (1, -1, 0)):
            rank = (y + more, -x, more)
            if (best is None or rank > best[0]) and _inside(points, x + 50 * to_x, y + 50 * to_y):
                best = rank, (x, x + 100) if to_x > 0 else (x - 80, x - 20), \
                    (y - 100, y) if to_y < 0 else (y + 20, y + 80)
    # With no such place Altium has a small one at the sheet's origin
    _, (l, r), (b, t) = best or (None, (-10, 10), (-10, 10))
    return [(l, t), (r, t), (r, b), (l, b)]


def _outline(draw, cv: Canvas, points, width, style, colour):
    """The closed line through points: style 0 solid, 1 dashed, 2 dotted (and
    3, dash-dot, which Altium draws dotted)."""
    ring = points + points[:1]
    hair = cv.d(width) < 1.5
    # Altium's dashes and gaps are two line widths long, plus the round ends;
    # a hairline's are 3 pixels on and 1 off, its dots every other pixel
    w = 1 / cv.k if hair else width
    pieces = zip(ring, ring[1:]) if style == 0 else _dashes(ring, 2 * w if style == 1 else w / 100, 2 * w)
    for a, b in pieces:
        if hair:
            draw.line([cv.p(*a), cv.p(*b)], fill=colour, width=1)
        else:
            _segment(draw, cv, *a, *b, width, colour)


def port_arrows(io_type: int, harness: bool, vertical: bool, wired) -> Tuple[bool, bool]:
    """Which ends of a port are pointed: (left or bottom, right or top).
    wired says the same of the ends that touch a wire.

    As Altium 26 draws them: from the I/O type, whatever STYLE the file has.
    An input points at its wire, an output away from it, a bidirectional or
    harness port both ways. An unspecified port is a plain box once wired;
    with no wire it points right or down, as inputs and outputs then do."""
    if harness or io_type == 3:
        return True, True
    if wired[0] == wired[1]:
        return (False, False) if io_type == 0 and wired[0] else (vertical, not vertical)
    if io_type == 0:
        return False, False
    return wired if io_type == 2 else (wired[1], wired[0])


def _picture(cv: Canvas, box, data: Optional[bytes]) -> Optional[str]:
    """Draw a picture file in box (mils), or a crossed frame; None, or what is
    wrong with it. Only the part in view is scaled, however far zoomed in.

    White lets what is below show: the file keeps no transparency, and a
    diagram's background would hide texts that Altium shows, as it draws the
    original picture when it can find it."""
    (ax, ay), (bx, by) = cv.p(box[0], box[3]), cv.p(box[2], box[1])
    problem = None if data else "its image data is missing from the file"
    if data and bx > ax and by > ay:
        x0, y0, x1, y1 = max(0, int(ax)), max(0, int(ay)), min(cv.size[0], math.ceil(bx)), min(cv.size[1], math.ceil(by))
        try:
            with Image.open(io.BytesIO(data)) as source:
                im = source.convert("RGBA")
            im = Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im).convert("RGB")
            if x1 > x0 and y1 > y0:
                sx, sy = im.width / (bx - ax), im.height / (by - ay)
                part = (max(0, (x0 - ax) * sx), max(0, (y0 - ay) * sy),
                        min(im.width, (x1 - ax) * sx), min(im.height, (y1 - ay) * sy))
                im = im.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS, box=part)
                cv.image.paste(ImageChops.darker(im, cv.image.crop((x0, y0, x1, y1))), (x0, y0))
            return None
        except Exception as e:  # whatever a damaged or unknown format raises
            problem = f"its image data cannot be read ({type(e).__name__})"
    draw = ImageDraw.Draw(cv.image)
    draw.rectangle([ax, ay, max(ax, bx), max(ay, by)], outline=MISSING, width=2)
    draw.line([ax, ay, bx, by], fill=MISSING, width=1)
    draw.line([ax, by, bx, ay], fill=MISSING, width=1)
    return problem


def _see_through(cv: Canvas, box, colour, ellipse: bool = False):
    """Tint what is already drawn in box (pixels), as a transparent shape does."""
    x0, y0 = max(0, int(box[0])), max(0, int(box[1]))
    x1, y1 = min(cv.size[0], math.ceil(box[2])), min(cv.size[1], math.ceil(box[3]))
    if x1 <= x0 or y1 <= y0:
        return
    below = cv.image.crop((x0, y0, x1, y1))
    mask = Image.new("L", below.size, 0 if ellipse else 128)
    if ellipse:
        ImageDraw.Draw(mask).ellipse([box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0], fill=128)
    cv.image.paste(Image.new("RGB", below.size, colour), (x0, y0), mask)


def render_sheet(records: List[dict], bbox=None, dpi: float = 150, pictures: Optional[dict] = None,
                 additional: Tuple[dict, ...] = ()) -> Tuple[Image.Image, dict]:
    """Draw a sheet's records (schdoc_reader.read_schdoc_streams) inside bbox
    [x1, y1, x2, y2] in mils, or the whole drawing. pictures holds the
    embedded ones (schdoc_reader.read_pictures), additional the file's second
    stream, with the blankets and the harnesses."""
    import hierarchy_check as hc
    from schdoc_reader import coord, picture_key
    from schematic_check import (EM_PER_POINT, PIN_DIR, pin_name_style, power_port_strokes, power_port_text_gap,
                                 text_box)

    hdr = next((r for r in records if r and r.get("RECORD") == "31"), {})
    fonts = {i: (hdr.get(f"FONTNAME{i}", "Times New Roman"), float(hdr.get(f"SIZE{i}", 10) or 10),
                 hdr.get(f"BOLD{i}") == "T", hdr.get(f"ITALIC{i}") == "T")
             for i in range(1, int(hdr.get("FONTIDCOUNT", 0) or 0) + 1)}
    system_font = int(hdr.get("SYSTEMFONT", 1) or 1)
    skip = {i for i, r in enumerate(records) if r and r.get("RECORD") == "39"}
    for i, r in enumerate(records):
        if r and "OWNERINDEX" in r and int(r["OWNERINDEX"]) + 1 in skip:
            skip.add(i)
    comps = {i: (int(r.get("CURRENTPARTID", 1) or 1), int(r.get("DISPLAYMODE", 0) or 0))
             for i, r in enumerate(records) if r and r.get("RECORD") == "1"}

    def owner(r):
        return int(r["OWNERINDEX"]) + 1 if "OWNERINDEX" in r else None

    def visible(r):
        o = owner(r)
        if o not in comps:
            return True
        part, mode = comps[o]
        return int(r.get("OWNERPARTID", -1) or -1) in (-1, 0, part) and \
            int(r.get("OWNERPARTDISPLAYMODE", 0) or 0) == mode

    # The parameter sets Altium draws as a differential pair, not as a circle
    pairs = {owner(r) for r in records if r and r.get("RECORD") == "41" and r.get("TEXT", "").lower() == "true"
             and r.get("NAME", "").lower() == "differentialpair"}

    def never_shown(r):
        """A parameter Altium does not show, hidden or not: one of the sheet
        itself, and a parameter set's DifferentialPair, whatever its value."""
        if r.get("RECORD") != "41":
            return False
        o = owner(r)
        return o is None or (o < len(records) and (records[o] or {}).get("RECORD") == "43"
                             and r.get("NAME", "").lower() == "differentialpair")

    def shown(r):
        """A text as the sheet has it: a parameter can show its name too."""
        if r.get("RECORD") == "41" and r.get("SHOWNAME") == "T" and r.get("TEXT"):
            return f"{r.get('NAME', '')}: {r['TEXT']}"
        return r.get("TEXT", "")

    def pts(r):
        n = int(r.get("LOCATIONCOUNT", 0) or 0)
        out = [(coord(r, f"X{k}"), coord(r, f"Y{k}")) for k in range(1, n + 1)]
        return _collapsed_box(out) if out and r.get("COLLAPSED") == "T" else out

    items = [(i, r) for i, r in enumerate(records) if r and i not in skip and visible(r)
             and r.get("RECORD") not in ("31", "39", "1") and r.get("ISHIDDEN") != "T" and not never_shown(r)]
    # The harnesses in the order Altium draws: INDEXINSHEET counts through both
    # streams (-1 and what belongs to another record aside). A connector's
    # entries and type come with it
    additional = list(additional)
    begun = [0]                    # the highest number up to each record
    for r in records:
        begun.append(max(begun[-1], int(r.get("INDEXINSHEET", 0) or 0)) if r and "OWNERINDEX" not in r else begun[-1])
    harnesses = sorted((int(r.get("INDEXINSHEET", 0) or 0), n) for n, r in enumerate(additional)
                       if r and r.get("RECORD") in ("215", "218"))
    order, items = items, []
    for i, r in order:
        while harnesses and harnesses[0][0] < begun[i + 1]:
            items.append((None, additional[harnesses.pop(0)[1]]))
        items.append((i, r))
    items += [(None, additional[n]) for _, n in harnesses]
    entries: Dict[int, List[dict]] = {}
    for r in additional:
        if r and r.get("RECORD") == "216":
            entries.setdefault(int(r.get("OWNERINDEX", 0) or 0) + 1, []).append(r)
    items += [(None, r) for r in additional if r and r.get("RECORD") == "217" and r.get("ISHIDDEN") != "T"]
    # The blankets last: Altium has their outlines over the rest
    items += [(None, r) for r in additional if r and r.get("RECORD") == "225"]
    auto = bbox is None

    def reach(r):
        """Points a record spans, without its text."""
        found = list(pts(r))
        if "LOCATION.X" in r or "LOCATION.Y" in r:
            x, y = coord(r, "LOCATION.X"), coord(r, "LOCATION.Y")
            found.append((x, y))
            if "CORNER.X" in r or "CORNER.Y" in r:
                found.append((coord(r, "CORNER.X"), coord(r, "CORNER.Y")))
            if r.get("RECORD") in ("15", "215"):
                found.append((x + coord(r, "XSIZE"), y - coord(r, "YSIZE")))
            if r.get("RECORD") == "18":
                w = coord(r, "WIDTH") or 300
                found.append((x, y + w) if int(r.get("STYLE", 0) or 0) >= 4 else (x + w, y))
        return found

    if auto:
        xs, ys = [], []
        for i, r in items:
            found = reach(r)
            if r.get("RECORD") == "43":
                # The symbol, and room for the name beyond it
                o = int(r.get("ORIENTATION", 0) or 0) % 4
                name = 0 if i in pairs or r.get("STYLE") == "1" else 60 * len(r.get("NAME", ""))
                far, side = (100, max(110, name / 2)) if o % 2 else (max(20, name), 110)
                found += _turned(coord(r, "LOCATION.X"), coord(r, "LOCATION.Y"), PIN_DIR[o],
                                 [(SET_NAME_AT + far, side), (SET_NAME_AT + far, -side)])
            if found and r.get("TEXT") and r.get("RECORD") in ("4", "25", "17", "34", "41", "217"):
                # Room for the text itself: about 60 mil a character at 10
                # point, either side of a power port
                x, y = coord(r, "LOCATION.X"), coord(r, "LOCATION.Y")
                k = max(1.0, fonts.get(int(r.get("FONTID", 1) or 1), ("", 10))[1] / 10)
                room = 60 * k * len(shown(r))
                if r["RECORD"] == "17":
                    found += [(x - room, y - 100 * k), (x + room, y + 100 * k)]
                else:
                    b = text_box(x, y, room, 150 * k, int(r.get("ORIENTATION", 0) or 0),
                                 int(r.get("JUSTIFICATION", 0) or 0))
                    found += [(b.l, b.b), (b.r, b.t)]
            for p in found:
                xs.append(p[0])
                ys.append(p[1])
        bbox = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 1000, 1000)
    cv = Canvas(bbox, dpi, SCH_BACKGROUND, margin=100 if auto else 0)
    draw = ImageDraw.Draw(cv.image)
    lw = max(1, int(round(cv.d(10))))
    placed: List[dict] = []
    left_out: Dict[str, int] = {}
    # What a port's end can be wired to: lines, and the points of pins and
    # power ports
    harnesses = [pts(r) for _, r in items if r.get("RECORD") == "218"]
    lines = [pts(r) for _, r in items if r.get("RECORD") in ("26", "27")] + harnesses
    points = []
    for _, r in items:
        if r.get("RECORD") in ("2", "17"):
            x, y, length = coord(r, "LOCATION.X"), coord(r, "LOCATION.Y"), coord(r, "PINLENGTH")
            d = PIN_DIR[int(r.get("PINCONGLOMERATE", 0) or 0) & 3]
            points.append((x + d[0] * length, y + d[1] * length))

    def wired(p):
        return any(hc._touches(p, line) for line in lines) or \
            any(abs(p[0] - q[0]) < 1 and abs(p[1] - q[1]) < 1 for q in points)

    def in_view(r):
        found = reach(r)
        return bool(found) and min(p[0] for p in found) <= cv.x1 and max(p[0] for p in found) >= cv.x0 \
            and min(p[1] for p in found) <= cv.y1 and max(p[1] for p in found) >= cv.y0

    def text(x, y, s, font_id=1, orientation=0, justification=0, colour=TEXT, font=None):
        """A text anchored at (x, y), justification and orientation as text_box
        has them: 180 is upside down."""
        name, size, bold, italic = font or fonts.get(int(font_id or 1), SET_LETTER_FONT)
        files, ascent, descent = SCH_FONTS.get(name.lower(), SCH_ARIAL)
        em = size * EM_PER_POINT
        font = _font(cv.d(em), files[bold + 2 * italic])
        # Centred or set to the right, it counts up to where its ink ends
        mask, off = font.getmask2(s, "L", anchor="ls")
        ink = mask.getbbox()
        wide = off[0] + ink[2] if ink else 0
        # Where the line it stands on starts, along the text and up from it
        u = -wide * (justification % 3) / 2
        v = cv.d(em) * (descent - (ascent + descent) * (justification // 3) / 2)
        px, py = cv.p(x, y)
        turn = orientation % 4
        if turn == 0:
            draw.text((px + u, py - v), s, fill=colour, font=font, anchor="ls")
            return
        # Drawn level on a tile, the start of its line at (at, at), then turned
        l, t, r, b = draw.textbbox((0, 0), s, font=font, anchor="ls")
        at = int(max(-l, -t, 0)) + 2
        tile = Image.new("RGBA", (int(at + max(r, 0)) + 3, int(at + max(b, 0)) + 3), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((at, at), s, fill=colour, font=font, anchor="ls")
        tw, th = tile.size
        turned = tile.transpose((Image.Transpose.ROTATE_90, Image.Transpose.ROTATE_180,
                                 Image.Transpose.ROTATE_270)[turn - 1])
        dx, dy = ((-v, -u), (-u, v), (v, u))[turn - 1]
        ox, oy = ((at, tw - at), (tw - at, th - at), (th - at, at))[turn - 1]
        cv.image.paste(turned, (round(px + dx - ox), round(py + dy - oy)), turned)

    def parameter_set(i, r, x, y):
        # The file leaves out a colour of 0, black
        ink = _colour(r.get("COLOR", 0), TEXT)
        o = int(r.get("ORIENTATION", 0) or 0) % 4
        d = PIN_DIR[o]
        if i in pairs:                                     # one symbol for both sizes, and no name
            shade = tuple(int(round(0.64 * b + 0.18 * c)) for b, c in zip(SCH_BACKGROUND, ink))
            for off, colour in ((10, shade), (0, ink)):    # its shadow falls the same way at every turn
                lines = [[(px + off, py - off) for px, py in _turned(x, y, d, line)] for line in SET_PAIR]
                draw.line([cv.p(x, y), cv.p(*lines[0][0])], fill=colour, width=1)
                for line in lines:
                    for a, b in zip(line, line[1:]):
                        _segment(draw, cv, *a, *b, SET_PAIR_WIDTH, colour)
            return
        away, radius, w = SET_TINY if r.get("STYLE") == "1" else SET_LARGE
        centre, stem, name_at = _turned(x, y, d, [(away, 0), (away - radius, 0), (SET_NAME_AT, 0)])
        _segment(draw, cv, x, y, *stem, w, ink)
        _arc(draw, cv, {"cx": centre[0], "cy": centre[1], "radius": radius, "width": w,
                        "start_angle": 0, "end_angle": 360}, ink)
        if r.get("STYLE") == "1":
            return
        # Both texts are upright at every turn
        for (px, py), s, font, just in (
                (centre, "i", SET_LETTER_FONT, 4),
                (name_at, r.get("NAME", ""), fonts.get(system_font, SET_LETTER_FONT), {0: 3, 1: 1, 2: 5, 3: 7}[o])):
            text(px, py, s, justification=just, colour=ink, font=font)

    def connector(r, x, y):
        outline, bracket = _harness_bracket(r, coord)
        mask = Image.new("L", cv.size, 0)
        ImageDraw.Draw(mask).polygon([cv.p(*q) for q in outline], fill=HARNESS_ALPHA)
        cv.image.paste(_colour(r.get("AREACOLOR", 0), TEXT), (0, 0), mask)
        _round_paths(draw, cv, [(bracket, LINE_WIDTHS.get(int(r.get("LINEWIDTH", 0) or 0), 0))],
                     _colour(r.get("COLOR", 0), TEXT))
        w, h = coord(r, "XSIZE"), coord(r, "YSIZE")
        number = next(n for n, other in enumerate(additional) if other is r)
        for e in entries.get(number, []):
            side, ink = int(e.get("SIDE", 0) or 0), _colour(e.get("TEXTCOLOR", 0), TEXT)
            along = (int(e.get("DISTANCEFROMTOP", 0) or 0) + int(e.get("DISTANCEFROMTOP_FRAC1", 0) or 0) / 1e6) * 100
            ex, ey = ((x, y - along), (x + w, y - along), (x + along, y), (x + along, y - h))[side]
            _round_paths(draw, cv, [([(ex, ey)], 2 * HARNESS_DOT)], ink)
            dx, dy = ((1, 0), (-1, 0), (0, -1), (0, 1))[side]
            text(ex + dx * HARNESS_NAME_INSET, ey + dy * HARNESS_NAME_INSET, e.get("NAME", ""), e.get("TEXTFONTID", 1),
                 side // 2, 3 if side in (0, 3) else 5, ink)

    def text_frame(r, x0, y0, x1, y1):
        """The text of a frame or note, wrapped, down to its bottom edge."""
        name, size, bold, italic = fonts.get(int(r.get("FONTID", 1) or 1), SET_LETTER_FONT)
        h = size * EM_PER_POINT
        font = _font(cv.d(h), SCH_FONTS.get(name.lower(), SCH_ARIAL)[0][bold + 2 * italic])
        room = x1 - x0 - 80
        rows = []
        for para in r.get("TEXT", "").replace("~1", "\n").replace("~2", "|").split("\n"):
            row = ""
            for word in para.split(" "):
                longer = f"{row} {word}" if row else word
                if row and r.get("WORDWRAP") == "T" and draw.textlength(longer, font=font) > cv.d(room):
                    rows.append(row)
                    longer = word
                row = longer
            rows.append(row)
        # ALIGNMENT: 0 centre, 1 left, 2 right
        side = {"1": 0.0, "2": 1.0}.get(r.get("ALIGNMENT", "0"), 0.5)
        y = y1 - 20
        for row in rows:
            if y - h < y0:
                break
            px, py = cv.p(x0 + 40, y)
            draw.text((px + (cv.d(room) - draw.textlength(row, font=font)) * side, py), row,
                      fill=_colour(r.get("TEXTCOLOR"), TEXT), font=font)
            y -= h * 1.15

    for i, r in items:
        k = r.get("RECORD")
        x, y = coord(r, "LOCATION.X"), coord(r, "LOCATION.Y")
        line = _colour(r.get("COLOR"), BODY_LINE)
        fill = _colour(r.get("AREACOLOR"), BODY_FILL)
        if k == "27":                                      # wire
            draw.line([cv.p(*p) for p in pts(r)], fill=WIRE, width=lw, joint="curve")
        elif k == "26":                                    # bus
            draw.line([cv.p(*p) for p in pts(r)], fill=WIRE, width=lw * 3, joint="curve")
        elif k in ("6", "5"):                              # polyline, bezier (as its control polygon)
            draw.line([cv.p(*p) for p in pts(r)], fill=line, width=lw)
        elif k == "7":                                     # polygon
            p = [cv.p(*q) for q in pts(r)]
            if len(p) >= 3:
                draw.polygon(p, fill=fill if r.get("ISSOLID") == "T" else None, outline=line, width=lw)
        elif k in ("14", "10"):                            # rectangle, rounded rectangle
            a, b = cv.p(x, coord(r, "CORNER.Y")), cv.p(coord(r, "CORNER.X"), y)
            box = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
            clear = r.get("TRANSPARENT") == "T"
            if clear and r.get("ISSOLID") == "T":
                _see_through(cv, box, fill)
            draw.rectangle(box, fill=fill if r.get("ISSOLID") == "T" and not clear else None, outline=line, width=lw)
        elif k in ("13", "37"):                            # line, bus entry
            draw.line([cv.p(x, y), cv.p(coord(r, "CORNER.X"), coord(r, "CORNER.Y"))], fill=line, width=lw)
        elif k in ("8", "12", "11"):                       # ellipse, arc, elliptical arc
            rx = coord(r, "RADIUS")
            ry = coord(r, "SECONDARYRADIUS") or rx
            box = [*cv.p(x - rx, y + ry), *cv.p(x + rx, y - ry)]
            if k == "8":
                clear = r.get("TRANSPARENT") == "T"
                if clear and r.get("ISSOLID") == "T":
                    _see_through(cv, box, fill, ellipse=True)
                draw.ellipse(box, fill=fill if r.get("ISSOLID") == "T" and not clear else None, outline=line, width=lw)
            else:
                a0 = float(r.get("STARTANGLE", 0) or 0)
                a1 = float(r.get("ENDANGLE", 360) or 360)
                draw.arc(box, start=-a1, end=-a0, fill=line, width=lw)
        elif k == "2":                                     # pin
            cong = int(r.get("PINCONGLOMERATE", 0) or 0)
            d = PIN_DIR[cong & 3]
            length = coord(r, "PINLENGTH")
            draw.line([cv.p(x, y), cv.p(x + d[0] * length, y + d[1] * length)], fill=TEXT, width=lw)
            name, number = r.get("NAME", ""), r.get("DESIGNATOR", "")
            vertical = (cong & 3) in (1, 3)
            # PINCONGLOMERATE: 0x08 shows the name, 0x10 the number
            if name and cong & 0x08 and name.strip():
                # The name sits inside the body, from the pin's base or across
                # the pin; a backslash overlines the letter before it (not drawn)
                part = records[owner(r)] if owner(r) in comps else {}
                font_id, inset, across = pin_name_style(r, system_font, int(part.get("ORIENTATION", 0) or 0) % 2)
                if across:
                    just = 7 if d[1] > d[0] else 1
                else:
                    just = 5 if d[0] + d[1] > 0 else 3
                text(x - d[0] * inset, y - d[1] * inset, name.replace("\\", ""), font_id,
                     1 if vertical != across else 0, just)
            if number and cong & 0x10:
                text(x + d[0] * PIN_NUMBER_INSET, y + d[1] * PIN_NUMBER_INSET, number, 1,
                     1 if vertical else 0, 0 if d[0] + d[1] > 0 else 2)
        elif k == "29":                                    # junction
            rr = 15
            draw.ellipse([*cv.p(x - rr, y + rr), *cv.p(x + rr, y - rr)], fill=JUNCTION)
        elif k == "25":                                    # net label
            text(x, y, r.get("TEXT", ""), r.get("FONTID", 1), int(r.get("ORIENTATION", 0) or 0),
                 int(r.get("JUSTIFICATION", 0) or 0), LABEL)
        elif k in ("4", "34", "41") and r.get("TEXT") and not r.get("TEXT", "").startswith("="):
            text(x, y, shown(r), r.get("FONTID", 1), int(r.get("ORIENTATION", 0) or 0),
                 int(r.get("JUSTIFICATION", 0) or 0), _colour(r.get("COLOR"), TEXT))
        elif k == "17":                                    # power port
            o, style = int(r.get("ORIENTATION", 0) or 0), int(r.get("STYLE", 0) or 0)
            if r.get("ISCROSSSHEETCONNECTOR") == "T":
                style = "connector"
            d = PIN_DIR[o]
            for a, b in power_port_strokes(x, y, o, style):
                draw.line([cv.p(*a), cv.p(*b)], fill=POWER, width=lw)
            if r.get("SHOWNETNAME") == "T":
                # A level name is 20 past the symbol, an upright port's at its
                # end; the power ground's symbol counts as 200, its last bar at 190
                gap = power_port_text_gap(style) + (10 if style == 4 else 0) - (20 if d[1] else 0)
                text(x + d[0] * gap, y + d[1] * gap, r.get("TEXT", ""), r.get("FONTID", 1), 0,
                     {0: 3, 1: 1, 2: 5, 3: 7}[o])
        elif k == "18":                                    # port
            w = coord(r, "WIDTH") or 300
            h = coord(r, "HEIGHT") or 100
            vertical = int(r.get("STYLE", 0) or 0) >= 4    # those run up from the location
            far = (x, y + w) if vertical else (x + w, y)
            harness = bool(r.get("HARNESSTYPE")) or \
                any(hc._touches(p, line) for p in ((x, y), far) for line in harnesses)
            near_tip, far_tip = port_arrows(int(r.get("IOTYPE", 0) or 0), harness, vertical,
                                            (wired((x, y)), wired(far)))
            tip = min(h, w) / 2
            shape = [(tip, h / 2), (0, 0), (tip, -h / 2)] if near_tip else [(0, h / 2), (0, -h / 2)]
            shape += [(w - tip, -h / 2), (w, 0), (w - tip, h / 2)] if far_tip else [(w, -h / 2), (w, h / 2)]
            draw.polygon([cv.p(x + v, y + u) if vertical else cv.p(x + u, y + v) for u, v in shape],
                         fill=_colour(r.get("AREACOLOR"), PORT_FILL), outline=TEXT, width=lw)
            # The name is in the middle, or off the left (1) or right (2) end;
            # an upright port's reads upwards, and 1 is its upper end. An
            # autosized port's is off the left or the lower end, whatever it says
            align = int(r.get("ALIGNMENT", 0) or 0)
            if r.get("AUTOSIZE") == "T":
                align = 1
            elif vertical:
                align = {1: 2, 2: 1}.get(align, align)
            along = {1: PORT_NAME_INSET, 2: w - PORT_NAME_INSET}.get(align, w / 2)
            text(x + (0 if vertical else along), y + (along if vertical else 0), r.get("NAME", ""), r.get("FONTID", 1),
                 1 if vertical else 0, {1: 3, 2: 5}.get(align, 4))
        elif k == "15":                                    # sheet symbol
            w, h = coord(r, "XSIZE"), coord(r, "YSIZE")
            draw.rectangle([*cv.p(x, y), *cv.p(x + w, y - h)], fill=_colour(r.get("AREACOLOR"), BODY_FILL),
                           outline=_colour(r.get("COLOR"), BODY_LINE), width=lw)
        elif k == "16" and owner(r) is not None:           # sheet entry, on its symbol's edge
            s = records[owner(r)]
            side = int(r.get("SIDE", 0) or 0)
            ex, ey = hc._entry_point({"at": (coord(s, "LOCATION.X"), coord(s, "LOCATION.Y")),
                                      "size": (coord(s, "XSIZE"), coord(s, "YSIZE"))},
                                     {"distance": hc._distance(r), "side": side})
            dx, dy = {1: (-1, 0), 2: (0, -1), 3: (0, 1)}.get(side, (1, 0))
            draw.polygon([cv.p(ex + dx * a + dy * b, ey + dy * a + dx * b)
                          for a, b in ((0, 40), (60, 40), (100, 0), (60, -40), (0, -40))],
                         fill=_colour(r.get("AREACOLOR"), PORT_FILL), outline=TEXT, width=lw)
            text(ex + dx * 130, ey + dy * 130, r.get("NAME", ""), r.get("TEXTFONTID", 1), 1 if dy else 0,
                 3 if dx + dy > 0 else 5, _colour(r.get("TEXTCOLOR"), TEXT))
        elif k in ("28", "209") and r.get("COLLAPSED") != "T":  # text frame, note
            x1, y1 = coord(r, "CORNER.X"), coord(r, "CORNER.Y")
            box = (min(x, x1), min(y, y1), max(x, x1), max(y, y1))
            draw.rectangle([*cv.p(box[0], box[3]), *cv.p(box[2], box[1])],
                           fill=fill if r.get("ISSOLID") == "T" else None,
                           outline=line if r.get("SHOWBORDER") == "T" else None, width=lw)
            text_frame(r, *box)
        elif k == "30":                                    # picture
            if not in_view(r):
                continue
            x1, y1 = coord(r, "CORNER.X"), coord(r, "CORNER.Y")
            box = [min(x, x1), min(y, y1), max(x, x1), max(y, y1)]
            name = r.get("FILENAME", "")
            problem = _picture(cv, box, (pictures or {}).get(picture_key(name)))
            if problem and r.get("EMBEDIMAGE") != "T":
                problem = "linked, not stored in the sheet; not looked up"
            placed.append({"file": name.replace("/", "\\").split("\\")[-1], "box": [round(v, 1) for v in box],
                           "drawn": problem is None, **({"problem": problem} if problem else {})})
        elif k in ("32", "33") and r.get("TEXT"):          # sheet name, file name
            text(x, y, r["TEXT"], r.get("FONTID", 1), int(r.get("ORIENTATION", 0) or 0), 0)
        elif k == "22":                                    # no-ERC
            rr = 25
            draw.line([*cv.p(x - rr, y - rr), *cv.p(x + rr, y + rr)], fill=(255, 0, 0), width=lw)
            draw.line([*cv.p(x - rr, y + rr), *cv.p(x + rr, y - rr)], fill=(255, 0, 0), width=lw)
        elif k == "43":                                    # parameter set (a directive)
            parameter_set(i, r, x, y)
        elif k == "215":                                   # harness connector, with its entries
            connector(r, x, y)
        elif k == "217" and r.get("TEXT"):                 # harness type
            text(x, y, r["TEXT"], r.get("FONTID", 1), int(r.get("ORIENTATION", 0) or 0),
                 int(r.get("JUSTIFICATION", 0) or 0), _colour(r.get("COLOR", 0), TEXT))
        elif k == "218":                                   # signal harness
            _signal_harness(cv, pts(r), BAND_WIDTHS.get(int(r.get("LINEWIDTH", 0) or 0), 20),
                            _colour(r.get("COLOR", 0), TEXT))
        elif k == "225":                                   # blanket, without its fill
            # Dash-dot is in LINESTYLEEXT alone
            _outline(draw, cv, pts(r), LINE_WIDTHS.get(int(r.get("LINEWIDTH", 0) or 0), 0),
                     int(r.get("LINESTYLEEXT", r.get("LINESTYLE", 0)) or 0), _colour(r.get("COLOR", 0), TEXT))
        elif (k not in ("4", "34", "41", "32", "33", "217") or r.get("TEXT")) and in_view(r):
            what = "collapsed notes" if k == "209" else NOT_DRAWN.get(k, f"record type {k}")
            if r.get("TEXT", "").startswith("="):
                what = "special strings (texts such as =Title)"
            left_out[what] = left_out.get(what, 0) + 1
    return cv.image, {"dpi": round(cv.dpi, 1), "size_px": list(cv.size),
                      "bbox": [round(cv.x0, 1), round(cv.y0, 1), round(cv.x1, 1), round(cv.y1, 1)],
                      "pictures": placed, "not_drawn": left_out}
