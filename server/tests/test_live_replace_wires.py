"""Live test of the wires at a part edit_schematic's replace_component replaces
by one whose pin sits further out, in a running Altium Designer.

- The new pin lands on the far end of the short wire from the old one (A148):
  the net is not open, so nothing says it is. The wire, now a stub under the
  pin, is taken off the sheet where nothing else needs it (only its first
  segment, when the wire goes on), and otherwise kept and named with the
  reason. The netlist is the same either way, compiled by Altium.
- A power port, a port or a net label alone at the far end holds the net on
  the pin itself, so that stub is taken off too (A151).
- A pin that lands past the far end is still reported as open.
- details names no workspace for a part that came from a .SchLib (A149).

See tests/live_altium.py for how to run it. The symbols and the sheet are the
test's own, made in a temporary folder and closed unsaved at the end.
"""
import asyncio
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close_all_under, new_document,
                               script, tool)

if LIVE:
    import main
    import netlist_diff
    import win32api

# Pin 2's connection point is 600 mil right of the origin, 700 on the new one
SYMBOLS = """LIBRARY|{lib}
SYMBOL|OLD_PART|two pins|1
PIN|1|A|eElectricPassive|eRotate180|0|0|1|200
PIN|2|B|eElectricPassive|eRotate0|400|0|1|200
SYMBOL|NEW_PART|two pins, pin 2 further out|1
PIN|1|A|eElectricPassive|eRotate180|0|0|1|200
PIN|2|B|eElectricPassive|eRotate0|500|0|1|200
"""

# The replaced part of each case: at x 2000, so that its pin 2 goes from
# x 2600 to 2700, in a row of its own
ROW = {"U1": 1000, "U2": 1700, "U3": 2400, "U4": 3100, "U5": 3800, "U6": 4500, "U7": 5200, "U8": 5900,
       "U9": 6600, "U10": 7300, "U11": 8000, "U12": 8700, "U13": 9400}
X, OLD, NEW, FAR = 2000, 2600, 2700, 3000
# The part of each case whose pin 1 the same power port, port or label holds
PARTNER = {"U9": "R12", "U10": "R13", "U11": "R14", "U12": "R15"}


