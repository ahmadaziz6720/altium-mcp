"""Live test of edit_schematic's delete_at removing one object per op (A68).

delete_at's description says it removes "the object located there", but it
removed every object of the kind at the point: with two no-ERC markers at one
point one op took both, and the result said 1 applied. One op now removes one
object, the first the sheet's iterator gives, and the result warns when more
of that kind remain at the point, so the caller can repeat the op.

A copy of a sheet of the SpiritLevel-SL1 example is edited, two no-ERC markers
and two junctions put at one point each by the tool, and the markers counted
from the sheet by script (never from the tool's result) before and after.
The copy is closed unsaved. See tests/live_altium.py for how to run it.
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, remove_folder,
                               script, tool)

if LIVE:
    import main
    import win32api

EXAMPLE = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\SpiritLevel-SL1")
X, Y = 123, 456   # mil, a point no example object sits on (checked in the test)


def count_at(sheet, kind, x=X, y=Y):
    """How many objects of kind (eNoERC, eJunction) sit at (x, y) mil, read through Altium."""
    out = script(f"""var
    D : ISch_Document;
    It : ISch_Iterator;
    O : ISch_GraphicalObject;
    N : Integer;
begin
D := SchServer.GetSchDocumentByPath('{sheet}');
N := 0;
It := D.SchIterator_Create;
It.AddFilter_ObjectSet(MkSet({kind}));
O := It.FirstSchObject;
while O <> nil do
begin
    if (Abs(O.Location.X - MilsToCoord({x})) <= MilsToCoord(1)) and
       (Abs(O.Location.Y - MilsToCoord({y})) <= MilsToCoord(1)) then N := N + 1;
    O := It.NextSchObject;
end;
D.SchIterator_Destroy(It);
ResultText := IntToStr(N);
end;""")
    return int(out.strip())


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless((EXAMPLE / "SL_Power.SchDoc").exists(), f"Altium's example sheet is not in {EXAMPLE}")
class LiveDeleteAtOneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="delete_at_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.sheet = tmp / "Power.SchDoc"
        shutil.copyfile(EXAMPLE / "SL_Power.SchDoc", cls.sheet)
        cls.addClassCleanup(close_all_under, str(tmp))
        out = tool(main.edit_schematic(None, str(cls.sheet), [
            {"op": "add_no_erc", "x": X, "y": Y}, {"op": "add_no_erc", "x": X, "y": Y},
            {"op": "add_junction", "x": X, "y": Y}, {"op": "add_junction", "x": X, "y": Y}]))
        if out.get("applied") != 4:
            raise AssertionError(f"the set-up did not hold: {json.dumps(out)}")
        for kind in ("eNoERC", "eJunction"):
            if count_at(cls.sheet, kind) != 2:
                raise AssertionError(f"the set-up did not hold: not two {kind} at the point")

    def test_one_op_removes_one_object(self):
        for kind, op_kind in (("eNoERC", "no_erc"), ("eJunction", "junction")):
            with self.subTest(kind=op_kind):
                out = tool(main.edit_schematic(None, str(self.sheet), [
                    {"op": "delete_at", "kind": op_kind, "x": X, "y": Y}]))
                self.assertEqual(out.get("applied"), 1, out)
                self.assertEqual(count_at(self.sheet, kind), 1,
                                 f"one delete_at {op_kind} did not leave one of the two: {json.dumps(out)}")
                warnings = out.get("warnings", [])
                self.assertTrue(any("1 more" in w and "repeat" in w for w in warnings),
                                f"no warning that one more remains at the point: {json.dumps(out)}")
                # The second op takes the last one, with no warning
                out = tool(main.edit_schematic(None, str(self.sheet), [
                    {"op": "delete_at", "kind": op_kind, "x": X, "y": Y}]))
                self.assertEqual(count_at(self.sheet, kind), 0, json.dumps(out))
                self.assertEqual(out.get("warnings", []), [], out)
                # Nothing left: refused, as before
                out = tool(main.edit_schematic(None, str(self.sheet), [
                    {"op": "delete_at", "kind": op_kind, "x": X, "y": Y}]))
                self.assertFalse(out.get("success"), out)


if __name__ == "__main__":
    unittest.main()
