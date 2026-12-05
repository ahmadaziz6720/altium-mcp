"""Offline tests for schlib_file and place_component's footprint links
(A116), no Altium needed: a symbol's footprints read from a saved .SchLib,
and the .PcbLib beside it each footprint is linked to.

Run: python -m unittest tests.test_schlib_file (from server/)
"""

import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import pythoncom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import sch_edit  # noqa: E402
import schlib_file as sf  # noqa: E402
from tests.test_pcblib_file import CREATE, write_library  # noqa: E402

LONG = "A SYMBOL NAME LONGER THAN THIRTY-ONE"


def record(text):
    raw = text.encode("latin-1") + b"\x00"
    return struct.pack("<I", len(raw)) + raw


def write_schlib(path, symbols):
    """symbols: {library reference: [(model, type, library)]}"""
    root = pythoncom.StgCreateDocfile(str(path), CREATE, 0)
    for ref, models in symbols.items():
        st = root.CreateStorage(ref[:31], CREATE, 0, 0)
        data = record("|RECORD=1|LIBREFERENCE=%s|PARTCOUNT=2" % ref) + record("|RECORD=44")
        for model, kind, library in models:
            link = "|DATAFILECOUNT=1|MODELDATAFILE0=%s|MODELDATAFILEKIND0=PCBLib" % library if library else ""
            data += record("|RECORD=45|OWNERINDEX=1|MODELNAME=%s|MODELTYPE=%s%s|ISCURRENT=T" % (model, kind, link))
        s = st.CreateStream("Data", CREATE, 0, 0)
        s.Write(data)
        s = None
        st.Commit(0)
        st = None
    root.Commit(0)
    root = None


def pcblib(path, *names):
    write_library(path, {n: (n, b"") for n in names})


class SchLibFileTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.folder = Path(self.dir.name) / "Vendor"
        self.folder.mkdir()
        self.lib = self.folder / "Parts.SchLib"
        self.other = Path(self.dir.name) / "Documents" / "Parts.PcbLib"
        write_schlib(self.lib, {
            "IC": [("SOT23", "PCBLIB", "Parts.PcbLib"), ("SOT23", "PCB3DLib", "Parts.PCB3DLib"),
                   ("SOT23-ALT", "PCBLIB", str(self.other))],
            LONG: [("QFN", "PCBLIB", "")],
            "BESIDE": [("SOT23", "PCBLIB", str(self.folder / "Parts.PcbLib"))],
        })

    def test_reads_the_footprints_of_one_symbol(self):
        self.assertEqual(sf.symbol_footprints(self.lib, "IC"),
                         [("SOT23", "Parts.PcbLib"), ("SOT23-ALT", str(self.other))])
        self.assertEqual(sf.symbol_footprints(self.lib, LONG), [("QFN", "")])
        # the library reference as placement matches it: exact
        self.assertEqual(sf.symbol_footprints(self.lib, "ic"), [])
        self.assertIsNone(sf.symbol_footprints(self.folder / "None.SchLib", "IC"))

    def test_linked_to_the_library_beside_that_holds_them(self):
        pcblib(self.folder / "Parts.PcbLib", "SOT23", "SOT23-ALT", "QFN")
        beside = str(self.folder / "Parts.PcbLib")
        # by file name, by a path in another folder, and by name alone
        self.assertEqual(sf.beside_links(str(self.lib), "IC"), [("SOT23", beside), ("SOT23-ALT", beside)])
        self.assertEqual(sf.beside_links(str(self.lib), LONG), [("QFN", beside)])
        # already linked beside
        self.assertEqual(sf.beside_links(str(self.lib), "BESIDE"), [])

    def test_left_as_the_symbol_has_it(self):
        # nothing beside: the library is not read
        def unread(*_):
            raise AssertionError("read with no .PcbLib beside")
        self.assertEqual(sf.beside_links(str(self.lib), "IC", footprints=unread), [])
        # the library beside does not hold the footprint
        pcblib(self.folder / "Parts.PcbLib", "OTHER")
        self.assertEqual(sf.beside_links(str(self.lib), "IC"), [])

    def test_the_one_library_beside_that_holds_it(self):
        pcblib(self.folder / "Parts.PcbLib", "OTHER")
        pcblib(self.folder / "More.PcbLib", "SOT23", "QFN")
        more = str(self.folder / "More.PcbLib")
        self.assertEqual(sf.beside_links(str(self.lib), "IC"), [("SOT23", more)])
        # two that hold it and neither named by the link: none taken
        pcblib(self.folder / "Most.PcbLib", "QFN")
        self.assertEqual(sf.beside_links(str(self.lib), LONG), [])

    def test_the_place_line_carries_the_links(self):
        pcblib(self.folder / "Parts.PcbLib", "SOT23")
        op = {"op": "place_component", "library": str(self.lib), "symbol": "IC", "designator": "U1", "x": 0, "y": 0}
        lines, error = sch_edit.encode_operations([op])
        self.assertEqual(error, "")
        self.assertEqual(lines, [f"PLACE|U1|{self.lib}|IC|0|0|0|0||1|FP|1|SOT23|{self.folder / 'Parts.PcbLib'}"])
        # a DbLib part's footprints are the row's
        lines, _ = sch_edit.encode_operations([dict(op, db_library="x.DbLib", db_table="T", db_key="K")])
        self.assertNotIn("|FP|", lines[0])
        self.assertIn("|DB|", lines[0])


if __name__ == "__main__":
    unittest.main()