def wires(lib):
    """The operations that draw the cases."""
    ops = []

    def part(designator, x, y):
        ops.append({"op": "place_component", "library": str(lib), "symbol": "OLD_PART",
                    "designator": designator, "x": x, "y": y})

    def wire(*points):
        ops.append({"op": "add_wire", "points": [list(p) for p in points]})

    for designator, y in ROW.items():
        part(designator, X, y)
    # A stub to a wire that passes its far end, joined there by a junction
    y = ROW["U1"]
    wire((OLD, y), (NEW, y))
    wire((FAR, y + 200), (NEW, y + 200), (NEW, y - 200), (FAR, y - 200))
    ops.append({"op": "add_junction", "x": NEW, "y": y})
    part("R1", FAR + 200, y + 200)
    part("R2", FAR + 200, y - 200)
    # One wire that turns where the pin lands
    y = ROW["U2"]
    wire((OLD, y), (NEW, y), (NEW, y + 200), (FAR, y + 200))
    part("R3", FAR + 200, y + 200)
    # A stub that carries the net's label
    y = ROW["U3"]
    wire((OLD, y), (NEW, y))
    wire((NEW, y), (NEW, y + 200), (FAR, y + 200))
    ops.append({"op": "add_net_label", "x": OLD + 50, "y": y, "text": "SIG_C"})
    part("R4", FAR + 200, y + 200)
    # A wire half as long: the pin lands past its far end
    y = ROW["U4"]
    wire((OLD, y), (OLD + 50, y))
    wire((OLD + 50, y), (OLD + 50, y + 200), (FAR, y + 200))
    part("R5", FAR + 200, y + 200)
    # A stub straight to another part's pin
    y = ROW["U5"]
    wire((OLD, y), (NEW, y))
    part("R6", NEW + 200, y)
    # A second wire from the old pin, to another part
    y = ROW["U6"]
    wire((OLD, y), (NEW, y))
    wire((NEW, y), (NEW, y + 200), (FAR, y + 200))
    wire((OLD, y), (OLD, y - 200), (FAR, y - 200))
    part("R7", FAR + 200, y + 200)
    part("R8", FAR + 200, y - 200)
    # One wire with its corner at the old pin; the new one lands along it
    y = ROW["U7"]
    wire((FAR, y - 200), (OLD, y - 200), (OLD, y), (NEW + 100, y), (NEW + 100, y + 200), (FAR, y + 200))
    part("R9", FAR + 200, y + 200)
    part("R10", FAR + 200, y - 200)
    # As U2, for the undo and the saved file
    y = ROW["U8"]
    wire((OLD, y), (NEW, y), (NEW, y + 200), (FAR, y + 200))
    part("R11", FAR + 200, y + 200)
    # A stub to one object alone, a second one right on another part's pin
    for designator, partner in PARTNER.items():
        y = ROW[designator]
        wire((OLD, y), (NEW, y))
        part(partner, FAR + 700, y)
    y, pin = ROW["U9"], FAR + 500
    for x in (NEW, pin):
        ops.append({"op": "add_power_port", "x": x, "y": y, "text": "RAIL_A"})
    # Each port by its left end, and by its right one
    y = ROW["U10"]
    for x in (NEW, pin - 300):
        ops.append({"op": "add_port", "x": x, "y": y, "name": "PORT_A", "width": 300})
    y = ROW["U11"]
    for x in (NEW, pin):
        ops.append({"op": "add_net_label", "x": x, "y": y, "text": "SIG_D"})
    # A vertical port, by its upper end
    y = ROW["U12"]
    for x in (NEW, pin):
        ops.append({"op": "add_port", "x": x, "y": y - 300, "name": "PORT_B", "width": 300, "style": "top"})
    # A stub to a No ERC marker, which holds nothing
    y = ROW["U13"]
    wire((OLD, y), (NEW, y))
    ops.append({"op": "add_no_erc", "x": NEW, "y": y})
    return ops


