"""Live test of create_footprints_batch given a layer name Altium does not
know (A128).

String2Layer gives 0, no layer, for a name it does not know. The batch put
the line's object on that layer: a 3D body on no layer was counted in
models_added with no problem and was gone from the saved file, the call
reporting success. Since upstream 0.8.1 the name the editor shows for a
mechanical layer ("Mechanical 13" for "Mechanical Layer 13") and one the
library gave a layer are looked up too, and are good names. A line with any
other name is refused, named in problems, and nothing is made for it; the
other lines are made as before.

Altium also gives a model for a file that is not one. Since upstream 0.8.3
such a file is left out and named in problems; the bodies made give no x|y,
which are optional.

See tests/live_altium.py for how to run it. It works on a copy of a footprint
library of the "Harness Demo MB" example Altium installs (skipped when it is
not there), whose embedded STEP is taken out to make the bodies from; the
library is saved (the test reads the saved file) and closed at the end.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, remove_folder, script, tool
from tests.test_live_footprint_body_placement import EXAMPLE, MODEL, embedded_step

if LIVE:
    import main
    import pcblib_file
    import win32api

NAME = "LAYER_NAME_TEST"
# The lines of the footprint, after FPLIB (line 1) and FOOTPRINT (line 2):
# (kind, the record after the kind, the layer name it gives or None when the
# name is good). Each bad name is one String2Layer gives 0 for (probed)
# and no mechanical layer has.
LINES = [
    ("PAD", "1|-60|0|0|Top Layer|0|0|0|0|0|40|50|2", None),
    ("PAD", "2|60|0|0|Top Layr|0|0|0|0|0|40|50|2", "Top Layr"),
    ("TRACK", "-100|-50|100|-50|5|Top Overlay", None),
    ("TRACK", "-100|50|100|50|5|TopOverlay", "TopOverlay"),
    ("ARC", "0|0|80|0|360|5|Top Overlay2", "Top Overlay2"),
    ("FILL", "-10|-10|10|10|0|Top Pastee", "Top Pastee"),
    ("VIA", "0|100|30|15|Top Layer|Bottom Layr", "Bottom Layr"),
    ("REGION", "Mechanical 15|0|-20|-20|20|-20|20|20", None),
    ("TEXT", "0|60|40|6|0|Top Silk|0|0|.Designator", "Top Silk"),
    ("MODEL3D", "{step}|Mechanical Layer 13|0|0|0|0", None),
    ("MODEL3D", "{step}|Mechanical 13|0|0|0|0", None),
    ("MODEL3D", "{step}|No Layer|0|0|0|0", "No Layer"),
]
FIRST = 3  # the line number of LINES[0] in the spec file


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(EXAMPLE.exists(), f"Altium's example library is not at {EXAMPLE}")
class LiveFootprintLayerNamesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        # Altium is given the long path: the one it reports back
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="layernames_live_")))
        cls.lib = cls.tmp / "Layers.PcbLib"
        shutil.copyfile(EXAMPLE, cls.lib)
        step = cls.tmp / "models" / MODEL
        step.parent.mkdir()
        embedded_step(cls.lib, MODEL, step)
        try:
            junk = cls.tmp / "models" / "junk.step"
            junk.write_text("not a STEP file", encoding="ascii")
            spec = cls.tmp / "footprints.txt"
            spec.write_text("\n".join(
                [f"FPLIB|{cls.lib}", f"FOOTPRINT|{NAME}|layer names"]
                + [f"{kind}|{rest.format(step=step)}" for kind, rest, _ in LINES]
                + [f"MODEL3D|{junk}|Mechanical 13|0|0|0|10"]) + "\n",
                encoding="utf-8")
            cls.out = tool(main.create_footprints_batch(None, str(spec)))
            if cls.out.get("created") != 1:
                raise AssertionError(f"the footprint was not made: {json.dumps(cls.out)[:600]}")
            before = cls.lib.stat().st_mtime_ns
            if script(f"SaveDoc('{cls.lib}');\nResultText := 'saved';").strip() != "saved":
                raise AssertionError("SaveDoc did not run")
            if cls.lib.stat().st_mtime_ns == before:
                raise AssertionError("the library's file was not written")
            cls.held = cls.footprint_objects()
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        remove_folder(cls.tmp)

    @classmethod
    def footprint_objects(cls):
        """What the footprint holds in Altium after the save, read by script:
        (kind, layer number) per object, a via by its low and high layers."""
        out = script(
            "var\n  Lib : IPCB_Library;\n  Comp : IPCB_LibComponent;\n  It : IPCB_GroupIterator;\n"
            "  P : IPCB_Primitive;\n  C : Integer;\n  S, K : String;\nbegin\n"
            "S := '';\nLib := PCBServer.GetCurrentPCBLibrary;\n"
            "for C := 0 to Lib.ComponentCount - 1 do\n"
            f"  if Lib.GetComponent(C).Name = '{NAME}' then Comp := Lib.GetComponent(C);\n"
            "It := Comp.GroupIterator_Create;\nP := It.FirstPCBObject;\n"
            "while P <> nil do\nbegin\n"
            "  K := IntToStr(P.ObjectId);\n"
            "  if P.ObjectId = ePadObject then K := 'PAD'\n"
            "  else if P.ObjectId = eTrackObject then K := 'TRACK'\n"
            "  else if P.ObjectId = eArcObject then K := 'ARC'\n"
            "  else if P.ObjectId = eFillObject then K := 'FILL'\n"
            "  else if P.ObjectId = eViaObject then K := 'VIA'\n"
            "  else if P.ObjectId = eRegionObject then K := 'REGION'\n"
            "  else if P.ObjectId = eTextObject then K := 'TEXT'\n"
            "  else if P.ObjectId = eComponentBodyObject then K := 'MODEL3D';\n"
            "  if P.ObjectId = eViaObject then\n"
            "    S := S + K + '|' + IntToStr(P.LowLayer) + '|' + IntToStr(P.HighLayer) + #13#10\n"
            "  else\n"
            "    S := S + K + '|' + IntToStr(P.Layer) + #13#10;\n"
            "  P := It.NextPCBObject;\nend;\n"
            "Comp.GroupIterator_Destroy(It);\nResultText := S;\nend;")
        return [line.split("|") for line in out.splitlines() if line.strip()]

    def test_nothing_is_on_no_layer(self):
        self.assertEqual([o for o in self.held if "0" in o[1:]], [], self.held)

    def test_the_good_lines_are_made_and_only_they(self):
        made = sorted(o[0] for o in self.held)
        self.assertEqual(made, sorted(kind for kind, _, bad in LINES if bad is None), self.held)

    def test_the_saved_file_holds_the_bodies_counted(self):
        saved = pcblib_file.body_placements(self.lib, [NAME]).get(NAME, [])
        self.assertEqual(len(saved), 2, saved)
        self.assertEqual(self.out.get("models_added"), len(saved), self.out)

    def test_a_file_with_no_shape_is_named_in_problems(self):
        problems = self.out.get("problems", [])
        self.assertEqual(sum("no 3D shape in" in p and "junk.step" in p for p in problems), 1, problems)

    def test_each_bad_line_is_named_in_problems(self):
        problems = [p for p in self.out.get("problems", []) if "junk.step" not in p]
        for n, (kind, _, bad) in enumerate(LINES, FIRST):
            if bad is None:
                continue
            with self.subTest(line=n, kind=kind):
                self.assertTrue([p for p in problems if f"line {n}:" in p and f'"{bad}"' in p and kind in p],
                                problems)
        self.assertEqual(len(problems), sum(1 for *_, bad in LINES if bad), problems)


if __name__ == "__main__":
    unittest.main()
