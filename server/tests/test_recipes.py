"""Offline tests of docs/recipes.md: run_altium_script's description names it
by a path that exists, each script passes the sandbox's checks and raises none
of its warnings, and each is the script its proof ran in Altium, unless its
section says "Proved by: not run yet" (the scenario test runs those), or names
the scenario test of the build that ran it (CHECKED), or a live test that reads
the script out of the file and runs it (FROM_FILE). No
Altium is touched: the live helpers are only asked for their script text, with
the call that would run it replaced.

Run from server/:  python -m unittest tests.test_recipes -v
"""
import asyncio
import os
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import main  # noqa: E402
import sandbox  # noqa: E402
from tests import (test_live_compile_refresh, test_live_pcblib_from_board,  # noqa: E402
                   test_live_symbol_footprint)

RECIPES = Path(main.__file__).resolve().parent.parent / "docs" / "recipes.md"
TEMPLATE = (Path(main.__file__).parent / "SandboxScript" / "Sandbox.pas").read_text(encoding="utf-8")
# <...>, not {...}: braces are a comment in Pascal
VALUES = {"<project>": r"C:\Work\Example.PrjPcb", "<sheet>": r"C:\Work\Example.SchDoc",
          "<designator>": "U1", "<kind>": "eNoERC", "<board>": r"C:\Work\Example.PcbDoc",
          "<library>": r"C:\Work\Example.PcbLib", "<footprint>": "R0603", "<pcbkind>": "eRegionObject",
          "<layer>": "eTopOverlay", "<rule>": "Clearance",
          "<x>": "1000", "<y>": "-200.5", "<hole>": "125.98", "<size>": "125.98", "<plated>": "False",
          "<style>": "eSheetA3", "<titleblock>": "True", "<option>": "AllowPortNetNames", "<on>": "True", "<title>": "Power", "<number>": "DOC-1",
          "<revision>": "A", "<name>": "Project", "<value>": "Example",
          "<net>": "GND", "<x1>": "0", "<y1>": "0", "<x2>": "100", "<y2>": "100", "<dx>": "50", "<dy>": "-25"}
NOT_RUN = "Proved by: not run yet"
# The recipes the scenario test of build 0.8.0-20261206-133918 ran once each as
# written, on a copy (A136): each section's "Proved by" line says what it showed.
BUILD = "0.8.0-20261206-133918"
CHECKED = {"A100 (a), (b)", "A100 (e)", "A100 (g)", "A64 (d)", "A114 (a)", "A114 (b)"}
# The sections whose live test runs the text read out of the file
FROM_FILE = {"A47": "test_live_sheet_recipe", "A52": "test_live_sheet_clear_recipe", "A54": "test_live_netlist_recipe",
             "A62": "test_live_project_option_recipe", "A82": "test_live_body_lock", "A101": "test_live_free_pads"}
# The values of AD25's TNetScope (what a net scope can be set to)
NET_SCOPES = {"eNetScope_DifferentNetsOnly", "eNetScope_SameNetOnly", "eNetScope_AnyNet"}


def sections():
    """[(key, text)] of the file's `## ` sections, the key being the heading before ' - '."""
    return [(s.splitlines()[0].split(" - ")[0], s)
            for s in re.split(r"(?m)^## ", RECIPES.read_text(encoding="utf-8"))[1:]]


def scripts():
    """{section key: script} of the file's sections that hold one; the scripts
    of a section with several are keyed "<key> (1)", "<key> (2)" and so on."""
    out = {}
    for key, section in sections():
        blocks = re.findall(r"(?ms)^```pascal\n(.*?)^```", section)
        for n, block in enumerate(blocks, 1):
            name = key if len(blocks) == 1 else f"{key} ({n})"
            assert name not in out, f"two sections keyed {key}"
            out[name] = block.strip()
    return out


def not_run():
    """Keys of the sections that say no live test has run their script yet."""
    return {key for key, section in sections() if NOT_RUN in section}


def sent(module, helper, *args, **kwargs):
    """The script a live test's helper sends."""
    with mock.patch.object(module, "script", return_value="True|x|") as script:
        getattr(module, helper)(*args, **kwargs)
    return script.call_args[0][0].strip()


def proved():
    """{item code: the script a live test ran in Altium and passed with}."""
    case = mock.Mock(unsafe=True)  # it has the test's assertEqual
    case.run_on_sheet.return_value = "removed"
    test_live_compile_refresh.LiveCompileAfterScriptEditTest.remove_by_script(case, "<kind>", notice=True)
    removal = case.run_on_sheet.call_args[0][0].replace("{sheet}", "<sheet>").strip()
    return {
        "A52 (1)": removal,
        "A55": sent(test_live_pcblib_from_board, "project_state", "<project>"),
        "A56 (b)": sent(test_live_symbol_footprint, "read_models", "<sheet>", "<designator>", in_library=False),
    }


class DescriptionTest(unittest.TestCase):
    def test_the_description_names_the_file_by_an_existing_absolute_path(self):
        tools = {t.name: t for t in asyncio.run(main.mcp.list_tools())}
        named = re.search(r"([A-Za-z]:[\\/][^\r\n]*recipes\.md)", tools["run_altium_script"].description)
        self.assertIsNotNone(named, "run_altium_script's description names no recipes file")
        path = Path(named.group(1))
        self.assertTrue(path.is_absolute())
        self.assertTrue(path.is_file(), f"no file at {path}")
        self.assertEqual(path, RECIPES)

    def test_the_description_says_the_lists_keep_strings_not_objects(self):
        # An object kept by List1.AddObject reads back as no interface, and a
        # removal through it does nothing with no error (A75)
        tools = {t.name: t for t in asyncio.run(main.mcp.list_tools())}
        self.assertRegex(" ".join(tools["run_altium_script"].description.split()),
                         r"List1\.\.3 keep strings, not objects")


