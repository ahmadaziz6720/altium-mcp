"""Replies made smaller by default (A105 (a), (b), (f)). Offline: the bridge
to Altium is replaced by made-up answers."""
import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import main  # noqa: E402


def call(tool, result, *args, **kwargs):
    """tool's reply when Altium answers result."""
    async def bridge(command, params):
        return {"success": True, "result": result}

    with mock.patch.object(main.altium_bridge, "execute_command", bridge):
        return json.loads(asyncio.run(tool(None, *args, **kwargs)))


def part(designator, x, y, rotation=0, layer="Top Layer", locked=False):
    return {"designator": designator, "x": x, "y": y, "rotation": rotation, "layer": layer, "locked": locked}


def placed(placements, parts, missing=()):
    return call(main.place_components, {"placed_count": len(parts), "missing_designators": list(missing),
                                        "components": parts}, placements)["result"]


class ComponentBoxIsNotAPropertyTest(unittest.TestCase):
    """box is get_component_data's alone (A98): the tools sharing its export
    give what they gave."""

    PARTS = [{"designator": "R1", "x": 10, "y": 20, "box": [1, 2, 3, 4]}]

    def test_get_component_data_gives_it(self):
        out = call(main.get_component_data, self.PARTS, ["R1"])
        self.assertEqual(out["components"][0]["box"], [1, 2, 3, 4])

    def test_the_property_tools_do_not(self):
        self.assertEqual(call(main.get_all_component_property_names, self.PARTS), ["designator", "x", "y"])
        out = call(main.get_component_property_values, self.PARTS, "box")
        self.assertEqual((out["values"], out["board_properties"]), ([], ["designator", "x", "y"]))


class PlaceComponentsReplyTest(unittest.TestCase):
    def test_parts_placed_as_asked_are_only_counted(self):
        asked = [{"designator": f"r{i}", "x": 100.00004 * i, "y": 50, "rotation": 360, "layer": "top"}
                 for i in range(1, 91)]
        out = placed(asked, [part(f"R{i}", 100.00004 * i, 50.0001) for i in range(1, 91)])
        self.assertEqual(out, {"placed_count": 90, "missing_designators": [], "not_as_asked": []})

    def test_a_part_not_as_asked_is_listed_with_what_differs(self):
        asked = [{"designator": "R1", "x": 10, "y": 20, "rotation": 90},
                 {"designator": "NOPE", "x": 0, "y": 0},
                 {"designator": "R2", "x": 10, "y": 20, "rotation": -90},
                 {"designator": "R3", "x": 10, "y": 20, "layer": "bottom", "locked": True},
                 {"designator": "R4", "x": 10, "y": 20}]
        out = placed(asked, [part("R1", 10.002, 20, 90), part("R2", 10, 20, 0), part("R3", 10, 19),
                             part("R4", 10, 20, 45, "Bottom Layer")], missing=["NOPE"])
        self.assertEqual(out["missing_designators"], ["NOPE"])
        self.assertEqual([(p["designator"], p["differs"]) for p in out["not_as_asked"]],
                         [("R1", ["x"]), ("R2", ["rotation"]), ("R3", ["y", "layer", "locked"])])
        self.assertEqual(out["not_as_asked"][0]["x"], 10.002, "what Altium read back")
        self.assertNotIn("locked", out, "no part is locked")

    def test_rotation_is_compared_modulo_360(self):
        out = placed([{"designator": "R1", "x": 0, "y": 0, "rotation": 0},
                      {"designator": "R2", "x": 0, "y": 0, "rotation": 450}],
                     [part("R1", 0, 0, 359.9999), part("R2", 0, 0, 90)])
        self.assertEqual(out["not_as_asked"], [])

    def test_a_locked_part_is_still_named(self):
        out = placed([{"designator": "R1", "x": 0, "y": 0}, {"designator": "R2", "x": 0, "y": 0, "locked": True}],
                     [part("R1", 0, 0, locked=True), part("R2", 0, 0, locked=True)])
        self.assertEqual(out["not_as_asked"], [])
        self.assertEqual(out["locked"], ["R1"], "locked, and the call did not ask for it")

    def test_a_designator_given_twice_is_named_and_counted_once(self):
        # A165: the first entry was lost without a word
        out = placed([{"designator": "R1", "x": 10, "y": 20, "rotation": 90, "locked": True},
                      {"designator": "R2", "x": 0, "y": 0},
                      {"designator": "r1", "x": 30, "y": 40}],
                     [part("R1", 10, 20, 90, locked=True), part("R2", 0, 0), part("R1", 30, 40, 90, locked=True)])
        self.assertEqual(out.get("given_twice"), ["r1"], out)
        self.assertEqual(out["placed_count"], 2)
        self.assertEqual(out["not_as_asked"], [], "the last entry's values are the ones compared")
        self.assertNotIn("locked", out, "the first entry asked for the lock")

    def test_a_designator_given_twice_is_compared_with_its_last_entry(self):
        out = placed([{"designator": "R1", "x": 10, "y": 20}, {"designator": "R1", "x": 30, "y": 40}],
                     [part("R1", 10, 20), part("R1", 30, 41)])
        self.assertEqual([p["differs"] for p in out["not_as_asked"]], [["y"]], out)
        self.assertEqual(out["placed_count"], 1)


