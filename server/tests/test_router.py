"""Unit tests for router (pure Python, no Altium needed).

Run from server/:  python -m unittest tests.test_router -v
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import router  # noqa: E402

TOP, BOT = "Top Layer", "Bottom Layer"


def board(area=(0, 0, 200, 100), layers=(TOP,), nets=("A",)):
    return router.Board(list(area), 2.5, list(layers), 6, 6, 24, set(nets))


def segments(legs):
    return [(l, a, b) for l, pts in legs for a, b in zip(pts, pts[1:])]


def angle_ok(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return dx == 0 or dy == 0 or abs(abs(dx) - abs(dy)) < 1e-6


class ShapeTest(unittest.TestCase):
    def test_distances(self):
        seg = router.Shape("seg", "A", [TOP], ax=0, ay=0, bx=10, by=0, hw=3)
        self.assertAlmostEqual(seg.dist(5, 10), 7)
        rect = router.Shape("rect", "A", [TOP], cx=0, cy=0, hx=5, hy=2, cos=1, sin=0)
        self.assertAlmostEqual(rect.dist(8, 0), 3)
        self.assertEqual(rect.dist(1, 1), 0)
        rot = router.Shape("rect", "A", [TOP], cx=0, cy=0, hx=5, hy=2, cos=0, sin=1)   # turned 90 degrees
        self.assertAlmostEqual(rot.dist(0, 8), 3)
        poly = router.Shape("poly", "A", [TOP], pts=[(0, 0), (10, 0), (10, 10), (0, 10)])
        self.assertEqual(poly.dist(5, 5), 0)
        self.assertAlmostEqual(poly.dist(15, 5), 5)

    def test_shapes_from_layout(self):
        lay = {"pads": [{"designator": "U1", "pad": "1", "x": 10, "y": 10, "layer": "Multi Layer", "shape": "round",
                         "size": [60, 60], "rotation": 0, "hole": 35, "net": "GND"}],
               "vias": [{"net": "A", "x": 50, "y": 50, "diameter": 24, "hole": 12}],
               "arcs": [{"net": "B", "layer": TOP, "width": 6, "center": [0, 0], "radius": 20,
                         "start_angle": 0, "end_angle": 90}]}
        shapes = router.shapes_from_layout(lay, [TOP, BOT])
        self.assertEqual(shapes[0].layers, [TOP, BOT])   # a through-hole pad blocks every layer
        self.assertTrue(shapes[0].g.get("pad"))
        self.assertEqual([s.kind for s in shapes].count("seg"), len(shapes) - 2)


class RouteTest(unittest.TestCase):
    def test_straight(self):
        b = board()
        legs, vias = router.route_one(b, "A", (10, 50), (190, 50), [TOP], [TOP])
        self.assertEqual(vias, [])
        self.assertEqual(legs, [(TOP, [(10.0, 50.0), (190.0, 50.0)])])

    def test_goes_round_another_net_and_keeps_clearance(self):
        b = board(nets=("A", "B"))
        wall = router.Shape("seg", "B", [TOP], ax=100, ay=20, bx=100, by=100, hw=3)
        b.add(wall)
        legs, _ = router.route_one(b, "A", (20, 60), (180, 60), [TOP], [TOP])
        for _, a, c in segments(legs):
            self.assertTrue(angle_ok(a, c), (a, c))
            # every point of the centre line keeps clearance + half width from the wall
            for t in range(11):
                p = (a[0] + (c[0] - a[0]) * t / 10, a[1] + (c[1] - a[1]) * t / 10)
                self.assertGreaterEqual(wall.dist(*p), 6 + 3 - 1e-6)

    def test_own_net_copper_is_no_obstacle(self):
        b = board(nets=("A",))
        b.add(router.Shape("seg", "A", [TOP], ax=100, ay=0, bx=100, by=100, hw=3))
        legs, _ = router.route_one(b, "A", (10, 50), (190, 50), [TOP], [TOP])
        self.assertEqual(len(segments(legs)), 1)

    def test_changes_layer_through_a_via(self):
        b = board(layers=(TOP, BOT), nets=("A", "B"))
        b.add(router.Shape("seg", "B", [TOP], ax=100, ay=0, bx=100, by=100, hw=3))
        legs, vias = router.route_one(b, "A", (20, 50), (180, 50), [TOP], [TOP])
        self.assertEqual(len(vias), 2)
        self.assertEqual([l for l, _ in legs], [TOP, BOT, TOP])

    def test_walled_in_fails(self):
        b = board(nets=("A", "B"))
        b.add(router.Shape("seg", "B", [TOP], ax=100, ay=-10, bx=100, by=110, hw=3))
        self.assertIsNone(router.route_one(b, "A", (20, 50), (180, 50), [TOP], [TOP]))

    def test_grid_size_is_limited(self):
        with self.assertRaises(router.RouteError):
            router.Board([0, 0, 10000, 10000], 2.5, [TOP], 6, 6, 24, {"A"})


class EndsTest(unittest.TestCase):
    """A route starts and ends at the exact pad centres, which lie off the
    grid, with no short stub where the grid's run meets the centre (A89)."""

    def check(self, start, end, nets=("A",), shapes=()):
        b = board(area=(0, 0, 300, 200), nets=nets)
        for s in shapes:
            b.add(s)
        legs, _ = router.route_one(b, "A", start, end, [TOP], [TOP])
        segs = segments(legs)
        self.assertEqual(segs[0][1], start)
        self.assertEqual(segs[-1][2], end)
        for _, a, c in segs:
            # exact in Altium's units (10000 per mil), as place_copper gets them
            ia = [round(v * 10000) for v in a]
            ic = [round(v * 10000) for v in c]
            dx, dy = ic[0] - ia[0], ic[1] - ia[1]
            self.assertTrue(dx == 0 or dy == 0 or abs(dx) == abs(dy), f"off 45 degrees: {a} {c}")
            self.assertGreaterEqual(math.hypot(c[0] - a[0], c[1] - a[1]), 2.5 - 1e-6,
                                    f"a stub shorter than the grid: {a} {c} in {segs}")
        return segs

    def test_diagonal_start_has_no_stub(self):
        self.check((10.3, 50.7), (190.9, 120.2))

    def test_straight_start_has_no_stub(self):
        self.check((10.3, 50.7), (190.9, 50.7))

    def test_around_an_obstacle_keeps_clearance(self):
        wall = router.Shape("seg", "B", [TOP], ax=100, ay=0, bx=100, by=140, hw=3)
        segs = self.check((11.1, 60.4), (231.7, 61.9), nets=("A", "B"), shapes=[wall])
        for _, a, c in segs:
            for t in range(41):
                p = (a[0] + (c[0] - a[0]) * t / 40, a[1] + (c[1] - a[1]) * t / 40)
                self.assertGreaterEqual(wall.dist(*p), 6 + 3 - 1e-6)


    def test_a_leg_to_a_via_steps_onto_its_line_under_the_via(self):
        b = board(area=(0, 0, 300, 200), layers=(TOP, BOT), nets=("A",))
        start, end = (40.3, 60.7), (200.9, 140.2)
        for (x, y), layer in ((start, TOP), (end, BOT)):
            b.add(router.Shape("rect", "A", [layer], cx=x, cy=y, hx=15, hy=15, cos=1, sin=0, pad=True))
        legs, vias = router.route_one(b, "A", start, end, [TOP], [BOT])
        self.assertEqual(len(vias), 1)
        segs = segments(legs)
        self.assertEqual((segs[0][1], segs[-1][2]), (start, end))
        for _, a, c in segs:
            ia, ic = [round(v * 10000) for v in a], [round(v * 10000) for v in c]
            dx, dy = ic[0] - ia[0], ic[1] - ia[1]
            self.assertTrue(dx == 0 or dy == 0 or abs(dx) == abs(dy), f"off 45 degrees: {a} {c}")
        for _, a, c in (segs[0], segs[-1]):
            self.assertGreaterEqual(math.hypot(c[0] - a[0], c[1] - a[1]), 2.5 - 1e-6, f"a stub at a pad: {segs}")
        v = vias[0]
        for x, y in (start, end):   # the via is off both pads
            self.assertTrue(abs(v[0] - x) > 15 + 12 or abs(v[1] - y) > 15 + 12, (v, x, y))


