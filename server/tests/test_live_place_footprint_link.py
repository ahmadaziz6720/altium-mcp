"""Live test of the footprint link of a part edit_schematic's place_component
takes from a .SchLib, in a running Altium Designer (A116): the part's
footprint is linked to the .PcbLib beside that .SchLib when it holds the
footprint, not to a library of the same name in another folder the project
reaches, nor to the other folder a symbol's link names; with no such
library beside it the link is left as the symbol has it. The result names
the library each placed part's current footprint is linked to, null when
that link names none (the symbol's link left as it was), for every part
placed from a .SchLib.

The links are read through Altium from the placed parts on the sheet. See
tests/live_altium.py for how to run it. The libraries are copies of the
"SpiritLevel-SL1" example's and of a "Harness Demo MB" footprint library
without that footprint (skipped when they are not there), the symbols
pointing elsewhere or nowhere edited by create_symbols_batch; everything is
made in a temporary folder and closed unsaved at the end.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, tool
from tests.test_live_symbol_footprint import JUMPER, PCBLIB, SCHLIB, read_model_list, save_library

if LIVE:
    import main
    import win32api

# A footprint library of another example that does not hold HDR1X2
OTHER_PCBLIB = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Harness Demo MB\Libs\PCB1.PcbLib")


def current_footprint(sheet, designator):
    """(name, library) of the placed part's current footprint, read through
    Altium from the sheet."""
    found = [(name, library) for kind, name, library, current in read_model_list(sheet, designator, in_library=False)
             if kind == "PCBLIB" and current]
    if len(found) != 1:
        raise AssertionError(f"{designator} has {len(found)} current footprints: {found}")
    return found[0]


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists() and PCBLIB.exists() and OTHER_PCBLIB.exists(),
                     "Altium's example libraries are not there")
class LivePlaceFootprintLinkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="fplink_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        fp_name = PCBLIB.name
        # A vendor's pair: the symbols link their footprints by the library's
        # file name alone, as the example's do
        cls.vendor = cls.tmp / "Vendor"
        cls.vendor.mkdir()
        cls.lib = cls.vendor / "Parts.SchLib"
        cls.beside = cls.vendor / fp_name
        shutil.copyfile(SCHLIB, cls.lib)
        shutil.copyfile(PCBLIB, cls.beside)
        # The same library in another folder, which the project holds
        cls.other_dir = cls.tmp / "Documents"
        cls.other_dir.mkdir()
        cls.other = cls.other_dir / fp_name
        shutil.copyfile(PCBLIB, cls.other)
        # A second pair whose symbol links to the other folder's library by
        # its full path
        cls.vendor2 = cls.tmp / "Vendor2"
        cls.vendor2.mkdir()
        cls.lib2 = cls.vendor2 / "Parts.SchLib"
        cls.beside2 = cls.vendor2 / fp_name
        shutil.copyfile(SCHLIB, cls.lib2)
        shutil.copyfile(PCBLIB, cls.beside2)
        spec = cls.tmp / "edit.txt"
        spec.write_text(f"LIBRARY|{cls.lib2}\nEDITSYMBOL|{JUMPER}\nFOOTPRINT|HDR1X2|{cls.other}|1\n", encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        assert out.get("edited") == 1 and not out.get("problems"), out
        save_library(cls.lib2)
        # A symbol library with no footprint library beside it
        cls.lone = cls.tmp / "Lone"
        cls.lone.mkdir()
        cls.lib3 = cls.lone / "Parts.SchLib"
        shutil.copyfile(SCHLIB, cls.lib3)
        # A symbol whose footprint link names no library at all, as some
        # vendors' have it, in three folders: beside a .PcbLib that does not
        # hold the footprint, beside two that both hold it, and alone
        bare = cls.tmp / "Bare.SchLib"
        shutil.copyfile(SCHLIB, bare)
        spec.write_text(f"LIBRARY|{bare}\nEDITSYMBOL|{JUMPER}\nFOOTPRINT|HDR1X2||1\n", encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        # It warns that the footprint is linked by name only, as asked
        assert out.get("edited") == 1 and all("by name only" in p for p in out.get("problems", [])), out
        save_library(bare)
        close_all_under(str(cls.tmp))
        cls.bare_libs = {}
        for folder, pcblibs in (("NotHeld", [OTHER_PCBLIB]), ("Both", [PCBLIB, PCBLIB]), ("Alone", [])):
            (cls.tmp / folder).mkdir()
            cls.bare_libs[folder] = cls.tmp / folder / "Parts.SchLib"
            shutil.copyfile(bare, cls.bare_libs[folder])
            for i, pcblib in enumerate(pcblibs):
                shutil.copyfile(pcblib, cls.tmp / folder / f"Footprints{i}.PcbLib")

        project = cls.tmp / "Target.PrjPcb"
        assert tool(main.create_project(None, str(project))).get("success")
        out = tool(main.add_project_document(None, str(project), str(cls.other)))
        assert out.get("success"), out
        cls.sheet = cls.tmp / "Placed.SchDoc"
        part = {"designator": "R1", "symbol_library": str(cls.lib3), "symbol": "RES", "x": 1000, "y": 1000}
        out = tool(main.build_schematic(None, [part], project_path=str(project), sheet_path=str(cls.sheet)))
        assert out.get("success"), out

    def place(self, library, designator, x):
        out = tool(main.edit_schematic(None, str(self.sheet), [
            {"op": "place_component", "library": str(library), "symbol": JUMPER, "designator": designator,
             "x": x, "y": 3000}], save=True))
        self.assertTrue(out.get("success"), out)
        self.assertEqual(out.get("applied"), 1, out)
        return out

    def test_linked_to_the_library_beside_not_the_one_the_project_holds(self):
        out = self.place(self.lib, "J1", 1000)
        name, library = current_footprint(self.sheet, "J1")
        self.assertEqual(name, "HDR1X2")
        self.assertEqual(library.upper(), str(self.beside).upper(),
                         "the footprint is not linked to the .PcbLib beside the .SchLib")
        self.assertEqual(out.get("footprint_libraries"), {"J1": library}, out)

    def test_a_link_to_another_folder_is_moved_beside(self):
        out = self.place(self.lib2, "J2", 2000)
        name, library = current_footprint(self.sheet, "J2")
        self.assertEqual(name, "HDR1X2")
        self.assertEqual(library.upper(), str(self.beside2).upper(),
                         "the footprint is still linked to the other folder's library")
        self.assertEqual(out.get("footprint_libraries"), {"J2": library}, out)

    def test_no_library_beside_leaves_the_link(self):
        out = self.place(self.lib3, "J3", 3000)
        name, library = current_footprint(self.sheet, "J3")
        self.assertEqual((name, library), ("HDR1X2", PCBLIB.name), "the symbol's own link was changed")
        self.assertEqual(out.get("footprint_libraries"), {"J3": PCBLIB.name}, out)

    def test_a_link_naming_no_library_is_given_as_null(self):
        for i, (folder, designator) in enumerate((("NotHeld", "J4"), ("Both", "J5"), ("Alone", "J6"))):
            with self.subTest(folder):
                out = self.place(self.bare_libs[folder], designator, 4000 + 1000 * i)
                self.assertEqual(current_footprint(self.sheet, designator), ("HDR1X2", ""),
                                 "the symbol's own link was changed")
                self.assertIn(designator, out.get("footprint_libraries") or {},
                              f"the part is missing from footprint_libraries: {out}")
                self.assertEqual(out["footprint_libraries"], {designator: None}, out)


if __name__ == "__main__":
    unittest.main()
