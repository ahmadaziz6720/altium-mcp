"""What GetPCBLayerStackup (AltiumScript/pcb_utils.pas) must read (no Altium needed).

The script runs only inside Altium, so these tests pin down the source: the
stack is walked top to bottom, a dielectric is one because the stack lists it
as one (not because of its type), and solder mask is part of the board's
thickness and left out of the thickness without it. The live test of the
same read is tests/test_live_layer_stackup.py.

Run from server/:  python -m unittest tests.test_pcb_stackup -v
"""
import re
import unittest
from pathlib import Path

PCB_UTILS = Path(__file__).resolve().parent.parent / "AltiumScript" / "pcb_utils.pas"


def routine(text, name):
    """One routine of a unit: its header line up to the column-0 'end;'."""
    text = text.replace("\r\n", "\n")
    match = re.search(rf"^function {name}\b.*?^end;", text, re.M | re.S)
    if match is None:
        raise AssertionError(f"{name} not found")
    return match.group(0)


class StackupSourceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = routine(PCB_UTILS.read_text(encoding="latin-1"), "GetPCBLayerStackup")

    def test_walks_the_stack_from_top_to_bottom(self):
        self.assertIn("TheLayerStack.First(eLayerClass_Physical)", self.src)
        self.assertIn("TheLayerStack.Next(eLayerClass_Physical, LayerObj)", self.src)

    def test_the_stack_decides_whether_a_dielectric_exists(self):
        # Rigid-flex stacks hold FR-4 and polyamide with type 0, eNoDielectric,
        # and a copper layer's own .Dielectric is empty on AD25
        self.assertIn("TheLayerStack.First(eLayerClass_Dielectric)", self.src)
        self.assertIn("DielectricIDs.IndexOf(IDText) >= 0", self.src)
        self.assertNotIn(".Dielectric.", self.src)

    def test_solder_mask_is_reported_and_counted(self):
        self.assertIn("'total_thickness_mils', TotalThickness)", self.src)
        self.assertIn("'thickness_without_soldermask_mils', TotalThickness - AboveTop - BelowBottom", self.src)

    def test_rigid_flex_is_marked(self):
        self.assertIn("Board.MasterLayerStack.SubstackCount", self.src)
        self.assertIn("'substack_count'", self.src)


if __name__ == "__main__":
    unittest.main()