class NegativeRotationTest(unittest.TestCase):
    """A162: the scripts read a negative rotation as "keep", -1 by name."""

    def sent(self, tool, *args):
        params = []

        async def bridge(command, request):
            params.append(request)
            return {"success": True, "result": {}}

        with mock.patch.object(main.altium_bridge, "execute_command", bridge):
            asyncio.run(tool(None, *args))
        return params[0]

    def test_place_components(self):
        def turn(**rotation):
            entry = self.sent(main.place_components, [dict({"designator": "R1", "x": 1, "y": 2}, **rotation)])
            return float(entry["placements"][0].split("|")[3])

        self.assertEqual([turn(rotation=r) for r in (-90, 270, -450, 90, 0)], [270, 270, 270, 90, 0])
        self.assertEqual([turn(), turn(rotation=-1)], [-1, -1], "not given")

    def test_set_component_position(self):
        def turn(*rotation):
            return self.sent(main.set_component_position, "R1", 1, 2, *rotation)["rotation"]

        self.assertEqual([turn(r) for r in (-90, 270, 90)], [270, 270, 90])
        self.assertEqual([turn(), turn(-1)], [-1, -1], "not given")


class PlacementsFileTest(unittest.TestCase):
    """A111 (b): placements is the list or a JSON file that holds it. Called
    through the server, which checks the argument's type."""

    LIST = [{"designator": "R1", "x": 1, "y": 2, "rotation": 90},
            {"designator": "C\u00b51", "x": 3, "y": 4, "designator_text": {"visible": False}}]

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.sent = []

    def place(self, placements):
        async def bridge(command, params):
            self.sent.append(params["placements"])
            return {"success": True, "result": {}}

        with mock.patch.object(main.altium_bridge, "execute_command", bridge):
            out = asyncio.run(main.mcp.call_tool("place_components", {"placements": placements}))
        content = out[0] if isinstance(out, tuple) else out
        return json.loads(content[0].text)

    def file(self, text, name="p.json", encoding="utf-8"):
        path = self.folder / name
        path.write_bytes(text.encode(encoding))
        return str(path)

    def test_a_file_is_sent_as_the_list_inline_is(self):
        self.assertTrue(self.place(self.LIST)["success"])
        for encoding in ("utf-8", "utf-8-sig", "utf-16"):
            out = self.place(self.file(json.dumps(self.LIST, ensure_ascii=False), encoding=encoding))
            self.assertTrue(out["success"], out)
        self.assertEqual(self.sent, [self.sent[0]] * 4)
        self.assertEqual(len(self.sent[0]), 2)

    def test_a_file_that_does_not_hold_a_list_places_nothing(self):
        for path, said in ((str(self.folder / "none.json"), "could not read"),
                           (self.file("[{", "bad.json"), "could not read"),
                           (self.file('{"placements": []}', "object.json"), "must hold a JSON list"),
                           ("p.json", "must be a full path")):
            out = self.place(path)
            self.assertFalse(out["success"], out)
            self.assertIn(said, out["error"])
        self.assertEqual(self.sent, [])


