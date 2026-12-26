"""Live test of run_drc in a running Altium Designer. A17: a check that
finds violations leaves a saved, unchanged board unmodified (Altium's check
marked it modified whenever it found any), and a board with unsaved changes
still modified. A18: a check answered before the dialog driver saw the
dialog close is still a check that ran. A19: a check of a board in a
freshly opened project leaves the project file unmodified too (the check
adds its report to the project's generated documents), a project with an
unsaved change stays marked, and get_project_info says which. A20: with
"rules" the report lists only the rules asked for. A5: a check leaves the
project folder as it found it (Altium's report, and the outputs folder it
made for it, are deleted once read, unless keep_report), and a compile
call leaves no file in it. A21: after copper under a pour was deleted,
Altium answers the Run press with a "Design Rule Check" message (Run DRC,
Cancel, Repour Polygons and Run DRC); the check presses Run DRC, leaves the
pours as they are and says the message was met. A139: that message taken for
one run_drc does not know, so left open: once answer_altium_message has
answered it, the reply is the tool's own. A160: a name in "rules" that is
no rule of the board is named as such, and a stopped check names the enabled
rules its report has no line for. A163: a violation whose values Altium
writes in both units has them as numbers.

See tests/live_altium.py for how to run it. It works on copies of the small
WiFi board of the "Mini PC" example Altium installs (skipped when it is not
there), given a via-to-via clearance rule it fails, and saved once; A19's
tests on a copy of the board's whole project folder.
"""
import asyncio
import json
import os
import re
import shutil
import stat
import struct
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.live_altium import (LIVE, SKIP_REASON, check_scripts_are_this_checkouts, close, close_all_under, listing,
                               modified, open_board, open_project, remove_folder, script, tool)

if LIVE:
    import drc
    import main
    import pythoncom
    import win32api
    import win32con
    import win32gui
    from win32com import storagecon

WIFI = Path(r"C:\Users\Public\Documents\Altium\AD25\Examples\Mini PC\Mini PC - WiFi\WiFi.PcbDoc")


class HoldReport:
    """Holds a report's file open, so that it cannot be deleted (WinError 32),
    from the moment it appears: for `seconds`, or until release()."""

    def __init__(self, path, seconds=None):
        self.path, self.seconds, self.held = Path(path), seconds, False
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        while not self.stop.is_set():
            try:
                f = open(self.path, "rb")
            except OSError:
                time.sleep(0.02)
                continue
            self.held = True
            self.stop.wait(self.seconds)
            f.close()
            return

    def release(self):
        self.stop.set()
        self.thread.join(10)


# The violations on the focused board, counted by rule
VIOLATIONS = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  V     : IPCB_Violation;
  Names : TStringList;
  I     : Integer;
begin
Board := PCBServer.GetCurrentPCBBoard;
Names := TStringList.Create;
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eViolationObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
V := Iter.FirstPCBObject;
while V <> nil do
begin
  I := StrToIntDef(Names.Values[V.Rule.Name], 0);
  Names.Values[V.Rule.Name] := IntToStr(I + 1);
  V := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
for I := 0 to Names.Count - 1 do
begin
  if I > 0 then ResultText := ResultText + ', ';
  ResultText := ResultText + '"' + Names.Names[I] + '": ' + Names.Values[Names.Names[I]];
end;
ResultText := '{' + ResultText + '}';
Names.Free;
end;"""


# The rules of the board at a path, each "name~kind~enabled~descriptor^"; not
# of the board in front: after a check that keeps its report that is none
RULES = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  R     : IPCB_Rule;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eRuleObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
R := Iter.FirstPCBObject;
while R <> nil do
begin
  ResultText := ResultText + R.Name + '~' + IntToStr(R.RuleKind) + '~' + BoolToStr(R.DRCEnabled, True) + '~' +
                R.Descriptor + '^';
  R := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
end;"""
# The kinds the WiFi board's batch DRC checks (RULESETTOCHECK in its file)
WIFI_BATCH = {0, 1, 2, 3, 4, 5, 6, 15, 16, 18, 19, 21}

# Turns off the named rule and every hole size rule of the board at a path,
# by DRCEnabled: the rules editor's checkbox, saved in the file (Enabled is
# another property, and is not saved)
DISABLE = """var
  Board : IPCB_Board;
  Iter  : IPCB_BoardIterator;
  R     : IPCB_Rule;
  Found : TInterfaceList;
  I     : Integer;
begin
Board := PCBServer.GetPCBBoardByPath('%s');
Found := TInterfaceList.Create;
Iter := Board.BoardIterator_Create;
Iter.AddFilter_ObjectSet(MkSet(eRuleObject));
Iter.AddFilter_LayerSet(AllLayers);
Iter.AddFilter_Method(eProcessAll);
R := Iter.FirstPCBObject;
while R <> nil do
begin
  if (R.RuleKind = eRule_MaxMinHoleSize) or (R.Name = '%s') then Found.Add(R);
  R := Iter.NextPCBObject;
end;
Board.BoardIterator_Destroy(Iter);
PCBServer.PreProcess;
for I := 0 to Found.Count - 1 do
begin
  R := Found.Items[I];
  PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
  R.DRCEnabled := False;
  PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
end;
PCBServer.PostProcess;
Found.Free;
end;"""


