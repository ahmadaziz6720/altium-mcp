"""Live test that a tool finding a part's parameter by its name takes the
part's own, not one of the part's simulation model, which Altium's iterator
gives with them (A183).

Each part is read from the saved sheet's records, without Altium. See
tests/live_altium.py for how to run it. The project is made of copies of the
"SpiritLevel-SL1" example's files (skipped when they are not there) in a
temporary folder, closed unsaved at the end.
"""
import shutil
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under,
                               open_project, remove_folder, tool)
from tests.test_live_schematic_data_message import close_project, front_document, show_again

if LIVE:
    import main
    import win32api
    from schdoc_reader import read_schdoc

SL1 = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
SCHLIB = SL1 / "Libraries" / "SpiritLevel_2E.SchLib"
SHEET = SL1 / "SL_Config_2E.SchDoc"
# A capacitor with no Value of its own, its simulation model with a VALUE
PART = "C4"


def saved_part(path, designator):
    """(the part's own parameters, those of its models) from the saved sheet's
    records, each {name: text}."""
    records = read_schdoc(path)
    children = defaultdict(list)
    for i, r in enumerate(records):
        if r:
            children[int(r.get("OWNERINDEX", -1)) + 1].append(i)

    def below(i):
        for k in children[i]:
            yield records[k]
            yield from below(k)

    for i, r in enumerate(records):
        if r and r.get("RECORD") == "1" and any(
                records[k].get("RECORD") == "34" and records[k].get("TEXT") == designator for k in children[i]):
            own = {records[k]["NAME"]: records[k].get("TEXT", "") for k in children[i]
                   if records[k].get("RECORD") == "41"}
            direct = [id(records[k]) for k in children[i]]
            model = {c["NAME"]: c.get("TEXT", "") for c in below(i)
                     if c.get("RECORD") == "41" and id(c) not in direct and c["NAME"] != "PinUniqueId"}
            return own, model
    raise AssertionError(f"no {designator} in {path}")


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists() and SHEET.exists(), "Altium's example files are not there")
class LiveModelParameterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="model_param_live_")))
        cls.addClassCleanup(remove_folder, cls.tmp)
        # Cleanups run last first: documents, then the project, then the front
        cls.addClassCleanup(show_again, front_document())
        cls.lib = cls.tmp / SCHLIB.name
        shutil.copyfile(SCHLIB, cls.lib)
        cls.sheet = str(cls.tmp / SHEET.name)
        shutil.copyfile(SHEET, cls.sheet)
        cls.project = str(cls.tmp / "Model.PrjPcb")
        Path(cls.project).write_text("[Design]\r\nVersion=1.0\r\n\r\n"
                                     f"[Document1]\r\nDocumentPath={SHEET.name}\r\n\r\n",
                                     encoding="latin-1", newline="")
        cls.addClassCleanup(close_project, cls.project)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        open_project(cls.project)

    # Named so that they run in this order: the text is looked for while the
    # part has no Value of its own
    def test_1_move_text_finds_no_value_on_the_part(self):
        own, model = saved_part(self.sheet, PART)
        self.assertNotIn("Value", own)
        self.assertIn("VALUE", model)
        out = tool(main.edit_schematic(None, self.sheet, [
            {"op": "move_text", "designator": PART, "name": "Value", "visible": True}], save=False))
        self.assertEqual(out.get("applied"), 0, out)
        self.assertIn("has no Value", str(out))

    def test_2_set_parameter_leaves_the_models_value(self):
        own, model = saved_part(self.sheet, PART)
        out = tool(main.edit_schematic(None, self.sheet, [
            {"op": "set_parameter", "designator": PART, "name": "Value", "value": "22nF"}], save=True))
        self.assertEqual(out.get("applied"), 1, out)
        after_own, after_model = saved_part(self.sheet, PART)
        self.assertEqual(after_model, model, "the simulation model's parameters changed")
        self.assertEqual(after_own, {**own, "Value": "22nF"})

    def test_3_build_schematic_leaves_the_models_value(self):
        parts = [{"designator": d, "symbol_library": str(self.lib), "symbol": "CAP", "x": x, "y": 2000, **extra}
                 for d, x, extra in (("C901", 2000, {}), ("C902", 3000, {"parameters": {"Value": "1uF"}}))]
        sheet = str(self.tmp / "Built.SchDoc")
        out = tool(main.build_schematic(None, parts, project_path=self.project, sheet_path=sheet))
        self.assertTrue(out.get("success"), out)
        own, model = saved_part(sheet, "C901")
        self.assertNotIn("Value", own)
        self.assertIn("VALUE", model)
        after_own, after_model = saved_part(sheet, "C902")
        self.assertEqual(after_model, model, "the simulation model's parameters changed")
        self.assertEqual(after_own, {**own, "Value": "1uF"})


if __name__ == "__main__":
    unittest.main()
