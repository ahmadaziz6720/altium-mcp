"""Replies made smaller by default (A105 (a), (b), (f)). Offline: the bridge
to Altium is replaced by made-up answers."""
import asyncio
import json
import os
import sys
import unittest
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
                         {"layer": "Top Layer", "width": 10, "height": 60, "shape": "Rectangular"}, out)
        self.assertEqual(out["pins"][1], {"name": "2", "net": "", "x": 1, "y": 2, "rotation": 90})
        self.assertEqual((out["rotation"], out["layer"]), (90, "Top Layer"), "the part's own")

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