def batch_rules(board):
    """The descriptor of each enabled rule of the WiFi copy at board that its
    batch DRC checks, by the rule's name, read by script."""
    rules = [r.strip("\r\n").split("~", 3) for r in script(RULES % board).split("^") if r.strip()]
    return {name: " ".join(text.split()) for name, kind, enabled, text in rules
            if enabled == "True" and int(kind) in WIFI_BATCH}


def add_to_batch(board, kinds):
    """Add rule kinds to those the closed board file's batch DRC checks (the
    WiFi board's leave the silkscreen kinds out)."""
    mode = storagecon.STGM_READWRITE | storagecon.STGM_SHARE_EXCLUSIVE
    root = pythoncom.StgOpenStorage(board, None, mode)
    options = root.OpenStorage("Design Rule Checker Options6", None, mode, None, 0)
    stream = options.OpenStream("Data", None, mode, 0)
    body = stream.Read(stream.Stat()[2])[4:]
    added = "".join(f",{k}" for k in sorted(kinds)).encode()
    body, found = re.subn(rb"(\|RULESETTOCHECK=[^|\x00]*)", lambda m: m.group(1) + added, body)
    assert found == 1, "the board's file holds no list of checked kinds"
    stream.SetSize(len(body) + 4)
    stream.Seek(0, 0)
    stream.Write(struct.pack("<I", len(body)) + body)