class ComponentPinsReplyTest(unittest.TestCase):
    def pins(self, *pins):
        out = call(main.get_component_pins, [{"designator": "U1", "rotation": 90, "layer": "Top Layer",
                                              "pins": list(pins)}], ["U1"])
        return out[0]

    def pin(self, name, **more):
        return dict({"name": name, "net": "", "x": 1, "y": 2, "rotation": 0, "layer": "Top Layer",
                     "width": 10, "height": 60, "shape": "Rectangular"}, **more)

    def test_a_pad_field_alike_on_every_pin_is_given_once(self):
        out = self.pins(self.pin("1"), self.pin("2", rotation=90), self.pin("3"))
        self.assertEqual(out.get("every_pin"),
                         {"rotation": 0, "layer": "Top Layer", "width": 10, "height": 60, "shape": "Rectangular"},
                         out)
        self.assertEqual(out["pins"][1], {"name": "2", "net": "", "x": 1, "y": 2, "rotation": 90}, "its own")
        self.assertEqual((out["rotation"], out["layer"]), (90, "Top Layer"), "the part's own")

    def test_the_value_most_pins_have_is_given_once(self):
        # A166: two pads of another size kept three fields on every pin
        fiducial = {"width": 40, "height": 40, "shape": "Round"}
        out = self.pins(self.pin("1"), self.pin("2"), self.pin("3"),
                        self.pin("F1", **fiducial), self.pin("F2", **fiducial))
        self.assertEqual(out.get("every_pin"), {"rotation": 0, "layer": "Top Layer", "width": 10,
                                                "height": 60, "shape": "Rectangular"}, out)
        self.assertEqual(out["pins"][0], {"name": "1", "net": "", "x": 1, "y": 2})
        self.assertEqual(out["pins"][3], dict({"name": "F1", "net": "", "x": 1, "y": 2}, **fiducial))

    def test_a_field_half_the_pins_have_stays_on_each(self):
        out = self.pins(self.pin("1"), self.pin("2"), self.pin("3", rotation=90), self.pin("4", rotation=90))
        self.assertNotIn("rotation", out["every_pin"])
        self.assertEqual([p["rotation"] for p in out["pins"]], [0, 0, 90, 90])

    def test_a_field_a_pin_lacks_is_not_given_for_all(self):
        # It would read as that pin's own
        bare = self.pin("3")
        del bare["shape"]
        out = self.pins(self.pin("1"), self.pin("2"), bare)
        self.assertNotIn("shape", out["every_pin"])
        self.assertEqual([p.get("shape") for p in out["pins"]], ["Rectangular", "Rectangular", None])

    def test_one_pin_and_no_pin_are_left_as_they_are(self):
        self.assertEqual(self.pins(self.pin("1"))["pins"], [self.pin("1")])
        self.assertEqual(self.pins(), {"designator": "U1", "rotation": 90, "layer": "Top Layer", "pins": []})


def unrouted(net_counts):
    """The bridge's lines for this many connections of each net."""
    return "\n".join(f"C|{net}|0|0|{(i + 1) * 10000}|0|Top Layer|Top Layer"
                     for net, count in net_counts.items() for i in range(count))


class UnroutedReplyTest(unittest.TestCase):
    def test_by_net_is_the_ten_nets_with_most_connections(self):
        nets = {f"N{i}": i for i in range(1, 26)}
        out = call(main.get_unrouted_connections, unrouted(nets), max_connections=5)
        self.assertEqual(out["by_net"], {f"N{i}": i for i in range(25, 15, -1)})
        self.assertEqual(out["net_count"], 25)
        self.assertIn("first 10 of 25 nets", out["by_net_note"])
        self.assertEqual(out["connection_count"], sum(nets.values()))
        self.assertEqual(len(out["connections"]), 5)

    def test_ten_nets_are_all_of_them(self):
        nets = {f"N{i}": 1 for i in range(10)}
        out = call(main.get_unrouted_connections, unrouted(nets))
        self.assertEqual(out["by_net"], nets)
        self.assertEqual(out["net_count"], 10)
        self.assertNotIn("by_net_note", out)


if __name__ == "__main__":
    unittest.main()
