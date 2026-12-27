"""Live test of what get_schematic_data gives of a placed part, in a running
Altium Designer (A107): every parameter, also one edit_schematic has just added
and not saved, and those of a part build_schematic placed; the part's
description, symbol, library and footprint models; and every placed part of a
designator, with which part of its symbol it is and whether it is mirrored
(A186).

Each part is compared with the records of the saved sheet, read from the file
without Altium. See tests/live_altium.py for how to run it. The project is made
of copies of the "SpiritLevel-SL1" example's files (skipped when they are not
there) in a temporary folder, closed unsaved at the end.
"""
import math
import shutil
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under,
                               modified, open_project, remove_folder, script, tool)
from tests.test_live_schematic_data_message import close_project, focused_project, front_document, show_again

if LIVE:
    import main
    import win32api
    from schdoc_reader import read_schdoc
    from schematic_check import Sheet
    from tests.test_live_symbol_footprint import save_library

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
SCHLIB = SL1 / "Libraries" / "SpiritLevel_2E.SchLib"
SHEETS = [SL1 / n for n in ("SL_Config_2E.SchDoc", "SL_FPGA_Auto_2E.SchDoc", "SL_Power.SchDoc")]
# The sheet edited unsaved, in no other test: Altium keeps an unsaved change of
# a project's sheet after the sheet is closed
EDITED, ON_EDITED = SL1 / "SL_LCD_SW_LED_2E.SchDoc", "R3"
FIELDS = ("description", "symbol", "library", "footprints")


