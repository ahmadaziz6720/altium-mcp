"""Unit tests for project_components (pure Python, no Altium needed).

Run from server/:  python -m unittest tests.test_project_components -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from project_components import compact_json, select  # noqa: E402


def comp(designator, sheet="Main.SchDoc", parameters=None, comment=None):
    # A comment of its own unless one is given, so that no two are alike
    c = {"designator": designator, "comment": comment or designator, "footprint": "0402", "library_reference": "RES", "sheet": sheet}
    if parameters is not None:
        c["parameters"] = parameters
    return c


DATA = {
    "project_path": "x.PrjPcb",
    "component_count": 5,
    "components": [comp("R1"), comp("R2", "Power.SchDoc"), comp("R10"), comp("C1", "Power.SchDoc"), comp("U1")],
}


class SelectTest(unittest.TestCase):
    def names(self, reply):
        return [d for c in reply["components"] for d in c["designators"]]

    def test_everything_when_it_fits(self):
        r = select(DATA)
        self.assertEqual(self.names(r), ["R1", "R2", "R10", "C1", "U1"])
        self.assertEqual((r["component_count"], r["matched"], r["returned"], r["next_offset"]), (5, 5, 5, None))
        self.assertEqual(r["project_path"], "x.PrjPcb")

    def test_designators_take_wildcards_and_ignore_case(self):
        self.assertEqual(self.names(select(DATA, designators=["r*", "U1"])), ["R1", "R2", "R10", "U1"])
        self.assertEqual(self.names(select(DATA, designators=["R?"])), ["R1", "R2"])

    def test_sheet(self):
        r = select(DATA, sheet="power.schdoc")
        self.assertEqual(self.names(r), ["R2", "C1"])
        self.assertEqual((r["component_count"], r["matched"]), (5, 2))

    def test_limit_and_offset(self):
        r = select(DATA, limit=2)
        self.assertEqual((self.names(r), r["next_offset"]), (["R1", "R2"], 2))
        r = select(DATA, offset=r["next_offset"], limit=2)
        self.assertEqual((self.names(r), r["next_offset"]), (["R10", "C1"], 4))
        r = select(DATA, offset=r["next_offset"], limit=2)
        self.assertEqual((self.names(r), r["next_offset"]), (["U1"], None))

    def test_offset_past_the_end(self):
        r = select(DATA, offset=50)
        self.assertEqual((r["returned"], r["next_offset"], r["matched"]), (0, None, 5))

    def test_size_cap_visits_every_component_once(self):
        data = {"components": [comp(f"R{i}") for i in range(500)]}
        seen, offset, pages = [], 0, 0
        while offset is not None:
            r = select(data, offset=offset, max_chars=4000)
            self.assertLessEqual(len(compact_json(r["components"])), 4000)
            seen += self.names(r)
            offset = r["next_offset"]
            pages += 1
        self.assertEqual(seen, [f"R{i}" for i in range(500)])
        self.assertGreater(pages, 5)

    def test_a_component_larger_than_the_cap_still_comes_back(self):
        big = comp("U1", parameters=[{"name": "Note", "value": "x" * 500}])
        r = select({"components": [big, comp("R1")]}, max_chars=100)
        self.assertEqual((self.names(r), r["next_offset"]), (["U1"], 1))

    def test_parts_alike_are_one_entry_and_each_part_comes_once(self):
        # Three values on two sheets, interleaved
        parts = [comp(f"R{i}", ("Main.SchDoc", "Power.SchDoc")[i % 2], comment=("1k", "10k", "1M")[i % 3])
                 for i in range(60)]
        data = {"component_count": 60, "components": parts}
        r = select(data)
        self.assertEqual((r["returned"], r["matched"], r["component_count"], r["next_offset"]), (6, 60, 60, None))
        self.assertEqual(r["components"][0]["designators"], [f"R{i}" for i in range(0, 60, 6)])
        self.assertNotIn("designator", r["components"][0])
        seen, offset = [], 0
        while offset is not None:
            r = select(data, offset=offset, limit=4)
            self.assertEqual(r["matched"], 60)
            seen += self.names(r)
            offset = r["next_offset"]
        self.assertEqual(sorted(seen), sorted(p["designator"] for p in parts))

    def test_a_part_alone_has_a_list_of_one(self):
        self.assertEqual(select(DATA, designators=["U1"])["components"][0]["designators"], ["U1"])

    def test_filters_go_before_the_grouping(self):
        data = {"components": [comp("R1", comment="1k"), comp("R2", comment="1k"), comp("R3", comment="1k")]}
        r = select(data, designators=["R1", "R3"])
        self.assertEqual((self.names(r), r["returned"], r["matched"]), (["R1", "R3"], 1, 2))

    def test_parts_are_alike_in_the_parameters_returned(self):
        def part(name, mpn, note, turned=False):
            parameters = [{"name": "MPN", "value": mpn}, {"name": "Note", "value": note}]
            return comp(name, comment="1k", parameters=parameters[::-1] if turned else parameters)

        def entries(reply):
            return [c["designators"] for c in reply["components"]]

        data = {"components": [part("R1", "A", "x"), part("R2", "A", "y"), part("R3", "B", "x"),
                               part("R4", "A", "x", turned=True)]}
        self.assertEqual(entries(select(data)), [["R1", "R4"], ["R2"], ["R3"]])
        self.assertEqual(entries(select(data, parameter_names=["MPN"])), [["R1", "R2", "R4"], ["R3"]])

    def test_an_entry_too_long_by_its_designators_comes_whole(self):
        data = {"components": [comp(f"R{i}", comment="1k") for i in range(100)] + [comp("U1")]}
        r = select(data, max_chars=100)
        self.assertEqual((len(r["components"][0]["designators"]), r["returned"], r["next_offset"]), (100, 1, 1))

    def test_parameter_names_keep_only_those(self):
        data = {"components": [comp("R1", parameters=[{"name": "MPN", "value": "A"}, {"name": "Comment", "value": "B"}])]}
        r = select(data, parameter_names=["mpn"])
        self.assertEqual(r["components"][0]["parameters"], [{"name": "MPN", "value": "A"}])
        self.assertEqual(len(data["components"][0]["parameters"]), 2)

    def test_a_parameter_no_matched_part_has_is_named(self):
        def part(name, sheet="Main.SchDoc", **parameters):
            return comp(name, sheet, parameters=[{"name": k, "value": v} for k, v in parameters.items()])

        data = {"components": [part("R1", MPN="A"), part("R2", MPN="", Maker="M"), part("C1", "Power.SchDoc", Volt="5")]}
        # In any case, as asked, once; one that some parts have, or have empty, is not named
        r = select(data, parameter_names=["mpn", "Manufactuer", "MAKER", "MANUFACTUER", "Tol"])
        self.assertEqual(r["missing_parameters"], ["Manufactuer", "Tol"])
        # Over the matched parts of every page, not of this one
        r = select(data, parameter_names=["Volt", "Tol"], limit=1)
        self.assertEqual((r["returned"], r["next_offset"], r["missing_parameters"]), (1, 1, ["Tol"]))
        r = select(data, parameter_names=["Volt", "Tol"], offset=1, limit=1)
        self.assertEqual(r["missing_parameters"], ["Tol"])
        # The parts the filters leave alone count
        self.assertEqual(select(data, sheet="Main*", parameter_names=["Volt"])["missing_parameters"], ["Volt"])

    def test_no_missing_parameters_field_without_one(self):
        data = {"components": [comp("R1", parameters=[{"name": "MPN", "value": "A"}]), comp("R2", parameters=[])]}
        self.assertNotIn("missing_parameters", select(data, parameter_names=["mpn"]))
        self.assertNotIn("missing_parameters", select(data))
        # No part matched: the name was looked for in none
        self.assertNotIn("missing_parameters", select(data, designators=["X*"], parameter_names=["Tol"]))


if __name__ == "__main__":
    unittest.main()
