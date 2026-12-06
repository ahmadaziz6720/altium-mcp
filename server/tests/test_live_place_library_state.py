"""Live test of the state edit_schematic's place_component leaves the .SchLib
it places from in, in a running Altium Designer (A131): a library the call
opened itself, which it does not change, is not left open and marked
modified, whether the symbol's footprint link names no library and none is
beside it (the link kept), names none with a differently named .PcbLib
beside that holds the footprint (the placed part relinked to it), or names
the .PcbLib of the same name beside it. Altium marks a library modified as
it opens it when a copy of it saved by Altium is open (it gives the copy's
objects new unique ids): one such copy is held open through the tests. A
library open before the call is left open, its flag as it was.

The flag is read through Altium (each open document's Modified), the file
by its hash. See tests/live_altium.py for how to run it. The libraries are
copies of the "SpiritLevel-SL1" example's, the symbol's link emptied by
create_symbols_batch; everything is made in a temporary folder and closed
unsaved at the end.
"""
import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool
from tests.test_live_symbol_footprint import JUMPER, PCBLIB, SCHLIB, save_library

if LIVE:
    import main
    import win32api


def open_state(path):
    """None when no document at path is open in Altium, else whether it is
    marked modified, read through Altium."""
    out = script("var I, J : Integer; M : IServerModule; D : IServerDocument;\nbegin\n"
                 "ResultText := 'closed';\n"
                 "for I := 0 to Client.Count - 1 do\nbegin\n"
                 "  M := Client.ServerModule[I];\n"
                 "  for J := 0 to M.DocumentCount - 1 do\n  begin\n"
                 "    D := M.Documents[J];\n"
                 f"    if UpperCase(D.FileName) = UpperCase('{path}') then\n"
                 "      ResultText := BoolToStr(D.Modified, True);\n"
                 "  end;\nend;\nend;").strip()
    return None if out == "closed" else out == "True"


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(SCHLIB.exists() and PCBLIB.exists(), "Altium's example libraries are not there")
class LivePlaceLibraryStateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="libstate_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        # A symbol whose footprint link names no library
        bare = cls.tmp / "Bare.SchLib"
        shutil.copyfile(SCHLIB, bare)
        spec = cls.tmp / "edit.txt"
        spec.write_text(f"LIBRARY|{bare}\nEDITSYMBOL|{JUMPER}\nFOOTPRINT|HDR1X2||1\n", encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        assert out.get("edited") == 1, out
        save_library(bare)
        close_all_under(str(cls.tmp))
        cls.libs = {}
        # Alone: no .PcbLib beside, the link kept; Other: a differently
        # named .PcbLib beside holds the footprint, the part relinked to it;
        # Same: the example's own pair, the link naming the .PcbLib beside;
        # Held: opened before the calls and kept open
        for folder, source, pcblib in (("Alone", bare, None), ("Other", bare, "Footprints.PcbLib"),
                                       ("Same", SCHLIB, PCBLIB.name), ("Held", bare, None)):
            (cls.tmp / folder).mkdir()
            cls.libs[folder] = cls.tmp / folder / "Parts.SchLib"
            shutil.copyfile(source, cls.libs[folder])
            if pcblib:
                shutil.copyfile(PCBLIB, cls.tmp / folder / pcblib)
        project = cls.tmp / "Target.PrjPcb"
        assert tool(main.create_project(None, str(project))).get("success")
        cls.sheet = cls.tmp / "Placed.SchDoc"
        part = {"designator": "R1", "symbol_library": str(bare), "symbol": "RES", "x": 1000, "y": 1000}
        out = tool(main.build_schematic(None, [part], project_path=str(project), sheet_path=str(cls.sheet)))
        assert out.get("success"), out
        # The libraries closed, so each call below opens its own
        for lib in [bare] + list(cls.libs.values()):
            close_all_under(str(lib))
        script(f"Obj1 := Client.OpenDocument('SchLib', '{cls.libs['Held']}');\nClient.ShowDocument(Obj1);\n"
               "ResultText := Obj1.FileName;")
        assert open_state(cls.libs["Held"]) is False, "the held library did not open unmodified"

    def place(self, lib, designator, x):
        out = tool(main.edit_schematic(None, str(self.sheet), [
            {"op": "place_component", "library": str(lib), "symbol": JUMPER, "designator": designator,
             "x": x, "y": 3000}], save=True))
        self.assertEqual(out.get("applied"), 1, out)

    def check_left_unmarked(self, folder, designator, x):
        lib = self.libs[folder]
        self.assertIsNone(open_state(lib), f"{lib} was open before the call")
        before = file_hash(lib)
        self.place(lib, designator, x)
        self.assertEqual(file_hash(lib), before, "the library's file changed")
        self.assertFalse(open_state(lib), f"the {folder} library the call opened is left marked modified, "
                                          "nothing in it changed")

    def test_link_kept_with_no_library_beside(self):
        self.check_left_unmarked("Alone", "J1", 1000)

    def test_relinked_to_a_differently_named_library_beside(self):
        self.check_left_unmarked("Other", "J2", 2000)

    def test_same_name_library_beside(self):
        self.check_left_unmarked("Same", "J3", 3000)

    def test_a_library_open_before_the_call_is_left_open(self):
        lib = self.libs["Held"]
        self.place(lib, "J4", 4000)
        self.assertIs(open_state(lib), False, "the library open before the call was closed or marked modified")


if __name__ == "__main__":
    unittest.main()
