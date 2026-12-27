"""Live test of the sheet settings recipe of docs/recipes.md (A47): the script,
read out of the file and filled in, sets a sheet's size, its title block and
its document parameters and saves the sheet, in a running Altium Designer.

See tests/live_altium.py for how to run it. The sheet worked on is a copy of
one of the "Mini PC" example's (size B, title block off, in no project). What
the script did is read from the saved file.
"""
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, remove_folder, script
from tests.test_recipes import scripts as recipe_scripts

if LIVE:
    import win32api
    from schdoc_reader import read_schdoc

SHEET = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\Connector_WiFi.SchDoc")
# TSheetStyle as the file writes it: A3 is 1, A4 is 0 and left out
A3 = "1"


def own_parameters(records):
    """The sheet's own parameters (record 41 with no owner): {name: text}."""
    out = {}
    for r in records:
        if r and r.get("RECORD") == "41" and "OWNERINDEX" not in r:
            assert r["NAME"] not in out, f"two parameters named {r['NAME']}"
            out[r["NAME"]] = r.get("TEXT", "")
    return out


def objects(records):
    """Every record but the sheet's settings and its own parameters, without the
    numbers that only say where in the file it stands, a font by what it is: a
    save may number the sheet's fonts anew, and a PinUniqueId parameter without
    its record's own id, which every save makes anew."""
    head = records[1]

    def value(key, v):
        if not key.endswith("FONTID"):
            return v
        return ",".join(f"{k}:{head.get(k + v, '')}" for k in ("SIZE", "FONTNAME", "ITALIC", "BOLD", "UNDERLINE"))

    return Counter("|".join(f"{k}={value(k, v)}" for k, v in sorted(r.items())
                            if k not in ("OWNERINDEX", "INDEXINSHEET")
                            and not (k == "UNIQUEID" and r.get("NAME") == "PinUniqueId"))
                   for r in records[2:]
                   if r and not (r.get("RECORD") == "41" and "OWNERINDEX" not in r))


def changed(before, after):
    """(gone, new): the records of the objects that differ."""
    a, b = objects(before), objects(after)
    return sorted(a - b), sorted(b - a)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(LIVE and SHEET.exists(), "Altium's examples are not there")
class LiveSheetRecipeTest(unittest.TestCase):
    def test_size_title_block_and_parameters_are_in_the_saved_sheet(self):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="sheetrecipe_live_")))
        self.addCleanup(remove_folder, tmp)
        sheet = tmp / "Settings.SchDoc"
        shutil.copyfile(SHEET, sheet)
        # The first save writes the example in this Altium's own way (unique ids,
        # junction colours): what the recipe changes is compared from after it
        script(f"Obj1 := OpenSchDoc('{sheet}');" + chr(10) + f"SaveDoc('{sheet}');" + chr(10)
               + "ResultText := 'saved';")
        before = read_schdoc(sheet)
        parameters = own_parameters(before)
        self.assertNotIn("A47_Added", parameters)
        self.assertNotEqual(before[1].get("SHEETSTYLE"), A3)
        self.assertNotIn("TITLEBLOCKON", before[1])

        def run(**values):
            text = recipe_scripts()["A47"].replace("<sheet>", str(sheet))
            for mark, value in values.items():
                text = text.replace(f"<{mark}>", value)
            return script(text).strip()

        said = run(style="eSheetA3", titleblock="True", title="Recipe''s board", number="DOC-47",
                   revision="B", name="A47_Added", value="10 kΩ")
        saved = read_schdoc(sheet)
        self.assertEqual(saved[1].get("SHEETSTYLE"), A3, said)
        self.assertEqual(saved[1].get("TITLEBLOCKON"), "T", said)
        wanted = {**parameters, "Title": "Recipe's board", "DocumentNumber": "DOC-47", "Revision": "B",
                  "A47_Added": "10 kΩ"}
        self.assertEqual(own_parameters(saved), wanted)
        self.assertEqual(changed(before, saved), ([], []), "an object on the sheet changed")

        # A second call: the block off, the added parameter changed, not added again
        run(style="eSheetA4", titleblock="False", title="Second", number="DOC-47",
            revision="C", name="A47_Added", value="2")
        saved = read_schdoc(sheet)
        self.assertNotIn("SHEETSTYLE", saved[1])
        self.assertNotIn("TITLEBLOCKON", saved[1])
        self.assertEqual(own_parameters(saved), {**wanted, "Title": "Second", "Revision": "C", "A47_Added": "2"})
        self.assertEqual(changed(before, saved), ([], []), "an object on the sheet changed")


if __name__ == "__main__":
    unittest.main()
