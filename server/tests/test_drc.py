"""Unit tests for drc (pure Python, no Altium needed).

Run from server/:  python -m unittest tests.test_drc -v
"""
import asyncio
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import altium_messages  # noqa: E402
import drc  # noqa: E402
import main  # noqa: E402

REPORT = """Protel Design System Design Rule Check
PCB File : C:\\x\\board.PcbDoc
Date     : 01/11/2026
Time     : 11:44:49

Processing Rule : Clearance Constraint (Gap=0.15mm) (All),(All)
Rule Violations :3

Processing Rule : Width Constraint (Min=0.15mm) (Max=3mm) (Preferred=0.15mm) (All)
Rule Violations :0

Processing Rule : Hole To Hole Clearance (Gap=0.2mm) (IsMicroVia and ((StartLayer = 'Top Layer') and (StopLayer = 'Inner 1'))),(All)
Rule Violations :1


Violations Detected : 4
Waived Violations : 1
Time Elapsed        : 00:00:00
"""


def board_rule(name, kind, kind_name, descriptor, enabled=True):
    """A rule as the run_drc command reads it from the board."""
    return {"name": name, "enabled": enabled, "kind": kind, "kind_name": kind_name, "descriptor": descriptor}


def board_file(path, kinds):
    """A board file holding only its DRC options, the kinds of rule its batch
    DRC checks as Altium writes them."""
    import pythoncom
    from win32com import storagecon as sc
    mode = sc.STGM_READWRITE | sc.STGM_SHARE_EXCLUSIVE | sc.STGM_CREATE
    root = pythoncom.StgCreateDocfile(str(path), mode, 0)
    options = root.CreateStorage("Design Rule Checker Options6", mode, 0, 0)
    stream = options.CreateStream("Data", mode, 0, 0)
    stream.Write(b"\x00\x01\x00\x00|RECORD=DesignRuleCheckerOptions|MAXVIOLATIONCOUNT=30|RULESETTOCHECK="
                 + kinds.encode() + b"|ONLINERULESETTOCHECK=0,1,2,27,39|REPORTDEADCOPPER=TRUE\x00")


# Each rule kind as Altium names it (its violations lead with the same words)
# and a report row of it, which is the rule's Descriptor: read from Altium
# Designer 25 (A173). Not here, as no row can be told from their words:
# Component Orientations (no descriptor) and Nets to Ignore ("Rule").
KIND_ROWS = [
    ('Clearance Constraint',
     'Clearance Constraint (Gap=10mil) (All),(All)'),
    ('Parallel Segment Constraint',
     'Parallel Segment Constraint (Gap=10mil ) (Limit=10000mil) (All),(All)'),
    ('Width Constraint',
     'Width Constraint (Min=0.25mm) (Max=0.35mm) (Preferred=0.3mm) (All)'),
    ('Length Constraint',
     'Length Constraint (Min=0mil) (Max=100000mil) (All)'),
    ('Matched Net Lengths',
     'Matched Lengths(Tolerance=1000mil) (All)'),
    ('Daisy Chain Stub Length',
     'Daisy Chain Stub Length(Maximum =1000mil) (All)'),
    ('Power Plane Connect Style',
     'Power Plane Connect Rule(Relief Connect )(Expansion=20mil) (Conductor Width=10mil) (Air Gap=10mil) (Entries=4) (All)'),
    ('Routing Topology',
     'Routing Topology Rule(Topology=Shortest) (All)'),
    ('Routing Priority',
     'TRoutingPriorityRule(Priority=0) (All)'),
    ('Routing Layers',
     'Routing Layers(All)'),
    ('Routing Corners',
     'Routing Corners (Style=45-Degree) (Min Setback=100mil) (Max Setback=100mil) (All)'),
    ('Routing Via Style',
     'Routing Via (MinHoleWidth=28mil) (MaxHoleWidth=28mil) (PreferredHoleWidth=28mil) (MinWidth=50mil) (MaxWidth=50mil) (PreferedWidth=50mil) (All)'),
    ('Power Plane Clearance',
     'Power Plane Clearance (Clearance =20mil) (All)'),
    ('Solder Mask Expansion',
     'Solder Mask Expansion (Expansion =4mil) (All)'),
    ('Paste Mask Expansion',
     'Paste Mask Expansion (Expansion =0mil) (All)'),
    ('Short-Circuit Constraint',
     'Short-Circuit Constraint (Allowed=No) (All),(All)'),
    ('Un-Routed Net Constraint',
     'Un-Routed Net Constraint ( (All) )'),
    ('Vias Under SMD Constraint',
     'Vias Under SMD Constraint (Allowed=Not Allowed) (All)'),
    ('Maximum Via Count Constraint',
     'Maximum Via Count Constraint (Limit=1000) (All)'),
    ('Minimum Annular Ring',
     'Minimum Annular Ring (Minimum=10mil) (All)'),
    ('Polygon Connect Style',
     'Polygon Connect Rule(Relief Connect )(Conductor Width=10mil) (Relief Angle=90 Angle) (Entries=4) (Air Gap Width=10mil) (All),(All)'),
    ('Acute Angle Constraint',
     'Acute Angle Constraint (Minimum=60.000) (All)'),
    ('Room Definition',
     "Room demo (Bounding Region = (1000mil, 1000mil, 6000mil, 6000mil) (InComponentClass('demo'))"),
    ('SMD To Corner Constraint',
     'SMD To Corner (Distance=0mil) (All)'),
    ('Component Clearance Constraint',
     'Component Clearance Constraint ( Horizontal Gap = 10mil, Vertical Gap = 10mil ) (All),(All)'),
    ('Permitted Layers Rule',
     'Permitted Layers - (Top Layer, Bottom Layer) (All)'),
    ('Signal Stimulus',
     'Net stimulus (All)'),
    ('Overshoot - Falling Edge',
     'Overshoot - Falling Edge (Maximum=1.000V) (All)'),
    ('Overshoot - Rising Edge',
     'Overshoot - Rising Edge (Maximium=1.000V) (All)'),
    ('Undershoot - Falling Edge',
     'Undershoot - Falling Edge (Maximum=1.000V) (All)'),
    ('Undershoot - Rising Edge',
     'Undershoot - Rising Edge (Maximum=1.000V) (All)'),
    ('Impedance Constraint',
     'Impedance (Minimum=1.000Ohms Maximum=10.00Ohms)'),
    ('Signal Top Value',
     'Allowable Top Value (Minimum=5.000V)'),
    ('Signal Base Value',
     'Allowable Base Value (Maximum=0.000V)'),
    ('Flight Time - Rising Edge',
     'Flight Time - Rising Edge (Maximum=1.000nS)'),
    ('Flight Time - Falling Edge',
     'Flight Time - Falling Edge (Maximum=1.000nS)'),
    ('Slope - Rising Edge',
     'Slope - Rising Edge (Maximum = 1.000ns) (All)'),
    ('Slope - Falling Edge',
     'Slope - Falling Edge (Maximum = 1.000ns) (All)'),
    ('Supply Nets',
     'Supply Net(s)(All)'),
    ('Hole Size Constraint',
     'Hole Size Constraint (Min=1mil) (Max=100mil) (All)'),
    ('Fabrication Testpoint Style',
     'Fabrication Testpoint Style (Under Component=Yes) (All)'),
    ('Fabrication Testpoint Usage',
     'Fabrication Testpoint Usage (Valid =One Required, Allow multiple per net=No) (All)'),
    ('Un-Connected Pin Constraint',
     'Un-Connected Pin Constraint ( (All) )'),
    ('SMD To Plane Constraint',
     'SMD To Plane Constraint (Distance=0mil) (All)'),
    ('SMD Neck-Down Constraint',
     'SMD Neck-Down Constraint (Percent=50%) (All)'),
    ('Layer Pairs',
     'Pads and Vias to follow the Drill pairs settings'),
    ('Fanout Control',
     'Fanout Control Rule ( (All) )'),
    ('Height Constraint',
     'Height Constraint (Min=0mil) (Max=1000mil) (Prefered=500mil) (All)'),
    ('Differential Pairs Routing',
     'Differential Pairs Uncoupled Length using the Gap Constraints (Min=0.254mm) (Max=0.254mm) (Prefered=0.254mm)  and Width Constraints (Min=0.381mm) (Max=0.381mm) (Prefered=0.381mm) (All)'),
    ('Hole To Hole Clearance Constraint',
     'Hole To Hole Clearance (Gap=10mil) (All),(All)'),
    ('Minimum Solder Mask Sliver Constraint',
     'Minimum Solder Mask Sliver (Gap=10mil) (All),(All)'),
    ('Silk To Solder Mask Clearance Constraint',
     'Silk To Solder Mask (Clearance=10mil) (IsPad),(All)'),
    ('Silk To Silk Clearance Constraint',
     'Silk to Silk (Clearance=10mil) (All),(All)'),
    ('Net Antennae',
     'Net Antennae (Tolerance=0mil) (All)'),
    ('Assembly Testpoint Style',
     'Assembly Testpoint Style (Under Component=Yes) (All)'),
    ('Assembly Testpoint Usage',
     'Assembly Testpoint Usage (Valid =One Required, Allow multiple per net=No) (All)'),
    ('Silk To Board Region Clearance',
     'Silk primitive without silk layer'),
    ('SMD Entry Constraint',
     'SMD Entry (Side = Allowed) (Corner = Allowed) (Any Angle = Not Allowed) (Ignore First Corner = Allowed)'),
    ('Modified Polygon',
     'Modified Polygon (Allow modified: No), (Allow shelved: No)'),
    ('Board Outline Clearance',
     'Board Clearance Constraint (Gap=0mil) (All)'),
    ('Max Via Stub Length (Back Drilling rule)',
     'Max Via Stub Length (Back Drilling rule) (Max Stub Length = 15mil) (All)'),
    ('Creepage Distance',
     'Creepage Distance Constraint =(10mil) (All),(All)'),
    ('Return Path',
     'Return Path Constraints (Gap =0mil) (All)'),
    ('Routing Neck-Down',
     'Routing Neck-Down Length Constraint (Max=2.54mm) (All)'),
    ('Wire Bonding',
     'Wire Bonding Rule using the Constraints (Wire To Wire Gap = 4mil)    (Min Wire Length  = 39.37mil)    (Max Wire Length  = 196.85mil(Bond Finger Margin  = 1mil)     (All)'),
]


