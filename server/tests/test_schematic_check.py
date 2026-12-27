"""Unit tests for schdoc_reader and schematic_check (pure Python, no Altium).

Run from server/:  python -m unittest tests.test_schematic_check -v
"""
import asyncio
import json
import os
import struct
import sys
import tempfile
import unittest
from collections import Counter
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import schematic_check as sc  # noqa: E402
from schdoc_reader import CompoundFile, coord, parse_records, read_schdoc  # noqa: E402

FREE, END = 0xFFFFFFFF, 0xFFFFFFFE


def compound_file(big: bytes, small: bytes) -> bytes:
    """A version 3 compound file holding stream "FileHeader" (>= 4096 bytes,
    in regular sectors) and stream "Small" (in the mini stream)."""
    S = 512
    pad = lambda b, n: b + b"\0" * (-len(b) % n)  # noqa: E731
    big_sectors = len(pad(big, S)) // S
    mini = pad(small, 64)
    mini_sectors = len(pad(mini, S)) // S
    first_big, minifat_sector = 2, 2 + big_sectors
    first_ministream = minifat_sector + 1

    fat = [FREE] * (S // 4)
    fat[0] = 0xFFFFFFFD          # the FAT sector itself
    fat[1] = END                 # directory
    for k in range(big_sectors):
        fat[first_big + k] = first_big + k + 1 if k < big_sectors - 1 else END
    fat[minifat_sector] = END
    for k in range(mini_sectors):
        fat[first_ministream + k] = first_ministream + k + 1 if k < mini_sectors - 1 else END
    minifat = [FREE] * (S // 4)
    n_mini = len(mini) // 64
    for k in range(n_mini):
        minifat[k] = k + 1 if k < n_mini - 1 else END

    def entry(name, obj_type, start, size):
        raw = name.encode("utf-16-le") + b"\0\0"
        e = raw.ljust(64, b"\0") + struct.pack("<HBB", len(raw), obj_type, 1)
        e += struct.pack("<III", FREE, FREE, FREE) + b"\0" * 36
        return e + struct.pack("<IQ", start, size)

    directory = entry("Root Entry", 5, first_ministream, len(mini)) + entry("FileHeader", 2, first_big, len(big)) \
        + entry("Small", 2, 0, len(small)) + entry("", 0, FREE, 0)

    header = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 16
    header += struct.pack("<HHHHH", 0x3E, 3, 0xFFFE, 9, 6) + b"\0" * 6
    header += struct.pack("<IIIIIIIII", 0, 1, 1, 0, 4096, minifat_sector, 1, END, 0)
    header += struct.pack("<109I", 0, *([FREE] * 108))
    return header + struct.pack(f"<{S // 4}I", *fat) + directory + pad(big, S) \
        + struct.pack(f"<{S // 4}I", *minifat) + pad(mini, S)


def records_stream(records) -> bytes:
    out = b""
    for r in records:
        body = ("|" + "|".join(f"{k}={v}" for k, v in r.items())).encode("cp1252") + b"\0"
        out += struct.pack("<I", len(body)) + body
    return out


def at(x, y, prefix="LOCATION."):
    """Mils to record fields (10-mil units plus a fraction)."""
    out = {}
    for axis, v in (("X", x), ("Y", y)):
        whole = int(v // 10)
        out[f"{prefix}{axis}"] = whole
        frac = round((v / 10 - whole) * 100000)
        if frac:
            out[f"{prefix}{axis}_FRAC"] = frac
    return out


def wire(*pts):
    r = {"RECORD": 27, "LOCATIONCOUNT": len(pts)}
    for k, (x, y) in enumerate(pts, 1):
        r[f"X{k}"], r[f"Y{k}"] = int(x // 10), int(y // 10)
    return r


def label(text, x, y, just=0, orient=0):
    return {"RECORD": 25, **at(x, y), "TEXT": text, "FONTID": 1, "JUSTIFICATION": just, "ORIENTATION": orient}


def port(x, y, orient):
    return {"RECORD": 17, **at(x, y), "STYLE": 2, "ORIENTATION": orient, "TEXT": "P", "FONTID": 1}


def scene():
    """A 100 mil grid sheet with one of each problem.

    C1 (record 2) is a vertical cap whose top pin lands ON a rail, with its
    designator drawn across that rail.
    """
    recs = [
        {"HEADER": "Protel for Windows - Schematic Capture Binary File Version 5.0"},
        {"RECORD": 31, "FONTIDCOUNT": 1, "SIZE1": 10, "FONTNAME1": "Times New Roman", "SNAPGRIDSIZE": 10},
        {"RECORD": 1, "LIBREFERENCE": "CAP", **at(1000, 850), "CURRENTPARTID": 1},
        # children of record index 2 have OWNERINDEX 1
        {"RECORD": 2, "OWNERINDEX": 1, "OWNERPARTID": 1, "PINCONGLOMERATE": 1, "PINLENGTH": 10,
         **at(1000, 900), "DESIGNATOR": "1"},
        {"RECORD": 2, "OWNERINDEX": 1, "OWNERPARTID": 1, "PINCONGLOMERATE": 3, "PINLENGTH": 10,
         **at(1000, 800), "DESIGNATOR": "2"},
        {"RECORD": 14, "OWNERINDEX": 1, "OWNERPARTID": 1, **at(960, 800), **at(1040, 900, "CORNER."), "ISNOTACCESIBLE": "T"},
        {"RECORD": 34, "OWNERINDEX": 1, **at(1050, 960), "TEXT": "C1", "NAME": "Designator", "FONTID": 1},
        {"RECORD": 41, "OWNERINDEX": 1, **at(1050, 720), "TEXT": "100nF", "NAME": "Value", "FONTID": 1},
        # rail across C1's top pin, held at both ends by ports
        wire((500, 1000), (1500, 1000)), port(500, 1000, 2), port(1500, 1000, 0),
        # GND stub below C1
        wire((1000, 700), (1000, 600)), port(1000, 600, 3),
        # a label 500 mil short of its wire's free end at x=3000
        wire((3000, 500), (4000, 500)), port(4000, 500, 0), label("FAR", 3500, 500),
        # a bottom-left label at a right-hand free end: text hangs off the wire
        wire((5000, 500), (6000, 500)), port(5000, 500, 2), label("HANG", 6000, 500, just=0),
        # the same end with a middle-left label reading outward: accepted
        wire((5000, 800), (6000, 800)), port(5000, 800, 2), label("CAP", 6000, 800, just=3),
        # right-justified at the right-hand end, running back along the wire
        wire((5000, 1100), (6000, 1100)), port(5000, 1100, 2), label("GOOD", 6000, 1100, just=2),
        # a wire end that goes nowhere
        wire((8000, 500), (8500, 500)), port(8000, 500, 2),
    ]
    return recs


class ReaderTest(unittest.TestCase):
    def test_reads_regular_and_mini_streams(self):
        big = records_stream(scene()) + b"\0" * 4096
        small = b"hello mini stream"
        cf = CompoundFile(compound_file(big, small))
        self.assertEqual(cf.stream("FileHeader"), big)
        self.assertEqual(cf.stream("Small"), small)

    def test_read_schdoc_and_owner_numbering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "t.SchDoc")
            with open(path, "wb") as f:
                f.write(compound_file(records_stream(scene()) + b"\0" * 4096, b"x"))
            recs = [r for r in read_schdoc(path) if r]
        self.assertEqual(recs[2]["RECORD"], "1")
        self.assertEqual(recs[3]["OWNERINDEX"], "1")   # record index 2 - 1

    def test_binary_records_keep_their_index(self):
        stream = records_stream([{"RECORD": 1}]) + struct.pack("<I", (1 << 24) | 3) + b"abc" \
            + records_stream([{"RECORD": 2}])
        recs = parse_records(stream)
        self.assertEqual([r and r["RECORD"] for r in recs], ["1", None, "2"])

    def test_coord_keeps_metric_fractions(self):
        self.assertAlmostEqual(coord({"X": "39", "X_FRAC": "37008"}, "X"), 393.70, places=2)
        self.assertEqual(coord({}, "X"), 0.0)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.sheet = sc.Sheet(parse_records(records_stream(scene())))
        self.issues = sc.Checker(self.sheet).run()

    def of(self, kind):
        return [i for i in self.issues if i["type"] == kind]

    def test_pin_and_hot_end(self):
        c1 = next(iter(self.sheet.components.values()))
        self.assertEqual(c1["designator"], "C1")
        self.assertEqual(sorted(p["hot"] for p in c1["pins"]), [(1000, 700), (1000, 1000)])

    def test_cap_on_its_rail_is_a_pin_tap(self):
        taps = self.of("pin_tap")
        self.assertEqual([(t["designator"], t["pin"]) for t in taps], [("C1", "1")])
        self.assertEqual(taps[0]["suggest"]["junction_at"], [1000, 1200])

    def test_label_short_of_free_end(self):
        far = self.of("label_not_at_end")
        self.assertEqual([i["label"] for i in far], ["FAR"])
        self.assertEqual(far[0]["suggest"], {"x": 3000, "y": 500, "orientation": 0, "justification": 0})

    def test_label_hanging_off_the_end_but_not_an_end_cap(self):
        hang = self.of("label_justification")
        self.assertEqual([i["label"] for i in hang], ["HANG"])
        self.assertEqual(hang[0]["suggest"]["justification"], 2)

    def test_dangling_wire(self):
        self.assertEqual([i["at"] for i in self.of("dangling_wire")], [[8500, 500]])

    def test_designator_across_rail_gets_a_clear_suggestion(self):
        overlaps = [i for i in self.of("text_overlap") if i.get("designator") == "C1"]
        self.assertTrue(overlaps)
        sug = overlaps[0]["suggest"]
        self.assertTrue(sug["clear"])
        rail = ((500, 1000), (1500, 1000))
        c1 = next(iter(self.sheet.components.values()))
        for t in sug["texts"]:
            size = next(x["size"] for x in c1["texts"] if x["name"] == t["parameter"])
            box = sc.text_box(t["x"], t["y"], *size, 0, t["justification"])
            self.assertFalse(box.crossed_by(rail), t)
            self.assertFalse(box.overlaps(c1["body"]), t)

    def test_no_other_issues(self):
        self.assertEqual(sorted({i["type"] for i in self.issues}),
                         ["dangling_wire", "label_justification", "label_not_at_end", "pin_tap", "text_overlap"])


class SheetSymbolTest(unittest.TestCase):
    def check(self, distance, file_y):
        recs = [
            {"HEADER": "x"},
            {"RECORD": 31, "FONTIDCOUNT": 1, "SIZE1": 10, "FONTNAME1": "Times New Roman", "SNAPGRIDSIZE": 10},
            {"RECORD": 15, **at(1000, 2000), "XSIZE": 100, "YSIZE": 80},
            # DistanceFromTop in 100 mil units
            {"RECORD": 16, "OWNERINDEX": 1, "SIDE": 0, "DISTANCEFROMTOP": distance, "NAME": "A"},
            {"RECORD": 16, "OWNERINDEX": 1, "SIDE": 1, "DISTANCEFROMTOP": distance + 1, "NAME": "B"},
            {"RECORD": 32, "OWNERINDEX": 1, **at(1000, 2100), "TEXT": "U_SUB", "FONTID": 1},
            {"RECORD": 33, "OWNERINDEX": 1, **at(1000, file_y), "TEXT": "Sub.SchDoc", "FONTID": 1},
        ]
        return sc.Checker(sc.Sheet(parse_records(records_stream(recs)))).run()

    def test_altium_default_layout_passes(self):
        self.assertEqual(self.check(1, 2000), [])

    def test_deep_first_entry_and_file_name_below(self):
        issues = {i["type"]: i for i in self.check(6, 1100)}
        self.assertEqual(sorted(issues), ["sheet_entry_margin", "sheet_symbol_text"])
        self.assertEqual(issues["sheet_entry_margin"]["suggest"],
                         {"first_entry_from_top": 100, "move_entries_up": 500})
        self.assertEqual(issues["sheet_symbol_text"]["suggest"]["file_name"], {"x": 1000, "y": 2000, "justification": 0})


class HarnessTest(unittest.TestCase):
    def test_wires_on_a_harness_connector_and_a_signal_harness_are_not_free(self):
        recs = [
            {"HEADER": "x"},
            {"RECORD": 31, "FONTIDCOUNT": 1, "SIZE1": 10, "FONTNAME1": "Times New Roman", "SNAPGRIDSIZE": 10},
            # from an entry on the connector's right edge (x=3000) to a label at the free end
            wire((3000, 2000), (3600, 2000)), label("SIG", 3600, 2000, just=2),
            # from a signal harness to a label at the free end
            wire((1500, 1500), (2000, 1500)), label("SIG2", 1500, 1500),
        ]
        # The connector, its entry and the harness are stored in the
        # "Additional" stream, numbered on their own
        additional = parse_records(records_stream([
            {"HEADER": "x"},
            {"RECORD": 215, **at(2300, 2300), "XSIZE": 70, "YSIZE": 60},
            {"RECORD": 216, "OWNERINDEXADDITIONALLIST": "T", "SIDE": 1, "DISTANCEFROMTOP": 3, "NAME": "SIG"},
            {"RECORD": 218, "LOCATIONCOUNT": 2, "X1": 200, "Y1": 160, "X2": 200, "Y2": 140},
        ]))
        sheet = parse_records(records_stream(recs))
        self.assertIn("dangling_wire", {i["type"] for i in sc.Checker(sc.Sheet(sheet)).run()})
        self.assertEqual(sc.Checker(sc.Sheet(sheet, additional)).run(), [])


class TextBoxTest(unittest.TestCase):
    def test_justification_and_rotation(self):
        b = sc.text_box(0, 0, 100, 10, 0, 0)
        self.assertEqual(b.as_list(), [0, 0, 100, 10])
        self.assertEqual(sc.text_box(0, 0, 100, 10, 0, 2).as_list(), [-100, 0, 0, 10])
        self.assertEqual(sc.text_box(0, 0, 100, 10, 0, 5).as_list(), [-100, -5, 0, 5])
        self.assertEqual(sc.text_box(0, 0, 100, 10, 1, 0).as_list(), [-10, 0, 0, 100])


def exact_wire(*pts):
    """A wire keeping fractions of a mil, as metric sheets store them."""
    r = {"RECORD": 27, "LOCATIONCOUNT": len(pts)}
    for k, (x, y) in enumerate(pts, 1):
        for key, v in at(x, y, "").items():
            r[key[0] + str(k) + key[1:]] = v
    return r


class SlantedWireTest(unittest.TestCase):
    def test_wire_to_an_off_grid_pin_is_slanted(self):
        # U1's pin ends 0.0866 mil (2.2 um) above the grid, as on a metric
        # symbol whose pins were rounded
        hot_y = 1000.0866
        recs = [
            {"HEADER": "x"},
            {"RECORD": 31, "FONTIDCOUNT": 1, "SIZE1": 10, "FONTNAME1": "Times New Roman", "SNAPGRIDSIZE": 10},
            {"RECORD": 1, "LIBREFERENCE": "CONN", **at(2000, 1000), "CURRENTPARTID": 1},
            {"RECORD": 2, "OWNERINDEX": 1, "OWNERPARTID": 1, "PINCONGLOMERATE": 2, "PINLENGTH": 20,
             **at(2000, hot_y), "DESIGNATOR": "1"},
            {"RECORD": 34, "OWNERINDEX": 1, **at(2100, 1300), "TEXT": "J1", "NAME": "Designator", "FONTID": 1},
            exact_wire((1800, hot_y), (1000, 1000)), label("A", 1000, 1000),
            # a deliberate diagonal and a wire a fraction of a micron out of level: not reported
            exact_wire((3000, 3000), (3200, 3200)), label("B", 3000, 3000), label("C", 3200, 3200),
            exact_wire((3000, 2000), (4000, 2000.001)), label("D", 3000, 2000), label("E", 4000, 2000.001),
        ]
        issues = [i for i in sc.Checker(sc.Sheet(parse_records(records_stream(recs)))).run()
                  if i["type"] == "slanted_wire"]
        self.assertEqual(len(issues), 1)
        self.assertEqual((issues[0]["designator"], issues[0]["pin"]), ("J1", "1"))
        # keeps the pin end and moves the far end level with it, unrounded
        self.assertEqual(issues[0]["suggest"], {"move_end": [1000, 1000], "to": [1000, hot_y]})


class PinOffGridTest(unittest.TestCase):
    def check(self, shift, shift2=None, part_shift=0):
        # a two-pin part whose drawing is shifted by shift mils (pin 2 by
        # shift2, when given); the part itself by part_shift
        shift2 = shift if shift2 is None else shift2
        recs = [
            {"HEADER": "x"},
            {"RECORD": 31, "FONTIDCOUNT": 1, "SIZE1": 10, "FONTNAME1": "Times New Roman", "SNAPGRIDSIZE": 10},
            {"RECORD": 1, "LIBREFERENCE": "CONN", **at(2000 + part_shift, 1000 + part_shift), "CURRENTPARTID": 1},
            {"RECORD": 2, "OWNERINDEX": 1, "OWNERPARTID": 1, "PINCONGLOMERATE": 2, "PINLENGTH": 20,
             **at(2000 + shift, 1000 + shift), "DESIGNATOR": "1"},
            {"RECORD": 2, "OWNERINDEX": 1, "OWNERPARTID": 1, "PINCONGLOMERATE": 2, "PINLENGTH": 20,
             **at(2000 + shift2, 900 + shift2), "DESIGNATOR": "2"},
            {"RECORD": 34, "OWNERINDEX": 1, **at(2100, 1300), "TEXT": "J1", "NAME": "Designator", "FONTID": 1},
        ]
        return [i for i in sc.Checker(sc.Sheet(parse_records(records_stream(recs)))).run()
                if i["type"] == "pin_off_grid"]

    def test_a_few_microns_off_is_reported(self):
        issues = self.check(-0.4094)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["designator"], "J1")
        self.assertIn("shifted from its origin", issues[0]["message"])
        self.assertEqual(issues[0]["suggest"], {"shift_contents_by": [0.4094, 0.4094]})

    def test_pins_off_by_different_amounts_get_no_shift(self):
        # one pin on the grid, one off: no single shift of the drawing fixes both
        issues = self.check(0, -0.4094)
        self.assertEqual(len(issues), 1)
        self.assertNotIn("suggest", issues[0])
        self.assertIn("different amounts", issues[0]["message"])

    def test_a_part_placed_off_the_grid_is_moved_back(self):
        # the whole part, pins with it, 1 um off: move it, do not shift its drawing
        issues = self.check(-0.0395, part_shift=-0.0395)
        self.assertEqual(len(issues), 1)
        self.assertIn("whole part", issues[0]["message"])
        self.assertEqual(issues[0]["suggest"], {"move_component_to": [2000, 1000]})

    def test_on_grid_and_another_grid_are_not(self):
        self.assertEqual(self.check(0), [])
        self.assertEqual(self.check(3.15), [])    # a metric symbol on an imperial grid


HEADER = [{"HEADER": "x"},
          {"RECORD": 31, "FONTIDCOUNT": 1, "SIZE1": 10, "FONTNAME1": "Times New Roman", "SNAPGRIDSIZE": 10}]


def part_records(owner, ref, designator, x, y, pins, body=None, **more):
    """A part whose own record is record owner + 1 (as OWNERINDEX counts), its
    body from (x, y) to body, its pins (x, y, orientation, name[, fields])."""
    own = {"OWNERINDEX": owner, "OWNERPARTID": 1}
    recs = [{"RECORD": 1, "LIBREFERENCE": ref, **at(x, y), "CURRENTPARTID": 1, **more},
            {"RECORD": 34, "OWNERINDEX": owner, **at(x, y - 300), "TEXT": designator, "NAME": "Designator", "FONTID": 1}]
    if body:
        recs.append({"RECORD": 14, **own, **at(x, y), **at(*body, "CORNER.")})
    for n, (px, py, orient, name, *fields) in enumerate(pins, 1):
        recs.append({"RECORD": 2, **own, "PINCONGLOMERATE": 0x38 | orient, "PINLENGTH": 10, **at(px, py),
                     "DESIGNATOR": n, "NAME": name, **(fields[0] if fields else {})})
    return recs


def issues_of(kind, records):
    sheet = sc.Sheet(parse_records(records_stream(HEADER + records)))
    return [i for i in sc.Checker(sheet).run() if i["type"] == kind]


class PinNameOverlapTest(unittest.TestCase):
    """Every place here was measured on a PDF Altium printed of such pins."""

    def part(self, designator="U1", x=3000, owner=1, height=800, **more):
        # a top pin's upright name crosses the left pins' names
        pins = [(x, 5700, 2, "SENSE_P"), (x, 5600, 2, "SENSE_N"), (x + 200, 5000 + height, 1, "VSUPPLY"),
                (x + 900, 5700, 0, "OUT")]
        return part_records(owner, "AMP", designator, x, 5000, pins, body=(x + 900, 5000 + height), **more)

    def test_a_crossing_is_one_issue_for_the_symbol(self):
        first = self.part(SOURCELIBRARYNAME="Parts.SchLib")
        second = self.part("U2", 5000, 1 + len(first), SOURCELIBRARYNAME="Parts.SchLib")
        issues = issues_of("pin_name_overlap", first + second)
        self.assertEqual(len(issues), 1, "one issue per library symbol, not per placed part")
        self.assertEqual({k: v for k, v in issues[0].items() if k not in ("at", "message")},
                         {"type": "pin_name_overlap", "symbol": "AMP", "library": "Parts.SchLib",
                          "designators": ["U1", "U2"], "pair_count": 2,
                          "pairs": ["1 SENSE_P / 3 VSUPPLY", "2 SENSE_N / 3 VSUPPLY"]})
        self.assertIn("AMP", issues[0]["message"])

    def test_names_apart_or_hidden_are_not(self):
        self.assertEqual(issues_of("pin_name_overlap", self.part(height=1300)), [])
        hidden = [dict(r, PINCONGLOMERATE=r["PINCONGLOMERATE"] & ~0x08) if r.get("NAME") == "VSUPPLY" else r
                  for r in self.part()]
        self.assertEqual(issues_of("pin_name_overlap", hidden), [])

    def test_pins_stacked_with_one_name_read_as_one(self):
        def stacked(*names):
            return issues_of("pin_name_overlap", part_records(1, "MCU", "U1", 3000, 5000,
                                                              [(3000, 5500, 2, n) for n in names], body=(4000, 6000)))
        self.assertEqual(stacked("GND", "GND"), [])
        self.assertEqual(len(stacked("GND", "VDD")), 1)

    def test_only_the_first_pairs_are_listed(self):
        pins = [(3000, 5100 + 100 * k, side, f"LONG_NAME_{k}") for k in range(8) for side in (2, 0)]
        pins = [(x + (300 if side == 0 else 0), y, side, name) for x, y, side, name in pins]
        issue, = issues_of("pin_name_overlap", part_records(1, "BUF", "U1", 3000, 5000, pins, body=(3300, 6000)))
        self.assertEqual((issue["pair_count"], len(issue["pairs"])), (8, 5))

    def box(self, orient, fields=None, name="LEFT_A", turned=0):
        recs = part_records(1, "P", "U1", 3000, 5000, [(3000, 5500, orient, name, fields or {})], ORIENTATION=turned)
        pin, = sc.Sheet(parse_records(records_stream(HEADER + recs))).pins
        return pin["label_box"]

    def assertBox(self, box, left=None, bottom=None, right=None, top=None):
        for side, got, want in (("left", box.l, left), ("bottom", box.b, bottom), ("right", box.r, right),
                                ("top", box.t, top)):
            if want is not None:
                self.assertAlmostEqual(got, want, delta=10, msg=f"{side} of {box.as_list()}")

    def test_the_place_altium_draws_a_name_at(self):
        self.assertBox(self.box(2), left=3070, bottom=5463, top=5523)
        self.assertBox(self.box(0), right=2930, bottom=5463, top=5523)
        self.assertBox(self.box(1), top=5430, left=2970, right=3030)
        self.assertBox(self.box(3), bottom=5570, left=2970, right=3030)
        # a backslash overlines the letter before it and is not drawn
        self.assertEqual(self.box(2, name="N\\B\\A\\R\\").as_list(), self.box(2, name="NBAR").as_list())

    def test_a_name_with_a_place_of_its_own(self):
        own = lambda flags, margin: {"PINNAME_POSITIONCONGLOMERATE": flags,  # noqa: E731
                                     "NAME_CUSTOMPOSITION_MARGIN": margin // 10}
        self.assertBox(self.box(2, own(1, 100)), left=3120, bottom=5463)
        # turned from the pin: upright, across it
        box = self.box(2, own(5, 100))
        self.assertBox(box, left=3140, right=3200)
        self.assertAlmostEqual((box.b + box.t) / 2, 5500)
        # its turn counted from the part: level on an upright pin
        box = self.box(1, own(3, 100))
        self.assertBox(box, bottom=5302, top=5362)
        self.assertAlmostEqual((box.l + box.r) / 2, 3000)
        # the same on a part placed at 90 degrees: along the pin again
        self.assertBox(self.box(1, own(3, 100), turned=1), top=5380, left=2970, right=3030)


class BodyLockTest(unittest.TestCase):
    def part(self, designator, x, owner, locked, ref="AMP"):
        recs = part_records(owner, ref, designator, x, 5000, [(x, 5700, 2, "IN")], body=(x + 900, 6000),
                            SOURCELIBRARYNAME="Parts.SchLib")
        line = {"RECORD": 13, "OWNERINDEX": owner, "OWNERPARTID": 1, **at(x, 5500), **at(x + 900, 5500, "CORNER.")}
        for r in (recs[2], line):
            if locked:
                r["ISNOTACCESIBLE"] = "T"
        return recs + [line]

    def test_one_issue_per_symbol_for_parts_with_a_body_graphic_not_locked(self):
        parts = []
        for designator, locked, ref in (("U1", False, "AMP"), ("U2", True, "AMP"), ("U3", False, "AMP"),
                                        ("U4", False, "BUF"), ("U5", True, "CMP")):
            parts += self.part(designator, 2000 * len(parts), 1 + len(parts), locked, ref)
        issues = issues_of("body_not_locked", parts)
        self.assertEqual([(i["symbol"], i["library"], i["designators"]) for i in issues],
                         [("AMP", "Parts.SchLib", ["U1", "U3"]), ("BUF", "Parts.SchLib", ["U4"])])
        self.assertIn("A82", issues[0]["message"])

    def test_locked_bodies_and_the_pins_and_texts_that_never_carry_the_flag_are_not_reported(self):
        self.assertEqual(issues_of("body_not_locked", self.part("U1", 3000, 1, True)), [])


class CutListTest(unittest.TestCase):
    """check_schematic's list cut by max_issues_per_sheet, check_sheet faked."""

    # in the order check_sheet lists them: the late types last
    KINDS = [("pin_tap", 3), ("text_overlap", 20), ("pin_name_overlap", 2), ("body_not_locked", 15)]

    def issues(self):
        return [{"type": kind, "n": n} for kind, count in self.KINDS for n in range(count)]

    def call(self, cap):
        import main
        result = {"sheet": "s", "issue_counts": dict(self.KINDS), "issues": self.issues()}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.SchDoc")
            open(path, "w").close()
            with mock.patch.object(sc, "check_sheet", lambda p: result):
                reply = json.loads(asyncio.run(main.check_schematic(None, path, max_issues_per_sheet=cap)))
        self.assertEqual(reply["issue_counts"], dict(self.KINDS))
        return reply["results"][0]

    def listed(self, r):
        return dict(Counter(i["type"] for i in r["issues"]))

    def test_every_type_stays_in_a_cut_list_in_its_order(self):
        r = self.call(25)
        self.assertEqual(self.listed(r), {"pin_tap": 3, "text_overlap": 10, "pin_name_overlap": 2,
                                          "body_not_locked": 10})
        self.assertEqual(r["issues"], [i for i in self.issues() if i["n"] < 10])
        self.assertEqual((r["truncated"], r["cut"]), (True, {"text_overlap": 10, "body_not_locked": 5}))

    def test_a_cap_below_the_number_of_types_keeps_the_first_types(self):
        r = self.call(3)
        self.assertEqual(self.listed(r), {"pin_tap": 1, "text_overlap": 1, "pin_name_overlap": 1})
        self.assertEqual(r["cut"], {"pin_tap": 2, "text_overlap": 19, "pin_name_overlap": 1,
                                    "body_not_locked": 15})

    def test_a_list_under_the_cap_is_as_it_was(self):
        for cap in (40, 150):
            r = self.call(cap)
            self.assertEqual(r["issues"], self.issues())
            self.assertEqual(sorted(r), ["issue_counts", "issues", "sheet"])


class PortOverlapTest(unittest.TestCase):
    def port(self, x, y, orient, style, text):
        return {"RECORD": 17, **at(x, y), "STYLE": style, "ORIENTATION": orient, "TEXT": text, "FONTID": 1,
                "SHOWNETNAME": "T"}

    def overlaps(self, *records):
        return [(i["text"], i["overlaps"], i["at"]) for i in issues_of("port_overlap", list(records))]

    def test_a_ground_port_over_a_rail_port(self):
        rail, ground = self.port(1000, 1000, 1, 2, "3V3"), self.port(1000, 1300, 3, 4, "GND")
        self.assertEqual(self.overlaps(rail, ground), [("3V3", ["power port GND"], [1000, 1000])])
        self.assertEqual(self.overlaps(rail, self.port(1000, 1500, 3, 4, "GND")), [])

    def test_two_ports_of_one_net(self):
        a = self.port(1000, 1000, 3, 4, "GND")
        self.assertEqual(self.overlaps(a, self.port(1100, 1000, 3, 4, "GND")), [("GND", ["power port GND"], [1000, 1000])])
        # side by side, end to end, and one exactly on the other
        self.assertEqual(self.overlaps(a, self.port(1300, 1000, 3, 4, "GND")), [])
        self.assertEqual(self.overlaps(self.port(1000, 1000, 1, 2, "A"), self.port(1000, 1000, 3, 2, "B")), [])
        self.assertEqual(self.overlaps(a, a), [])

    def test_a_port_on_a_body(self):
        part = part_records(1, "IC", "U1", 3000, 5000, [], body=(4000, 6000))
        inside, edge = self.port(3500, 5500, 3, 4, "GND"), self.port(4000, 5500, 0, 2, "VCC")
        self.assertEqual(self.overlaps(*part, inside), [("GND", ["body of U1"], [3500, 5500])])
        self.assertEqual(self.overlaps(*part, edge), [])

    def test_beside_a_slanted_body_is_clear(self):
        # inside the triangle's box, outside the triangle
        part = part_records(1, "AMP", "U1", 3000, 5000, []) + [
            {"RECORD": 7, "OWNERINDEX": 1, "OWNERPARTID": 1, "LOCATIONCOUNT": 3, "X1": 300, "Y1": 500, "X2": 400,
             "Y2": 550, "X3": 300, "Y3": 600}]
        self.assertEqual(self.overlaps(*part, self.port(3850, 5250, 3, 5, "GND")), [])
        self.assertEqual(self.overlaps(*part, self.port(3300, 5550, 3, 5, "GND")), [("GND", ["body of U1"], [3300, 5550])])

    def test_a_port_on_a_sheet_port(self):
        sheet_port = {"RECORD": 18, **at(1000, 1000), "WIDTH": 100, "HEIGHT": 10, "NAME": "CLK"}
        self.assertEqual(self.overlaps(sheet_port, self.port(1500, 1150, 3, 2, "GND")),
                         [("GND", ["port CLK"], [1500, 1150])])


class ProjectTest(unittest.TestCase):
    def test_project_sheets(self):
        with tempfile.TemporaryDirectory() as tmp:
            prj = os.path.join(tmp, "a.PrjPcb")
            with open(prj, "w") as f:
                f.write("[Document1]\nDocumentPath=Sub\\A.SchDoc\n[Document2]\nDocumentPath=B.PcbDoc\n")
            got = sc.project_sheets(prj)
        self.assertEqual([p.name for p in got], ["A.SchDoc"])


if __name__ == "__main__":
    unittest.main()
