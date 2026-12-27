"""Live test of what get_schematic_data gives of a placed part, in a running
Altium Designer (A107): every parameter, also one edit_schematic has just added
and not saved, and those of a part build_schematic placed; the part's
description, symbol, library and footprint models.

Each part is compared with the records of the saved sheet, read from the file
without Altium. See tests/live_altium.py for how to run it. The project is made
of copies of the "SpiritLevel-SL1" example's files (skipped when they are not
there) in a temporary folder, closed unsaved at the end.
"""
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
        """{designator: the tool's component}, read from the test's project."""
        out = tool(main.get_schematic_data(None, list(designators)))
        self.assertEqual(out.get("project_path", "").lower(), self.project.lower(), out)
        self.assertNotIn("missing_designators", out)
        return {c["designator"]: c for c in out["components"]}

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


if __name__ == "__main__":
    unittest.main()
