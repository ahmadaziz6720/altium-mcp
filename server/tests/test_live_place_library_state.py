"""Live test of the state edit_schematic's place_component leaves the .SchLib
it places from in, in a running Altium Designer (A131), and build_schematic
and get_symbol_primitives the one they read (A170): a library the call
opened itself, which it does not change, is not left open and marked
modified, whether the symbol's footprint link names no library and none is
beside it (the link kept), names none with a differently named .PcbLib
beside that holds the footprint (the placed part relinked to it), or names
the .PcbLib of the same name beside it. Altium marks a library modified as
it opens it when a copy of it saved by Altium is open (it gives the copy's
objects new unique ids): one such copy is held open through the tests. A
library open before the call is left open, its flag and its unsaved change as
they were.

The flag is read through Altium (each open document's Modified), the file
by its hash. See tests/live_altium.py for how to run it. The libraries are
copies of the "SpiritLevel-SL1" example's, the symbol's link emptied by
create_symbols_batch; everything is made in a temporary folder and closed
unsaved at the end.
"""
import hashlib
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool
from tests.test_live_build_focus import drop_unsaved
from tests.test_live_schematic_data_message import front_document
from tests.test_live_symbol_footprint import JUMPER, PCBLIB, SCHLIB, save_library

if LIVE:
    import main
    import win32api

UNSAVED = "Changed by A170, not saved"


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


def description(lib, symbol):
    """A symbol's description in an open library, read through Altium."""
    return script(f"""var
  D : ISch_Document;
  I : ISch_Iterator;
  C : ISch_Component;
begin
D := SchServer.GetSchDocumentByPath('{lib}');
I := D.SchLibIterator_Create;
I.AddFilter_ObjectSet(MkSet(eSchComponent));
C := I.FirstSchObject;
while C <> nil do
begin
  if C.LibReference = '{symbol}' then ResultText := C.ComponentDescription;
  C := I.NextSchObject;
end;
D.SchIterator_Destroy(I);
end;""").strip()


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
        # Held: opened before the calls and kept open; Edited: opened with an
        # unsaved change by the tests that need one
        for folder, source, pcblib in (("Alone", bare, None), ("Other", bare, "Footprints.PcbLib"),
                                       ("Same", SCHLIB, PCBLIB.name), ("Held", bare, None),
                                       ("Edited", bare, None)):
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

    def build(self, *parts):
        """Build a free sheet of these (library, symbol) parts, dropped at
        the end of the test."""
        out = tool(main.build_schematic(None, [
            {"designator": f"R{n}", "symbol_library": str(lib), "symbol": symbol, "x": 1000 * n, "y": 1000}
            for n, (lib, symbol) in enumerate(parts, start=1)]))
        # A failure's details are JSON inside its error text
        name = re.search(r'"sheet": *"([^"\\/]+)"', json.dumps(out).replace('\\"', '"'))
        self.assertIsNotNone(name, out)
        self.addCleanup(drop_unsaved, name.group(1))
        return out

    def closed_library(self, folder):
        """A library not open in Altium, closed again at the end of the
        test, and its file's hash."""
        lib = self.libs[folder]
        self.addCleanup(close_all_under, str(lib))
        self.assertIsNone(open_state(lib), f"{lib} was open before the call")
        return lib, file_hash(lib)

    def check_closed(self, lib, before):
        self.assertEqual(file_hash(lib), before, "the library's file changed")
        state = open_state(lib)
        self.assertIsNone(state, f"the library the call opened is left open, marked modified: {state}")

    def edited_library(self):
        """A library open in Altium with a change not saved, and its file's
        hash."""
        lib = self.libs["Edited"]
        self.addCleanup(close_all_under, str(lib))
        before = file_hash(lib)
        spec = self.tmp / "unsaved.txt"
        spec.write_text(f"LIBRARY|{lib}\nEDITSYMBOL|{JUMPER}\nDESCRIPTION|{UNSAVED}\n", encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        self.assertEqual(out.get("edited"), 1, out)
        self.assertIs(open_state(lib), True, "the fixture's change did not mark the library modified")
        return lib, before

    def check_still_edited(self, lib, before):
        self.assertIs(open_state(lib), True, "the library open and modified before the call was closed or "
                                             "marked unmodified")
        self.assertEqual(description(lib, JUMPER), UNSAVED, "the unsaved change is lost")
        self.assertEqual(file_hash(lib), before, "the library was saved")

    def test_a_build_closes_the_library_it_opened(self):
        lib, before = self.closed_library("Alone")
        out = self.build((lib, "RES"))
        self.assertTrue(out.get("success"), out)
        self.check_closed(lib, before)

    def test_a_build_that_finds_no_such_symbol_closes_the_library_it_opened(self):
        lib, before = self.closed_library("Alone")
        out = self.build((lib, "NO_SUCH_SYMBOL_A170"))
        self.assertFalse(out.get("success"), out)
        self.check_closed(lib, before)

    def test_a_build_leaves_a_library_open_with_an_unsaved_change(self):
        # And closes the other one it places from
        edited, edited_before = self.edited_library()
        lib, before = self.closed_library("Alone")
        out = self.build((edited, "RES"), (lib, "RES"), (edited, JUMPER))
        self.assertTrue(out.get("success"), out)
        self.check_still_edited(edited, edited_before)
        self.check_closed(lib, before)

    def test_reading_symbols_closes_the_library_it_opened(self):
        # The document in front stays there: a later call with no
        # library_path works on it
        lib, before = self.closed_library("Alone")
        script(f"Client.ShowDocument(Client.GetDocumentByPath('{self.libs['Held']}'));\nResultText := 'shown';")
        out = tool(main.get_symbol_primitives(None, str(lib), JUMPER))
        self.assertEqual(out.get("symbol_name"), JUMPER, out)
        self.check_closed(lib, before)
        self.assertEqual(front_document().lower(), str(self.libs["Held"]).lower(), "another document is in front")

    def test_reading_symbols_leaves_a_library_open_with_an_unsaved_change(self):
        lib, before = self.edited_library()
        out = tool(main.get_symbol_primitives(None, str(lib), JUMPER))
        self.assertEqual(out.get("description"), UNSAVED, out)
        self.check_still_edited(lib, before)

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