class RouteConnectionsTest(unittest.TestCase):
    """route_connections on a synthetic board, its reads of Altium faked (A89)."""

    def run_tool(self, pads, tracks, conns, **kwargs):
        import asyncio
        import json
        from unittest import mock
        import main

        async def unrouted(ctx, **kw):
            return json.dumps({"success": True, "connection_count": len(conns), "inside_count": len(conns),
                               "connections": conns})

        async def layout(ctx, **kw):
            return json.dumps({"success": True, "pads": pads, "tracks": tracks, "arcs": [], "vias": [],
                               "fills": [], "regions": []})

        async def rules(nets, layer, board_path):
            return {}

        with mock.patch.object(main, "get_unrouted_connections", unrouted), \
                mock.patch.object(main, "get_layout", layout), mock.patch.object(main, "_net_rules", rules):
            return json.loads(asyncio.run(main.route_connections(None, nets=["A"], dry_run=True, **kwargs)))

    def pad(self, x, y, net="A", layer=TOP, size=(40, 40)):
        return {"designator": "R1", "pad": "1", "x": x, "y": y, "layer": layer, "shape": "rectangular",
                "size": list(size), "rotation": 0, "hole": 0, "net": net}

    def conn(self, a, b):
        return {"net": "A", "from": [a["x"], a["y"]], "to": [b["x"], b["y"]], "from_pad": "R1-1", "to_pad": "R2-1",
                "from_layer": a["layer"], "to_layer": b["layer"], "inside": True,
                "length": math.hypot(a["x"] - b["x"], a["y"] - b["y"])}

    def test_routes_only_on_the_layers_given(self):
        # Net B's wall cuts Top Layer between the pads; the board has a
        # Bottom Layer (B's track there), which the call was not given
        a, b = self.pad(100.3, 100.7), self.pad(300.9, 100.7)
        tracks = [{"net": "B", "layer": TOP, "width": 6, "start": [200, -100], "end": [200, 300]},
                  {"net": "B", "layer": BOT, "width": 6, "start": [0, 230], "end": [400, 230]}]
        out = self.run_tool([a, b], tracks, [self.conn(a, b)], layers=[TOP], width_mils=8)
        self.assertEqual({t["layer"] for t in out["track_list"]} - {TOP}, set(),
                         f"tracks off the layers given: {out}")
        self.assertEqual(out["via_list"], [], f"vias with one layer given: {out}")
        self.assertEqual(out["routed"], 0, out)
        self.assertEqual([f["net"] for f in out["failed"]], ["A"], out)

    def test_no_via_inside_a_pad(self):
        # Net B's wall cuts Top Layer between the two pads: the route goes
        # down to Bottom Layer and up again, its vias beside the pads
        a, b = self.pad(100.3, 100.7), self.pad(300.9, 100.7)
        tracks = [{"net": "B", "layer": TOP, "width": 6, "start": [200, -100], "end": [200, 300]}]
        out = self.run_tool([a, b], tracks, [self.conn(a, b)], layers=[TOP, BOT], width_mils=8)
        self.assertEqual(out["routed"], 1, out)
        self.assertEqual(len(out["via_list"]), 2, out)
        for v in out["via_list"]:
            for p in (a, b):
                pad = router.Shape("rect", "A", [TOP], cx=p["x"], cy=p["y"], hx=20, hy=20, cos=1, sin=0)
                self.assertGreater(pad.dist(v["x"], v["y"]), v["diameter"] / 2, f"a via on a pad: {v}, {out}")

    def test_tracks_end_at_the_pad_centres_with_no_stub(self):
        a, b = self.pad(100.3, 100.7), self.pad(300.9, 170.2)
        out = self.run_tool([a, b], [], [self.conn(a, b)], layers=[TOP], width_mils=8)
        segs = out["track_list"]
        self.assertTrue(segs, out)
        ends = [tuple(s["start"]) for s in segs] + [tuple(s["end"]) for s in segs]
        self.assertIn((100.3, 100.7), ends)
        self.assertIn((300.9, 170.2), ends)
        for s in segs:
            length = math.hypot(s["end"][0] - s["start"][0], s["end"][1] - s["start"][1])
            self.assertGreaterEqual(length, 2.5 - 1e-6, f"a stub: {s} in {segs}")