def report_documents(folder):
    """The reports' documents Altium has open under folder, read by script
    (a report is open under a file:/// name)."""
    out = script("var\n  I, J : Integer;\n  M : IServerModule;\n  D : IServerDocument;\nbegin\n"
                 "for I := 0 to Client.Count - 1 do\nbegin\n"
                 "  M := Client.ServerModule[I];\n"
                 "  for J := 0 to M.DocumentCount - 1 do\n  begin\n"
                 "    D := M.Documents[J];\n"
                 f"    if (Pos(UpperCase('{folder}'), UpperCase(D.FileName)) > 0) and "
                 "(Pos('DESIGN RULE CHECK', UpperCase(D.FileName)) > 0) then\n"
                 "      ResultText := ResultText + D.FileName + '|';\n"
                 "  end;\nend;\nend;")
    return [name for name in out.split("|") if name.strip()]


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveDrcTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        # Altium is given the long path: the one it reports back
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="drc_live_")))
        self.addCleanup(remove_folder, tmp)
        self.board = str(tmp / "drc.PcbDoc")
        shutil.copyfile(WIFI, self.board)
        open_board(self.board)
        # The board, and the reports the checks opened
        self.addCleanup(close_all_under, str(tmp))
        rule = tool(main.create_pcb_rule(None, "clearance", "LiveViaGap", {"gap_mils": 40}, "IsVia", "IsVia",
                                         board_path=self.board))
        self.assertTrue(rule.get("success"), rule)

    def save_and_reopen(self):
        saved = script(f"Obj1 := Client.GetDocumentByPath('{self.board}');\n"
                       "ResultText := BoolToStr(Obj1.DoFileSave(''), True);").strip()
        self.assertEqual(saved, "True")
        close(self.board)
        open_board(self.board)

    def test_check_leaves_a_saved_board_unmodified(self):
        self.save_and_reopen()
        self.assertFalse(modified(self.board), "the board is freshly opened")
        out = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(out["success"], out)
        self.assertTrue(out["ran"], out)
        self.assertGreater(out["violation_count"], 0, "the rule should fail on the board's vias")
        self.assertFalse(modified(self.board), "the check left the board modified")
        self.assertFalse(out["board_modified"])

    def test_ran_when_the_reply_beats_the_close_check(self):
        # A18: a small board is checked and answered within the quarter
        # second the driver waits after its press. The close is hidden from
        # the driver here, so it is always stopped with the press sent and
        # the close unseen, as it was then by chance.
        import drc
        with mock.patch.object(drc, "_is_open", return_value=True):
            out = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(out["ran"], out)
        self.assertTrue(out["success"], out)
        self.assertIn("report", out, "the report this check wrote is its result")

    def test_a_rule_not_reached_before_the_limit_is_not_given_as_clean(self):
        # A95: width violations fill Altium's limit first; the clearance
        # rules, which have violations, gave matching_count 0
        rule = tool(main.create_pcb_rule(None, "width", "LiveFat",
                                         {"min_mils": 100, "max_mils": 200, "preferred_mils": 150},
                                         "All", board_path=self.board))
        self.assertTrue(rule.get("success"), rule)
        out = tool(main.run_drc(None, board_path=self.board, rules=["Clearance"], keep_report=True))
        self.assertTrue(out["ran"], out)
        # What Altium wrote: stopped, with no clearance violation in it
        report = drc.parse_report(Path(out["report"]["path"]).read_text(errors="replace"))
        self.assertTrue(report["stopped"], report)
        self.assertEqual([r for r in report["rules"] if drc.rule_key(drc._kind(r["rule"])) == "clearance"
                          and r["violations"]], [], report)
        self.assertIsNone(out["matching_count"], f"0 reads as clean: {out}")
        self.assertEqual(out["rules_not_reached"], ["Clearance"], out)

    def fill_the_limit(self):
        """A width rule whose violations stop the check before the clearance
        rules."""
        rule = tool(main.create_pcb_rule(None, "width", "LiveFat",
                                         {"min_mils": 100, "max_mils": 200, "preferred_mils": 150},
                                         "All", board_path=self.board))
        self.assertTrue(rule.get("success"), rule)

    def test_a_name_that_matches_no_rule_is_named(self):
        # A160 (a): matching_count 0 for a misspelt kind on a finished check,
        # and rules_not_reached naming it on a stopped one
        def check(rules):
            out = tool(main.run_drc(None, board_path=self.board, rules=rules))
            self.assertTrue(out["ran"], out)
            self.assertNotIn("board_rules", out)
            return out

        out = check(["Clearence"])
        self.assertEqual((out.get("rules_unknown"), out["matching_count"]), (["Clearence"], None), out)
        self.assertNotIn("complete", out)
        out = check(["Clearence", "LiveViaGap"])
        self.assertEqual(out.get("rules_unknown"), ["Clearence"], out)
        self.assertGreater(out["matching_count"], 0, out)
        # every rule by its name, and by its kind as Altium's descriptor and
        # get_pcb_rules spell it, is a rule of the board
        rules = tool(main.get_pcb_rules(None))
        names = [n for r in rules for n in (r["name"], r["rule_kind"], drc._kind(r["constraint"]))]
        self.assertGreater(len(names), 60, "the board's rules")
        self.assertNotIn("rules_unknown", check(names))
        self.fill_the_limit()
        out = check(["Clearence", "Clearance"])
        self.assertIs(out.get("complete"), False, out)
        self.assertEqual((out.get("rules_unknown"), out.get("rules_not_reached"), out["matching_count"]),
                         (["Clearence"], ["Clearance"], None), out)

    def test_a_stopped_check_names_the_rules_without_a_line(self):
        # A160 (b): the clearance rules, with no line in the stopped report,
        # were not named
        def check():
            out = tool(main.run_drc(None, board_path=self.board, keep_report=True))
            self.assertTrue(out["ran"], out)
            report = drc.parse_report(Path(out["report"]["path"]).read_text(errors="replace"))
            return out, {" ".join(r["rule"].split()) for r in report["rules"]}, report["stopped"]

        out, lines, stopped = check()
        self.assertFalse(stopped, out)
        # What the fix rests on: a finished report has one line a rule of the
        # board's batch set, the rule's Descriptor
        self.assertEqual(lines, set(batch_rules(self.board).values()))
        self.assertNotIn("rules_not_in_report", out)
        self.fill_the_limit()
        out, lines, stopped = check()
        self.assertTrue(stopped, out)
        absent = sorted(name for name, text in batch_rules(self.board).items() if text not in lines)
        self.assertIn("LiveViaGap", absent, "the clearance rules should not be reached")
        self.assertEqual(sorted(out.get("rules_not_in_report", [])), absent, out)

    def test_a_rule_the_batch_drc_does_not_check_is_not_given_as_clean(self):
        # A164: the board's batch set has no hole size rules (kind 27), so a
        # finished check gave matching_count 0 for a rule the board fails
        rule = tool(main.create_pcb_rule(None, "hole_size", "LiveHole", {"min_mils": 1, "max_mils": 5},
                                         "All", board_path=self.board))
        self.assertTrue(rule.get("success"), rule)

        def check(**kw):
            out = tool(main.run_drc(None, board_path=self.board, **kw))
            self.assertTrue(out["ran"], out)
            self.assertNotIn("complete", out)
            return out

        out = check(rules=["LiveHole"], keep_report=True)
        # What Altium wrote: a finished check, with no hole size line
        report = drc.parse_report(Path(out["report"]["path"]).read_text(errors="replace"))
        kinds = {drc.rule_key(drc._kind(r["rule"])) for r in report["rules"]}
        self.assertFalse(report["stopped"], report)
        self.assertNotIn("holesize", kinds, report)
        self.assertIn("shortcircuit", kinds, report)
        self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (["LiveHole"], None), out)
        # by its kind too
        out = check(rules=["Hole Size"])
        self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (["Hole Size"], None), out)
        # a checked and clean kind stays 0
        out = check(rules=["Short-Circuit"])
        self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (None, 0), out)
        out = check(rules=["LiveHole", "Short-Circuit"])
        self.assertEqual((out.get("rules_not_checked"), out["matching_count"]), (["LiveHole"], 0), out)
        out = check(rules=["LiveHole", "LiveViaGap", "Clearence"])
        self.assertEqual((out.get("rules_not_checked"), out.get("rules_unknown")),
                         (["LiveHole"], ["Clearence"]), out)
        self.assertGreater(out["matching_count"], 0, out)
        self.assertNotIn("rules_not_checked", check())

    def test_a_disabled_rule_is_not_given_as_clean(self):
        # A168: matching_count 0, nothing said, for rules all disabled
        rule = tool(main.create_pcb_rule(None, "hole_size", "LiveHole", {"min_mils": 1, "max_mils": 5},
                                         "All", board_path=self.board))
        self.assertTrue(rule.get("success"), rule)
        script(DISABLE % (self.board, "LiveViaGap"))
        self.save_and_reopen()      # as on a board opened from its file
        rows = [r.strip().split("~", 3) for r in script(RULES % self.board).split("^") if r.strip()]
        self.assertLessEqual({"LiveHole", "LiveViaGap"}, {r[0] for r in rows if r[2] != "True"}, rows)
        self.assertEqual([r for r in rows if r[1] == "27" and r[2] == "True"], [], "a hole size rule is on")

        def check(**kw):
            out = tool(main.run_drc(None, board_path=self.board, **kw))
            self.assertTrue(out["ran"], out)
            return out

        def named(out):
            return out.get("rules_not_checked"), out["matching_count"]

        # a kind with every rule disabled
        out = check(rules=["Hole Size"], keep_report=True)
        # What Altium wrote: a rule that is off has "(Disabled)" in its line
        # and 0, or no line (hole size, not in the board's batch set)
        report = drc.parse_report(Path(out["report"]["path"]).read_text(errors="replace"))
        lines = {r["rule"]: r["violations"] for r in report["rules"]}
        self.assertEqual([t for t in lines if t.startswith("Hole Size")], [], lines)
        self.assertEqual([v for t, v in lines.items() if "(IsVia),(IsVia)" in t and drc.DISABLED in t], [0], lines)
        self.assertEqual(named(out), (["Hole Size"], None), out)
        self.assertIn("disabled", out["rules_not_checked_note"])
        self.assertNotIn("no line", out["rules_not_checked_note"])
        # a disabled rule's own name, its kind still checked
        out = check(rules=["LiveViaGap"])
        self.assertEqual(named(out), (["LiveViaGap"], None), out)
        out = check(rules=["LiveViaGap", "Short-Circuit", "Clearence"])
        self.assertEqual(named(out), (["LiveViaGap"], 0), out)
        self.assertEqual(out.get("rules_unknown"), ["Clearence"], out)
        self.assertNotIn("rules_not_checked", check(rules=["Clearance"]))
        self.assertNotIn("rules_not_checked", check())
        # and on a stopped check, where it is not one that was not reached
        self.fill_the_limit()
        out = check(rules=["LiveViaGap", "Clearance"])
        self.assertIs(out.get("complete"), False, out)
        self.assertEqual((named(out), out.get("rules_not_reached")),
                         ((["LiveViaGap"], None), ["Clearance"]), out)

    def test_a_violation_in_both_units_has_its_numbers(self):
        # A163: "(0.3043mm (11.9808mil) < 0.3048mm (12mil))" was not read
        rule = tool(main.create_pcb_rule(None, "clearance", "LivePadGap", {"gap_mils": 12}, "IsPad", "IsVia",
                                         board_path=self.board))
        self.assertTrue(rule.get("success"), rule)
        out = tool(main.run_drc(None, board_path=self.board, rules=["LivePadGap"]))
        self.assertTrue(out["ran"], out)
        both = [v for v in out["violations"] if "mil) <" in v["description"]]
        self.assertTrue(both, f"Altium wrote none in both units: {[v['description'] for v in out['violations']]}")
        for v in both:
            self.assertEqual((v.get("limit_mils"), v.get("comparison")), (12.0, "<"), v)
            # The mils Altium wrote (A167), not the rounded millimetres'
            self.assertAlmostEqual(v["actual_mils"], float(v["description"].split("mm (")[1].split("mil")[0]),
                                   delta=0.0006)

    def test_without_a_filter_three_violations_a_rule_are_listed(self):
        # A105 (c): 76k characters for 100 violations. The width rule's 16
        # and the via rule's 8 are under this board's limit of 30
        rule = tool(main.create_pcb_rule(None, "width", "LiveFat",
                                         {"min_mils": 100, "max_mils": 200, "preferred_mils": 150},
                                         "InNet('GND')", board_path=self.board))
        self.assertTrue(rule.get("success"), rule)

        def check(**kw):
            """The reply as a session gets it, and its size."""
            start = time.monotonic()
            sent = asyncio.run(main.mcp.call_tool("run_drc", {"board_path": self.board, **kw}))
            sent = sent[0] if isinstance(sent, tuple) else sent
            text = "".join(c.text for c in sent)
            print(f"run_drc {kw}: {len(text)} characters, {time.monotonic() - start:.1f} s", flush=True)
            return json.loads(text), len(text)

        out, size = check()
        self.assertTrue(out["ran"], out.get("error"))
        whole, whole_size = check(max_violations=5000)
        on_board = json.loads(script(VIOLATIONS))
        self.assertGreater(min(on_board.values()), 3, on_board)
        self.assertEqual(whole["listed_by_rule"], on_board, "a given max_violations lists as before")
        self.assertNotIn("found_by_rule", whole)
        self.assertEqual(out["listed_by_rule"], {r: min(n, 3) for r, n in on_board.items()},
                         f"{size} characters")
        self.assertEqual(out["found_by_rule"], on_board)
        self.assertEqual(out["violation_count"], sum(on_board.values()))
        for name in on_board:
            past = [[abs(v["limit_mils"] - v["actual_mils"]) for v in reply["violations"]
                     if v["rule"] == name and "actual_mils" in v] for reply in (whole, out)]
            self.assertEqual(past[1], sorted(past[0], reverse=True)[:3], name)
        self.assertLess(size, whole_size / 2)

    def test_a_list_cut_by_max_violations_counts_each_rule(self):
        # A167 (a): the rules past the cut went unnamed
        rule = tool(main.create_pcb_rule(None, "width", "LiveFat",
                                         {"min_mils": 100, "max_mils": 200, "preferred_mils": 150},
                                         "InNet('GND')", board_path=self.board))
        self.assertTrue(rule.get("success"), rule)
        out = tool(main.run_drc(None, board_path=self.board, max_violations=5))
        self.assertTrue(out["ran"], out.get("error"))
        on_board = json.loads(script(VIOLATIONS))
        self.assertGreater(len(on_board), 1, on_board)
        self.assertEqual(len(out["violations"]), 5)
        self.assertEqual(sum(out["listed_by_rule"].values()), 5)
        self.assertEqual(out.get("found_by_rule"), on_board, out.get("list_note"))
        self.assertIn(f"5 of {sum(on_board.values())}", out["list_note"])

    def test_report_lists_only_the_rules_asked_for(self):
        # A20: the filter used to narrow the violations and leave the
        # report's per-rule counts at all the board's rules
        full = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(full["ran"], full)
        kinds = {drc.rule_key(drc._kind(r["rule"])) for r in full["report"]["rules"]}
        self.assertGreater(len(kinds), 2, "the report lists the board's rules")
        self.assertIn("clearance", kinds)
        self.assertNotIn("rules_omitted", full["report"], "without rules the report is whole")
        # a kind that is not the via rule's (the violations it filters to
        # are none, the case that cost the most)
        out = tool(main.run_drc(None, board_path=self.board, rules=["Width"]))
        self.assertTrue(out["ran"], out)
        self.assertEqual(out["matching_count"], 0, out)
        rules = out["report"]["rules"]
        self.assertTrue(rules, "the board has width rules")
        self.assertEqual({drc.rule_key(drc._kind(r["rule"])) for r in rules}, {"width"}, rules)
        self.assertEqual(out["report"]["rules_omitted"], len(full["report"]["rules"]) - len(rules))
        self.assertEqual(out["report"]["violations"], full["report"]["violations"],
                         "the totals are the check's")
        # the via rule's own kind: its entries, with the violations the rule found
        out = tool(main.run_drc(None, board_path=self.board, rules=["Clearance"]))
        rules = out["report"]["rules"]
        self.assertEqual({drc.rule_key(drc._kind(r["rule"])) for r in rules}, {"clearance"}, rules)
        self.assertGreater(sum(r["violations"] for r in rules), 0, rules)
        self.assertGreater(out["matching_count"], 0, out)

    def test_a_silk_rules_rows_are_in_the_report(self):
        # A173: a silk to silk rule's rows lead with other words than its
        # violations, and "rules" naming it left them out
        close(self.board)
        add_to_batch(self.board, {54, 55})     # silk to solder mask, silk to silk
        open_board(self.board)
        rule = tool(main.create_pcb_rule(None, "silk_to_silk", "LiveSilk", {"gap_mils": 20},
                                         board_path=self.board))
        self.assertTrue(rule.get("success"), rule)
        out = tool(main.run_drc(None, board_path=self.board, rules=["LiveSilk"]))
        self.assertTrue(out["ran"], out)
        found = json.loads(script(VIOLATIONS)).get("LiveSilk", 0)
        self.assertGreater(found, 0, "the rule should fail on the board's silkscreen")
        rows = out["report"]["rules"]
        self.assertEqual({drc._kind(r["rule"]) for r in rows}, {"Silk to Silk"}, out["report"])
        self.assertIn(found, [r["violations"] for r in rows], rows)

    def test_check_of_the_focused_board_leaves_its_folder_as_found(self):
        # A5, a board under Free Documents, named by no board_path: the
        # report beside it goes
        self.save_and_reopen()
        folder = Path(self.board).parent
        before = listing(folder)
        out = tool(main.run_drc(None))
        self.assertTrue(out["ran"], out)
        self.assertEqual(out["board"].lower(), self.board.lower(), out)
        self.assertEqual(listing(folder), before, "the check left its report beside the board")
        self.assertIs(out["report"].get("deleted"), True, out["report"])
        self.assertFalse(modified(self.board), "the check left the board modified")

    def test_a_report_made_just_before_the_call_is_not_its_own(self):
        # A157: an earlier report Altium cannot overwrite, made just before
        # the call, was given as this check's report
        self.save_and_reopen()
        folder = Path(self.board).parent
        earlier = folder / "Design Rule Check - drc.drc"
        earlier.write_text("an earlier report")
        os.chmod(earlier, stat.S_IREAD)
        self.addCleanup(os.chmod, earlier, stat.S_IWRITE)
        before = listing(folder)
        out = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(out["ran"], out)
        self.assertNotIn("report", out, out)
        self.assertIn("no report", out.get("report_note", ""), out)
        self.assertEqual(listing(folder), before, "the folder is not as the call found it")
        self.assertEqual(report_documents(str(folder)), [], "the report is still open in Altium")

    def test_check_keeps_unsaved_changes_marked(self):
        self.assertTrue(modified(self.board), "the added rule is an unsaved change")
        out = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(out["ran"], out)
        self.assertTrue(modified(self.board), "the check cleared an unsaved change's mark")
        self.assertTrue(out["board_modified"])


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveDrcProjectTest(unittest.TestCase):
    """A19, on a copy of the WiFi board's project, opened as a project."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="drc_prj_live_")))
        cls.addClassCleanup(remove_folder, tmp)
        cls.folder = str(tmp / "WiFi")
        shutil.copytree(WIFI.parent, cls.folder)
        cls.project = str(Path(cls.folder) / "WiFi_miniPCIe.PrjPcb")
        cls.board = str(Path(cls.folder) / WIFI.name)
        # The board is given a rule it fails and saved, so the check finds
        # violations; then everything is closed for a fresh open per test
        cls.addClassCleanup(close_all_under, cls.folder)
        cls.open()
        rule = tool(main.create_pcb_rule(None, "clearance", "LiveViaGap", {"gap_mils": 40}, "IsVia", "IsVia",
                                         board_path=cls.board))
        assert rule.get("success"), rule
        saved = script(f"Obj1 := Client.GetDocumentByPath('{cls.board}');\n"
                       "ResultText := BoolToStr(Obj1.DoFileSave(''), True);").strip()
        assert saved == "True", saved
        close_all_under(cls.folder)

    @classmethod
    def open(cls):
        opened = open_project(cls.project)
        assert opened.lower() == cls.project.lower(), opened
        open_board(cls.board)

    def setUp(self):
        self.open()
        # A report a check left (A5) goes, so each test starts from the copy
        self.addCleanup(remove_folder, self.outputs())
        self.addCleanup(close_all_under, self.folder)

    def check(self):
        out = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(out["success"], out)
        self.assertTrue(out["ran"], out)
        self.assertGreater(out["violation_count"], 0, "the rule should fail on the board's vias")
        return out

    def test_check_leaves_a_fresh_project_unmodified(self):
        self.assertFalse(modified(self.project), "the project is freshly opened")
        self.assertFalse(modified(self.board), "the board is freshly opened")
        out = self.check()
        self.assertFalse(modified(self.project), "the check left the project file modified")
        self.assertFalse(modified(self.board), "the check left the board modified")
        self.assertEqual(out.get("project", "").lower(), self.project.lower(), out)
        self.assertIs(out.get("project_modified"), False, out)
        info = tool(main.get_project_info(None))
        self.assertEqual(info["project_path"].lower(), self.project.lower())
        self.assertIs(info.get("project_modified"), False, info)
        self.assertEqual(info["modified_document_count"], 0, info)

    def test_check_keeps_a_projects_unsaved_change_marked(self):
        # The flag is what an unsaved change of the project sets, and what
        # the tools read
        script(f"Obj1 := Client.GetDocumentByPath('{self.project}');\n"
               "Obj1.SetModified(True);\nResultText := 'set';")
        self.assertTrue(modified(self.project))
        info = tool(main.get_project_info(None))
        self.assertIs(info.get("project_modified"), True, info)
        self.assertEqual(info["modified_document_count"], 1, info)
        out = self.check()
        self.assertTrue(modified(self.project), "the check cleared the project's unsaved change")
        self.assertIs(out.get("project_modified"), True, out)
        info = tool(main.get_project_info(None))
        self.assertIs(info.get("project_modified"), True, info)
        self.assertEqual(info["modified_document_count"], 1, info)

    @classmethod
    def outputs(cls):
        return Path(cls.folder) / "Project Outputs for WiFi_miniPCIe"

    def test_check_leaves_the_project_folder_as_found(self):
        self.assertFalse(self.outputs().exists(), "the copy has no outputs folder")
        before = listing(self.folder)
        out = self.check()
        self.assertEqual(listing(self.folder), before, "the check left files in the project folder")
        report = out["report"]
        self.assertIs(report.get("deleted"), True, report)
        self.assertNotIn("path", report, "a deleted report has no path")
        self.assertGreater(report["violations"], 0, "the report was read before it was deleted")
        # Deleting the report Altium lists among the project's generated
        # documents marks nothing and asks nothing
        self.assertFalse(modified(self.project), "the project file is left modified")
        self.assertFalse(modified(self.board), "the board is left modified")

    def test_keep_report_keeps_it(self):
        out = tool(main.run_drc(None, board_path=self.board, keep_report=True))
        self.assertTrue(out["ran"], out)
        report = out["report"]
        self.assertIs(report.get("deleted"), False, report)
        self.assertEqual(Path(report["path"]).parent, self.outputs(), report)
        self.assertTrue(Path(report["path"]).is_file(), report)
        self.assertTrue(Path(report["path"]).with_suffix(".html").is_file(), report)

    def test_an_existing_outputs_folder_and_report_stay(self):
        # Only what the check wrote goes: a folder that was there stays,
        # with what it held, and an earlier report is put back as it was
        self.outputs().mkdir()
        (self.outputs() / "other.txt").write_text("kept")
        earlier = self.outputs() / "Design Rule Check - WiFi.drc"
        earlier.write_text("an earlier report")
        before = listing(self.folder)
        out = self.check()
        self.assertEqual(listing(self.folder), before, "the check did not leave the folder as found")
        self.assertEqual(earlier.read_text(), "an earlier report")
        self.assertIs(out["report"].get("deleted"), True, out["report"])
        self.assertIs(out["report"].get("restored"), True, out["report"])

    # A96: Altium kept the report's .html open as a document, and a call
    # that could not delete it left the folder it made, which the next call
    # put back as the user's own earlier report
    def test_the_reports_document_is_closed_with_the_report(self):
        out = self.check()
        self.assertIs(out["report"].get("deleted"), True, out["report"])
        self.assertEqual(report_documents(self.folder), [],
                         "Altium still has the report's document open after the call")

    def test_a_report_held_for_a_moment_is_deleted_all_the_same(self):
        before = listing(self.folder)
        holder = HoldReport(self.report_html(), seconds=2.0)
        self.addCleanup(holder.release)
        out = self.check()
        holder.release()
        self.assertTrue(holder.held, "the test never held the report")
        self.assertIs(out["report"].get("deleted"), True, out["report"])
        self.assertEqual(listing(self.folder), before, "the call left the folder it made")

    def test_a_report_left_is_not_put_back_by_the_next_call(self):
        before = listing(self.folder)
        holder = HoldReport(self.report_html())
        self.addCleanup(holder.release)
        first = self.check()
        holder.release()
        self.assertTrue(holder.held, "the test never held the report")
        self.assertIs(first["report"].get("deleted"), False, first["report"])
        self.assertTrue(self.outputs().is_dir(), "the held report's folder is left")
        second = self.check()
        self.assertIs(second["report"].get("deleted"), True, second["report"])
        self.assertNotIn("restored", second["report"], "the call put its own leftover back as the user's")
        self.assertEqual(listing(self.folder), before, "the next call did not clear what the first left")
        self.assertIn("left", first["report"].get("delete_error", ""), "the result does not say what is left")

    def report_html(self):
        return self.outputs() / "Design Rule Check - WiFi.html"


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveCompileFolderTest(unittest.TestCase):
    """A5: a compile call writes nothing into the project folder. The
    project's <name>.PrjPcbStructure is written by Altium when the project
    is closed, compiled or not, so the call cannot remove it."""

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="compile_live_")))
        self.addCleanup(remove_folder, tmp)
        self.folder = tmp / "WiFi"
        shutil.copytree(WIFI.parent, self.folder)
        self.project = str(self.folder / "WiFi_miniPCIe.PrjPcb")
        self.structure = self.folder / "WiFi_miniPCIe.PrjPcbStructure"
        self.addCleanup(close_all_under, str(self.folder))

    def compile_calls(self):
        # Opened by the first call, as a caller giving project_path does
        erc = tool(main.get_erc_violations(None, project_path=self.project))
        self.addCleanup(Path(erc["full_list"]).unlink, missing_ok=True)  # in the server's folder
        self.assertEqual(erc["project_path"].lower(), self.project.lower(), erc)
        self.assertTrue(erc["compiled"], erc)
        parts = tool(main.get_project_components(None, project_path=self.project))
        self.assertGreater(parts["component_count"], 0, parts)

    def test_no_structure_file_where_none_was(self):
        self.structure.unlink()
        before = listing(self.folder)
        self.compile_calls()
        self.assertEqual(listing(self.folder), before, "a compile call left a file in the project folder")

    def test_an_existing_structure_file_stays(self):
        content = self.structure.read_bytes()
        before = listing(self.folder)
        self.compile_calls()
        self.assertEqual(listing(self.folder), before)
        self.assertEqual(self.structure.read_bytes(), content)


# Each pour by the holes and outline points of its poured regions: a
# repour of the WiFi board with its tracks deleted changes them (Top_GND
# 18/481 to 18/476), its region count does not
POURS = """var
    Board : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Polygon;
    G : IPCB_GroupIterator;
    R : IPCB_Region;
    H, V : Integer;