def rows_report(rows):
    """A .drc report holding the rows given as (rule descriptor, violations)."""
    head = REPORT.split("\n\n", 1)[0]
    body = "".join(f"Processing Rule : {rule}\nRule Violations :{n}\n\n" for rule, n in rows)
    return head + "\n\n" + body


class ReportTest(unittest.TestCase):
    def test_parse_report(self):
        r = drc.parse_report(REPORT)
        self.assertEqual(r["violations"], 4)
        self.assertEqual(r["waived"], 1)
        self.assertEqual([x["violations"] for x in r["rules"]], [3, 0, 1])
        self.assertEqual(r["rules"][0]["rule"], "Clearance Constraint (Gap=0.15mm) (All),(All)")
        self.assertIn("StopLayer = 'Inner 1'", r["rules"][2]["rule"])

    def test_parse_empty(self):
        self.assertEqual(drc.parse_report(""), {"violations": None, "waived": None, "rules": [],
                                                 "errors": [], "stopped": False})

    def test_report_narrowed_to_the_rules_asked_for(self):
        r = drc.parse_report(REPORT)
        self.assertEqual(drc.narrow_report(r, [])["rules"], r["rules"])    # no filter: as it is
        self.assertNotIn("rules_omitted", drc.narrow_report(r, []))
        # a kind, in any case, spacing or "Constraint": the entries of that kind
        for ask in (["Clearance"], ["clearance constraint"], ["CLEARANCE"]):
            n = drc.narrow_report(r, ask)
            self.assertEqual([x["violations"] for x in n["rules"]], [3], ask)
            self.assertEqual(n["rules_omitted"], 2)
            self.assertEqual((n["violations"], n["waived"]), (4, 1), "the totals are the check's")
        # whole kinds: Clearance is not Hole To Hole Clearance
        n = drc.narrow_report(r, ["Hole To Hole Clearance"])
        self.assertEqual([x["violations"] for x in n["rules"]], [1])
        # a rule with no violation is still a rule asked for
        self.assertEqual([x["violations"] for x in drc.narrow_report(r, ["Width"])["rules"]], [0])
        n = drc.narrow_report(r, ["Width", "Clearance"])
        self.assertEqual([x["violations"] for x in n["rules"]], [3, 0])
        # a kind the report has no entry for: no entries, all omitted
        n = drc.narrow_report(r, ["Short-Circuit"])
        self.assertEqual((n["rules"], n["rules_omitted"]), ([], 3))
        self.assertEqual(len(r["rules"]), 3, "the parsed report is not changed")

    def test_report_narrowed_by_a_rules_own_name(self):
        r = drc.parse_report(REPORT)
        gnd = {"rule": "Clearance_GND", "description": "Clearance Constraint: (0.1mm < 0.152mm) Between Via"}
        gnd.update(drc.measurement(gnd["description"]))
        # the report does not name a rule: the kind of what the name picked
        n = drc.narrow_report(r, ["clearance_gnd"], [gnd])
        self.assertEqual([x["violations"] for x in n["rules"]], [3])
        self.assertEqual(drc.narrow_report(r, ["clearance_gnd"], [])["rules"], [])

    def test_a_silk_rules_rows_are_kept(self):
        # A173: the rows lead with other words than the violations do
        r = drc.parse_report(rows_report([("Silk to Silk (Clearance=0.254mm) (All),(All)", 3),
                                          ("Silk To Solder Mask (Clearance=0.254mm) (IsPad),(All)", 0),
                                          ("Clearance Constraint (Gap=0.2mm) (All),(All)", 1)]))
        for name, kind, row in (("MySilk", "Silk To Silk Clearance Constraint", "Silk to Silk"),
                                ("MyMask", "Silk To Solder Mask Clearance Constraint", "Silk To Solder Mask")):
            found = {"rule": name, "description": kind + ": (0.1mm < 0.254mm) Between Text And Track"}
            for ask in (name, kind, row):
                n = drc.narrow_report(r, [ask], [found])
                self.assertEqual([drc._kind(x["rule"]) for x in n["rules"]], [row], ask)
            self.assertTrue(drc.matches(found, [row]), row)
            # the rule's own name with no violation: what the board holds says its kind
            mine = board_rule(name, 0, kind, row + " (Clearance=0.254mm) (All),(All)")
            n = drc.narrow_report(r, [name], [], [mine])
            self.assertEqual([drc._kind(x["rule"]) for x in n["rules"]], [row], name)

    def test_every_kinds_rows_are_its_own(self):
        # A173: each kind matched to its own rows and to no other kind's
        r = drc.parse_report(rows_report([(row, 1) for _, row in KIND_ROWS]))
        self.assertEqual(len(r["rules"]), len(KIND_ROWS))
        for kind_name, row in KIND_ROWS:
            kept = drc.narrow_report(r, [kind_name])["rules"]
            self.assertEqual([x["rule"] for x in kept], [row], kind_name)

    def test_a_stopped_reports_silk_rows_count_as_checked(self):
        # A173: a row with violations under its own words is not "not reached"
        head, rest = rows_report([(row, 1) for _, row in KIND_ROWS]).split("\n\n", 1)
        r = drc.parse_report(head + "\n\nERROR : More than 500 violations detected, DRC was stopped\n\n" + rest)
        self.assertEqual(drc.not_reached(r, [kind for kind, _ in KIND_ROWS]), [])
        r["rules"] = [x for x in r["rules"] if not x["rule"].startswith("Silk to Silk")]
        self.assertEqual(drc.not_reached(r, ["Silk To Silk Clearance Constraint",
                                             "Silk To Solder Mask Clearance Constraint"]),
                         ["Silk To Silk Clearance Constraint"])

    def test_stopped_at_the_violation_limit(self):
        head, rest = REPORT.split("\n\n", 1)
        r = drc.parse_report(head + "\n\nERROR : More than 500 violations detected, DRC was stopped\n\n" + rest)
        self.assertTrue(r["stopped"])
        self.assertEqual(r["errors"], ["More than 500 violations detected, DRC was stopped"])
        self.assertEqual(len(r["rules"]), 3)
        self.assertFalse(drc.parse_report(REPORT)["stopped"])

    def test_find_report_beside_board_or_in_output_folder(self):
        with tempfile.TemporaryDirectory() as d:
            board = Path(d) / "board.PcbDoc"
            board.write_text("x")
            self.assertIsNone(drc.find_report(str(board), time.time()))
            beside = Path(d) / "Design Rule Check - board.drc"
            beside.write_text(REPORT)
            self.assertEqual(drc.find_report(str(board), time.time()), beside)
            out = Path(d) / "Project Outputs for P" / "Design Rule Check - board.drc"
            out.parent.mkdir()
            out.write_text(REPORT)
            later = time.time() + 5
            os.utime(out, (later, later))
            self.assertEqual(drc.find_report(str(board), time.time()), out)

    def test_old_report_is_not_this_run(self):
        with tempfile.TemporaryDirectory() as d:
            board = Path(d) / "board.PcbDoc"
            old = Path(d) / "Design Rule Check - board.drc"
            old.write_text(REPORT)
            past = time.time() - 3600
            os.utime(old, (past, past))
            self.assertIsNone(drc.find_report(str(board), time.time()))