class FanoutTest(unittest.TestCase):
    def test_via_goes_outward(self):
        b = board(area=(0, 0, 300, 300), layers=(TOP, BOT), nets=("GND",))
        pad = {"x": 150, "y": 150, "size": [10, 30], "net": "GND"}
        (vx, vy), legs = router.fanout_site(b, pad, "GND", 8, 24, 80, (100, 150), [TOP])
        self.assertGreater(vx, 150)
        self.assertAlmostEqual(vy, 150)
        self.assertEqual(legs, [(TOP, [(150, 150), (vx, vy)])])

    def test_large_pad_gets_its_via_inside(self):
        b = board(area=(0, 0, 300, 300), layers=(TOP, BOT), nets=("GND",))
        pad = {"x": 150, "y": 150, "size": [100, 100], "net": "GND"}
        (vx, vy), legs = router.fanout_site(b, pad, "GND", 8, 24, 80, (150, 150), [TOP])
        self.assertEqual(((vx, vy), legs), ((150, 150), []))

    def test_blocked_on_every_side(self):
        b = board(area=(0, 0, 300, 300), layers=(TOP, BOT), nets=("GND", "X"))
        b.add(router.Shape("circle", "X", [TOP, BOT], cx=150, cy=150, r=200))
        pad = {"x": 150, "y": 150, "size": [10, 10], "net": "GND"}
        self.assertIsNone(router.fanout_site(b, pad, "GND", 8, 24, 80, (100, 150), [TOP]))


if __name__ == "__main__":
    unittest.main()