Board := PCBServer.GetPCBBoardByPath('%s');
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePolyObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    H := 0;
    V := 0;
    G := P.GroupIterator_Create;
    G.AddFilter_ObjectSet(MkSet(eRegionObject));
    R := G.FirstPCBObject;
    while R <> nil do
    begin
        H := H + R.HoleCount;
        V := V + R.MainContour.Count;
        R := G.NextPCBObject;
    end;
    P.GroupIterator_Destroy(G);
    ResultText := ResultText + P.Name + '=' + IntToStr(H) + '/' + IntToStr(V) + ' ';
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);"""


def repour_prompts():
    """Altium's "Design Rule Check" repour messages that are up, each as
    (window, {button text: button}), found here by their title and buttons,
    apart from the driver under test."""
    found = []

    def top(hwnd, _):
        if (win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "TMessageForm"
                and win32gui.GetWindowText(hwnd) == "Design Rule Check"):
            buttons = {}
            win32gui.EnumChildWindows(hwnd, lambda c, _: buttons.__setitem__(
                win32gui.GetWindowText(c).replace("&", "").strip().lower(), c), None)
            if "run drc" in buttons:
                found.append((hwnd, buttons))
    win32gui.EnumWindows(top, None)
    return found


def answer_repour_prompts(button="cancel"):
    """Never leave Altium blocked behind the message: press one of its
    buttons, close a Design Rule Checker dialog left up, and give Altium a
    moment to finish the bridge command."""
    for _ in range(20):
        prompts = repour_prompts()
        if not prompts:
            break
        for _, buttons in prompts:
            if button in buttons:
                win32gui.PostMessage(buttons[button], win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, 0)
                win32gui.PostMessage(buttons[button], win32con.WM_LBUTTONUP, 0, 0)
        time.sleep(0.5)
    dialog = drc.find_dialog()
    if dialog is not None:
        win32gui.PostMessage(dialog, win32con.WM_CLOSE, 0, 0)
    time.sleep(3)


@unittest.skipUnless(LIVE, SKIP_REASON)
@unittest.skipUnless(WIFI.exists(), f"Altium's example board is not at {WIFI}")
class LiveDrcRepourTest(unittest.TestCase):
    """A21, on a copy of the WiFi board, whose tracks under its GND pours
    are deleted the way a session does."""

    # How long the check may take: a few seconds on this board. Before the
    # fix the call waited on the message for the bridge's 30 minutes.
    WAIT = 90

    @classmethod
    def setUpClass(cls):
        check_scripts_are_this_checkouts()

    def setUp(self):
        tmp = Path(win32api.GetLongPathName(tempfile.mkdtemp(prefix="drc_repour_live_")))
        self.addCleanup(remove_folder, tmp)
        self.board = str(tmp / "repour.PcbDoc")
        shutil.copyfile(WIFI, self.board)
        open_board(self.board)
        self.addCleanup(close_all_under, str(tmp))
        # Runs first: a message left up would block every later script
        self.addCleanup(answer_repour_prompts)

    def test_check_presses_run_drc_on_the_repour_message(self):
        for net in ("NetDS1_2", "NetC39_1"):
            out = tool(main.delete_pcb_objects(None, kinds=["track", "arc", "via"], net=net,
                                               board_path=self.board))
            self.assertGreater(out.get("deleted", 0), 0, out)
        pours = script(POURS % self.board).strip()
        self.assertIn("Top_GND=", pours)
        try:
            out = json.loads(asyncio.run(asyncio.wait_for(main.run_drc(None, board_path=self.board), self.WAIT)))
        except asyncio.TimeoutError:
            left = "Altium's repour message left up" if repour_prompts() else "no repour message seen"
            self.fail(f"run_drc did not return within {self.WAIT} s ({left})")
        self.assertTrue(out["success"], out)
        self.assertTrue(out["ran"], out)
        self.assertIs(out.get("repour_prompt"), True, out)
        self.assertIn("repour_note", out)
        self.assertEqual(repour_prompts(), [], "the message was left up")
        # The check of the board as it is: the three open connections the
        # deleted tracks left (2-pad net 1, 3-pad net 2), pours unchanged
        # (repoured, the check found 5)
        self.assertEqual(out["violation_count"], 3, out)
        self.assertEqual(out["listed_by_rule"], {"UnRoutedNet": 3}, out)
        self.assertEqual(script(POURS % self.board).strip(), pours, "the pours were repoured")
        self.assertTrue(modified(self.board), "the deleted tracks are an unsaved change")
        self.assertTrue(out["board_modified"])

    def left_waiting(self, **kw):
        """run_drc with its driver blind to the repour message, the one box a
        check can be made to raise: it is left open, as any other is."""
        for net in ("NetDS1_2", "NetC39_1"):
            out = tool(main.delete_pcb_objects(None, kinds=["track", "arc", "via"], net=net,
                                               board_path=self.board))
            self.assertGreater(out.get("deleted", 0), 0, out)
        before = listing(Path(self.board).parent)
        with mock.patch.object(drc, "is_repour_prompt", return_value=False), \
                mock.patch.object(drc, "find_repour_prompt", return_value=None):
            out = tool(main.run_drc(None, board_path=self.board, **kw))
        self.assertFalse(out["success"], out)
        self.assertIn("left open", out["error"])
        self.assertTrue(repour_prompts(), "the message is not up")
        return before

    def assert_nothing_left(self, before):
        folder = Path(self.board).parent
        self.assertEqual(repour_prompts(), [], "the message was left up")
        self.assertEqual(listing(folder), before, "the call left its report beside the board")
        self.assertEqual(report_documents(str(folder)), [], "the report is still open in Altium")

    def test_the_reply_after_an_answered_message_is_the_tools(self):
        # A139: it was the bridge's raw result, the filter not applied
        before = self.left_waiting(rules=["Clearance"])
        out = tool(main.answer_altium_message(None, button="Run DRC"))
        self.assertEqual(out.get("outcome"), "replied", out)
        reply = out["reply"]
        self.assertIs(reply.get("ran"), True, out)
        self.assertEqual(reply["violation_count"], 3, out)
        self.assertEqual((reply.get("matching_count"), reply["violations"]), (0, []), out)
        self.assertGreater(reply["report"]["rules_omitted"], 0, out)
        self.assertIs(reply["report"].get("deleted"), True, out)
        self.assert_nothing_left(before)

    def test_a_check_cancelled_by_the_answer_did_not_run(self):
        before = self.left_waiting()
        out = tool(main.answer_altium_message(None, button="Cancel"))
        self.assertEqual(out.get("outcome"), "replied", out)
        self.assertIs(out["reply"].get("ran"), False, out)
        self.assertIs(out["reply"]["success"], False, out)
        self.assertNotIn("report", out["reply"], out)
        self.assert_nothing_left(before)

    def test_no_repour_message_no_field(self):
        out = tool(main.run_drc(None, board_path=self.board))
        self.assertTrue(out["ran"], out)
        self.assertNotIn("repour_prompt", out)
        self.assertFalse(modified(self.board), "the check left the board modified")


if __name__ == "__main__":
    unittest.main()
