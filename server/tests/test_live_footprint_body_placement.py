"""Live test of get_footprint_primitives on a footprint just made with a 3D
body and saved (A64 (c), A63 (c)).

A64 (c): after create_footprints_batch with MODEL3D and SaveDoc, bodies_3d
gave the rotations and z offset null, "not in the saved library file", while
the saved file held them: Altium reports the body's model by the full path
its STEP was read from, the file's record (MODEL.NAME) by the bare file name,
and the two were compared whole. A63 (c): a text held as one special string
in quotes ('.Designator') and a rotation of 360 were dumped so, and a dump fed
back to create_footprints_batch as it read would carry them.

See tests/live_altium.py for how to run it. It works on a copy of a footprint
library of the "Harness Demo MB" example Altium installs (skipped when it is
not there), whose embedded STEP is taken out to make the body from; the
library is saved (the test reads the saved file) and closed at the end.
"""
import json
import re
import shutil
import tempfile
import unittest
import zlib
from pathlib import Path

from tests.live_altium import LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, script, tool

if LIVE:
    import main
    import pcblib_file
    import win32api

EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Harness Demo MB\Libs\PCB2.PcbLib")
MODEL = "RESC3116X06M.step"
NAME = "BODY_PLACEMENT_TEST"
# rot_x, rot_y, rot_z (degrees), z offset (mils)
PLACED = (90.0, 0.0, 270.0, 10.0)


def embedded_step(library, name, out):
    """Write the embedded model name of a saved library to out: the stream
    Library/Models/<n> of the record that names it (A63 (e): the n is the
    record's own index, and the stream a STEP, checked)."""
    root, _ = pcblib_file._open_root(library)
    # each storage held: a parent let go closes its children
    lib = root.OpenStorage("Library", None, pcblib_file._CHILD, None, 0)
    models = lib.OpenStorage("Models", None, pcblib_file._CHILD, None, 0)
    names = [m.decode("latin-1") for m in re.findall(rb"\|NAME=([^|\x00]*)", pcblib_file._read_stream(models, "Data"))]
    data = zlib.decompress(pcblib_file._read_stream(models, str(names.index(name))))
    if not data.startswith(b"ISO-10303-21"):
        raise AssertionError(f"model {name} of {library} is not a STEP")
    Path(out).write_bytes(data)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(EXAMPLE.exists(), f"Altium's example library is not at {EXAMPLE}")
class LiveFootprintBodyPlacementTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        # Altium is given the long path: the one it reports back
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="bodyplace_live_")))
        cls.lib = cls.tmp / "Bodies.PcbLib"
        shutil.copyfile(EXAMPLE, cls.lib)
        cls.step = cls.tmp / "models" / MODEL
        cls.step.parent.mkdir()
        embedded_step(cls.lib, MODEL, cls.step)
        try:
            spec = cls.tmp / "footprints.txt"
            rx, ry, rz, dz = PLACED
            spec.write_text("\n".join([
                f"FPLIB|{cls.lib}",
                f"FOOTPRINT|{NAME}|a body placed and saved",
                "PAD|1|-60|0|0|Top Layer|0|0|0|0|0|40|50|2",
                "PAD|2|60|0|0|Top Layer|0|0|0|0|0|40|50|2",
                "TEXT|0|60|40|6|360|Top Overlay|0|0|'.Designator'",
                # x|y left out (A127); the layer by Altium's name for it, as
                # get_footprint_primitives gives it ("Mechanical 13" is no
                # layer to String2Layer, and a body on none is lost at the save)
                f"MODEL3D|{cls.step}|Mechanical Layer 13|{rx}|{ry}|{rz}|{dz}",
            ]) + "\n", encoding="utf-8")
            out = tool(main.create_footprints_batch(None, str(spec)))
            if out.get("created") != 1:
                raise AssertionError(f"the footprint was not made: {json.dumps(out)[:600]}")
            before = cls.lib.stat().st_mtime_ns
            if script(f"SaveDoc('{cls.lib}');\nResultText := 'saved';").strip() != "saved":
                raise AssertionError("SaveDoc did not run")
            if cls.lib.stat().st_mtime_ns == before:
                raise AssertionError("the library's file was not written")
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        close_all_under(str(cls.tmp))
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def saved_body(self):
        """The body's record as the saved file holds it, read from the file."""
        saved = pcblib_file.body_placements(self.lib, [NAME])
        self.assertIn(NAME, saved, "the footprint is not in the saved file")
        self.assertEqual(len(saved[NAME]), 1, saved)
        return saved[NAME][0]

    def test_the_saved_file_holds_the_placement_given(self):
        body = self.saved_body()
        self.assertEqual(body["model_name"].upper(), MODEL.upper(), body)
        self.assertEqual(tuple(body[k] for k in ("rotation_x", "rotation_y", "rotation_z", "model_z_offset")),
                         PLACED, body)

    def test_bodies_3d_gives_the_saved_placement(self):
        got = tool(main.get_footprint_primitives(None, str(self.lib), NAME))
        self.assertEqual(got.get("footprint_name"), NAME, got)
        self.assertEqual(len(got["bodies_3d"]), 1, got["bodies_3d"])
        body = got["bodies_3d"][0]
        self.assertEqual(body.get("placement"), "saved library file", body)
        # x|y left out of the MODEL3D line: the model at the footprint origin
        self.assertEqual((body.get("model_x"), body.get("model_y")), (0, 0), body)
        saved = self.saved_body()
        for key in ("rotation_x", "rotation_y", "rotation_z", "model_z_offset"):
            self.assertEqual(body[key], saved[key], key)

    def test_the_designator_text_reads_as_create_footprints_batch_takes_it(self):
        got = tool(main.get_footprint_primitives(None, str(self.lib), NAME))
        texts = [p for p in got["primitives"] if p.get("type") == "text"]
        self.assertEqual(len(texts), 1, texts)
        self.assertEqual((texts[0]["text"], texts[0]["rotation"]), (".Designator", 0), texts[0])


if __name__ == "__main__":
    unittest.main()