class RecipesTest(unittest.TestCase):
    def test_each_script_is_the_one_its_proof_ran(self):
        ran = proved()
        ran_by_test = {k: s for k, s in scripts().items()
                       if k not in not_run() | CHECKED and (k.split(" (")[0] not in FROM_FILE or k in ran)}
        self.assertEqual(ran_by_test, ran)

    def test_a_script_a_live_test_reads_from_the_file_names_that_test(self):
        by_key = dict(sections())
        for code, module in FROM_FILE.items():
            with self.subTest(code):
                self.assertRegex(by_key[code], rf"(?m)^Proved by: `{module}`")
                source = (Path(__file__).parent / f"{module}.py").read_text(encoding="utf-8")
                self.assertIn("recipe_scripts()", source)

    def test_a_section_not_run_yet_holds_a_script(self):
        self.assertLessEqual(not_run(), set(scripts()))

    def test_no_recipe_the_scenario_test_ran_is_left_not_run_yet(self):
        self.assertLessEqual(CHECKED, set(scripts()))
        self.assertEqual(not_run() & CHECKED, set(), "a recipe the scenario test ran still reads 'not run yet'")

    def test_each_recipe_the_scenario_test_ran_has_its_proved_by_line_naming_the_build(self):
        by_key = dict(sections())
        for code in sorted(CHECKED):
            with self.subTest(code):
                line = re.search(r"(?ms)^Proved by: (.*?)(?:\n\n|\Z)", by_key[code])
                self.assertIsNotNone(line, "no Proved by line")
                self.assertIn(BUILD, line.group(1))

    def test_no_recipe_names_a_net_scope_value_outside_ad25s_three(self):
        # eNetScope_DifferentNets is "Undeclared identifier" on AD25 (A136 (e))
        for code, section in sections():
            with self.subTest(code):
                self.assertLessEqual(set(re.findall(r"eNetScope_\w+", section)), NET_SCOPES)

    def test_the_numbers_recipe_gives_the_text_the_script_prints(self):
        # FmtNum drops trailing zeros: 4620, not 4620.00 (A136 (a))
        section = dict(sections())["A100 (a), (b)"]
        self.assertIn("Result: `46200000|4620`", section)
        self.assertNotIn("4620.00", section)

    def test_the_arc_recipe_says_its_coordinates_are_absolute_and_adds_the_board_origin(self):
        # (1000, 1000) mil is Altium's absolute position, off a board whose origin lies elsewhere (A136 (c))
        self.assertIn("absolute", dict(sections())["A100 (g)"])
        self.assertIn("A.XCenter := Brd.XOrigin + MilsToCoord(1000);", scripts()["A100 (g)"])
        self.assertIn("A.YCenter := Brd.YOrigin + MilsToCoord(1000);", scripts()["A100 (g)"])

    def test_the_board_by_path_recipe_notes_its_premise_did_not_show_on_the_build(self):
        # Right after run_drc the board stayed GetCurrentPCBBoard on this build (A96's fix) (A136 (b))
        self.assertIn("did not show", dict(sections())["A100 (e)"])

    def test_each_script_passes_the_sandbox_checks(self):
        for code, script in scripts().items():
            with self.subTest(code):
                for mark, value in VALUES.items():
                    script = script.replace(mark, value)
                self.assertNotRegex(script, r"<[a-z]+>", "a placeholder the test does not know")
                split = sandbox.split_var_block(script)
                names = sandbox.declared_names(split.decls)
                self.assertEqual(sandbox.check_script(split.body, names, split.body_offset), [])
                self.assertEqual(sandbox.lint_script(split.body, split.body_offset, split.decls), [])
                # The warnings run_altium_script adds: a recipe must not trip them
                lines = split.routines + split.body
                self.assertEqual(sandbox.removal_notice_warnings(lines, split.routines_offset), [])
                self.assertEqual(sandbox.iterator_modify_warnings(lines, split.routines_offset), [])
                self.assertEqual(sandbox.unmatched_postprocess_warnings(lines), [])
                self.assertIn("ResultText :=", sandbox.build_script(TEMPLATE, script, "log", "out").text)

    def test_a_board_notice_goes_by_dispatchmessage(self):
        # SendMessageToRobots marks other open boards and libraries modified (A147)
        for code, script in scripts().items():
            with self.subTest(code):
                changes = script.count(".AddPCBObject(") + script.count(".RemovePCBObject(")
                self.assertEqual(len(re.findall(r"\.DispatchMessage\([^;]*PCBM_BoardRegisteration", script)), changes)
                self.assertEqual(script.count("PCBM_BoardRegisteration"), changes)

    def test_a_script_that_removes_sends_the_notice(self):
        # Without it the compile keeps the removed object (A48 b)
        for code, script in scripts().items():
            with self.subTest(code):
                # An object added is told by the same notice (A47)
                changes = script.count(".RemoveSchObject(") + script.count(".RegisterSchObjectInContainer(")
                self.assertEqual(changes, script.count("SCHM_PrimitiveRegistration"))


if __name__ == "__main__":
    unittest.main()