@unittest.skipUnless(LIVE, SKIP_REASON)
class LiveReplaceWiresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        cls.tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="wires_live_")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.addClassCleanup(close_all_under, str(cls.tmp))
        cls.lib = cls.tmp / "Parts.SchLib"
        cls.project = cls.tmp / "Target.PrjPcb"
        cls.sheet = cls.tmp / "One.SchDoc"
        out = script(f"Obj1 := Client.GetDocumentByPath('{new_document('SCHLIB')}');\n"
                     f"ResultText := BoolToStr(Obj1.DoSafeChangeFileNameAndSave('{cls.lib}', 'SCHLIB'), True);")
        assert out.strip() == "True", out
        spec = cls.tmp / "symbols.txt"
        spec.write_text(SYMBOLS.format(lib=cls.lib), encoding="utf-8")
        out = tool(main.create_symbols_batch(None, str(spec)))
        assert out.get("created") == 2, out
        script(f"Obj1 := Client.GetDocumentByPath('{cls.lib}');\nObj1.SetModified(True);\n"
               "ResultText := BoolToStr(Obj1.DoFileSave(''), True);")
        close_all_under(str(cls.lib))
        assert tool(main.create_project(None, str(cls.project))).get("success")
        out = tool(main.add_project_document(None, str(cls.project), str(cls.sheet), create=True))
        assert out.get("success"), out
        out = tool(main.edit_schematic(None, str(cls.sheet), wires(cls.lib), save=True))
        assert out.get("success"), out

    def replace(self, designator, dry_run=False):
        out = tool(main.edit_schematic(None, str(self.sheet), [
            {"op": "replace_component", "designator": designator, "item": "NEW_PART",
             "library": str(self.lib), "dry_run": dry_run}]))
        self.assertTrue(out.get("success"), out)
        detail = out["details"][0]
        pin = [p for p in detail["pins"] if p["pin"] == "2"][0]
        self.assertEqual((pin["old"], pin["new"]), ([OLD, ROW[designator]], [NEW, ROW[designator]]))
        return detail

    def netlist(self, against=""):
        """The netlist saved as "start", or the changes since."""
        out = tool(main.compare_netlist(None, str(self.project), against=against, save_as="" if against else "start"))
        self.assertNotIn("error", out, out)
        return out.get("summary")

    def net_of(self, pin):
        """The net Altium compiles a pin ("R1-2") on, now."""
        source, error = asyncio.run(main._bridge_json("get_eco_source", {"project_path": str(self.project)}))
        self.assertFalse(error)
        return netlist_diff.from_source(source)[pin]

    def wires_at(self, x, y):
        """The vertices, in mil, of each wire with one at x, y."""
        out = script("var Doc : ISch_Document; It : ISch_Iterator; W : ISch_Wire; K : Integer; S : String;\nbegin\n"
                     f"Doc := SchServer.GetSchDocumentByPath('{self.sheet}');\nS := '';\n"
                     "It := Doc.SchIterator_Create;\nIt.AddFilter_ObjectSet(MkSet(eWire));\n"
                     "W := It.FirstSchObject;\nwhile W <> nil do\nbegin\n"
                     "  for K := 1 to W.VerticesCount do\n"
                     "    S := S + IntToStr(Round(CoordToMils(W.Vertex[K].X))) + ',' + "
                     "IntToStr(Round(CoordToMils(W.Vertex[K].Y))) + ' ';\n"
                     "  S := S + #13#10;\n  W := It.NextSchObject;\nend;\n"
                     "Doc.SchIterator_Destroy(It);\nResultText := S;\nend;")
        found = [[tuple(int(v) for v in p.split(",")) for p in line.split()] for line in out.splitlines()]
        return [w for w in found if (x, y) in w]

    def check_connected(self, designator, removed):
        """Replaces the part: no open net reported, none made, and the wire
        listed as removed or as kept. Returns the detail."""
        self.netlist()
        dry = self.replace(designator, dry_run=True)
        detail = self.replace(designator)
        self.assertEqual(self.netlist("start"), {}, "the replacement changed the netlist")
        y = ROW[designator]
        where, other = ("wires_removed", "wires_kept") if removed else ("wires_kept", "wires_removed")
        for d in (dry, detail):
            self.assertNotIn("warnings", d, "an open net is reported, the netlist is the same")
            self.assertNotIn("wires_not_moved", d)
            self.assertEqual([(w["pin"], w["from"], w["to"]) for w in d[where]], [("2", [OLD, y], [NEW, y])], d)
            self.assertNotIn(other, d)
        return detail

    def check_held_by_one_object(self, designator, net=None):
        """The stub to a power port, port or net label alone goes, the pin
        stays on its net, and the saved file has no dangling wire there."""
        y, partner = ROW[designator], f"{PARTNER[designator]}-1"
        self.assertEqual(self.net_of(f"{designator}-2"), self.net_of(partner), "the case is drawn wrong")
        self.check_connected(designator, removed=True)
        self.assertEqual(self.net_of(f"{designator}-2"), self.net_of(partner), "the net is open")
        if net:
            self.assertEqual(self.net_of(partner), net)
        self.assertEqual(self.wires_at(OLD, y), [], "the stub is left under the new pin")
        self.check_no_dangling_wire(y)

    def check_no_dangling_wire(self, y):
        """Saves the sheet and reads the file."""
        out = tool(main.edit_schematic(None, str(self.sheet), [
            {"op": "add_junction", "x": 500, "y": y}], save=True))
        self.assertTrue(out.get("success"), out)
        issues = tool(main.check_schematic(None, str(self.sheet)))["results"][0]["issues"]
        dangling = [i for i in issues if i["type"] == "dangling_wire"]
        self.assertEqual([i for i in dangling if str(y) in str(i)], [], "the stub is in the saved file")

    def test_the_stub_to_a_power_port_is_removed(self):
        self.check_held_by_one_object("U9", "RAIL_A")

    def test_the_stub_to_a_port_is_removed(self):
        self.check_held_by_one_object("U10")

    def test_the_stub_to_a_net_label_is_removed(self):
        self.check_held_by_one_object("U11", "SIG_D")

    def test_the_stub_to_a_ports_other_end_is_removed(self):
        self.check_held_by_one_object("U12")

    def test_a_stub_to_a_no_erc_marker_is_kept(self):
        detail = self.check_connected("U13", removed=False)
        self.assertEqual(detail["wires_kept"][0]["reason"],
                         "no other wire, pin, port, power port or net label is at its far end")
        self.assertEqual(len(self.wires_at(OLD, ROW["U13"])), 1)

    def test_the_stub_to_a_passing_wire_is_removed(self):
        self.check_connected("U1", removed=True)
        self.assertEqual(self.wires_at(OLD, ROW["U1"]), [], "the stub is left under the new pin")

    def test_a_wire_that_goes_on_loses_its_first_segment_only(self):
        self.check_connected("U2", removed=True)
        y = ROW["U2"]
        self.assertEqual(self.wires_at(OLD, y), [], "the segment is left under the new pin")
        self.assertEqual(self.wires_at(NEW, y), [[(NEW, y), (NEW, y + 200), (FAR, y + 200)]])

    def test_a_stub_with_a_label_is_kept_and_named(self):
        detail = self.check_connected("U3", removed=False)
        self.assertIn("net label", detail["wires_kept"][0]["reason"])
        self.assertEqual(len(self.wires_at(OLD, ROW["U3"])), 1)

    def test_a_pin_past_the_far_end_is_still_an_open_net(self):
        self.netlist()
        detail = self.replace("U4")
        self.assertNotEqual(self.netlist("start"), {}, "the net is not open: the case is drawn wrong")
        self.assertEqual([w["pin"] for w in detail["wires_not_moved"]], ["2"])
        self.assertIn("open until", detail["warnings"][0])

    def test_the_stub_to_a_pin_is_removed(self):
        self.check_connected("U5", removed=True)
        self.assertEqual(self.wires_at(OLD, ROW["U5"]), [], "the stub is left under the new pin")

    def test_a_stub_another_wire_leaves_from_is_kept(self):
        detail = self.check_connected("U6", removed=False)
        self.assertIn("another wire", detail["wires_kept"][0]["reason"])
        self.assertEqual(len(self.wires_at(OLD, ROW["U6"])), 2)

    def test_a_pin_that_lands_along_a_wire_is_connected(self):
        self.check_connected("U7", removed=False)
        self.assertEqual(len(self.wires_at(OLD, ROW["U7"])), 1)

    def test_one_undo_takes_it_back_and_the_saved_file_has_no_stub(self):
        y = ROW["U8"]
        whole = [[(OLD, y), (NEW, y), (NEW, y + 200), (FAR, y + 200)]]
        self.assertEqual(self.wires_at(OLD, y), whole)
        self.replace("U8")
        self.assertEqual(self.wires_at(OLD, y), [])
        script(f"Obj1 := Client.GetDocumentByPath('{self.sheet}');\nClient.ShowDocument(Obj1);\nResetParameters;\n"
               "RunProcess('Sch:Undo');\nResultText := 'done';")
        self.assertEqual(self.wires_at(OLD, y), whole, "one Undo did not bring the wire back")
        self.replace("U8")
        self.check_no_dangling_wire(y)

    def test_no_workspace_named_for_a_part_from_a_file(self):
        out = tool(main.edit_schematic(None, str(self.sheet), [
            {"op": "replace_component", "designator": "R1", "item": "NEW_PART", "library": str(self.lib),
             "dry_run": True}]))
        self.assertTrue(out.get("success"), out)
        self.assertNotIn("workspace", out["details"][0])


if __name__ == "__main__":
    unittest.main()