class RemoveReportTest(unittest.TestCase):
    """A5: the folder is left as the check found it."""

    def tree(self, d):
        return sorted((str(p.relative_to(d)), p.read_bytes() if p.is_file() else None,
                       p.stat().st_mtime_ns if p.is_file() else None) for p in Path(d).rglob("*"))

    def write_report(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        for name in drc.report_names("board"):
            (folder / name).write_text("this check")
        return folder / drc.report_names("board")[0]

    def test_report_and_the_folder_made_for_it_go(self):
        with tempfile.TemporaryDirectory() as d:
            board = Path(d) / "board.PcbDoc"
            board.write_text("x")
            (Path(d) / "History").mkdir()
            before = self.tree(d)
            snap = drc.snapshot_reports(str(board))
            report = self.write_report(Path(d) / "Project Outputs for P")
            self.assertEqual(drc.find_report(str(board), time.time()), report)
            self.assertEqual(drc.remove_report(report, snap), {"deleted": True})
            self.assertEqual(self.tree(d), before)

    def test_beside_the_board(self):
        with tempfile.TemporaryDirectory() as d:
            board = Path(d) / "board.PcbDoc"
            board.write_text("x")
            before = self.tree(d)
            snap = drc.snapshot_reports(str(board))
            report = self.write_report(Path(d))
            self.assertEqual(drc.remove_report(report, snap), {"deleted": True})
            self.assertEqual(self.tree(d), before)

    def test_an_earlier_report_and_its_folder_stay(self):
        with tempfile.TemporaryDirectory() as d:
            board = Path(d) / "board.PcbDoc"
            board.write_text("x")
            outputs = Path(d) / "Project Outputs for P"
            outputs.mkdir()
            (outputs / "other.txt").write_text("kept")
            earlier = outputs / drc.report_names("board")[0]
            earlier.write_text("an earlier report")
            past = time.time() - 3600
            os.utime(earlier, (past, past))
            before = self.tree(d)
            snap = drc.snapshot_reports(str(board))
            report = self.write_report(outputs)
            self.assertEqual(drc.remove_report(report, snap), {"deleted": True, "restored": True})
            self.assertEqual(self.tree(d), before)

    def test_a_folder_holding_something_else_is_left(self):
        with tempfile.TemporaryDirectory() as d:
            board = Path(d) / "board.PcbDoc"
            board.write_text("x")
            snap = drc.snapshot_reports(str(board))
            outputs = Path(d) / "Project Outputs for P"
            report = self.write_report(outputs)
            (outputs / "status.txt").write_text("not the report")
            out = drc.remove_report(report, snap)
            self.assertEqual(out, {"deleted": True, "folder_left": str(outputs)})
            self.assertEqual(sorted(p.name for p in outputs.iterdir()), ["status.txt"])

    def test_nothing_goes_without_a_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            report = self.write_report(Path(d) / "Project Outputs for P")
            out = drc.remove_report(report, None)
            self.assertFalse(out["deleted"])
            self.assertIn("delete_error", out)
            self.assertTrue(report.is_file())

    def test_a_report_outside_the_boards_folder_stays(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as e:
            board = Path(d) / "board.PcbDoc"
            board.write_text("x")
            snap = drc.snapshot_reports(str(board))
            report = self.write_report(Path(e) / "out")
            self.assertFalse(drc.remove_report(report, snap)["deleted"])
            self.assertTrue(report.is_file())


class HeldReportTest(unittest.TestCase):
    """A96: a report Altium still holds is tried again, and one that stays is
    cleared by the next call, never put back as the user's."""

    def setUp(self):
        drc._left_files.clear()
        drc._left_folders.clear()
        self.addCleanup(drc._left_files.clear)
        self.addCleanup(drc._left_folders.clear)
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.d = Path(self.dir.name)
        self.board = self.d / "board.PcbDoc"
        self.board.write_text("x")
        self.outputs = self.d / "Project Outputs for P"

    def tree(self):
        return sorted((str(p.relative_to(self.d)), p.read_bytes() if p.is_file() else None)
                      for p in self.d.rglob("*") if p != self.board)

    def check(self, held, wait=0.0, sleep=None):
        """One call's snapshot, report and removal, `held` times the page is held."""
        snap = drc.snapshot_reports(str(self.board))
        self.outputs.mkdir(exist_ok=True)
        for name in drc.report_names("board"):
            (self.outputs / name).write_text("this check")
        report = self.outputs / drc.report_names("board")[0]
        real, left = Path.unlink, [held]

        def unlink(p, *a, **k):
            if p.suffix == ".html" and left[0] > 0:
                left[0] -= 1
                raise PermissionError(32, "The process cannot access the file", str(p))
            return real(p, *a, **k)
        with mock.patch.object(Path, "unlink", unlink), \
                mock.patch.object(drc.time, "sleep", sleep or (lambda s: None)):
            return drc.remove_report(report, snap, wait=wait)

    def test_a_page_held_for_a_moment_is_deleted(self):
        out = self.check(held=2, wait=60)
        self.assertEqual(out, {"deleted": True})
        self.assertEqual(self.tree(), [])

    def test_a_page_held_after_the_wait_is_left_and_says_so(self):
        clock = [0.0]

        def sleep(s):
            clock[0] += s
        with mock.patch.object(drc.time, "monotonic", lambda: clock[0]):
            out = self.check(held=10 ** 6, wait=2, sleep=sleep)
        self.assertFalse(out["deleted"])
        self.assertIn("32", out["delete_error"])
        self.assertIn(str(self.outputs), out["delete_error"])
        self.assertIn("next run_drc", out["delete_error"])
        self.assertGreaterEqual(clock[0], 2, "it tried again until the wait was up")
        self.assertTrue((self.outputs / drc.report_names("board")[1]).is_file())

    def test_the_next_call_clears_what_a_call_left(self):
        self.assertFalse(self.check(held=10 ** 6)["deleted"])
        # the file the first call left is in the next snapshot, not as an earlier report
        out = self.check(held=0)
        self.assertEqual(out, {"deleted": True})
        self.assertEqual(self.tree(), [])
        self.assertEqual((drc._left_files, drc._left_folders), ({}, set()))

    def test_a_leftover_the_user_changed_is_the_users(self):
        self.assertFalse(self.check(held=10 ** 6)["deleted"])
        html = self.outputs / drc.report_names("board")[1]
        html.write_text("the user's own, longer than before")
        out = self.check(held=0)
        self.assertEqual(out, {"deleted": True, "restored": True})
        self.assertEqual(html.read_text(), "the user's own, longer than before")

    def test_a_folder_the_user_put_a_file_in_is_the_users(self):
        self.assertFalse(self.check(held=10 ** 6)["deleted"])
        (self.outputs / "other.txt").write_text("kept")
        self.check(held=0)
        self.assertEqual(self.tree(), [("Project Outputs for P", None),
                                       ("Project Outputs for P\\other.txt", b"kept")])

    def test_an_earlier_report_of_the_user_is_not_marked_when_the_page_stays(self):
        self.outputs.mkdir()
        earlier = self.outputs / drc.report_names("board")[0]
        earlier.write_text("an earlier report")
        self.assertFalse(self.check(held=10 ** 6)["deleted"])
        self.assertNotIn(drc._key(earlier), drc._left_files)


class DriveDialogTest(unittest.TestCase):
    """drive_dialog with the window functions replaced: the outcome must say
    whether the check really ran."""

    def run_driver(self, open_states, button=1, before_press=None):
        states = iter(open_states)
        outcome = drc.DialogOutcome()
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(drc, "find_dialog", return_value=42), \
                mock.patch.object(drc, "_run_button", return_value=button), \
                mock.patch.object(drc, "_is_open", side_effect=lambda h: next(states, True)), \
                mock.patch.object(drc.ctypes, "windll") as windll:
            async def go():
                task = asyncio.create_task(drc.drive_dialog(outcome, Path(d) / "progress.txt", keep_alive=0.01,
                                                            settle=0, press_wait=0.5, before_press=before_press))
                for _ in range(400):
                    if outcome.pressed or outcome.cancelled:
                        break
                    await asyncio.sleep(0.01)
                await asyncio.sleep(0.05)
                task.cancel()
            asyncio.run(go())
            posted = [c.args[1] for c in windll.user32.PostMessageW.call_args_list]
        return outcome, posted

    def test_pressed_when_dialog_closes(self):
        outcome, posted = self.run_driver([True, False])
        self.assertTrue(outcome.pressed)
        self.assertFalse(outcome.cancelled)
        self.assertEqual(posted, [drc.WM_LBUTTONDOWN, drc.WM_LBUTTONUP])

    def test_before_press_runs_once(self):
        calls = []
        outcome, posted = self.run_driver([True, False], before_press=lambda: calls.append(1))
        self.assertTrue(outcome.pressed)
        self.assertEqual(calls, [1])

    def test_a_failing_before_press_does_not_stop_the_check(self):
        def fail():
            raise OSError("no such file")
        outcome, posted = self.run_driver([True, False], before_press=fail)
        self.assertTrue(outcome.pressed)
        self.assertIn("before the check: no such file", outcome.notes)

    def test_closed_not_left_open_when_run_does_nothing(self):
        outcome, posted = self.run_driver([True] * 1000)
        self.assertFalse(outcome.pressed)
        self.assertTrue(outcome.cancelled)
        self.assertEqual(posted[-1], drc.WM_CLOSE)
        self.assertEqual(posted.count(drc.WM_LBUTTONDOWN), 3)
        self.assertFalse(outcome.ran_after_reply())

    def test_ran_when_the_reply_beats_the_close_check(self):
        # A small board is checked and answered before the driver looks
        # again: it is stopped with the press sent and the close unseen
        outcome = drc.DialogOutcome()
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(drc, "find_dialog", return_value=42), \
                mock.patch.object(drc, "_run_button", return_value=1), \
                mock.patch.object(drc, "_is_open", return_value=True), \
                mock.patch.object(drc.ctypes, "windll"):
            async def go():
                task = asyncio.create_task(drc.drive_dialog(outcome, Path(d) / "progress.txt", settle=0,
                                                            press_wait=5.0))
                while not outcome.posted:
                    await asyncio.sleep(0.001)
                task.cancel()
            asyncio.run(go())
        self.assertFalse(outcome.pressed)
        self.assertFalse(outcome.cancelled)
        self.assertTrue(outcome.ran_after_reply())

    def test_not_ran_when_no_dialog_was_seen(self):
        self.assertFalse(drc.DialogOutcome().ran_after_reply())
        self.assertFalse(drc.DialogOutcome(seen=True).ran_after_reply())

    # A21: Altium's repour message, answered with Run DRC
    PROMPT = (7, {"run drc": 71, "cancel": 72, "repour polygons and run drc": 73})

    def run_with_prompt(self, prompt_states, open_states=(True, True)):
        """The dialog stays open after the press while the message is up
        (open_states), then the message is up for as many looks as
        prompt_states gives True; returns the outcome and the windows posted to."""
        prompts = iter(prompt_states)
        states = iter(open_states)
        outcome = drc.DialogOutcome()
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(drc, "find_dialog", return_value=42), \
                mock.patch.object(drc, "_run_button", return_value=1), \
                mock.patch.object(drc, "_is_open", side_effect=lambda h: next(states, False)), \
                mock.patch.object(drc, "find_repour_prompt",
                                  side_effect=lambda: self.PROMPT if next(prompts, False) else None), \
                mock.patch.object(drc.ctypes, "windll") as windll:
            async def go():
                task = asyncio.create_task(drc.drive_dialog(outcome, Path(d) / "progress.txt", keep_alive=0.01,
                                                            settle=0, press_wait=0.5, poll=0.01,
                                                            repour_wait=0.05))
                await asyncio.sleep(1.0)
                task.cancel()
            asyncio.run(go())
            posted = [(c.args[0], c.args[1]) for c in windll.user32.PostMessageW.call_args_list]
        return outcome, posted

    def test_repour_message_gets_run_drc(self):
        # Seen once by the press loop, then once by the keep-alive loop,
        # which presses Run DRC; then it is gone
        outcome, posted = self.run_with_prompt([True, True])
        self.assertTrue(outcome.pressed)
        self.assertTrue(outcome.repour_prompt)
        self.assertFalse(outcome.repour_cancelled)
        self.assertTrue(outcome.ran_after_reply())
        self.assertEqual([w for w, m in posted if m == drc.WM_LBUTTONDOWN], [1, 71],
                         "Run in the dialog, then Run DRC in the message, nothing else")
        self.assertNotIn(drc.WM_CLOSE, [m for _, m in posted])

    def test_repour_message_after_the_dialog_closed(self):
        outcome, posted = self.run_with_prompt([False, True], open_states=[False])
        self.assertTrue(outcome.pressed)
        self.assertTrue(outcome.repour_prompt)
        self.assertEqual([w for w, m in posted if m == drc.WM_LBUTTONDOWN], [1, 71])

    def test_repour_message_that_stays_is_cancelled(self):
        outcome, posted = self.run_with_prompt([True] * 1000)
        self.assertTrue(outcome.repour_prompt)
        self.assertTrue(outcome.repour_cancelled)
        self.assertFalse(outcome.ran_after_reply(), "a cancelled message is no check")
        downs = [w for w, m in posted if m == drc.WM_LBUTTONDOWN]
        self.assertEqual(downs, [1, 71, 71, 71, 72], "three Run DRC presses, then Cancel once")
        self.assertTrue(any("cancelled" in n for n in outcome.notes), outcome.notes)

    def test_no_repour_message_no_flag(self):
        outcome, posted = self.run_with_prompt([], open_states=[False])
        self.assertTrue(outcome.pressed)
        self.assertFalse(outcome.repour_prompt)


class RepourPromptTest(unittest.TestCase):
    def test_known_by_class_title_and_buttons(self):
        buttons = ["&Run DRC", "Cancel", "Repour Polygons and Run DRC"]
        self.assertTrue(drc.is_repour_prompt("TMessageForm", "Design Rule Check", buttons))
        # in any order, any case
        self.assertTrue(drc.is_repour_prompt("TMessageForm", "Design Rule Check ",
                                             ["repour polygons and run drc", "RUN DRC"]))

    def test_other_windows_are_not_it(self):
        buttons = ["Run DRC", "Cancel", "Repour Polygons and Run DRC"]
        self.assertFalse(drc.is_repour_prompt("#32770", "Design Rule Check", buttons))
        self.assertFalse(drc.is_repour_prompt("TMessageForm", "Confirm", buttons))
        self.assertFalse(drc.is_repour_prompt("TDesignRuleCheckForm", "Design Rule Checker",
                                              ["Run Design Rule Check...", "Cancel"]))
        # a message of that title without the repour choice
        self.assertFalse(drc.is_repour_prompt("TMessageForm", "Design Rule Check", ["OK"]))
        self.assertFalse(drc.is_repour_prompt("TMessageForm", "Design Rule Check", ["Run DRC", "Cancel"]))

    def test_button_key(self):
        self.assertEqual(drc.button_key(" &Run DRC "), "run drc")


BOX = ") expected at Line:2, Char:56.\r\nContinue execution?"


class ScopeBoxesTest(unittest.TestCase):
    """A138: the query compiler's box on a rule scope is cancelled by the
    check, up to a cap, and named in the result."""

    def run_boxes(self, looks, boxes=None, **kw):
        """answer() over the looks, each the boxes up then as (hwnd, text);
        returns the boxes object and the windows cancelled."""
        boxes = boxes or drc.ScopeBoxes()
        cancelled = []
        left = iter(looks)

        async def go():
            task = asyncio.create_task(boxes.answer(poll=0, **kw))
            for _ in range(len(looks) + 5):
                await asyncio.sleep(0)
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        with mock.patch.object(drc.pcb_query, "_error_dialogs", lambda: [(h, s, 0) for h, s in next(left, [])]), \
                mock.patch.object(drc.pcb_query, "_cancel", cancelled.append):
            asyncio.run(go())
        return boxes, cancelled

    def test_each_box_is_cancelled_once(self):
        boxes, cancelled = self.run_boxes([[(1, BOX)], [(1, BOX)], [], [(2, BOX)]])
        self.assertEqual(cancelled, [1, 2])
        self.assertEqual(boxes.texts, [") expected at Line:2, Char:56."], "the same text is named once")
        warning = boxes.warning()["scope_warning"]
        self.assertIn(") expected at Line:2, Char:56.", warning)
        self.assertIn("cannot be taken as checked", warning)
        self.assertNotIn("Continue execution", warning)
        self.assertIn("once each time the board is opened", warning)

    def test_a_box_that_stays_is_pressed_again(self):
        self.assertEqual(self.run_boxes([[(1, BOX)]] * 3, again=0)[1], [1, 1, 1])

    def test_past_the_cap_it_is_left(self):
        boxes, cancelled = self.run_boxes([[(n, BOX)] for n in range(1, 6)], drc.ScopeBoxes(cap=3))
        self.assertEqual(cancelled, [1, 2, 3])
        self.assertFalse(boxes.handles("#32770", BOX))

    def test_another_box_is_left(self):
        boxes, cancelled = self.run_boxes([[(1, "Continue execution? Save first")]])
        self.assertEqual((cancelled, boxes.warning()), ([], {}))
        self.assertFalse(drc.is_scope_box("TMessageForm", BOX))

    def test_handled_only_while_the_check_runs(self):
        # A box open before the check's script runs is not the check's
        boxes = drc.ScopeBoxes()
        self.assertFalse(boxes.handles("#32770", BOX))
        boxes._answering = True
        self.assertTrue(boxes.handles("#32770", BOX))
        self.assertFalse(boxes.handles("#32770", "Save changes?"))


class RunDrcReplyTest(unittest.TestCase):
    """run_drc with the bridge faked: its result, and that of a reply that
    came only after the call ended on a message (A139)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # The long path, as Altium gives it back
        self.dir = Path(main.long_path(tmp.name)) / "prj"
        self.dir.mkdir()
        self.board = self.dir / "b.PcbDoc"
        self.board.write_text("board")
        self.report = self.dir / "Design Rule Check - b.drc"
        self.response = Path(tmp.name) / "response.json"
        last_board = Path(tmp.name) / "last_board.txt"
        last_board.write_text(str(self.board))
        self.commands = []

        async def acquire(timeout):
            return True
        bridge = main.altium_bridge
        lock = mock.Mock(acquire=acquire)
        for target, name, value in ((main, "RESPONSE_FILE", self.response),
                                    (main, "LAST_BOARD_FILE", last_board),
                                    (main, "_message_picture", lambda m: "p.png"),
                                    (main.foreground, "ForegroundGuard", lambda f: mock.MagicMock()),
                                    (drc, "drive_dialog", self.driver),
                                    (bridge, "_exchange_lock", lock), (bridge, "_waiting", None),
                                    (bridge, "execute_command", self.execute)):
            patch = mock.patch.object(target, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    async def driver(self, outcome, progress_file, before_press=None):
        if self.posted:
            before_press()
            outcome.seen = outcome.posted = True
        await asyncio.sleep(60)

    async def execute(self, command, params, handled=None, watcher=None, finish=None, **kw):
        self.commands.append(command)
        self.asked = params.get("max_violations", self.asked)
        await asyncio.sleep(0)   # the driver starts
        if command != "run_drc":
            return {"success": True, "result": {"success": True}}
        if self.left is None:
            if self.writes:
                self.write_report()
            for text in self.boxes:
                with mock.patch.object(drc.pcb_query, "_error_dialogs", lambda: [(1, text, 0)]), \
                        mock.patch.object(drc.pcb_query, "_cancel"):
                    task = asyncio.create_task(watcher(asyncio.Event()))
                    await asyncio.sleep(0.01)
                    task.cancel()
            return self.reply()
        main.altium_bridge._waiting = {"command": command, "request_id": "ab", "mutating": False,
                                       "hwnd": self.left.hwnd, "finish": finish, "answered": []}
        return altium_messages.failure(command, [], self.left, None, False)

    posted, left, boxes, writes = True, None, (), True

    def write_report(self):
        self.report.write_text(REPORT)
        self.report.with_suffix(".html").write_text("page")

    def reply(self, rid="ab"):
        return {"success": True, "request_id": rid, "result": {
            "success": True, "board": str(self.board), "violation_count": self.count or len(self.found),
            "violations": [dict(v) for v in self.found[:self.asked]],
            **({} if self.board_rules is None else {"board_rules": self.board_rules})}}

    board_rules = None      # as the script reads them from the board; None: not read

    # What is on the board; count: more than that; asked: how many the script was asked to list
    count = asked = None
    found = [{"rule": "HoleSize", "description": "Hole Size Constraint: (3mm > 2mm) Via"},
             {"rule": "Sliver", "description": "Minimum Solder Mask Sliver Constraint: (0.1mm < 0.2mm)"}]
    # 40 of a clearance rule, the last one touching, 30 of a width rule, 2
    # nets not routed
    MANY = ([{"rule": "Gap", "description": f"Clearance Constraint: ({(i * 7 % 39) / 100 + 0.01:.2f}mm < 0.5mm) "
                                            f"Between Via {i} And Via"} for i in range(39)]
            + [{"rule": "Gap", "description": "Clearance Constraint: (Collision < 0.5mm) Between Via c And Via"}]
            + [{"rule": "Fat", "description": f"Width Constraint: Track {i} Actual Width = 0.{10 + i}mm, "
                                              "Target Width = 0.09mm"} for i in range(30)]
            + [{"rule": "Open", "description": f"Un-Routed Net Constraint: Net {i}"} for i in range(2)])

    def run_plain(self, **kw):
        self.left = None
        return json.loads(asyncio.run(main.run_drc(None, board_path=str(self.board), **kw)))

    def assert_cut(self, out):
        self.assertEqual(out["listed_by_rule"], {"Gap": 3, "Fat": 3, "Open": 2})
        self.assertEqual(out["found_by_rule"], {"Gap": 40, "Fat": 30, "Open": 2}, out)
        self.assertEqual(out["violation_count"], 72)
        self.assertIn("rules=[", out["list_note"])
        # The furthest past the limit, the worst first
        self.assertEqual([v["description"].split("(")[1].split(" <")[0] for v in out["violations"][:3]],
                         ["Collision", "0.01mm", "0.02mm"])
        self.assertEqual([v["actual_mils"] for v in out["violations"][3:6]], [15.354, 14.961, 14.567])

    def test_without_a_filter_three_violations_a_rule_are_listed(self):
        # A105 (c): 76k characters for 100 violations
        self.found = self.MANY
        self.assert_cut(self.run_plain())

    def test_a_late_reply_is_cut_the_same(self):
        self.found, self.left = self.MANY, self.OTHER
        asyncio.run(main.run_drc(None, board_path=str(self.board)))
        self.assert_cut(self.answer("Yes", up=[self.OTHER])["reply"])

    def test_asked_for_the_list_is_whole(self):
        self.found = self.MANY
        for kw, listed in (({"max_violations": 200}, {"Gap": 40, "Fat": 30, "Open": 2}),
                           ({"rules": ["Gap"]}, {"Gap": 40})):
            with self.subTest(**kw):
                out = self.run_plain(**kw)
                self.assertEqual(out["listed_by_rule"], listed)
                self.assertNotIn("found_by_rule", out)
                self.assertNotIn("list_note", out)

    def test_a_list_cut_by_max_violations_counts_each_rule(self):
        # A167: five of 72 listed, and the other rules went unnamed
        self.found = self.MANY
        every = {"Gap": 40, "Fat": 30, "Open": 2}
        for kw, listed, found in (({"max_violations": 5}, {"Gap": 5}, every),
                                  ({"max_violations": 50}, {"Gap": 40, "Fat": 10}, every),
                                  ({"max_violations": 0}, {}, every),
                                  ({"rules": ["Gap", "Open"], "max_violations": 5}, {"Gap": 5},
                                   {"Gap": 40, "Open": 2})):
            with self.subTest(**kw):
                out = self.run_plain(**kw)
                self.assertEqual(out["listed_by_rule"], listed)
                self.assertEqual(out.get("found_by_rule"), found, out)
                self.assertIn("list is cut", out["list_note"])
                self.assertNotIn("Only the first", out["list_note"])

    def test_a_late_reply_cut_by_max_violations_counts_too(self):
        self.found, self.left = self.MANY, self.OTHER
        asyncio.run(main.run_drc(None, board_path=str(self.board), max_violations=5))
        out = self.answer("Yes", up=[self.OTHER])["reply"]
        self.assertEqual(len(out["violations"]), 5)
        self.assertEqual(out.get("found_by_rule"), {"Gap": 40, "Fat": 30, "Open": 2}, out)

    def test_counts_of_a_stopped_check_are_not_a_rules_total(self):
        self.found = self.MANY

        def write():
            self.report.write_text(REPORT.replace(
                "\n\n", "\n\nERROR : More than 72 violations detected, DRC was stopped\n\n", 1))
            self.report.with_suffix(".html").write_text("page")
        self.write_report = write
        for kw in ({}, {"max_violations": 5}):
            with self.subTest(**kw):
                self.assertIn("not a rule's total", self.run_plain(**kw).get("list_note", ""))

    def test_nothing_cut_says_nothing(self):
        out = self.run_plain()
        self.assertEqual(len(out["violations"]), 2)
        self.assertNotIn("found_by_rule", out)
        self.assertNotIn("list_note", out)

    def test_counts_of_a_part_of_the_violations_say_so(self):
        self.found, self.count = self.MANY, 6000
        for kw in ({}, {"max_violations": 5}, {"max_violations": 200}):
            with self.subTest(**kw):
                note = self.run_plain(**kw).get("list_note", "")
                self.assertIn("first 72 of 6000", note)
                self.assertNotIn("counts them all", note)

    def start(self, message=None, **kw):
        self.left = message
        return json.loads(asyncio.run(main.run_drc(None, board_path=str(self.board), rules=["Hole Size"], **kw)))

    def run_stopped(self, rules):
        """run_drc whose check wrote a report stopped at Altium's limit:
        clearance 3, width 0, hole to hole 0, no line for other rules."""
        head, rest = REPORT.split("\n\n", 1)
        text = (head + "\n\nERROR : More than 2 violations detected, DRC was stopped\n\n"
                + rest.replace("Rule Violations :1", "Rule Violations :0"))

        def write():
            self.report.write_text(text)
            self.report.with_suffix(".html").write_text("page")
        self.write_report = write
        return json.loads(asyncio.run(main.run_drc(None, board_path=str(self.board), rules=rules)))

    # The rules of the board REPORT is of: the stopped check never came to
    # the clearance to vias, nor to the net and the silk rules
    BOARD_RULES = [board_rule(*r) for r in (
        ("Gap", 0, "Clearance Constraint", "Clearance Constraint (Gap=0.15mm) (All),(All)"),
        ("GapVia", 0, "Clearance Constraint", "Clearance Constraint (Gap=0.3mm) (IsVia),(All)"),
        ("GapOff", 0, "Clearance Constraint", "Clearance Constraint (Gap=0.9mm) (IsPad),(All)", False),
        ("Fat", 2, "Width Constraint", "Width Constraint (Min=0.15mm) (Max=3mm) (Preferred=0.15mm) (All)"),
        ("Holes", 52, "Hole To Hole Clearance Constraint",
         "Hole To Hole Clearance (Gap=0.2mm) (IsMicroVia and ((StartLayer = 'Top Layer') and "
         "(StopLayer = 'Inner 1'))),(All)"),
        ("HoleSize", 27, "Hole Size Constraint", "Hole Size Constraint (Min=0.1mm) (Max=2mm) (All)"),
        ("Sliver", 53, "Minimum Solder Mask Sliver Constraint", "Minimum Solder Mask Sliver (Gap=0.2mm) (All),(All)"),
        ("Open", 16, "Un-Routed Net Constraint", "Un-Routed Net Constraint ( (All) )"),
        ("Silk", 54, "Silk To Silk Clearance Constraint", "Silk to Silk (Clearance=0.254mm) (All),(All)"),
        ("Fanout", 39, "Fanout Control", "Fanout Control (Style - Auto) (All)"))]

    def test_a_name_that_matches_no_rule_is_named(self):
        # A160 (a): a misspelt kind read as clean, or as a rule not reached
        self.board_rules = self.BOARD_RULES
        for rules, unknown, count in ((["Clearence"], ["Clearence"], None),
                                      (["Clearence", "Hole Size"], ["Clearence"], 1),
                                      (["Clearence", "Fat"], ["Clearence"], 0),
                                      (["Hole Size"], None, 1),
                                      # a kind as the report, the rules list or the filter spells it, a rule's name
                                      (["silk to silk", "SilkToSilkClearance", "un-routed net", "GAPVIA", "GapOff"],
                                       None, None)):
            with self.subTest(rules=rules):
                out = self.run_plain(rules=rules)
                self.assertEqual(out.get("rules_unknown"), unknown, out)
                self.assertEqual("rules_unknown_note" in out, unknown is not None)
                self.assertEqual(out["matching_count"], count, out)
                self.assertNotIn("rules_not_reached", out)
                self.assertNotIn("board_rules", out)

    def test_a_finished_check_names_a_rule_it_did_not_check(self):
        # A164: the sliver, silk, fanout and clearance-to-via rules are
        # enabled and have no line in REPORT
        self.board_rules, self.found = self.BOARD_RULES, []
        for rules, unchecked, count in (
                (["Silk"], ["Silk"], None),
                (["silk to silk", "Fanout Control"], ["silk to silk", "Fanout Control"], None),
                (["GapVia"], ["GapVia"], None),         # its kind has a line, the rule none
                (["Clearance"], None, 0),               # a kind with a checked rule
                (["Fat", "Silk"], ["Silk"], 0),         # a checked, clean one too
                (["Clearence", "Silk"], ["Silk"], None)):
            with self.subTest(rules=rules):
                out = self.run_plain(rules=rules)
                self.assertEqual(out.get("rules_not_checked"), unchecked, out)
                self.assertEqual("rules_not_checked_note" in out, unchecked is not None)
                self.assertEqual(out["matching_count"], count, out)
        self.assertNotIn("rules_not_checked", self.run_plain())
        # a stopped check says rules_not_reached instead (A95)
        out = self.run_stopped(["Silk"])
        self.assertEqual((out.get("rules_not_checked"), out.get("rules_not_reached")), (None, ["Silk"]), out)

    def test_a_name_whose_rules_are_all_disabled_is_not_checked(self):
        # A168: GapOff is disabled beside enabled clearance rules, HoleOff is
        # the only fanout rule here
        self.board_rules = self.BOARD_RULES[:3] + [
            board_rule("HoleOff", 27, "Hole Size Constraint", "Hole Size Constraint (Max=1mm) (All)", False)]
        self.found = []
        for rules, off, count in ((["GapOff"], ["GapOff"], None),
                                  (["Hole Size"], ["Hole Size"], None),
                                  (["HoleOff", "Clearance"], ["HoleOff"], 0),
                                  (["Clearence", "GapOff"], ["GapOff"], None),
                                  (["Clearance"], None, 0)):
            with self.subTest(rules=rules):
                out = self.run_plain(rules=rules)
                self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (off, count), out)
                if off:
                    self.assertIn("disabled", out["rules_not_checked_note"])
                    self.assertNotIn("no line", out["rules_not_checked_note"])
        # a disabled one and an unchecked one, each told apart
        self.board_rules = self.BOARD_RULES
        out = self.run_plain(rules=["GapOff", "Silk"])
        self.assertEqual(out["rules_not_checked"], ["GapOff", "Silk"], out)
        self.assertIn("of GapOff are all disabled", out["rules_not_checked_note"])
        self.assertIn("of Silk have no line", out["rules_not_checked_note"])
        # a stopped check: disabled, not merely not reached
        out = self.run_stopped(["GapOff", "Un-Routed Net"])
        self.assertEqual((out.get("rules_not_checked"), out.get("rules_not_reached"), out["matching_count"]),
                         (["GapOff"], ["Un-Routed Net"], None), out)
        self.assertNotIn("rules_not_checked", self.run_plain())

    def test_what_was_found_of_an_unchecked_rule_is_counted(self):
        self.board_rules = self.BOARD_RULES
        out = self.run_plain(rules=["Sliver"])
        self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (["Sliver"], 1), out)

    def test_a_late_reply_names_an_unchecked_rule_too(self):
        self.board_rules, self.left, self.found = self.BOARD_RULES, self.OTHER, []
        asyncio.run(main.run_drc(None, board_path=str(self.board), rules=["Silk"]))
        out = self.answer("Yes", up=[self.OTHER])["reply"]
        self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (["Silk"], None), out)

    def test_a_stopped_check_does_not_call_an_unknown_name_not_reached(self):
        self.board_rules = self.BOARD_RULES
        for rules, unknown, missed, count in (
                (["Clearence"], ["Clearence"], None, None),
                (["Clearence", "Un-Routed Net"], ["Clearence"], ["Un-Routed Net"], None),
                (["Clearence", "Sliver"], ["Clearence"], None, 1),
                (["Clearence", "Clearance"], ["Clearence"], None, 0)):
            with self.subTest(rules=rules):
                out = self.run_stopped(rules)
                self.assertEqual((out.get("rules_unknown"), out.get("rules_not_reached")), (unknown, missed), out)
                self.assertEqual(out["matching_count"], count, out)

    def test_no_name_is_called_unknown_when_the_rules_were_not_read(self):
        for self.board_rules in (None, []):
            self.assertNotIn("rules_unknown", self.start())
            for rules in (["Clearence"], None):
                out = self.run_stopped(rules)
                self.assertNotIn("rules_unknown", out)
                self.assertNotIn("rules_not_in_report", out)

    def test_a_late_reply_names_an_unknown_rule_too(self):
        self.board_rules, self.left = self.BOARD_RULES, self.OTHER
        asyncio.run(main.run_drc(None, board_path=str(self.board), rules=["Clearence"]))
        out = self.answer("Yes", up=[self.OTHER])["reply"]
        self.assertEqual((out.get("rules_unknown"), out["matching_count"]), (["Clearence"], None), out)

    def test_a_stopped_check_names_the_rules_without_a_line(self):
        # A160 (b): the hole size and fanout rules are not in the board's
        # batch set, GapOff is disabled
        self.board_rules = self.BOARD_RULES
        board_file(self.board, "0,2,16,52,53,54")
        out = self.run_stopped(None)
        self.assertEqual(out.get("rules_not_in_report"), ["GapVia", "Sliver", "Open", "Silk"], out)
        self.assertIn("unknown, not clean", out["rules_not_in_report_note"])
        self.assertNotIn("board_rules", out)
        # with rules, rules_not_reached says it of those asked for
        self.assertNotIn("rules_not_in_report", self.run_stopped(["Clearance"]))
        # a long list is a count
        self.board_rules = self.BOARD_RULES + [
            board_rule(f"G{i}", 0, "Clearance Constraint", f"Clearance Constraint (Gap={i}mm) (All),(All)")
            for i in range(1, 20)]
        self.assertEqual(self.run_stopped(None)["rules_not_in_report"], 23)

    def test_a_finished_check_names_no_rule_without_a_line(self):
        self.board_rules = self.BOARD_RULES
        board_file(self.board, "0,2,16,52,53,54")
        self.assertNotIn("rules_not_in_report", self.run_plain())

    def test_a_batch_set_not_known_gives_a_count_that_says_so(self):
        self.board_rules = self.BOARD_RULES
        for kinds in (None, "0,16"):    # not read; not the one checked with (a width rule has a line)
            with self.subTest(kinds=kinds):
                if kinds:
                    board_file(self.board, kinds)
                out = self.run_stopped(None)
                self.assertEqual(out.get("rules_not_in_report"), 6, out)
                self.assertIn("does not check", out["rules_not_in_report_note"])

    def test_stopped_report_gives_no_count_for_a_rule_not_reached(self):
        # A95: Altium stops at its limit; a rule it never reached has no
        # line, or a line with 0, and neither is a result
        for rules, not_reached, count in (
                (["Un-Routed Net"], ["Un-Routed Net"], None),       # no line at all
                (["Hole To Hole Clearance"], ["Hole To Hole Clearance"], None),   # a line with 0
                (["Sliver", "Un-Routed Net"], ["Un-Routed Net"], 1),    # one seen, one not
                (["Clearance"], None, 0),                               # a line with violations
                (["HoleSize"], None, 1)):                               # a rule's own name, seen
            with self.subTest(rules=rules):
                out = self.run_stopped(rules)
                self.assertEqual(out.get("rules_not_reached"), not_reached, out)
                self.assertEqual(out["matching_count"], count, out)
                self.assertNotIn(0, [r["violations"] for r in out["report"]["rules"]], out)

    def answer(self, button="", check_ran=True, up=()):
        if check_ran:
            self.write_report()
        self.response.write_text(json.dumps(self.reply()))
        looks = [list(up), []]
        with mock.patch.object(altium_messages, "find", lambda handled=None: looks.pop(0) if looks else []), \
                mock.patch.object(altium_messages, "press", return_value=True), \
                mock.patch.object(altium_messages, "_is_window", return_value=False), \
                mock.patch.object(main.altium_bridge, "_waiting_reply", self.waiting_reply(not up)):
            return json.loads(asyncio.run(main.answer_altium_message(None, button=button)))

    def waiting_reply(self, there):
        """The reply is in only once the button was pressed, unless there."""
        real, asked = main.altium_bridge._waiting_reply, []

        def read():
            asked.append(1)
            return real() if there or len(asked) > 1 else None
        return read

    OTHER = altium_messages.Message(7, "TMessageForm", "Confirm", "", ["&Yes", "&No", "Cancel"])

    def assert_whole(self, out):
        """The tool's own result: filtered, the report read and removed."""
        self.assertTrue(out["success"], out)
        self.assertTrue(out["ran"], out)
        self.assertEqual((out["matching_count"], [v["rule"] for v in out["violations"]]), (1, ["HoleSize"]))
        self.assertEqual(out["report"]["rules_omitted"], 3, out["report"])
        self.assertIs(out["report"]["deleted"], True, out["report"])
        self.assertEqual([p.name for p in self.dir.iterdir()], ["b.PcbDoc"], "the report was left")
        self.assertIn("close_report_document", self.commands)

    def test_a_check_with_no_message(self):
        out = self.start()
        self.assertTrue(out["ran"], out)
        self.assertNotIn("scope_warning", out)
        self.assertNotIn("error", out)

    def test_the_compilers_box_is_in_the_result(self):
        self.boxes = [BOX]
        out = self.start()
        self.assertTrue(out["success"], out)
        self.assertIn(") expected", out["scope_warning"])
        # A156: one box stands for every scope that does not compile
        self.assertIn("At least one rule's scope did not compile", out["scope_warning"])
        self.assertIn("any rule with such a scope cannot", out["scope_warning"])

    def earlier_report(self):
        """A report of an earlier check, made a second before the call."""
        self.report.write_text("an earlier report")
        past = time.time() - 1
        os.utime(self.report, (past, past))
        return self.report.stat().st_mtime_ns

    def test_a_report_made_just_before_the_call_is_not_its_own(self):
        # A157: the check wrote none, and the earlier one was given as its own
        made = self.earlier_report()
        self.writes = False
        out = self.start()
        self.assertTrue(out["ran"], out)
        self.assertNotIn("report", out, out)
        self.assertIn("no report", out["report_note"])
        self.assertEqual((self.report.read_text(), self.report.stat().st_mtime_ns), ("an earlier report", made))

    def test_the_page_of_a_report_that_was_not_written_goes(self):
        # Seen on AD25: the earlier .drc read-only, the page written all the same
        self.earlier_report()
        page = self.report.with_suffix(".html")
        self.write_report = lambda: page.write_text("page")
        self.writes = True
        out = self.start()
        self.assertNotIn("report", out, out)
        self.assertIn("no report", out["report_note"])
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), [self.report.name, "b.PcbDoc"])
        self.assertEqual(self.report.read_text(), "an earlier report")
        self.assertIn("close_report_document", self.commands)

    def test_an_earlier_report_the_check_overwrote_is_its_own(self):
        made = self.earlier_report()
        out = self.start()
        self.assertEqual(out["report"]["rules_omitted"], 3, out)
        self.assertIs(out["report"].get("restored"), True, out)
        self.assertNotIn("report_note", out)
        self.assertEqual((self.report.read_text(), self.report.stat().st_mtime_ns), ("an earlier report", made))

    def test_overwritten_with_the_same_file_time_is_its_own(self):
        # A file system with coarse times: only the content tells
        made = self.earlier_report()
        write = self.write_report

        def same_time():
            write()
            os.utime(self.report, ns=(made, made))
        self.write_report = same_time
        out = self.start()
        self.assertEqual(out["report"]["rules_omitted"], 3, out)
        self.assertEqual(self.report.read_text(), "an earlier report")

    def test_reply_after_the_button_is_the_tools(self):
        for posted in (True, False):    # the message came after the dialog, or before it
            with self.subTest(posted=posted):
                self.posted, self.commands = posted, []
                first = self.start(self.OTHER)
                self.assertFalse(first["success"])
                self.assertIn("left open", first["error"])
                out = self.answer("Yes", up=[self.OTHER])
                self.assertEqual(out["outcome"], "replied", out)
                self.assertIn("reported success", out["note"])
                self.assertIsNone(main.altium_bridge._waiting)
                self.assert_whole(out["reply"])

    def test_reply_found_by_the_listing_is_the_tools(self):
        self.posted = False
        self.start(self.OTHER)
        out = self.answer()
        self.assertEqual((out["messages"], out["command"]), ([], "run_drc"))
        self.assert_whole(out["reply"])

    def test_ran_is_judged_again_not_assumed(self):
        # The Run press was sent, but the answer cancelled the check: no
        # report, and the reply's violations are not a result
        self.start(self.OTHER)
        out = self.answer("Cancel", check_ran=False, up=[self.OTHER])
        self.assertIs(out["reply"]["ran"], False, out)
        self.assertIs(out["reply"]["success"], False, out)
        self.assertNotIn("report", out["reply"])
        self.assertIn("not known to have run", out["note"])

    def test_an_earlier_report_does_not_show_that_it_ran(self):
        self.posted = False
        self.write_report()
        self.start(self.OTHER)
        out = self.answer("Cancel", check_ran=False, up=[self.OTHER])
        self.assertIs(out["reply"]["ran"], False, out)
        self.assertTrue(self.report.is_file(), "the user's earlier report is gone")

    def test_a_compilers_box_the_caller_answered_is_warned_of(self):
        self.start(self.OTHER)
        box = altium_messages.Message(8, "#32770", "X2", BOX, ["OK", "Cancel"])
        out = self.answer("Cancel", up=[box])
        self.assertIn(") expected", out["reply"]["scope_warning"], out)