def saved_parts(path):
    """{designator: a part's parameters and FIELDS} from the saved sheet's
    records, a field with no value left out; the first part placed of a
    designator, as the tool gives it."""
    records = read_schdoc(path)
    children = defaultdict(list)
    for i, r in enumerate(records):
        if r:
            children[int(r.get("OWNERINDEX", -1)) + 1].append((i, r))
    parts = {}
    for i, r in enumerate(records):
        if not r or r.get("RECORD") != "1":
            continue
        own = [c for _, c in children[i]]
        designator = next(c.get("TEXT", "") for c in own if c.get("RECORD") == "34")
        # The models hang under the part's implementation list, record 44
        models = [m for k, c in children[i] if c.get("RECORD") == "44" for _, m in children[k]
                  if m.get("RECORD") == "45" and m.get("MODELTYPE", "").upper() == "PCBLIB"]
        footprints = []
        for m in models:
            footprint = {"name": m["MODELNAME"], "current": m.get("ISCURRENT") == "T"}
            if m.get("MODELDATAFILE0"):
                footprint["library"] = m["MODELDATAFILE0"]
            footprints.append(footprint)
        fields = {"description": r.get("COMPONENTDESCRIPTION"), "symbol": r.get("LIBREFERENCE"),
                  "library": r.get("SOURCELIBRARYNAME"), "footprints": footprints}
        parts.setdefault(designator, {
            "parameters": {c["NAME"]: c.get("TEXT", "") for c in own if c.get("RECORD") == "41"},
            **{k: v for k, v in fields.items() if v}})
    return parts


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists() and all(s.exists() for s in [*SHEETS, EDITED]), "Altium's example files are not there")
class LiveSchematicDataFieldsTest(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="sch_fields_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        # Cleanups run last first: documents, then the project, then the front
        cls.addClassCleanup(show_again, front_document())
        cls.lib = cls.tmp / SCHLIB.name
        shutil.copyfile(SCHLIB, cls.lib)
        cls.sheets = [str(cls.tmp / s.name) for s in SHEETS]
        cls.edited = str(cls.tmp / EDITED.name)
        for source in (*SHEETS, EDITED):
            shutil.copyfile(source, cls.tmp / source.name)
        cls.project = str(cls.tmp / "Fields.PrjPcb")
        Path(cls.project).write_text("[Design]\r\nVersion=1.0\r\n\r\n" + "".join(
            f"[Document{n}]\r\nDocumentPath={s.name}\r\n\r\n" for n, s in enumerate([*SHEETS, EDITED], start=1)),
            encoding="latin-1", newline="")
        cls.addClassCleanup(close_project, cls.project)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        open_project(cls.project)

    def setUp(self):
        script(f"Obj1 := Client.OpenDocument('SCH', '{self.sheets[2]}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := 'shown';")
        self.assertEqual(focused_project().lower(), self.project.lower(), "the test's project is not focused")

    def read(self, designators):
        """{designator: the tool's component, the first of its placed parts},
        read from the test's project."""
        out = tool(main.get_schematic_data(None, list(designators)))
        self.assertEqual(out.get("project_path", "").lower(), self.project.lower(), out)
        self.assertNotIn("missing_designators", out)
        return {c["designator"]: c for c in reversed(out["components"])}

    def test_every_parameter_of_the_parts_as_they_come(self):
        saved = {}
        for sheet in self.sheets:
            saved.update(saved_parts(sheet))
        self.assertGreater(len(saved), 60)
        # Not those of its simulation model (TYPE, VALUE), which Altium's
        # iterator gives with the part's own
        self.assertNotIn("VALUE", saved["C4"]["parameters"])
        found = self.read(saved)
        self.assertEqual({d: c["parameters"] for d, c in found.items()},
                         {d: p["parameters"] for d, p in saved.items()})

    def test_a_parameter_just_added_and_not_saved(self):
        sheet = self.edited
        before = saved_parts(sheet)[ON_EDITED]["parameters"]
        out = tool(main.edit_schematic(None, sheet, [
            {"op": "set_parameter", "designator": ON_EDITED, "name": "Order Code", "value": "A, \"B\" 1%"},
            {"op": "set_parameter", "designator": ON_EDITED, "name": "Maker", "value": "Some maker"}], save=False))
        self.assertEqual(out.get("applied"), 2, out)
        self.assertTrue(modified(sheet), "the edit was saved")
        self.assertEqual(saved_parts(sheet)[ON_EDITED]["parameters"], before, "the edit is in the file")
        self.assertEqual(self.read([ON_EDITED])[ON_EDITED]["parameters"],
                         {**before, "Order Code": "A, \"B\" 1%", "Maker": "Some maker"})

    def test_a_part_build_schematic_placed(self):
        sheet = str(self.tmp / "Built.SchDoc")
        out = tool(main.build_schematic(None, [
            {"designator": "R901", "symbol_library": str(self.lib), "symbol": "RES", "x": 2000, "y": 2000,
             "comment": "10k", "description": "A resistor, 1%", "footprint": "CR2012-0805",
             "parameters": {"Order Code": "C123", "Maker": "Some maker"}}],
            project_path=self.project, sheet_path=sheet))
        self.assertTrue(out.get("success"), out)
        saved = saved_parts(sheet)["R901"]
        self.assertEqual({k: saved["parameters"].get(k) for k in ("Order Code", "Maker")},
                         {"Order Code": "C123", "Maker": "Some maker"})
        found = self.read(["R901"])["R901"]
        self.assertEqual(found["parameters"], saved["parameters"])
        self.assertEqual({k: found[k] for k in FIELDS if k in found}, {k: saved[k] for k in FIELDS if k in saved})

    def test_description_symbol_library_and_footprints(self):
        saved = {}
        for sheet in self.sheets:
            saved.update(saved_parts(sheet))
        # The sheets hold what the comparison needs: several footprints on a
        # part, one linked to no library, a part with no description
        self.assertTrue([p for p in saved.values() if len(p.get("footprints", [])) > 1])
        self.assertTrue([f for p in saved.values() for f in p.get("footprints", []) if "library" not in f])
        self.assertTrue([p for p in saved.values() if "description" not in p])
        found = self.read(saved)
        self.assertEqual({d: {k: c[k] for k in FIELDS if k in c} for d, c in found.items()},
                         {d: {k: p[k] for k in FIELDS if k in p} for d, p in saved.items()})


SYMBOL = "THREE_PARTS_TEST"
# (designator, part, orientation, mirror): the parts build_schematic places,
# RES where no part is given
PLACED = [("U1", 1, 0, 0), ("U1", 2, 0, 0), ("U1", 3, 0, 0), ("R?", None, 0, 0), ("R?", None, 0, 0),
          ("U2", 1, 0, 1), ("U3", 2, 1, 1), ("U4", 2, 1, 0), ("U5", 1, 2, 1), ("U6", 3, 3, 1), ("U7", 1, 3, 0)]


def placed_parts(path):
    """What a saved sheet holds of its placed parts, from the file's records:
    {(designator, x, y): the entry's fields that follow from them}. Whether a
    part of SYMBOL is mirrored, and its rotation, are read from where its pins
    are, not from its flags."""
    out = {}
    for c in Sheet(read_schdoc(path)).components.values():
        place = (c["designator"], *(round(v, 2) for v in c["location"]))
        entry = {"schematic_rotation": 90 * c["orientation"]}
        if c["lib"] == SYMBOL:
            # Unturned: the odd pin on the left, the even one level with it on
            # the right, pin 20 above them
            hot = {p["name"]: p["hot"] for p in c["pins"]}
            left, right, top = hot[str(2 * c["part"] - 1)], hot[str(2 * c["part"])], hot["20"]
            along = (right[0] - left[0], right[1] - left[1])
            mirrored = along[0] * (top[1] - left[1]) - along[1] * (top[0] - left[0]) < 0
            # Rotated first, then mirrored in x
            turn = math.degrees(math.atan2(along[1], -along[0] if mirrored else along[0]))
            entry = {"part": c["part"], "schematic_rotation": round(turn) % 360}
            if mirrored:
                entry["schematic_mirrored"] = True
        out[place] = entry
    return out


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists(), f"Altium's example library is not at {SCHLIB}")
class LiveSchematicDataPartsTest(unittest.TestCase):
    """A symbol of three parts, two parts named R?, parts turned and mirrored,
    on a sheet build_schematic made."""
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="sch_parts_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        cls.addClassCleanup(show_again, front_document())
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        lib = cls.tmp / "Parts.SchLib"
        shutil.copyfile(SCHLIB, lib)
        pins = ["PIN|20|VCC|eElectricPower|eRotate90|200|100|0"]
        for part in (1, 2, 3):
            pins += [f"PIN|{2 * part - 1}|IN{part}|eElectricInput|eRotate180|0|{-100 * part}|{part}",
                     f"PIN|{2 * part}|OUT{part}|eElectricOutput|eRotate0|400|{-100 * part}|{part}"]
        spec = cls.tmp / "spec.txt"
        spec.write_text("\n".join([f"LIBRARY|{lib}", f"SYMBOL|{SYMBOL}|Three parts|3", *pins]) + "\n",
                        encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        if out.get("created") != 1 or out.get("failed") or out.get("problems"):
            raise AssertionError(f"the test's symbol was not made: {out}")
        save_library(lib)
        cls.project = str(cls.tmp / "Parts" / "Parts.PrjPcb")
        out = tool(main.create_project(None, cls.project))
        if not out.get("success"):
            raise AssertionError(f"no project: {out}")
        cls.addClassCleanup(close_project, cls.project)
        focused = focused_project()
        if focused != "Free Documents" and not focused.lower().startswith(str(cls.tmp).lower()):
            raise AssertionError(f"not run: the focused project is not the test's: {focused}")
        parts = []
        for n, (designator, part, orientation, mirror) in enumerate(PLACED):
            entry = {"designator": designator, "symbol_library": str(lib), "symbol": SYMBOL if part else "RES",
                     "x": 2000 + 1500 * (n % 4), "y": 2000 + 1500 * (n // 4),
                     "orientation": orientation, "mirror": mirror}
            parts.append({**entry, "part": part} if part else entry)
        cls.sheet = str(cls.tmp / "Parts" / "Parts.SchDoc")
        out = tool(main.build_schematic(None, parts, project_path=cls.project, sheet_path=cls.sheet))
        if not out.get("success"):
            raise AssertionError(f"the sheet was not built: {out}")
        script(f"Obj1 := Client.OpenDocument('SCH', '{cls.sheet}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := 'shown';")
        cls.saved = placed_parts(cls.sheet)

    def read(self, *designators):
        self.assertEqual(focused_project().lower(), self.project.lower(), "the test's project is not focused")
        return tool(main.get_schematic_data(None, list(designators)))

    def assert_as_saved(self, out, designators):
        """Each placed part of these designators once, in the order asked, as
        the saved sheet holds it."""
        asked = list(dict.fromkeys(designators))
        got = [c["designator"] for c in out["components"]]
        self.assertEqual(got, sorted(got, key=asked.index), "not in the order asked")
        found = {(c["designator"], c["schematic_x"], c["schematic_y"]):
                 {k: c[k] for k in ("part", "schematic_rotation", "schematic_mirrored") if k in c}
                 for c in out["components"]}
        self.assertEqual(found, {k: v for k, v in self.saved.items() if k[0] in asked})
        self.assertEqual(len(out["components"]), len(found), "a placed part came twice")

    def test_the_sheet_is_as_meant(self):
        self.assertEqual(sorted((k[0], v.get("part", 0), "schematic_mirrored" in v) for k, v in self.saved.items()),
                         sorted((d, part or 0, bool(mirror)) for d, part, _, mirror in PLACED))

    def test_every_part_of_a_symbol(self):
        self.assert_as_saved(self.read("U1"), ["U1"])

    def test_parts_that_share_a_designator(self):
        self.assert_as_saved(self.read("U4", "R?", "U1", "R?"), ["U4", "R?", "U1"])

    def test_a_mirrored_part_says_so_turned_or_not(self):
        asked = [f"U{n}" for n in range(2, 8)]
        self.assert_as_saved(self.read(*asked), asked)

    def test_the_height_is_the_height_of_the_box(self):
        boxes = script(f"""var
    D : ISch_Document;
    It : ISch_Iterator;
    C : ISch_Component;
    R : TCoordRect;
    S : String;
begin
D := SchServer.GetSchDocumentByPath('{self.sheet}');
It := D.SchIterator_Create;
It.AddFilter_ObjectSet(MkSet(eSchComponent));
C := It.FirstSchObject;
S := '';
while C <> nil do
begin
    R := C.BoundingRectangle;
    S := S + IntToStr(Abs(R.Right - R.Left)) + ',' + IntToStr(Abs(R.Top - R.Bottom)) + '|';
    C := It.NextSchObject;
end;
D.SchIterator_Destroy(It);
ResultText := S;
end;""")
        boxes = sorted(tuple(int(v) / 10000 for v in b.split(",")) for b in boxes.strip().split("|") if b)
        out = self.read(*dict.fromkeys(p[0] for p in PLACED))
        self.assertEqual(sorted((c["schematic_width"], c["schematic_height"]) for c in out["components"]), boxes)


if __name__ == "__main__":
    unittest.main()