class ViolationTest(unittest.TestCase):
    def test_measurement_from_the_descriptor(self):
        self.assertEqual(drc.measurement("Clearance Constraint: (0.659mm < 1.27mm) Between Via (91.6mm,65.4mm)"),
                         {"kind": "Clearance Constraint", "actual_mils": 25.945, "limit_mils": 50.0,
                          "comparison": "<"})
        w = drc.measurement("Width Constraint: Track (9mm,44.2mm)(12.475mm,47.675mm) on SIG Actual Width = "
                            "0.125mm, Target Width = 0.254mm")
        self.assertEqual((w["actual_mils"], w["limit_mils"], w["comparison"]), (4.921, 10.0, "<"))
        self.assertEqual(drc.measurement("Un-Routed Net Constraint: Net GND Between Pad"),
                         {"kind": "Un-Routed Net Constraint"})

    def test_measurement_with_both_units(self):
        # A163: Altium writes a value close to its limit in both units
        for text, want in (
                ("Clearance Constraint: (0.3043mm (11.9808mil) < 0.3048mm (12mil)) Between Pad", (11.981, 12.0, "<")),
                ("Clearance Constraint: (0.2504mm (9.86mil) < 0.254mm (10mil)) Between Pad", (9.86, 10.0, "<")),
                ("Clearance Constraint: (11.9808mil (0.3043mm) < 12mil (0.3048mm)) Between Pad", (11.981, 12.0, "<")),
                ("Clearance Constraint: (0.3043mm (11.9808mil) < 12mil) Between Pad", (11.981, 12.0, "<")),
                ("Hole Size Constraint: (2.0004mm (78.756mil) > 2mm) Via", (78.756, 78.74, ">")),
                ("Width Constraint: Track (9mm,44.2mm) on SIG Actual Width = 0.3043mm (11.9808mil), "
                 "Target Width = 0.3048mm (12mil)", (11.981, 12.0, "<"))):
            with self.subTest(text):
                m = drc.measurement(text)
                self.assertEqual((m.get("actual_mils"), m.get("limit_mils"), m.get("comparison")), want)
        self.assertNotIn("actual_mils", drc.measurement("Clearance Constraint: (Collision < 0.3048mm (12mil))"))

    def test_a_long_descriptor_is_read_in_time(self):
        for part in ("(", "( ", "(0.3mm", "(0.3mm (", "(0.3mm (1mil) ", "(0.3mm (1mil) < ", "Actual ",
                     "Actual Width = 0.3mm (", "Actual Width = 0.3mm (1mil), Target ", "1", " "):
            for head in ("K: ", "K: (0.3mm", "K: Actual Width = 0.3mm"):
                text = head + part * (100000 // len(part))
                start = time.perf_counter()
                drc.measurement(text)
                took = time.perf_counter() - start
                with self.subTest(head=head, part=part):
                    self.assertLess(took, 0.5)

    def test_filters(self):
        v = {"rule": "Clearance_GND", "kind": "Clearance Constraint", "x_mils": 100, "y_mils": 100,
             "primitive1": {"net": "GND", "x_mils": 95, "y_mils": 100},
             "primitive2": {"net": "CLK", "x_mils": 300, "y_mils": 300}}
        self.assertTrue(drc.matches(v, rules=["clearance"]))
        self.assertFalse(drc.matches(v, rules=["width"]))
        self.assertTrue(drc.matches(v, nets=["clk"]))
        self.assertFalse(drc.matches(v, nets=["5V"]))
        self.assertTrue(drc.matches(v, area=[250, 250, 350, 350]))    # by an object's position
        self.assertFalse(drc.matches(v, area=[500, 500, 600, 600]))

    def test_rules_match_whole_names_and_kinds(self):
        def viol(rule, description):
            return {"rule": rule, "description": description, **drc.measurement(description)}

        gnd = viol("Clearance_GND", "Clearance Constraint: (0.1mm < 0.152mm) Between Via (1mm,1mm) And Via")
        holes = viol("HoleToHoleClearance", "Hole To Hole Clearance (Gap=0.1mm): (0.05mm < 0.1mm) Between Pad")
        edge = viol("BoardOutlineClearance", "Board Outline Clearance(Outline Edge): (Collision < 25mil) Between")
        net = viol("UnRoutedNet", "Un-Routed Net Constraint: Net GND Between Pad U1-1 And Pad U1-2")
        self.assertEqual(edge["kind"], "Board Outline Clearance")
        # a kind picks every rule of that kind, a name only its rule
        self.assertTrue(drc.matches(gnd, rules=["Clearance"]))
        self.assertTrue(drc.matches(gnd, rules=["clearance_gnd"]))
        self.assertFalse(drc.matches(holes, rules=["Clearance"]))
        self.assertFalse(drc.matches(edge, rules=["Clearance"]))
        self.assertTrue(drc.matches(holes, rules=["Hole To Hole Clearance"]))
        self.assertTrue(drc.matches(edge, rules=["BoardOutlineClearance"]))
        self.assertTrue(drc.matches(net, rules=["Un-Routed Net"]))
        self.assertTrue(drc.matches(net, rules=["unroutednet constraint"]))
        self.assertFalse(drc.matches(net, rules=["Net"]))
        # a name of letters outside a-z is a name too
        self.assertTrue(drc.matches(viol("\u95f4\u8ddd", "Clearance Constraint: x"), rules=["\u95f4\u8ddd"]))


class SilkDistanceTest(unittest.TestCase):
    """A174: a silk violation's distance is the one Altium's own text gives."""
    TRACK = ('Silk To Silk Clearance Constraint: (%s < 0.762mm) Between Text "U1" (55.4mm,25.4mm) on TopOverlay '
             'And Track (55mm,25.3mm)(55mm,26.5mm) on TopOverlay Silk Text to Silk Clearance [0.177mm]')
    EDGE = 'Board Outline Clearance(Outline Edge): (%s < 0.2mm) Between Board Edge And Text "U1" (28mm,13mm)'

    def test_check_silkscreen(self):
        found = [{"rule": "silk_to_silk", "violation": self.TRACK % figure}
                 for figure in ("0.177mm", "29.596mil", "Collision")]
        found += [{"rule": "board_edge", "violation": self.EDGE % figure} for figure in ("0.076mm", "Collision")]
        found += [{"rule": "silk_to_mask"}, {"rule": "silk_to_silk", "violation": "no figure"}]
        drc.silk_distances(found)
        self.assertEqual([v.get("distance_mils") for v in found], [6.97, 29.6, 0, 2.99, None, None, None])
        self.assertFalse(any("violation" in v for v in found))

    def test_which_rule(self):
        def distance(kind, given, violation="", a="text"):
            result = {"object_a": {"kind": a}, "object_b": {"kind": "track"}, "distance_mils": given}
            if violation:
                result["violation"] = violation
            drc.rule_distance(kind, result)
            return {k: v for k, v in result.items() if not k.startswith("object")}

        self.assertEqual(distance("silk_to_silk", 5, self.TRACK % "0.177mm"), {"distance_mils": 6.969})
        self.assertEqual(distance("silk_to_silk", 0, self.TRACK % "Collision"), {"distance_mils": 0})
        self.assertEqual(distance("silk_to_mask", 99999, self.TRACK % "0.177mm"), {"distance_mils": 6.969})
        # A pair that passes has no violation to read
        self.assertEqual(distance("silk_to_silk", 50), {"distance_to_text_box_mils": 50})
        self.assertEqual(distance("silk_to_silk", 50, a="arc"), {"distance_mils": 50})
        self.assertEqual(distance("silk_to_mask", 99999), {})
        # The clearance rule itself takes a copper text by its box
        self.assertEqual(distance("clearance", 9, "Clearance Constraint: (0.229mm < 0.508mm) Between Text"),
                         {"distance_mils": 9})
        one = {"object_a": {"kind": "track"}, "violation": "Width Constraint: x"}
        drc.rule_distance("width", one)
        self.assertEqual(one, {"object_a": {"kind": "track"}})


if __name__ == "__main__":
    unittest.main()
