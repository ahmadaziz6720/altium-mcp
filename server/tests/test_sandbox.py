"""Unit tests for sandbox (pure Python, no Altium needed).

Run from the repo root:  python -m unittest server.tests.test_sandbox -v
or from server/:          python -m unittest tests.test_sandbox -v
"""
import hashlib
import os
import re
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import sandbox  # noqa: E402

TEMPLATE = (Path(__file__).resolve().parent.parent / "SandboxScript" / "Sandbox.pas").read_text(encoding="utf-8")


def build(script):
    return sandbox.build_script(TEMPLATE, script, r"C:\x\log.txt", r"C:\x\out.txt")


class VarBlockTest(unittest.TestCase):
    def test_no_var_block(self):
        sp = sandbox.split_var_block("S1 := 'a';\nI1 := 2;")
        self.assertEqual(sp.decls, [])
        self.assertEqual(sp.body, ["S1 := 'a';", "I1 := 2;"])
        self.assertEqual(sp.body_offset, 0)

    def test_var_block(self):
        sp = sandbox.split_var_block("var\n    Doc, Comp : IDispatch;\n    X : Integer;\nX := 1;")
        self.assertEqual(sp.decls, ["Doc, Comp : IDispatch;", "X : Integer;"])
        self.assertEqual(sp.decl_src, [2, 3])
        self.assertEqual(sp.body, ["X := 1;"])
        self.assertEqual(sp.body_offset, 3)
        self.assertEqual(sandbox.declared_names(sp.decls), ["Doc", "Comp", "X"])

    def test_var_on_first_line(self):
        sp = sandbox.split_var_block("var X : Integer;\nX := 1;")
        self.assertEqual(sp.decls, ["X : Integer;"])
        self.assertEqual(sp.body, ["X := 1;"])

    def test_variable_named_like_var_prefix(self):
        sp = sandbox.split_var_block("Variance := 1;")
        self.assertEqual(sp.decls, [])

    def test_several_declarations_on_the_var_line(self):
        sp = sandbox.split_var_block("var Board : IPCB_Board; Net : IPCB_Net; i : Integer;\nX := 1;")
        self.assertEqual(sp.decls, ["Board : IPCB_Board;", "Net : IPCB_Net;", "i : Integer;"])
        self.assertEqual(sp.body, ["X := 1;"])
        self.assertEqual(sandbox.declared_names(sp.decls), ["Board", "Net", "i"])

    def test_several_declarations_on_a_following_line(self):
        sp = sandbox.split_var_block("var\n  A : Integer; B, C : String;\n  D : Double;\nX := 1;")
        self.assertEqual(sp.decls, ["A : Integer;", "B, C : String;", "D : Double;"])
        self.assertEqual(sp.decl_src, [2, 2, 3])
        self.assertEqual(sp.body, ["X := 1;"])
        self.assertEqual(sandbox.declared_names(sp.decls), ["A", "B", "C", "D"])

    def test_var_line_with_names_and_comment(self):
        sp = sandbox.split_var_block("var a, b : Integer; // a : b; c : d;\nX := 1;")
        self.assertEqual(sandbox.declared_names(sp.decls), ["a", "b"])
        sp = sandbox.split_var_block("var\n  A : Integer; B : Integer; // E : Integer;\n  C : Integer; // D : Integer;\nX := 1;")
        self.assertEqual(sp.body, ["X := 1;"])
        self.assertEqual(sandbox.declared_names(sp.decls), ["A", "B", "C"])

    def test_comments_before_and_inside_the_var_block(self):
        script = ("// read the ports\n{ second note }\nvar\n    X : Integer;\n"
                  "    // the document\n    Doc : IDispatch;\nX := 1;")
        sp = sandbox.split_var_block(script)
        self.assertEqual(sp.decls, ["X : Integer;", "Doc : IDispatch;"])
        self.assertEqual(sp.decl_src, [4, 6])
        self.assertEqual(sp.body, ["X := 1;"])
        self.assertEqual(sp.body_offset, 6)
        # and the declared name is no longer refused
        b = build("// note\nvar\n    X : Integer;\nX := 1;\nResultText := IntToStr(X);")
        self.assertIn("    X : Integer;", b.text)

    def test_comment_without_var_block_stays_in_the_body(self):
        sp = sandbox.split_var_block("// just a note\nI1 := 1;")
        self.assertEqual(sp.decls, [])
        self.assertEqual(sp.body, ["// just a note", "I1 := 1;"])
        self.assertEqual(sp.body_offset, 0)


class CheckTest(unittest.TestCase):
    def check(self, script):
        sp = sandbox.split_var_block(script)
        return sandbox.check_script(sp.body, sandbox.declared_names(sp.decls), sp.body_offset)

    def test_scratch_and_declared_names_pass(self):
        self.assertEqual(self.check("var\n  Doc : IDispatch;\nDoc := nil;\nS9 := 'x';\nfor I4 := 1 to 2 do F1 := 0.5;"), [])

    def test_every_declaration_of_a_var_line_is_known(self):
        script = ("var Board : IPCB_Board; Net : IPCB_Net; i : Integer;\n"
                  "Board := PCBServer.GetCurrentPCBBoard;\nNet := nil;\ni := 1;")
        self.assertEqual(self.check(script), [])

    def test_comma_list_and_later_declaration_lines_are_known(self):
        script = ("var\n  a, b : Integer;\n  c : Integer; d, e : String;\n"
                  "a := 1;\nb := 2;\nc := 3;\nd := 'x';\ne := 'y';")
        self.assertEqual(self.check(script), [])

    def test_a_name_in_a_comment_or_after_the_var_line_is_still_undeclared(self):
        problems = self.check("var a : Integer; // z : Integer;\na := 1;\nz := 2;")
        self.assertEqual(len(problems), 1)
        self.assertIn("'z'", problems[0])
        self.assertIn("line 3", problems[0])

    def test_undeclared_assignment(self):
        problems = self.check("S1 := 'a';\nS10 := 'b';")
        self.assertEqual(len(problems), 1)
        self.assertIn("line 2", problems[0])
        self.assertIn("'S10'", problems[0])

    def test_line_number_counts_var_block(self):
        problems = self.check("var\n  X : Integer;\nX := 1;\nY := 2;")
        self.assertIn("line 4", problems[0])

    def test_properties_indexes_strings_comments_ignored(self):
        script = ("Obj1.Location := Point(0, 0);\nList1[I1] := 'a';\n"
                  "S1 := 'Undeclared := 1';\n// Bogus := 1\n{ Other := 2 }\nS2 := 'it''s';")
        self.assertEqual(self.check(script), [])

    def test_case_insensitive(self):
        self.assertEqual(self.check("resulttext := 'ok';\nobj1 := nil;"), [])

    def test_with_statement_not_checked(self):
        # Inside a with block a plain name can be the object's property
        self.assertEqual(self.check("Obj1 := SchServer.GetCurrentSchDocument;\nwith Obj1 do\n  DocumentName := 'x';"), [])

    def test_template_declares_scratch_names(self):
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        declared = set()
        for m in re.finditer(r"^\s*([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*:\s*[A-Za-z_]\w*\s*;", code, re.M):
            declared |= {n.strip().lower() for n in m.group(1).split(",")}
        missing = [n for n in sandbox.TEMPLATE_NAMES if n.lower() not in declared]
        self.assertEqual(missing, [])


class OpenSchDocTest(unittest.TestCase):
    """A70: the helper opens a .SchLib as a library, by its extension; opened
    as 'SCH' it is a sheet and every library call on it fails."""

    def test_kind_follows_the_extension(self):
        text = TEMPLATE[TEMPLATE.index("function OpenSchDoc"):]
        text = text[:text.index("\nend;")]
        self.assertIn("'.SCHLIB'", text.upper())
        self.assertRegex(text, r"Client\.OpenDocument\(Kind,\s*Path\)")
        self.assertNotRegex(text, r"Client\.OpenDocument\('SCH',")
        self.assertRegex(text, r"Kind\s*:=\s*'SCHLIB'")

    def test_a_schlib_already_open_as_a_sheet_is_logged(self):
        text = TEMPLATE[TEMPLATE.index("function OpenSchDoc"):]
        text = text[:text.index("\nend;")]
        self.assertIn("ObjectId <> 33", text)
        self.assertIn("is open as a schematic sheet, not a library", text)

    def test_batch_error_names_the_kind_found(self):
        pas = (Path(__file__).resolve().parent.parent / "AltiumScript" / "schematic_utils.pas").read_text(encoding="utf-8")
        self.assertRegex(pas, r"Could not open and focus ' \+ LibPath \+ OpenKindNote\(LibPath\)")
        note = pas[pas.index("function OpenKindNote"):]
        note = note[:note.index("\nend;")]
        self.assertIn("FindOpenDocument(Path)", note)
        self.assertIn("kind SCH (a schematic sheet", note)


class LintTest(unittest.TestCase):
    def lint(self, script):
        sp = sandbox.split_var_block(script)
        return sandbox.lint_script(sp.body, sp.body_offset, sp.decls)

    def test_clean_edit_passes(self):
        script = ("Obj1 := OpenSchDoc('C:\\x.SchDoc');\nSchServer.ProcessControl.PreProcess(Obj1, '');\n"
                  "Obj2.Corner := Point(MilsToCoord(100), MilsToCoord(100));\n"
                  "List1.Clear;\nList1.Add('a');\nSchServer.ProcessControl.PostProcess(Obj1, '');")
        self.assertEqual(self.lint(script), [])

    def test_known_crash_with_line_number(self):
        problems = self.lint("var\n  R : IDispatch;\nS1 := 'x';\nI1 := R.Corner.X;")
        self.assertEqual(len(problems), 1)
        self.assertIn("line 4", problems[0])
        self.assertIn("Corner", problems[0])

    def test_var_array_create_refused(self):
        problems = self.lint("var\n  A : Variant;\nA := VarArrayCreate([0, 9], varInteger);")
        self.assertEqual(len(problems), 1)
        self.assertIn("line 3", problems[0])
        self.assertIn("TList", problems[0])

    def test_record_reads_through_typed_variables_allowed(self):
        # Read live on Altium 26.10 from a schematic rectangle and a PCB
        # component; the production units read them the same way
        script = ("var\n  Prim : ISch_GraphicalObject;\n  Comp : IPCB_Component;\n  R : TCoordRect;\n"
                  "I1 := Prim.Corner.X;\nR := Comp.BoundingRectangle;\nI2 := Comp.BoundingRectangle.Left;")
        self.assertEqual(self.lint(script), [])
        self.assertEqual(len(self.lint("I1 := Obj3.BoundingRectangle.Left;")), 1)

    def test_only_the_idispatch_declaration_of_a_line_is_checked_as_untyped(self):
        script = ("var Prim : ISch_GraphicalObject; R : IDispatch; Q : IDispatch;\n"
                  "I1 := Prim.Corner.X;\nI2 := R.Corner.X;\nI3 := Q.BoundingRectangle.Left;")
        problems = self.lint(script)
        self.assertEqual(len(problems), 2)
        self.assertIn("line 3", problems[0])
        self.assertIn("line 4", problems[1])

    def test_record_reads_through_routine_parameters_and_locals(self):
        script = ("function Left(Prim : IDispatch; N : Integer) : Integer;\n"   # line 1
                  "var\n    A, B : IDispatch;\n    C : IPCB_Component;\n"
                  "begin\n"
                  "    Result := Prim.BoundingRectangle.Left;\n"                # line 6
                  "    I1 := B.Corner.X;\n"                                     # line 7
                  "    I2 := C.BoundingRectangle.Left;\n"
                  "end;\n"
                  "function Get : IDispatch;\n"                                # line 10
                  "begin\n    Result := nil;\n    I3 := Result.Corner.X;\nend;\n"  # line 13
                  "procedure Other(X : IPCB_Component);\n"
                  "begin\n    I4 := X.BoundingRectangle.Left;\n    I5 := Prim.Corner.X;\nend;\n"
                  "I6 := Left(nil, 1);\nI7 := A.Corner.X;")
        sp = sandbox.split_var_block(script)
        problems = sandbox.lint_script(sp.routines + sp.body, sp.routines_offset, sp.decls,
                                       sandbox.routines(sp))
        self.assertEqual([p.split(":")[0] for p in problems], ["line 6", "line 7", "line 13"])
        self.assertIn("(Prim)", problems[0])
        self.assertIn("(B)", problems[1])
        # A routine's own names do not reach other routines or the statements
        # (Prim in Other and A in the statements are some other, undeclared name)
        self.assertEqual(sandbox.routines(sp)[0].untyped, ["Prim", "A", "B"])
        self.assertEqual(sandbox.routines(sp)[1].untyped, ["Result"])
        self.assertEqual(sandbox.routines(sp)[2].untyped, [])

    def test_case_insensitive(self):
        self.assertEqual(len(self.lint("S1 := Obj1.getstate_descriptionstring;")), 1)
        self.assertEqual(len(self.lint("list1.free;")), 1)
        self.assertEqual(len(self.lint("Obj4 := TStringList.Create;")), 1)

    def test_strings_and_comments_ignored(self):
        script = "S1 := 'List1.Free';\n// Obj1.Tag := 1\n{ SCHM_PrimitiveRegistration }\nS2 := 'x.Tag';"
        self.assertEqual(self.lint(script), [])

    def test_robot_manager_registration_allowed(self):
        # The production units and the run_altium_script docstring use it to
        # report a new object; registering a placed net label works
        script = ("SchServer.ProcessControl.PreProcess(Obj1, '');\n"
                  "SchServer.RobotManager.SendMessage(Obj1.I_ObjectAddress, c_BroadCast, "
                  "SCHM_PrimitiveRegistration, Obj2.I_ObjectAddress);\n"
                  "SchServer.ProcessControl.PostProcess(Obj1, '');")
        self.assertEqual(self.lint(script), [])

    def test_unbalanced_preprocess(self):
        problems = self.lint("SchServer.ProcessControl.PreProcess(Obj1, '');\nObj1.GraphicallyInvalidate;")
        self.assertEqual(len(problems), 1)
        self.assertIn("PostProcess", problems[0])
        # PCBServer's take no parameters and are written without parentheses
        self.assertEqual(len(self.lint("PCBServer.PreProcess;\nI1 := 1;")), 1)
        self.assertEqual(self.lint("PCBServer.PreProcess;\nI1 := 1;\nPCBServer.PostProcess;"), [])

    def test_template_creates_and_frees_lists(self):
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        run = code[code.index("procedure Run;"):]
        body = re.search(r"\btry\b", run).start()      # the script body runs inside this try
        for name in ("List1", "List2", "List3"):
            created = re.search(name + r"\s*:=\s*TStringList\.Create", run)
            self.assertIsNotNone(created, name)
            self.assertLess(created.start(), body, name)
            self.assertRegex(run, name + r"\.Free;")


class LintAcceptsScriptsThatRunTest(unittest.TestCase):
    """A53: scripts that compile and run are not refused by the lint, called as
    run_altium_script calls it (routines and statements in one pass)."""

    def lint(self, script):
        sp = sandbox.split_var_block(script)
        return sandbox.lint_script(sp.routines + sp.body, sp.routines_offset, sp.decls, sandbox.routines(sp))

    def warnings(self, script):
        sp = sandbox.split_var_block(script)
        return sandbox.unmatched_postprocess_warnings(sp.routines + sp.body)

    # (a) and (c) pass on upstream's lint, merged: regression guards, written
    # after the fact, not tests of a fix

    def test_a_procedure_with_its_own_var_block_passes(self):
        script = ("var\n  Ws : IDispatch;\n"
                  "procedure Bump(N : Integer);\nvar\n  K : Integer;\nbegin\n  K := N + 1;\nend;\n"
                  "function Twice(N : Integer) : Integer;\nvar\n  T : Integer;\nbegin\n"
                  "  T := N * 2;\n  Result := T;\nend;\n"
                  "I1 := Twice(21);")
        self.assertEqual(self.lint(script), [])
        sp = sandbox.split_var_block(script)
        self.assertEqual(sandbox.check_routines(sp), [])
        self.assertEqual(sandbox.check_script(sp.body, sandbox.declared_names(sp.decls)
                                              + [r.name for r in sandbox.routines(sp)], sp.body_offset), [])

    def test_a_leading_comment_before_the_var_block_passes(self):
        for lead in ("{ opens the sheets }", "(* opens the sheets *)", "// opens the sheets"):
            script = lead + "\nvar\n  Ws : IDispatch;\n  N : Integer;\nN := 1;\nWs := nil;"
            sp = sandbox.split_var_block(script)
            self.assertEqual(sandbox.declared_names(sp.decls), ["Ws", "N"], lead)
            self.assertEqual(sandbox.check_script(sp.body, sandbox.declared_names(sp.decls), sp.body_offset),
                             [], lead)
            self.assertEqual(self.lint(script), [], lead)

    # (b)

    PER_BRANCH = ("var\n  Doc : IDispatch;\n  K : Integer;\n"
                  "for K := 1 to 2 do\nbegin\n"
                  "  if K = 1 then\n  begin\n"
                  "    SchServer.ProcessControl.PreProcess(Doc, '');\n"
                  "    SchServer.ProcessControl.PostProcess(Doc, '');\n"
                  "  end\n  else\n  begin\n"
                  "    SchServer.ProcessControl.PostProcess(Doc, '');\n"
                  "  end;\nend;")

    def test_a_balanced_pair_per_document_run_time_passes(self):
        # one PreProcess opens the group, each branch closes it: 1 Pre, 2 Post in the text
        script = ("var\n  Doc : IDispatch;\n  K : Integer;\n"
                  "SchServer.ProcessControl.PreProcess(Doc, '');\n"
                  "if K = 1 then\n  SchServer.ProcessControl.PostProcess(Doc, '')\n"
                  "else\n  SchServer.ProcessControl.PostProcess(Doc, '');")
        self.assertEqual(self.lint(script), [])
        self.assertEqual(self.lint(self.PER_BRANCH), [])

    def test_fewer_postprocess_than_preprocess_is_still_refused(self):
        problems = self.lint("PCBServer.PreProcess;\nif K = 1 then\n  PCBServer.PreProcess;\nPCBServer.PostProcess;")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("2 PreProcess but 1 PostProcess", problems[0])
        self.assertEqual(len(self.lint("SchServer.ProcessControl.PreProcess(Obj1, '');\nI1 := 1;")), 1)

    def test_more_postprocess_than_preprocess_is_warned_of_not_refused(self):
        script = ("SchServer.ProcessControl.PreProcess(Obj1, '');\nif K = 1 then\n"
                  "  SchServer.ProcessControl.PostProcess(Obj1, '')\nelse\n"
                  "  SchServer.ProcessControl.PostProcess(Obj1, '');")
        w = self.warnings(script)
        self.assertEqual(len(w), 1, w)
        self.assertIn("1 PreProcess but 2 PostProcess", w[0])
        self.assertIn("balance at run time", w[0])

    def test_matching_counts_or_none_give_no_warning(self):
        self.assertEqual(self.warnings("PCBServer.PreProcess;\nPCBServer.PostProcess;"), [])
        self.assertEqual(self.warnings("I1 := 1;"), [])
        self.assertEqual(self.warnings("// PCBServer.PostProcess\nS1 := 'PCBServer.PostProcess';"), [])


class RemovalNoticeTest(unittest.TestCase):
    """A removal with no SCHM_PrimitiveRegistration in the script is warned of, not refused (A48)."""

    NOTICE = ("SchServer.RobotManager.SendMessage(Obj1.I_ObjectAddress, c_BroadCast, "
              "SCHM_PrimitiveRegistration, Obj2.I_ObjectAddress);")

    def warnings(self, script):
        sp = sandbox.split_var_block(script)
        return sandbox.removal_notice_warnings(sp.routines + sp.body, sp.routines_offset)

    def test_removal_without_notice_warns_naming_the_notice(self):
        w = self.warnings("Obj1 := OpenSchDoc('C:\\x.SchDoc');\nObj1.RemoveSchObject(Obj2);")
        self.assertEqual(len(w), 1, w)
        self.assertIn("line 2", w[0])
        self.assertIn("SCHM_PrimitiveRegistration", w[0])
        self.assertIn("RemoveSchObject", w[0])

    def test_component_removal_without_notice_warns(self):
        self.assertEqual(len(self.warnings("Obj1.RemoveSchComponent(Obj2);")), 1)

    def test_many_removals_give_one_warning(self):
        self.assertEqual(len(self.warnings("Obj1.RemoveSchObject(Obj2);\nObj1.RemoveSchObject(Obj3);")), 1)

    def test_removal_with_notice_is_silent(self):
        self.assertEqual(self.warnings("Obj1.RemoveSchObject(Obj2);\n" + self.NOTICE), [])
        self.assertEqual(self.warnings(self.NOTICE + "\nObj1.RemoveSchComponent(Obj2);"), [])

    def test_notice_in_a_comment_or_string_does_not_count(self):
        self.assertEqual(len(self.warnings("Obj1.RemoveSchObject(Obj2);\n// SCHM_PrimitiveRegistration")), 1)
        self.assertEqual(len(self.warnings("Obj1.RemoveSchObject(Obj2);\nS1 := 'SCHM_PrimitiveRegistration';")), 1)

    def test_a_removal_in_a_comment_or_no_removal_is_silent(self):
        self.assertEqual(self.warnings("// Obj1.RemoveSchObject(Obj2);\nS1 := 'RemoveSchObject';"), [])
        self.assertEqual(self.warnings("Obj1.GraphicallyInvalidate;"), [])

    def test_the_line_is_the_submitted_scripts_with_routines(self):
        script = ("var\n    N : Integer;\nprocedure Drop(O : IDispatch);\nbegin\n"
                  "    Obj1.RemoveSchObject(O);\nend;\nN := 1;")
        w = self.warnings(script)
        self.assertEqual(len(w), 1, w)
        self.assertIn("line 5", w[0])

    def test_the_warning_does_not_refuse_the_script(self):
        sp = sandbox.split_var_block("Obj1.RemoveSchObject(Obj2);")
        self.assertEqual(sandbox.lint_script(sp.body, sp.body_offset, sp.decls), [])


class IteratorModifyTest(unittest.TestCase):
    """A modify inside the loop a board iterator drives is warned of, not refused (A99):
    the modified object is inserted again and the iterator meets it again."""

    WHILE_MOVE = ("It := Board.BoardIterator_Create;\n"
                  "It.AddFilter_ObjectSet(MkSet(ePadObject));\n"
                  "Pad := It.FirstPCBObject;\n"
                  "while Pad <> nil do\n"
                  "begin\n"
                  "    Pad.MoveToXY(Pad.X + 100, Pad.Y);\n"
                  "    Pad := It.NextPCBObject;\n"
                  "end;\n"
                  "Board.BoardIterator_Destroy(It);")

    DECLARED = "var\n    It, Pad : IDispatch;\n" + WHILE_MOVE

    def warnings(self, script):
        sp = sandbox.split_var_block(script)
        return sandbox.iterator_modify_warnings(sp.routines + sp.body, sp.routines_offset)

    def test_a_move_inside_the_while_loop_warns_naming_the_workaround(self):
        w = self.warnings(self.WHILE_MOVE)
        self.assertEqual(len(w), 1, w)
        self.assertIn("line 6", w[0])
        self.assertIn("MoveToXY", w[0])
        self.assertIn("NextPCBObject", w[0])
        self.assertIn("TInterfaceList", w[0])
        self.assertIn("destroy the iterator", w[0])

    def test_begin_modify_and_a_notice_inside_the_loop_warn(self):
        for call in ("Pad.BeginModify;", "Pad.GraphicallyInvalidate;\n    Pad.BeginModify;",
                     "PCBServer.SendMessageToRobots(Pad.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, "
                     "Pad.I_ObjectAddress);"):
            w = self.warnings(self.WHILE_MOVE.replace("Pad.MoveToXY(Pad.X + 100, Pad.Y);", call))
            self.assertEqual(len(w), 1, (call, w))

    def test_a_rule_scope_set_inside_the_loop_warns(self):
        script = ("It := Board.BoardIterator_Create;\nR := It.FirstPCBObject;\nwhile R <> nil do\nbegin\n"
                  "    R.Scope1Expression := 'InNet(''GND'')';\n    R := It.NextPCBObject;\nend;")
        w = self.warnings(script)
        self.assertEqual(len(w), 1, w)
        self.assertIn("Scope1Expression", w[0])

    def test_a_repeat_loop_warns(self):
        script = ("Pad := It.FirstPCBObject;\nrepeat\n    Pad.MoveToXY(1, 2);\n    Pad := It.NextPCBObject;\n"
                  "until Pad = nil;")
        self.assertEqual(len(self.warnings(script)), 1)

    def test_a_single_statement_loop_body_warns(self):
        self.assertEqual(len(self.warnings("while Pad <> nil do Pad := It.NextPCBObject + Pad.BeginModify;")), 1)

    def test_collecting_first_and_changing_after_is_silent(self):
        script = ("var\n    L : TInterfaceList;\n    I : Integer;\n"
                  "L :=TInterfaceList.Create;\n"
                  "It := Board.BoardIterator_Create;\n"
                  "Pad := It.FirstPCBObject;\n"
                  "while Pad <> nil do\nbegin\n    L.Add(Pad);\n    Pad := It.NextPCBObject;\nend;\n"
                  "Board.BoardIterator_Destroy(It);\n"
                  "I := 0;\n"
                  "while I < L.Count do\nbegin\n    Pad := L[I];\n    Pad.BeginModify;\n"
                  "    Pad.MoveToXY(1, 2);\n    Pad.EndModify;\n    I := I + 1;\nend;\n"
                  "for I := 0 to L.Count - 1 do\n    L[I].MoveToXY(3, 4);")
        self.assertEqual(self.warnings(script), [])

    def test_a_modify_before_or_after_the_iterator_loop_is_silent(self):
        script = ("Obj1.MoveToXY(1, 2);\nPad := It.FirstPCBObject;\nwhile Pad <> nil do\nbegin\n"
                  "    N := N + 1;\n    Pad := It.NextPCBObject;\nend;\nObj1.BeginModify;")
        self.assertEqual(self.warnings(script), [])

    def test_a_modify_in_an_outer_loop_outside_the_inner_iterator_loop_is_silent(self):
        script = ("while I < 3 do\nbegin\n    Obj1.MoveToXY(1, 2);\n    Pad := It.FirstPCBObject;\n"
                  "    while Pad <> nil do\n    begin\n        N := N + 1;\n        Pad := It.NextPCBObject;\n"
                  "    end;\n    I := I + 1;\nend;")
        self.assertEqual(self.warnings(script), [])

    def test_a_modify_in_a_nested_loop_of_the_iterator_loop_warns(self):
        script = ("while Pad <> nil do\nbegin\n    J := 0;\n    while J < 2 do\n    begin\n"
                  "        Pad.BeginModify;\n        J := J + 1;\n    end;\n    Pad := It.NextPCBObject;\nend;")
        w = self.warnings(script)
        self.assertEqual(len(w), 1, w)
        self.assertIn("line 6", w[0])

    def test_a_loop_with_no_iterator_next_is_silent(self):
        self.assertEqual(self.warnings("while I < 3 do\nbegin\n    Obj1.MoveToXY(1, 2);\n    I := I + 1;\nend;"), [])

    def test_comments_and_strings_are_ignored(self):
        script = ("while Pad <> nil do\nbegin\n    // Pad.MoveToXY(1, 2);\n    S := 'Pad.BeginModify';\n"
                  "    Pad := It.NextPCBObject;\nend;")
        self.assertEqual(self.warnings(script), [])

    def test_many_modifies_give_one_warning(self):
        script = self.WHILE_MOVE.replace("    Pad := It.NextPCBObject;", "    Pad.BeginModify;\n"
                                         "    Pad := It.NextPCBObject;")
        self.assertEqual(len(self.warnings(script)), 1)

    def test_the_line_is_the_submitted_scripts_with_routines(self):
        script = ("var\n    N : Integer;\nprocedure Shift(It : IDispatch);\nbegin\n"
                  "    Pad := It.FirstPCBObject;\n    while Pad <> nil do\n    begin\n"
                  "        Pad.MoveToXY(1, 2);\n        Pad := It.NextPCBObject;\n    end;\nend;\nN := 1;")
        w = self.warnings(script)
        self.assertEqual(len(w), 1, w)
        self.assertIn("line 8", w[0])

    def test_the_warning_does_not_refuse_the_script(self):
        sp = sandbox.split_var_block(self.WHILE_MOVE)
        self.assertEqual(sandbox.lint_script(sp.body, sp.body_offset, sp.decls), [])


class RunScriptWarningTest(unittest.TestCase):
    """main.run_altium_script with Altium faked: the warning rides in the result's "warnings"."""

    def run_script(self, script, **kw):
        import asyncio
        import json
        import tempfile
        from unittest import mock
        import main

        async def ensure_paths(need_script=True):
            return None

        def launch(_self, files):
            files.result.write_text("done", encoding="utf-8")
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(main, "SANDBOX_RUNS", Path(d)), \
                mock.patch.object(main.altium_bridge, "ensure_paths", ensure_paths), \
                mock.patch.object(main, "altium_limit_problem", lambda: None), \
                mock.patch.object(sandbox, "altium_hung", lambda: False), \
                mock.patch.object(sandbox, "altium_dialogs", lambda: []), \
                mock.patch.object(main.altium_messages, "find", lambda handled=None: []), \
                mock.patch.object(sandbox.Sandbox, "launch", launch):
            return json.loads(asyncio.run(main.run_altium_script(None, script, snapshot=[], **kw)))

    def test_removal_without_notice_runs_and_warns(self):
        r = self.run_script("Obj1.RemoveSchObject(Obj2);")
        self.assertTrue(r["success"], r)
        self.assertEqual(len(r["warnings"]), 1, r)
        self.assertIn("SCHM_PrimitiveRegistration", r["warnings"][0])

    def test_removal_with_notice_has_no_warnings(self):
        r = self.run_script("Obj1.RemoveSchObject(Obj2);\n" + RemovalNoticeTest.NOTICE)
        self.assertTrue(r["success"], r)
        self.assertNotIn("warnings", r)

    def test_skip_lint_skips_the_warning(self):
        r = self.run_script("Obj1.RemoveSchObject(Obj2);", skip_lint=True)
        self.assertTrue(r["success"], r)
        self.assertNotIn("warnings", r)

    def test_modify_inside_an_iterator_loop_runs_and_warns(self):
        r = self.run_script(IteratorModifyTest.DECLARED)
        self.assertTrue(r["success"], r)
        self.assertEqual(len(r["warnings"]), 1, r)
        self.assertIn("TInterfaceList", r["warnings"][0])

    def test_both_warnings_share_the_list(self):
        r = self.run_script(IteratorModifyTest.DECLARED + "\nObj1.RemoveSchObject(Obj2);")
        self.assertEqual(len(r["warnings"]), 2, r)

    def test_one_preprocess_two_postprocess_runs_and_warns(self):
        # A53 (b): refused with "1 PreProcess but 2 PostProcess call(s)" before
        script = ("SchServer.ProcessControl.PreProcess(Obj1, '');\nif I1 = 1 then\n"
                  "  SchServer.ProcessControl.PostProcess(Obj1, '')\nelse\n"
                  "  SchServer.ProcessControl.PostProcess(Obj1, '');")
        r = self.run_script(script)
        self.assertTrue(r["success"], r)
        self.assertEqual(len(r["warnings"]), 1, r)
        self.assertIn("1 PreProcess but 2 PostProcess", r["warnings"][0])
        self.assertNotIn("warnings", self.run_script(script, skip_lint=True))

    def test_skip_lint_skips_the_iterator_warning(self):
        r = self.run_script(IteratorModifyTest.DECLARED, skip_lint=True)
        self.assertTrue(r["success"], r)
        self.assertNotIn("warnings", r)


class RunScriptErrorBoxCountTest(unittest.TestCase):
    """A137: the error box the run's watch answers (here the query compiler's,
    A32 (f)) is counted in dialogs_dismissed, as its picture is listed."""

    def test_answered_error_box_is_counted(self):
        import asyncio
        import json
        import tempfile
        from unittest import mock
        import main

        box = sandbox.Dialog(7, "#32770", "X2", ") expected at Line:2, Char:56. Continue execution?")
        answered, launched = [], []

        async def ensure_paths(need_script=True):
            return None

        # The box comes up once the run is launched, until it is answered
        def dialogs():
            return [box] if launched and box.hwnd not in answered else []

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(main, "SANDBOX_RUNS", Path(d)), \
                mock.patch.object(main.altium_bridge, "ensure_paths", ensure_paths), \
                mock.patch.object(main, "altium_limit_problem", lambda: None), \
                mock.patch.object(main, "_mark_script_stuck", lambda what: None), \
                mock.patch.object(main, "_clear_script_stuck", lambda: None), \
                mock.patch.object(main, "_recover_wedged", lambda sb: {"recovered": True, "attempts": 1}), \
                mock.patch.object(sandbox, "altium_hung", lambda: False), \
                mock.patch.object(sandbox, "altium_dialogs", dialogs), \
                mock.patch.object(main.altium_messages, "find", lambda handled=None: []), \
                mock.patch.object(sandbox, "answer_dialog", lambda dlg: answered.append(dlg.hwnd)), \
                mock.patch.object(sandbox, "snapshot_dialog", lambda dlg, directory: str(Path(d) / "box.png")), \
                mock.patch.object(sandbox.Sandbox, "launch", lambda self, files: launched.append(1)):
            r = json.loads(asyncio.run(main.run_altium_script(
                None, "Obj1 := Client.OpenDocument('PCB', 'x');", 30, snapshot=[])))
        self.assertEqual(r["error"], "query compiler error", r)
        self.assertEqual(answered, [7], r)
        self.assertEqual(len(r["dialog_snapshots"]), 1, r)
        self.assertEqual(r["dialogs_dismissed"], 1, r)
        self.assertEqual(r["dismissed_dialog_titles"], ["X2"], r)


class _FakeAltium:
    """Altium showing a script's boxes one after another: the next comes up
    once the one before is gone, and after the last the script's result is
    written (or not, with result=None)."""

    def __init__(self, *boxes, result="done", steps="sandbox start\nbefore", free=True):
        self.boxes, self.result, self.steps = list(boxes), result, steps
        self.free = free  # answers its windows' messages, with no modal dialog up
        self.files, self.launched, self.answers = None, 0, []

    def launch(self, _sandbox, files):
        self.files, self.launched = files, self.launched + 1
        if self.steps:
            files.log.write_text(self.steps, encoding="utf-8")
        self.go_on()

    def go_on(self):
        if not self.boxes and self.result is not None:
            self.files.result.write_text(self.result, encoding="utf-8")

    def up(self):
        return self.boxes[:1] if self.files else []

    def find(self, handled=None):
        return [m for m in self.up() if handled is None or not handled(m)]

    def dialogs(self):
        return [sandbox.Dialog(m.hwnd, m.cls, m.title, m.text) for m in self.up()]

    def gone(self, answer):
        self.answers.append((self.boxes.pop(0).hwnd, answer))
        self.go_on()

    def press(self, m, button=None):
        self.gone(button)
        return True

    def close(self, dialog):
        self.gone("closed")

    def is_window(self, hwnd):
        return any(m.hwnd == hwnd for m in self.up())

    def is_free(self):
        return self.free


class ScriptMessageTest(unittest.TestCase):
    """A32: a message with choices a script puts up is left open and named,
    and answer_altium_message gives the script's result. Altium is faked."""

    def setUp(self):
        import tempfile
        from unittest import mock
        import main
        self.main, self.mock = main, mock
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.addCleanup(setattr, main.altium_bridge, "_waiting", None)
        self.recovered = []

    def box(self, hwnd, title="Confirm", buttons=("&Yes", "&No"), cls="#32770", text=""):
        return self.main.altium_messages.Message(hwnd, cls, title, text, list(buttons))

    def call(self, altium, coro):
        import asyncio
        import json
        main, patch = self.main, self.mock.patch.object

        async def yes(*args, **kw):
            return None

        async def acquired(timeout):
            return True

        def recover(sb):
            self.recovered.append(1)
            return {"recovered": True, "attempts": 1}
        with patch(main, "SANDBOX_RUNS", Path(self.dir.name)), \
                patch(main.altium_bridge, "ensure_paths", yes), \
                patch(main.altium_bridge, "_exchange_lock",
                      self.mock.Mock(acquire=acquired, release=lambda: None)), \
                patch(main, "altium_limit_problem", lambda: None), \
                patch(main, "_mark_script_stuck", lambda what: None), \
                patch(main, "_clear_script_stuck", lambda: None), \
                patch(main, "_wedge_view", lambda: None), \
                patch(main, "_recover_wedged", recover), \
                patch(main, "_message_picture", lambda m: f"{m.hwnd}.png"), \
                patch(main._ScriptRun, "CLOSE_AFTER", 0), \
                patch(main._ScriptRun, "DEAD_AFTER", 1, create=True), \
                patch(main, "_altium_is_free", altium.is_free, create=True), \
                patch(main.altium_messages, "find", altium.find), \
                patch(main.altium_messages, "press", altium.press), \
                patch(main.altium_messages, "_is_window", altium.is_window), \
                patch(sandbox, "altium_hung", lambda: False), \
                patch(sandbox, "altium_dialogs", altium.dialogs), \
                patch(sandbox, "answer_dialog", altium.close), \
                patch(sandbox, "snapshot_dialog", lambda d, directory: f"{d.hwnd}.png"), \
                patch(sandbox.Sandbox, "launch", lambda sb, files: altium.launch(sb, files)):
            return json.loads(asyncio.run(coro()))

    def run_script(self, altium, timeout=30, script="I1 := 1;"):
        return self.call(altium, lambda: self.main.run_altium_script(None, script, timeout, snapshot=[]))

    def answer(self, altium, button="", wait=5):
        return self.call(altium, lambda: self.main.answer_altium_message(None, button, "", wait))

    def test_left_open_then_answered_gives_the_result(self):
        altium = _FakeAltium(self.box(1), result="answer 6")
        out = self.run_script(altium)
        self.assertFalse(out["success"], out)
        self.assertIn("'Confirm' (#32770, buttons: Yes, No)", out["error"])
        self.assertIn("The script waits on it", out["error"])
        self.assertEqual(out["altium_messages"][0]["picture"], "1.png")
        self.assertEqual((out["last_step_reached"], out["dialogs_dismissed"], out["executor_wedged"]),
                         ("before", 0, False), out)
        self.assertEqual((altium.answers, self.recovered), ([], []))
        self.assertTrue(altium.files.held.exists(), "the loop guard is not told of the wait")
        said = self.answer(altium, "yes")
        self.assertEqual((said["outcome"], said["command"]), ("replied", "run_altium_script"), said)
        self.assertEqual((said["reply"]["success"], said["reply"]["result"]), (True, "answer 6"), said)
        self.assertNotIn("reply", self.answer(altium))

    def test_named_at_a_timeout_shorter_than_the_grace(self):
        altium = _FakeAltium(self.box(1))
        with self.mock.patch.object(self.main.altium_messages.Watch, "due", lambda self, found, now: []):
            out = self.run_script(altium, 1)
        self.assertIn("The script waits on it", out["error"])
        self.assertEqual((altium.answers, self.recovered), ([], []))

    def test_a_run_behind_an_open_message_is_not_launched(self):
        altium = _FakeAltium(self.box(1))
        self.run_script(altium)
        out = self.run_script(altium)
        self.assertTrue(out["error"].startswith("Not run: 'run_altium_script'"), out)
        self.assertEqual((altium.launched, altium.answers), (1, []))
        self.assertEqual(self.answer(altium, "No")["outcome"], "replied")

    def test_a_second_message_and_a_lone_ok(self):
        altium = _FakeAltium(self.box(1), self.box(2, "X2", ["OK"]), self.box(3, "Again"))
        self.run_script(altium)
        said = self.answer(altium, "Yes")
        self.assertEqual((said["outcome"], said["altium_messages"][0]["title"]), ("another_message", "Again"), said)
        said = self.answer(altium, "No")
        self.assertEqual((said["outcome"], said["reply"]["dialogs_dismissed"]), ("replied", 1), said)
        self.assertEqual(altium.answers, [(1, "&Yes"), (2, "closed"), (3, "&No")])

    def test_a_lone_ok_alone_is_closed_and_counted(self):
        out = self.run_script(_FakeAltium(self.box(1, "X2", ["OK"])))
        self.assertEqual((out["success"], out["dialogs_dismissed"]), (True, 1), out)

    ERROR = "Undeclared identifier: Foo at Line:9999, Char:1. Continue execution?"

    def test_an_error_box_after_the_answer_is_the_scripts_error(self):
        altium = _FakeAltium(self.box(1), self.box(2, "X2", ["OK", "Cancel"], text=self.ERROR), result=None)
        self.run_script(altium)
        said = self.answer(altium, "Yes")
        self.assertEqual(said["outcome"], "replied", said)
        self.assertFalse(said["reply"]["success"], said)
        self.assertEqual(said["reply"]["altium_message"], self.ERROR, said)
        self.assertEqual(self.recovered, [1])

    def test_an_error_box_nobody_watched_is_read_by_either_call(self):
        # The message was answered in Altium, then the script stopped
        for button in ("", "Cancel"):
            with self.subTest(button=button):
                altium = _FakeAltium(self.box(1), self.box(2, "X2", ["OK", "Cancel"], text=self.ERROR), result=None)
                self.run_script(altium)
                altium.gone("by hand")
                said = self.answer(altium, button)
                self.assertEqual(said["command"], "run_altium_script", said)
                self.assertEqual(said["reply"]["altium_message"], self.ERROR, said)
                self.assertEqual(said.get("messages", []), [], said)
                self.assertEqual(len(altium.answers), 2)

    def test_no_result_yet_is_read_later(self):
        altium = _FakeAltium(self.box(1), result=None, free=False)  # still running
        self.run_script(altium)
        said = self.answer(altium, "Yes", 1)
        self.assertEqual(said["outcome"], "no_reply_yet", said)
        self.assertEqual(self.recovered, [])
        altium.files.result.write_text("late", encoding="utf-8")
        self.assertEqual(self.answer(altium)["reply"]["result"], "late")

    def test_a_new_run_drops_the_one_answered_in_altium(self):
        altium = _FakeAltium(self.box(1))
        self.run_script(altium)
        altium.gone("by hand")
        self.assertTrue(self.run_script(_FakeAltium())["success"])
        self.assertNotIn("reply", self.answer(altium))

    def kept(self):
        """A script whose message was answered in Altium, still running."""
        altium = _FakeAltium(self.box(1), result=None, free=False)
        self.run_script(altium)
        altium.gone("by hand")
        return altium

    def test_a_run_that_never_started_drops_nothing_and_never_runs(self):
        # A169: Altium held by the first script keeps the launch for later
        first = self.kept()
        second = _FakeAltium(steps="", result=None, free=False)
        out = self.run_script(second, 1)
        self.assertIn("Altium never started the script", out["error"])
        self.assertIn("will not run later", out["diagnosis"])
        self.assertNotIn("I1 := 1", second.files.script.read_text(encoding="ascii"))
        listed = self.answer(first)
        self.assertIn("'run_altium_script', which waited on one", listed["note"])
        first.files.result.write_text("late", encoding="utf-8")
        self.assertEqual(self.answer(first)["reply"]["result"], "late")

    def test_the_kept_scripts_next_box_is_not_the_new_runs(self):
        # Its next message, its error box, and an access violation's box
        for box in (self.box(2, "Again"), self.box(2, "X2", ["OK", "Cancel"], text=self.ERROR),
                    self.box(2, *self.CRASH)):
            with self.subTest(box.title):
                first = self.kept()
                second = _FakeAltium(box, steps="", result=None, free=False)
                out = self.run_script(second, 5)
                self.assertTrue(out["error"].startswith("Not run: 'run_altium_script'"), out)
                self.assertIn(f"'{box.title}'", out["error"])
                self.assertNotIn("run_file", out)
                self.assertNotIn("I1 := 1", second.files.script.read_text(encoding="ascii"))
                self.assertEqual((second.answers, self.recovered), ([], []))
                first.files.result.write_text("late", encoding="utf-8")
                self.assertEqual(self.answer(first)["reply"]["result"], "late")

    def test_the_kept_scripts_error_outlives_a_run_that_answers_its_box(self):
        first = self.kept()
        box = self.box(2, "X2", ["OK", "Cancel"], text=self.ERROR)
        second = _FakeAltium(box, steps="", result=None, free=False)
        second.files = first.files      # its box is up before the call
        with self.mock.patch.object(sandbox.Sandbox, "recover",
                                    lambda sb: second.gone("closed") or {"recovered": True, "attempts": 1}):
            self.assertIn("never started", self.run_script(second, 1)["error"])
        said = self.answer(second)
        self.assertEqual(said["reply"]["altium_message"], self.ERROR, said)

    def test_a_run_that_did_not_compile_drops_nothing(self):
        first = self.kept()
        first.files.result.write_text("late", encoding="utf-8")
        out = self.run_script(_FakeAltium(self.box(2, *self.CRASH), steps="", result=None))
        self.assertEqual(out["error"], "compile error", out)
        self.assertEqual(self.answer(first)["reply"]["result"], "late")

    CRASH = ("Error", ["OK"], "TMessageForm")

    def test_a_script_dead_after_its_box_ends_the_call(self):
        # A32 (e): an access violation's box, closed, and then nothing
        altium = _FakeAltium(self.box(1, *self.CRASH), result=None)
        start = time.monotonic()
        out = self.run_script(altium, 8)
        self.assertLess(time.monotonic() - start, 6, out)
        self.assertEqual((out["success"], out["error"], out["last_step_reached"]),
                         (False, "script stopped", "before"), out)
        self.assertIn("picture", out["altium_message"])
        self.assertEqual(out["dialog_snapshots"], ["1.png"], out)
        self.assertEqual((out["dialogs_dismissed"], out["executor_wedged"], self.recovered), (1, False, [1]), out)

    def test_a_script_dead_after_an_answer_is_told_by_the_answer(self):
        altium = _FakeAltium(self.box(1), result=None)
        self.run_script(altium)
        said = self.answer(altium, "Yes", 8)
        self.assertEqual((said["outcome"], (said.get("reply") or {}).get("error")),
                         ("replied", "script stopped"), said)
        self.assertEqual(self.recovered, [1])

    def test_a_script_that_may_be_running_is_not_taken_as_dead(self):
        # Altium held by it or by a dialog; no box closed; and a script that
        # has Altium answer its messages, which looks as a dead one does
        for why, boxes, free, script in (
                ("held", [self.box(1, *self.CRASH)], False, "I1 := 1;"),
                ("no box", [], True, "I1 := 1;"),
                ("pumps", [self.box(1, *self.CRASH)], True,
                 "for I1 := 1 to 9 do application.processmessages;")):
            with self.subTest(why):
                out = self.run_script(_FakeAltium(*boxes, result=None, free=free), 3, script)
                self.assertEqual(out["error"], "no result after 3 s", out)

    def test_met_before_the_script_started_is_said(self):
        out = self.run_script(_FakeAltium(self.box(1), steps=""))
        self.assertIn("had not started", out["error"])

    def test_the_busy_box_of_a_refused_launch_is_not_the_scripts(self):
        altium = _FakeAltium(self.box(1, "Information", ["OK"], "TMessageForm"), steps="", result=None)
        with self.mock.patch.object(self.main.sandbox, "answer_dialog", lambda d: None):
            out = self.run_script(altium, 1)
        self.assertIn("Altium never started the script", out["error"])


class BuildTest(unittest.TestCase):
    def test_paths_and_markers_filled(self):
        b = build("ResultText := 'ok';")
        self.assertIn(r"LogPath := 'C:\x\log.txt';", b.text)
        self.assertIn(r"OutPath := 'C:\x\out.txt';", b.text)
        self.assertNotIn("%LOG_PATH%", b.text)
        self.assertNotIn("no script loaded", b.text)
        lines = b.text.splitlines()
        self.assertEqual(lines[b.body_first_line - 1], "        ResultText := 'ok';")
        self.assertIn("// === END EXPERIMENT", lines[b.body_first_line])

    def test_user_vars_are_globals(self):
        # Global, so the script's own functions and procedures can use them
        b = build("var\n  Doc : IDispatch;\nDoc := nil;")
        lines = b.text.splitlines()
        self.assertEqual(lines[b.vars_first_line - 1], "    Doc : IDispatch;")
        self.assertLess(b.text.index("    Doc : IDispatch;"), b.text.index("procedure SandboxLog"))

    def test_body_is_its_own_procedure(self):
        # An Exit in the script ends SbxBody; Run still writes the result
        b = build("Exit;")
        body = b.text.index("procedure SbxBody;")
        run = b.text.index("procedure Run;")
        # (the template's own routines use Exit too, further indented)
        self.assertLess(body, b.text.index("\n        Exit;"))
        self.assertLess(b.text.index("\n        Exit;"), run)
        tail = b.text[run:]
        self.assertLess(tail.index("SbxBody;"), tail.index("OutLines.SaveToFile(OutPath);"))

class RoutineTest(unittest.TestCase):
    SCRIPT = ("var\n    N : Integer;\n"
              "function Twice(X : Integer) : Integer;\nvar\n    Y : Integer;\nbegin\n"
              "    Y := X * 2;\n    if Y > 0 then\n    begin\n        Result := Y;\n    end;\nend;\n"
              "\n"
              "procedure Note(S : String);\nbegin\n    try\n        SandboxLog(S);\n    finally\n"
              "        N := N + 1;\n    end;\nend;\n"
              "N := Twice(2);\nNote('x');\nResultText := IntToStr(N);")

    def test_split(self):
        sp = sandbox.split_var_block(self.SCRIPT)
        self.assertEqual(sp.decls, ["N : Integer;"])
        self.assertEqual(sp.routines[0], "function Twice(X : Integer) : Integer;")
        self.assertEqual(sp.routines[-1], "end;")
        self.assertEqual(sp.routines_offset, 2)
        self.assertEqual(sp.body[0], "N := Twice(2);")
        self.assertEqual(sp.body_offset, 21)
        rs = sandbox.routines(sp)
        self.assertEqual([r.name for r in rs], ["Twice", "Note"])
        self.assertEqual(rs[0].names, ["X", "Y"])
        self.assertEqual([r.first_line for r in rs], [3, 14])

    def test_routines_without_var_block_and_none_at_all(self):
        sp = sandbox.split_var_block("procedure P;\nbegin\n    S1 := 'end';\nend;\nP;")
        self.assertEqual(len(sp.routines), 4)
        self.assertEqual(sp.body, ["P;"])
        sp = sandbox.split_var_block("var\n  X : Integer;\n\nX := 1;")
        self.assertEqual(sp.routines, [])
        self.assertEqual(sp.body, ["X := 1;"])
        self.assertEqual(sp.body_offset, 3)

    def test_checks_know_params_locals_and_result(self):
        sp = sandbox.split_var_block(self.SCRIPT)
        self.assertEqual(sandbox.check_routines(sp), [])
        self.assertEqual(sandbox.check_declarations(sp), [])
        sp = sandbox.split_var_block("function F(A : Integer) : Integer;\nbegin\n    Z := A;\nend;\nI1 := F(1);")
        problems = sandbox.check_routines(sp)
        self.assertEqual(len(problems), 1)
        self.assertIn("line 3", problems[0])
        self.assertIn("'Z'", problems[0])

    def test_built_in_order_with_lines_mapped(self):
        b = build(self.SCRIPT)
        t = b.text
        self.assertLess(t.index("    N : Integer;"), t.index("procedure SandboxLog"))
        self.assertLess(t.index("procedure SaveDoc"), t.index("function Twice"))
        self.assertLess(t.index("function Twice"), t.index("procedure SbxBody"))
        self.assertLess(t.index("procedure SbxBody"), t.index("N := Twice(2);"))
        self.assertLess(t.index("N := Twice(2);"), t.index("procedure Run;"))
        lines = t.splitlines()
        self.assertEqual(lines[b.routines_first_line - 1], "function Twice(X : Integer) : Integer;")
        msg = f"Undeclared identifier at Line:{b.routines_first_line + 4}, Char:5"
        self.assertEqual(sandbox.map_error_line(b, msg), {"where": "script", "line": 7, "char": 5})
        msg = f"x at Line:{b.body_first_line + 1}, Char:9"
        self.assertEqual(sandbox.map_error_line(b, msg), {"where": "script", "line": 23, "char": 1})

    def test_loops_in_routines_guarded(self):
        b = build("procedure P;\nbegin\n    while I1 < 3 do I1 := I1 + 1;\nend;\nP;")
        self.assertIn("while SandboxTick(3) and (I1 < 3) do", b.text)


class DeclarationTest(unittest.TestCase):
    def test_reserved_words(self):
        sp = sandbox.split_var_block("var\n    Label, X : Integer;\n    Object : IDispatch;\nX := 1;")
        problems = sandbox.check_declarations(sp)
        self.assertEqual(len(problems), 2)
        self.assertIn("line 2", problems[0])
        self.assertIn("'Label' is a reserved word", problems[0])
        self.assertIn("line 3", problems[1])
        sp = sandbox.split_var_block("procedure P(Unit : Integer);\nbegin\nend;\nP(1);")
        self.assertIn("'Unit' is a reserved word", sandbox.check_declarations(sp)[0])

    def test_directives_that_broke_builds(self):
        for word in ("Stored", "Index", "Default", "Read", "Write", "Message", "At", "On", "Absolute"):
            sp = sandbox.split_var_block(f"var\n    {word} : Integer;\nS1 := 'x';")
            problems = sandbox.check_declarations(sp)
            self.assertEqual(len(problems), 1, word)
            self.assertIn(f"'{word}' is a reserved word", problems[0])
        sp = sandbox.split_var_block("function F(Index : Integer) : Integer;\nvar\n    Read : Integer;\n"
                                     "begin\n    Result := 1;\nend;\nI1 := F(1);")
        self.assertEqual(len(sandbox.check_declarations(sp)), 2)

    def test_variable_hiding_a_builtin_the_template_calls(self):
        sp = sandbox.split_var_block("var\n    Round, X : Integer;\nX := 1;")
        problems = sandbox.check_declarations(sp)
        self.assertEqual(len(problems), 1)
        self.assertIn("line 2", problems[0])
        self.assertIn("hides the built-in Round()", problems[0])
        # A routine's local is not global: it cannot hide the template's call
        sp = sandbox.split_var_block("procedure P;\nvar\n    Round : Integer;\nbegin\nend;\nP;")
        self.assertEqual(sandbox.check_declarations(sp), [])

    def test_skip_lint_skips_reserved_words_only(self):
        sp = sandbox.split_var_block("var\n    Label, S1 : Integer;\nprocedure Read(Unit : Integer);\n"
                                     "begin\nend;\nRead(1);")
        self.assertEqual(len(sandbox.check_declarations(sp)), 4)
        # A sandbox name declared again never compiles, so it stays refused
        problems = sandbox.check_declarations(sp, reserved_words=False)
        self.assertEqual(len(problems), 1)
        self.assertIn("'S1' is already declared", problems[0])

    def test_names_the_template_declares(self):
        sp = sandbox.split_var_block("var\n    S1 : Integer;\nfunction MM(V : Double) : Integer;\nbegin\nend;\nI1 := 1;")
        problems = sandbox.check_declarations(sp)
        self.assertEqual(len(problems), 2)
        self.assertIn("'S1' is already declared", problems[0])
        self.assertIn("'MM' is already a sandbox name", problems[1])

    def test_template_builtins_called(self):
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        for name in sandbox.TEMPLATE_BUILTINS:
            self.assertRegex(code, r"(?i)\b" + name + r"\s*\(", name)

    def test_template_globals_listed(self):
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        routines = re.findall(r"^\s*(?:procedure|function)\s+([A-Za-z_]\w*)", code, re.M | re.I)
        self.assertEqual([n for n in routines if n not in sandbox.TEMPLATE_GLOBALS], [])
        consts = re.findall(r"^\s*([A-Za-z_]\w*)\s*=", code, re.M)
        self.assertEqual([n for n in consts if n not in sandbox.TEMPLATE_GLOBALS], [])
        globals_block = code[:code.index("procedure SandboxLog")]
        for m in re.finditer(r"^\s*([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*:\s*[A-Za-z_]\w*\s*;", globals_block, re.M):
            for n in m.group(1).split(","):
                self.assertIn(n.strip(), sandbox.TEMPLATE_NAMES + sandbox.TEMPLATE_GLOBALS)


class TextOutsideTheCodePageTest(unittest.TestCase):
    def test_plain_script_unchanged(self):
        code = "S1 := 'abc';  // note\nI1 := 2;"
        self.assertEqual(sandbox.externalise_text(code), (code, [], []))

    def test_literal_taken_out(self):
        code, texts, problems = sandbox.externalise_text("S1 := '10 k\u03a9';\nS2 := 'It''s \u6f22';\nS3 := 'plain';")
        self.assertEqual(code, "S1 := SbxText(0);\nS2 := SbxText(1);\nS3 := 'plain';")
        self.assertEqual(texts, ["10 k\u03a9", "It's \u6f22"])
        self.assertEqual(problems, [])

    def test_comment_and_code(self):
        code, texts, problems = sandbox.externalise_text("// \u03a9 here\n{ and \u03a9\n here }\n\u03a9 := 1;")
        self.assertEqual(code, "// ? here\n{ and ?\n here }\n\u03a9 := 1;")
        self.assertEqual(texts, [])
        self.assertEqual(len(problems), 1)
        self.assertIn("line 4", problems[0])
        self.assertIn("U+03A9", problems[0])

    def test_quote_inside_a_comment_is_not_a_string(self):
        code, texts, _ = sandbox.externalise_text("// don't\nS1 := '\u03a9';")
        self.assertEqual(code, "// don't\nS1 := SbxText(0);")
        self.assertEqual(texts, ["\u03a9"])

    def test_built_script(self):
        b = sandbox.build_script(TEMPLATE, "S1 := '\u03a9';\nResultText := S1;", r"C:\x\log.txt", r"C:\x\out.txt",
                                 text_path=r"C:\x\text.txt")
        self.assertEqual(b.texts, ["\u03a9"])
        self.assertIn("S1 := SbxText(0);", b.text)
        self.assertIn(r"SbxTexts.LoadFromFile('C:\x\text.txt');", b.text)
        self.assertNotIn("%TEXT_PATH%", b.text)
        # line numbers still point at the script as written
        self.assertEqual(b.text.splitlines()[b.body_first_line].strip(), "ResultText := S1;")
        b.text.encode(sandbox.ANSI_CODEC)   # nothing left that the script file cannot hold

    def test_template_saves_log_and_result_as_utf8(self):
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        self.assertIn("SbxUtf8(LogLines)", code)
        self.assertIn("SbxUtf8(OutLines)", code)


class PrecedenceTest(unittest.TestCase):
    def problems(self, code):
        return sandbox.precedence_problems(sandbox.strip_strings_and_comments(code))

    def test_comparison_next_to_and_or(self):
        p = self.problems("I1 := 1;\nif I1 = 1 and I2 = 2 then S1 := 'a';")
        self.assertEqual(len(p), 1)
        self.assertIn("line 2", p[0])
        self.assertEqual(len(self.problems("while (I1 < 3) and\n  I2 > 0 do I1 := I1 + 1;")), 1)
        self.assertEqual(len(self.problems("B1 := X = 1 or Y;")), 1)
        self.assertEqual(len(self.problems("if F(A = 1 or B) then ;")), 1)
        # Within one argument the comma does not hide it
        self.assertEqual(len(self.problems("I1 := Max(I2, A = 1 or B);")), 1)
        self.assertEqual(len(self.problems("I1 := Max(A = 1 or B, I2);")), 1)

    def test_parenthesized_and_plain_pass(self):
        for ok in ("if (I1 = 1) and (I2 = 2) then S1 := 'a';",
                   "if A and B then S1 := 'x' else if C = 2 then S1 := 'y';",
                   "S1 := 'a = 1 and b';\nI1 := I2 and 3;\nif I1 = 1 then I2 := 3 and I1;",
                   "repeat I1 := I1 + 1 until (I1 = 3) or (I2 > 4);",
                   "Ok := Pos('x', S1) > 0;\nX := A[I1 = 1];",
                   "function F(A : Integer = 4; B : Boolean = False) : Integer;",
                   # Commas separate arguments: a comparison in one, or in another
                   "I1 := Max(A = 1, B or C);",
                   "S1 := Copy(S2, I1 = 1, I2 and 3);"):
            self.assertEqual(self.problems(ok), [], ok)

    def test_not_before_comparison(self):
        p = self.problems("if not I1 = 1 then S1 := 'a';")
        self.assertEqual(len(p), 1)
        self.assertIn("not I1 =", p[0])
        self.assertEqual(len(self.problems("if not Obj1.Selection(1) <> 0 then ;")), 1)
        self.assertEqual(self.problems("if not (I1 = 1) then ;\nif not B1 then ;\nif I1 <> 1 then ;"), [])

    def test_reported_by_lint(self):
        sp = sandbox.split_var_block("var\n  X : Integer;\nif X = 1 and X = 2 then X := 3;")
        p = sandbox.lint_script(sp.body, sp.body_offset, sp.decls)
        self.assertEqual(len(p), 1)
        self.assertIn("line 3", p[0])


class SnapshotTest(unittest.TestCase):
    def test_doc_paths_from_string_literals(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "A.SchDoc"
            b = Path(d) / "it's.PcbDoc"
            a.write_text("x")
            b.write_text("y")
            q = str(b).replace("'", "''")
            script = (f"Obj1 := OpenSchDoc('{a}');\nSaveDoc('{str(a).upper()}');\n"
                      f"S1 := '{q}';\nS2 := '{d}\\missing.SchDoc';\nS3 := 'Rel.SchDoc';")
            self.assertEqual(sandbox.doc_paths(script), [str(a), str(b)])

    def _docs(self, d, *names):
        for n in names:
            (Path(d) / n).write_text("x")
        return [str(Path(d) / n) for n in names]

    def test_doc_paths_joined_from_parts(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a, b, c, e = self._docs(d, "A.SchDoc", "B.PcbDoc", "C.SchLib", "it's.OutJob")
            f = d + "\\"
            for script, want in (
                    (f"P := '{f}';\nObj1 := OpenSchDoc(P + 'A.SchDoc');", [a]),
                    (f"var P, q : String;\nbegin p := '{d}' + '\\';\nSaveDoc(P + 'B' + '.PcbDoc') end;", [b]),
                    (f"SaveDoc('{f}' + 'C.SchLib');", [c]),
                    (f"P := '{f}';\nQ := P + 'it''s.OutJob';", [e]),
                    (f"P := {{ not '{d}' }} '{f}'; // it's\nSaveDoc(P (* + 'x' *) + 'A.SchDoc');", [a]),
                    # a brace and // inside a literal are not comments
                    (f"S1 := '{{'; S2 := '//'; SaveDoc('{f}' + 'A.SchDoc');", [a]),
                    # a full path in a comment is copied, as before
                    (f"{{'{a}'}}", [a]),
                    # the loop only uses the variable
                    (f"P := '{f}';\nfor I1 := 0 to 1 do begin SaveDoc(P + 'A.SchDoc'); end;", [a]),
                    # set after the loops have ended
                    (f"for I1 := 0 to 1 do if B1 = 1 then begin end else B2 := 1;\n"
                     f"while B1 = 1 do repeat B1 := 0; until True;\n"
                     f"P := '{f}';\nSaveDoc(P + 'A.SchDoc');", [a])):
                with self.subTest(script=script):
                    self.assertEqual(sandbox.doc_paths(script), want)
                    self.assertEqual(sandbox.unresolved_doc_names(script), [])

    def test_doc_paths_not_guessed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self._docs(d, "A.SchDoc")
            f = d + "\\"
            use = "\nSaveDoc(P + 'A.SchDoc');"
            for script in (
                    f"P := 'C:\\other\\';\nP := '{f}';" + use,
                    f"P := '{f}';\np := p;" + use,
                    f"for I1 := 0 to 1 do\nbegin\n  P := '{f}';\nend;" + use,
                    f"for I1 := 0 to 1 do P := '{f}';" + use,
                    f"while B1 = 0 do begin B1 := 1; P := '{f}'; end;" + use,
                    f"repeat P := '{f}'; until True;" + use,
                    f"with Obj1 do P := '{f}';" + use,
                    f"P := '{f}'; P[1] := 'D';" + use,
                    f"P := '{f}'; Delete(P, 1, 2);" + use,
                    f"procedure M(var S : String); begin S := ''; end;\nP := '{f}'; M(P);" + use,
                    f"procedure M(P : String);\nbegin SaveDoc(P + 'A.SchDoc'); end;\nP := '{f}';",
                    f"var P : String;\nprocedure M; var P : String; begin end;\nP := '{f}';" + use,
                    "P := ParamStr(1);" + use,
                    f"P := '{f}'#13;" + use,
                    f"P := Chr(67) + '{f[1:]}';" + use,
                    f"P := '{f}';\nSaveDoc(P + IntToStr(1) + 'A.SchDoc');",
                    f"P := '{f}';\nSaveDoc(GetDir + P + 'A.SchDoc');",
                    f"P := '{f}';\nSaveDoc(Obj1.P + 'A.SchDoc');",
                    f"P := '{d}';\nSaveDoc(P + #92 + 'A.SchDoc');",
                    f"const P = '{f}';" + use,
                    "SaveDoc(S1 + 'A.SchDoc');"):
                with self.subTest(script=script):
                    self.assertEqual(sandbox.doc_paths(script), [])
                    self.assertEqual(sandbox.unresolved_doc_names(script), ["A.SchDoc"])

    def test_unresolved_names(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a, = self._docs(d, "A.SchDoc")
            # named beside a document that is copied, each once
            script = (f"SaveDoc('{a}');\nSaveDoc(S1 + 'B.SchDoc');\nSaveDoc(S1 + 'b.schdoc');\n"
                      "Obj1 := OpenSchDoc('Rel.SchLib');\nSaveDoc(S1 + '.PcbDoc');")
            self.assertEqual(sandbox.unresolved_doc_names(script), ["B.SchDoc", "Rel.SchLib", ".PcbDoc"])
            # compared or only logged: not a document the run is said to change
            quiet = ("if S1 = 'A.SchLib' then ;\nif 'B.SchLib' <> S1 then ;\nI1 := Pos('.PcbDoc', S1);\n"
                     "B1 := SameText(S1, '.SchDoc');\nSandboxLog('saved ' + 'x.SchDoc');\n"
                     "ResultText := 'no x.SchDoc'; // 'y.SchDoc'\n{ 'z.SchDoc' }")
            self.assertEqual(sandbox.unresolved_doc_names(quiet), [])
            # a full path that does not exist yet is read: nothing to copy, nothing to say
            self.assertEqual(sandbox.unresolved_doc_names(f"P := '{d}\\'; SaveDoc(P + 'new.SchDoc');"), [])

    def test_doc_paths_time_on_a_long_script(self):
        import tempfile
        import time
        with tempfile.TemporaryDirectory() as d:
            a, = self._docs(d, "A.SchDoc")
            script = (f"P := '{d}\\';\n"
                      + "S1 := S1 + 'it''s' + #13#10 + '{' + P + '''' + '.x'; // it's\n" * 3000
                      + "S2 := " + "'a' + " * 20000 + "'b';\n"
                      + "".join(f"V{i} := 'x';\n" for i in range(3000))
                      + "for I1 := 0 to 1 do " * 3000 + "B1 := 1;\n"
                      + "f(" * 5000 + "1" + ")" * 5000 + ";\n"
                      + "SaveDoc(P + 'A.SchDoc');\n" + "(* " * 5000 + "'")
            self.assertGreater(len(script), 300_000)
            start = time.monotonic()
            self.assertEqual(sandbox.doc_paths(script), [a])
            sandbox.unresolved_doc_names(script)
            self.assertLess(time.monotonic() - start, 3)

    def test_take_snapshot_and_doc_states(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "A.SchDoc"
            a.write_bytes(b"abc")
            entries = sandbox.take_snapshot(Path(d) / "snap", [str(a)])
            self.assertEqual(entries, [{"path": str(a), "copy": "0_A.SchDoc", "bytes": 3,
                                        "sha256": hashlib.sha256(b"abc").hexdigest()}])
            self.assertEqual((Path(d) / "snap" / "0_A.SchDoc").read_bytes(), b"abc")
            self.assertEqual(json.loads((Path(d) / "snap" / "manifest.json").read_text()), entries)
        states = sandbox.doc_states(["sandbox start", "DOC STATE: unsaved|C:\\X\\A.SchDoc",
                                     "DOC STATE: closed|C:\\X\\B.PcbDoc", "DOC AFTER: open|C:\\X\\B.PcbDoc"])
        self.assertEqual(states, {"c:\\x\\a.schdoc": "unsaved", "c:\\x\\b.pcbdoc": "closed"})
        after = sandbox.doc_states(["DOC AFTER: open|C:\\X\\B.PcbDoc"], sandbox.DOC_AFTER_PREFIX)
        self.assertEqual(after, {"c:\\x\\b.pcbdoc": "open"})

    def test_rollback_refused_after_a_later_save(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "A.SchDoc", Path(d) / "B.PcbDoc"
            a.write_bytes(b"before")
            b.write_bytes(b"pcb")
            snap = Path(d) / "snap"
            sandbox.take_snapshot(snap, [str(a), str(b)])
            # The end of the run was never recorded: nothing is safe to restore
            self.assertEqual(sandbox.changed_since_run(sandbox.read_manifest(snap)), [str(a), str(b)])
            a.write_bytes(b"script saved this")
            entries = sandbox.record_run_end(snap, [f"DOC STATE: open|{a}", f"DOC AFTER: unsaved|{a}"])
            self.assertEqual(entries[0]["state_before"], "open")
            self.assertEqual(entries[0]["state_after"], "unsaved")
            self.assertIsNone(entries[1]["state_before"])
            self.assertEqual(sandbox.read_manifest(snap), entries)
            self.assertEqual(sandbox.changed_since_run(entries), [])
            # The user saves later work: rolling back would lose it
            b.write_bytes(b"user saved this")
            self.assertEqual(sandbox.changed_since_run(entries), [str(b)])
            b.unlink()
            self.assertEqual(sandbox.changed_since_run(entries), [str(b)])
        self.assertIsNone(sandbox.read_manifest(Path(d) / "gone"))

    def test_the_time_of_a_sheet_closed_unsaved_is_moved(self):
        import os
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        import main
        # name: (state before the run, after it, saved by it, time moved)
        cases = {"unsaved.SchDoc": ("unsaved", "closed", False, True),
                 "unmarked.SCHDOC": ("open", "closed", False, True),
                 "saved.SchDoc": ("unsaved", "closed", True, False),
                 "open.SchDoc": ("unsaved", "open", False, False),
                 "read.SchDoc": ("closed", "closed", False, False),
                 "board.PcbDoc": ("unsaved", "closed", False, False),
                 "died.SchDoc": ("unsaved", None, False, False)}
        with tempfile.TemporaryDirectory() as d:
            paths = {name: Path(d) / name for name in cases}
            for path in paths.values():
                path.write_bytes(b"as it was")
            snap = Path(d) / "snap"
            sandbox.take_snapshot(snap, [str(p) for p in paths.values()])
            log = Path(d) / "log.txt"
            log.write_text("\n".join([f"DOC STATE: {cases[n][0]}|{p}" for n, p in paths.items()]
                                     + [f"DOC AFTER: {cases[n][1]}|{p}" for n, p in paths.items() if cases[n][1]]),
                           encoding="utf-8")
            paths["saved.SchDoc"].write_bytes(b"saved by the run")
            for path in paths.values():
                os.utime(path, (1_000_000_000, 1_000_000_000))

            def settle():
                run = main._ScriptRun(None, SimpleNamespace(log=log), SimpleNamespace(text=""),
                                      {"snapshot": {"files": [str(p) for p in paths.values()]}}, snap, 5, 5)
                run._settle()
                return run.report
            with mock.patch.object(main.os, "utime", side_effect=PermissionError("read-only")):
                warned = settle()["warnings"]
            self.assertEqual(["unsaved.SchDoc" in warned[0], "unmarked.SCHDOC" in warned[1], len(warned)],
                             [True, True, 2], warned)
            self.assertNotIn("warnings", settle())
            self.assertEqual({n: p.stat().st_mtime != 1_000_000_000 for n, p in paths.items()},
                             {n: case[3] for n, case in cases.items()})
            self.assertEqual(paths["unsaved.SchDoc"].read_bytes(), b"as it was")

    def test_unique_paths_normalised(self):
        norm = lambda p: p.replace("/", "\\")
        self.assertEqual(sandbox.unique_paths(["C:/p/A.SchDoc", "c:\\P\\a.schdoc", "C:\\p\\B.PcbDoc"], norm),
                         ["C:\\p\\A.SchDoc", "C:\\p\\B.PcbDoc"])

    def test_nothing_snapshotted_note(self):
        self.assertIn("GetCurrentPCBBoard", sandbox.nothing_snapshotted_note(False))
        self.assertIn("snapshot=[] was passed", sandbox.nothing_snapshotted_note(True))

    def test_doc_states_logged_before_and_after_the_script(self):
        b = sandbox.build_script(TEMPLATE, "S1 := 'x';", "l", "o", snapshot_docs=["C:\\it's\\A.SchDoc"])
        run = b.text[b.text.index("procedure Run;"):]
        self.assertIn("SbxNoteDoc('C:\\it''s\\A.SchDoc');", run)
        self.assertLess(run.index("SbxNoteDoc("), run.index("SbxBody;"))
        self.assertLess(run.index("SbxSnapDocs := TStringList.Create;"), run.index("SbxNoteDoc("))
        self.assertLess(run.index("SbxBody;"), run.index("SbxNoteDocsAfter;"))
        self.assertLess(run.index("SbxNoteDocsAfter;"), run.index("SbxSnapDocs.Free;"))

    def test_norm_path(self):
        self.assertEqual(sandbox.norm_path(" C:/P//Sub\\A.SchDoc "), "c:\\p\\sub\\a.schdoc")
        self.assertEqual(sandbox.norm_path("\\\\Srv\\Share\\\\A.SchDoc"), "\\\\srv\\share\\a.schdoc")

    def test_template_finds_open_documents_by_any_spelling(self):
        # Client.IsDocumentOpen and GetDocumentByPath miss a path spelled
        # differently from Altium's; the template compares normalised paths
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        self.assertNotIn("IsDocumentOpen", code)
        for name in ("SbxDocState", "SbxCloseDoc", "SbxProjectUnsaved"):
            start = code.index(f"function {name}(")
            body = code[start:code.index("\nend;", start)]
            self.assertIn("SbxFindDoc(", body, name)
            self.assertNotIn("GetDocumentByPath", body, name)

    def test_template_reads_modified_through_booltostr(self):
        # Modified read directly in a condition is always False in a script
        code = sandbox.strip_strings_and_comments(TEMPLATE)
        self.assertEqual(re.findall(r"\.Modified\b(?!\s*,\s*True\))", code), [])
        self.assertIn("D.SetModified(False);", code)

    def test_close_state_and_reopen_scripts(self):
        paths = ["C:\\p\\A.SchDoc", "C:\\p\\P.PrjPcb", "C:\\p\\B.PcbDoc"]
        close = sandbox.close_script(paths)
        # Documents before the project, which would close them with it
        self.assertEqual(re.findall(r"SbxCloseDoc\('([^']+)'\)", close),
                         ["C:\\p\\A.SchDoc", "C:\\p\\B.PcbDoc", "C:\\p\\P.PrjPcb"])
        self.assertEqual(sandbox.check_script(close.split("\n"), []), [])
        state = sandbox.state_script(paths)
        self.assertEqual(state.count("SbxDocState("), 3)
        self.assertEqual(state.count("SbxProjectUnsaved("), 1)
        self.assertIn("SbxProjectUnsaved('C:\\p\\P.PrjPcb', '|C:\\P\\A.SCHDOC||C:\\P\\P.PRJPCB||C:\\P\\B.PCBDOC|')",
                      state)
        # The skip list is compared with SbxNormPath's form of each path
        self.assertIn("'|C:\\P\\A.SCHDOC||\\\\SRV\\P\\B.PCBDOC||C:\\P\\P.PRJPCB|'",
                      sandbox.state_script(["C:/p//A.SchDoc", "\\\\srv\\p\\\\B.PcbDoc", "C:\\p\\P.PrjPcb"]))
        self.assertEqual(sandbox.check_script(state.split("\n"), []), [])
        now, children = sandbox.parse_states(
            "unsaved|C:\\p\\A.SchDoc\nopen|C:\\p\\P.PrjPcb\nchildren|C:\\p\\P.PrjPcb|C:\\p\\C.SchDoc*C:\\p\\D.SchDoc*\n"
            "closed|C:\\p\\B.PcbDoc\n")
        self.assertEqual(now, {"c:\\p\\a.schdoc": "unsaved", "c:\\p\\p.prjpcb": "open", "c:\\p\\b.pcbdoc": "closed"})
        self.assertEqual(children, {"c:\\p\\p.prjpcb": ["C:\\p\\C.SchDoc", "C:\\p\\D.SchDoc"]})
        self.assertEqual(sandbox.parse_states("children|C:\\p\\P.PrjPcb|\n")[1], {"c:\\p\\p.prjpcb": []})
        reopen = sandbox.reopen_script(paths)
        self.assertIn("Client.OpenDocument('SCH', 'C:\\p\\A.SchDoc');", reopen)
        self.assertIn("GetWorkspace.DM_OpenProject('C:\\p\\P.PrjPcb', True);", reopen)
        self.assertIn("Client.OpenDocument('PCB', 'C:\\p\\B.PcbDoc');", reopen)

    def test_snapshot_dir_by_id(self):
        sb = sandbox.Sandbox("x", Path("t.pas"), Path("runs"), snapshots_dir=Path("snaps"))
        self.assertEqual(sb.snapshot_dir("Sbx_1"), Path("snaps") / "Sbx_1")
        self.assertIsNone(sb.snapshot_dir("..\\Sbx_1"))
        self.assertIsNone(sb.snapshot_dir(""))
        self.assertIsNone(sandbox.Sandbox("x", Path("t.pas"), Path("runs")).snapshot_dir("Sbx_1"))

    def test_prune_keeps_script_runs_apart_from_helpers(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            runs, snaps = Path(d) / "runs", Path(d) / "snaps"
            sb = sandbox.Sandbox("x", Path(d) / "t.pas", runs, keep_runs=2, snapshots_dir=snaps)
            runs.mkdir()
            t = time.time() - 100
            for n in range(3):
                for tag in ("Sbx", "Helper", "Probe"):
                    p = runs / f"{tag}_{n}.pas"
                    p.write_text("x")
                    os.utime(p, (t + n, t + n))
                (snaps / f"Sbx_{n}").mkdir(parents=True)
                os.utime(snaps / f"Sbx_{n}", (t + n, t + n))
            (runs / "Sbx_0_snapshot").mkdir()        # the old place, readable by every account
            sb.prune()
            self.assertEqual(sorted(p.stem for p in runs.glob("Sbx_*.pas")), ["Sbx_1", "Sbx_2"])
            # Five helper and probe runs after them did not push the script runs out
            self.assertEqual(len([p for p in runs.glob("*.pas") if not p.stem.startswith("Sbx")]), 2)
            self.assertEqual(sorted(p.name for p in snaps.iterdir()), ["Sbx_1", "Sbx_2"])
            self.assertFalse((runs / "Sbx_0_snapshot").exists())

    def test_prune_removes_a_snapshot_with_a_read_only_file(self):
        import stat
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            runs, snaps = Path(d) / "runs", Path(d) / "snaps"
            sb = sandbox.Sandbox("x", Path(d) / "t.pas", runs, keep_runs=1, snapshots_dir=snaps)
            t = time.time() - 100
            copies = []
            # an old run's snapshot, one in the old place beside the runs, and the newest
            for n, folder in enumerate((snaps / "Sbx_0", runs / "Sbx_0_snapshot", snaps / "Sbx_1")):
                folder.mkdir(parents=True)
                copies.append(folder / "A.SchDoc")
                copies[-1].write_text("x")
                os.chmod(copies[-1], stat.S_IREAD)  # as a copy of a read-only document is
                os.utime(folder, (t + n, t + n))
            try:
                sb.prune()
                self.assertEqual(sorted(p.name for p in snaps.iterdir()), ["Sbx_1"])
                self.assertEqual(list(runs.iterdir()), [])
                self.assertFalse(os.access(copies[2], os.W_OK), "a kept snapshot keeps its mark")
            finally:
                for copy in copies:
                    if copy.exists():
                        os.chmod(copy, stat.S_IWRITE)

    def test_prune_names_a_folder_it_could_not_remove(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            snaps = Path(d) / "snaps"
            sb = sandbox.Sandbox("x", Path(d) / "t.pas", Path(d) / "runs", keep_runs=0, snapshots_dir=snaps)
            (snaps / "Sbx_0").mkdir(parents=True)
            with mock.patch.object(sandbox.shutil, "rmtree"), self.assertLogs("AltiumMCPServer", "WARNING") as logged:
                sb.prune()
            self.assertIn(str(snaps / "Sbx_0"), logged.output[0])


class HelperDialogTest(unittest.TestCase):
    def test_only_new_dialogs_closed_and_listed_once(self):
        import tempfile
        from unittest import mock
        users = sandbox.Dialog(1, "TMessageForm", "Confirm")
        prompt = sandbox.Dialog(2, "TMessageForm", "Confirm")
        error = sandbox.Dialog(3, "TMessageForm", "Error")
        calls = {"n": 0}

        def dialogs():
            calls["n"] += 1
            return [users] if calls["n"] == 1 else [users, prompt, error]

        answered = []
        with tempfile.TemporaryDirectory() as d:
            sb = sandbox.Sandbox("x", Path(d) / "t.pas", Path(d))
            files = sb.new_run_files("Helper")
            with mock.patch.object(sandbox, "altium_dialogs", dialogs), \
                    mock.patch.object(sandbox, "answer_dialog", lambda dlg: answered.append(dlg.hwnd)), \
                    mock.patch.object(sandbox.Sandbox, "write", lambda self, f, script: None), \
                    mock.patch.object(sandbox.Sandbox, "launch", lambda self, f: None), \
                    mock.patch.object(sandbox.time, "sleep", lambda s: None):
                closed = []
                self.assertFalse(sb._run_until_done(files, "x", 0.3, closed))
                self.assertEqual(closed, [{"title": "Confirm", "picture": None}])
                self.assertNotIn(1, answered)
                self.assertIn(2, answered)
                self.assertIn(3, answered)
                # Without the list, only error boxes are answered
                answered.clear()
                calls["n"] = 0
                sb._run_until_done(files, "x", 0.3)
                self.assertEqual(set(answered), {3})


class LoopGuardTest(unittest.TestCase):
    def test_while_and_repeat(self):
        code = "while I1 < 10 do\n  I1 := I1 + 1;\nrepeat\n  I2 := I2 + 1;\nuntil I2 > 5;"
        self.assertEqual(sandbox.guard_loops(code, 1),
                         "while SandboxTick(1) and (I1 < 10) do\n  I1 := I1 + 1;\nrepeat\n"
                         "  I2 := I2 + 1;\nuntil (not SandboxTick(5)) or (I2 > 5);")

    def test_line_numbers_follow_first_line_and_lines_are_kept(self):
        code = "S1 := 'a';\n\nwhile (A <> nil)\n  and (B = nil) do\n  A := nil;"
        out = sandbox.guard_loops(code, 4)
        self.assertIn("while SandboxTick(6) and ((A <> nil)\n  and (B = nil)) do", out)
        self.assertEqual(out.count("\n"), code.count("\n"))

    def test_nested_loops(self):
        # The script that froze Altium: an outer retry loop around an iterator walk
        code = ("while K = 1 do\nbegin\n  C := It.FirstSchObject;\n"
                "  while (C <> nil) and (Hit = nil) do\n    C := It.NextSchObject;\nend;")
        out = sandbox.guard_loops(code, 7)
        self.assertIn("while SandboxTick(7) and (K = 1) do", out)
        self.assertIn("while SandboxTick(10) and ((C <> nil) and (Hit = nil)) do", out)

    def test_until_ends_at_end_or_else_or_text_end(self):
        self.assertEqual(sandbox.guard_loops("repeat I1 := I1 + 1 until I1 = 3\nend", 1),
                         "repeat I1 := I1 + 1 until (not SandboxTick(1)) or (I1 = 3)\nend")
        self.assertEqual(sandbox.guard_loops("repeat I1 := 1 until F(I1, 2) > 0", 1),
                         "repeat I1 := 1 until (not SandboxTick(1)) or (F(I1, 2) > 0)")

    def test_strings_comments_properties_and_for_untouched(self):
        code = ("S1 := 'while x do';\n// while y do\n{ repeat until z; }\n"
                "Obj1.While := 1;\nfor I1 := 0 to 9 do S2 := '';")
        self.assertEqual(sandbox.guard_loops(code, 1), code)

    def test_keywords_case_insensitive(self):
        self.assertEqual(sandbox.guard_loops("WHILE B1 = 0 DO B1 := 1;", 1),
                         "WHILE SandboxTick(1) and (B1 = 0) DO B1 := 1;")

    def test_build_guards_body_and_fills_deadline(self):
        b = sandbox.build_script(TEMPLATE, "var\n  K : Integer;\nwhile K = 1 do K := 0;",
                                 r"C:\x\log.txt", r"C:\x\out.txt", guard_seconds=42)
        self.assertNotIn(sandbox.GUARD_TOKEN, b.text)
        self.assertIn("SbxGuardUntil := Now + 42 / 86400;", b.text)
        lines = b.text.splitlines()
        # Line 3 of the submitted script, at its usual place in the run file
        self.assertEqual(lines[b.body_first_line - 1], "        while SandboxTick(3) and (K = 1) do K := 0;")

    def test_template_defines_guard(self):
        self.assertIn("function SandboxTick(Line : Integer) : Boolean;", TEMPLATE)
        self.assertIn("'" + sandbox.GUARD_PREFIX, TEMPLATE)


class UndoGroupTest(unittest.TestCase):
    def test_pre_and_post_process_routed_through_template(self):
        code = ("SchServer.ProcessControl.PreProcess(Doc, '');\n"
                "PCBServer.PreProcess;\n"
                "PcbServer . PostProcess;\n"
                "schserver.processcontrol.postprocess(Doc, '');")
        self.assertEqual(sandbox.track_undo(code),
                         "SbxPreProcess(Doc, '');\nSbxPcbPreProcess;\nSbxPcbPostProcess;\nSbxPostProcess(Doc, '');")

    def test_strings_comments_and_other_names_untouched(self):
        code = ("S1 := 'SchServer.ProcessControl.PreProcess';\n// PCBServer.PostProcess\n"
                "MySchServer.ProcessControl.PreProcess(D);\nObj1.PCBServer.PreProcess;")
        self.assertEqual(sandbox.track_undo(code), code)

    def test_build_tracks_body_and_fills_undo_path(self):
        b = sandbox.build_script(TEMPLATE, "SchServer.ProcessControl.PreProcess(Obj1, '');",
                                 r"C:\x\log.txt", r"C:\x\out.txt", undo_path=r"C:\x\undo.txt")
        self.assertNotIn(sandbox.UNDO_TOKEN, b.text)
        self.assertIn(r"SbxUndoPath := 'C:\x\undo.txt';", b.text)
        self.assertEqual(b.text.splitlines()[b.body_first_line - 1], "        SbxPreProcess(Obj1, '');")

    def test_template_closes_groups_after_the_except_block(self):
        for name in ("procedure SbxPreProcess(", "procedure SbxPostProcess(", "procedure SbxPcbPreProcess;",
                     "procedure SbxPcbPostProcess;", "procedure SbxCloseUndo;"):
            self.assertIn(name, TEMPLATE)
        self.assertIn("'" + sandbox.UNDO_PREFIX, TEMPLATE)
        # after the except block, so a script that failed still has its groups closed
        run = TEMPLATE[TEMPLATE.index("procedure Run;"):]
        self.assertLess(run.index("ExceptionMessage"), run.index("SbxCloseUndo;"))
        self.assertLess(run.index("SbxCloseUndo;"), run.index("SandboxLog('sandbox end');"))

    def test_result_is_written_in_a_finally_block(self):
        # Exit in the script ends Run; only a finally block still runs then,
        # so cleanup and the result file must be inside one
        run = TEMPLATE[TEMPLATE.index("procedure Run;"):]
        # the script itself is in SbxBody, which Run calls
        self.assertIn(sandbox.BODY_BEGIN, TEMPLATE[TEMPLATE.index("procedure SbxBody;"):TEMPLATE.index("procedure Run;")])
        body = run.index("SbxBody;")
        except_at = run.index("\n    except", body)
        finally_at = run.index("finally", except_at)
        for step in ("List1.Free;", "SbxCloseUndo;", "OutLines.SaveToFile(OutPath);"):
            self.assertLess(finally_at, run.index(step), step)
        # the finally belongs to a try opened before the script body
        self.assertRegex(run[:body], r"\btry\s+try\b")

    def test_close_leftover_undo_builds_cleanup_from_list(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            sb = sandbox.Sandbox("x2.exe", Path("t.pas"), Path(d))
            files = sb.new_run_files()
            files.undo.write_text("SCH|C:\\a\\It's.SchDoc\nPCB|\n", encoding="utf-8")
            ran = []
            sb._run_until_done = lambda f, script, timeout: ran.append(script) or True
            self.assertEqual(sb.close_leftover_undo(files), ["SCH|C:\\a\\It's.SchDoc", "PCB|"])
            # newest first, the quote doubled
            self.assertEqual(ran[0].splitlines()[:2],
                             ["PCBServer.PostProcess;", "Obj1 := SchServer.GetSchDocumentByPath('C:\\a\\It''s.SchDoc');"])
            files.undo.write_text("", encoding="utf-8")
            self.assertEqual(sb.close_leftover_undo(files), [])


class MapLineTest(unittest.TestCase):
    def test_body_line(self):
        b = build("S1 := 'a';\nS2 := Undeclared;")
        msg = f"Undeclared identifier: Undeclared at Line:{b.body_first_line + 1}, Char:15. Continue execution?"
        self.assertEqual(sandbox.map_error_line(b, msg), {"where": "script", "line": 2, "char": 7})

    def test_body_line_after_var_block(self):
        b = build("var\n  X : Integer;\nX := 1;\nS1 := Bad;")
        msg = f"at Line:{b.body_first_line + 1}, Char:9."
        self.assertEqual(sandbox.map_error_line(b, msg)["line"], 4)

    def test_var_block_line(self):
        b = build("var\n  X : Integerr;\nX := 1;")
        msg = f"Undeclared identifier: Integerr at Line:{b.vars_first_line}, Char:9."
        self.assertEqual(sandbox.map_error_line(b, msg), {"where": "var block", "line": 2, "char": 5})

    def test_template_line_and_no_line(self):
        b = build("S1 := 'a';")
        n = b.text.split("\n").index("    LogLines.Add(Msg);") + 1
        self.assertEqual(sandbox.map_error_line(b, f"at Line:{n}, Char:5"),
                         {"where": "sandbox template", "line": n, "char": 5})
        self.assertIsNone(sandbox.map_error_line(b, "Access violation"))

    def test_no_code_at_the_place_is_the_query_compiler(self):
        # A32 (f): a rule scope compiled as a board loads, its position on the
        # template's "//" line 2, past a code line's end, or past the file
        b = build("Obj1 := Client.OpenDocument('PCB', 'C:\\x\\b.PcbDoc');")
        lines = b.text.split("\n")
        self.assertEqual(lines[1].strip(), "//")
        n = lines.index("    LogLines.Add(Msg);") + 1
        for msg in (") expected at Line:2, Char:86. Continue execution?",
                    f") expected at Line:{n}, Char:40. Continue execution?",
                    f"x at Line:{len(lines) + 5}, Char:1"):
            self.assertEqual(sandbox.map_error_line(b, msg), {"where": sandbox.QUERY_COMPILER}, msg)


class RunFilesTest(unittest.TestCase):
    def test_names_unique_across_sandbox_instances(self):
        # main.py builds a new Sandbox for every call; names must still differ
        # within the same second
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a = sandbox.Sandbox("x2.exe", Path("t.pas"), Path(d)).new_run_files()
            b = sandbox.Sandbox("x2.exe", Path("t.pas"), Path(d)).new_run_files()
            self.assertNotEqual(a.script, b.script)

    def test_read_when_ready_retries_locked_file(self):
        calls = []

        def reader(path):
            calls.append(path)
            if len(calls) < 3:
                raise PermissionError("still open in Altium")
            return "ok"

        self.assertEqual(sandbox.read_when_ready(Path("r.txt"), reader, timeout=2), "ok")
        self.assertEqual(len(calls), 3)

    def test_read_when_ready_gives_up(self):
        def reader(path):
            raise PermissionError("locked")

        with self.assertRaises(PermissionError):
            sandbox.read_when_ready(Path("r.txt"), reader, timeout=0.3)


class DialogTest(unittest.TestCase):
    def test_script_error_detection(self):
        err = sandbox.Dialog(1, "#32770", "X2", "Undeclared identifier: X at Line:5, Char:20. Continue execution?")
        self.assertTrue(err.is_script_error)
        self.assertFalse(sandbox.Dialog(2, "#32770", "X2", "Save changes?").is_script_error)
        self.assertFalse(sandbox.Dialog(3, "TMessageForm", "Error", "Continue execution?").is_script_error)

    def test_error_boxes_only(self):
        # Recovery answers script errors and OK-only Error/Information boxes,
        # never a Confirm or Warning box or another #32770 dialog (the user's)
        self.assertTrue(sandbox.Dialog(1, "#32770", "X2", "Bad at Line:1, Char:2. Continue execution?").is_error_box)
        self.assertTrue(sandbox.Dialog(2, "TMessageForm", "Error").is_error_box)
        self.assertTrue(sandbox.Dialog(3, "TMessageForm", "Information").is_error_box)
        self.assertFalse(sandbox.Dialog(4, "TMessageForm", "Confirm").is_error_box)
        self.assertFalse(sandbox.Dialog(5, "TMessageForm", "Warning").is_error_box)
        self.assertFalse(sandbox.Dialog(6, "#32770", "Save As", "File name:").is_error_box)



class OneLineVarBlockTest(unittest.TestCase):
    def test_several_declarations_on_one_line(self):
        split = sandbox.split_var_block("var D: IServerDocument; P, S: String;\nS := P;\nResultText := S;")
        self.assertEqual(split.decls, ["D: IServerDocument;", "P, S: String;"])
        self.assertEqual(sandbox.declared_names(split.decls), ["D", "P", "S"])
        self.assertEqual(split.body, ["S := P;", "ResultText := S;"])

    def test_array_types(self):
        decls = ["Ls : array[0..9] of Integer;", "Names: Array of String;", "M: array [1..N, 0..3] of Double;"]
        tail = ["function F(X: Integer): Integer;", "begin", "    Result := X;", "end;", "ResultText := 'x';"]
        split = sandbox.split_var_block("\n".join(["var", "    " + decls[0], "    " + " ".join(decls[1:])] + tail))
        self.assertEqual(split.decls, decls)
        self.assertEqual(sandbox.declared_names(split.decls), ["Ls", "Names", "M"])
        self.assertEqual([r.name for r in sandbox.routines(split)], ["F"])
        # still strict: no 'of' is not a declaration, and the var block ends there
        split = sandbox.split_var_block("\n".join(["var", "    " + decls[0], "    Bad : array[0..9] Integer;"] + tail))
        self.assertEqual(split.decls, decls[:1])


class RollbackToolTest(unittest.TestCase):
    """main.rollback_altium_script with Altium faked."""

    def setUp(self):
        import asyncio
        import json
        import tempfile
        from unittest import mock
        import main
        self.main, self.json, self.mock, self.asyncio = main, json, mock, asyncio
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.doc = self.dir / "A.SchDoc"
        self.doc.write_bytes(b"before")
        patch = mock.patch.object(main, "SANDBOX_SNAPSHOTS", self.dir / "snaps")
        patch.start()
        self.addCleanup(patch.stop)
        self.sb = main._sandbox()
        sandbox.take_snapshot(self.sb.snapshot_dir("Sbx_1"), [str(self.doc)])
        # The script edits the document and leaves it unsaved
        self.doc.write_bytes(b"script saved this")
        sandbox.record_run_end(self.sb.snapshot_dir("Sbx_1"),
                               [f"DOC STATE: open|{self.doc}", f"DOC AFTER: unsaved|{self.doc}"])

    def rollback(self, running, replies=(), **kw):
        mock, main = self.mock, self.main
        calls = []

        def run_quick(_self, script, timeout=30.0, closed_dialogs=None):
            calls.append(script)
            return replies[len(calls) - 1]

        async def ensure_paths(need_script=True):
            return None
        with mock.patch.object(type(main.altium_bridge), "_altium_running", staticmethod(lambda: running)), \
                mock.patch.object(main.altium_bridge, "ensure_paths", ensure_paths), \
                mock.patch.object(main, "altium_limit_problem", lambda: None), \
                mock.patch.object(sandbox, "altium_hung", lambda: False), \
                mock.patch.object(sandbox, "altium_dialogs", lambda: []), \
                mock.patch.object(sandbox.Sandbox, "run_quick", run_quick), \
                mock.patch.object(sandbox.Sandbox, "prune", lambda _self: None):
            result = self.asyncio.run(main.rollback_altium_script(None, "Sbx_1", **kw))
        return self.json.loads(result), calls

    def test_altium_not_running_restores_without_starting_it(self):
        result, calls = self.rollback(running=False)
        self.assertTrue(result["success"], result)
        self.assertEqual(result["restored"], [str(self.doc)])
        self.assertEqual(calls, [])
        self.assertEqual(self.doc.read_bytes(), b"before")

    def test_altium_not_running_still_checks_the_disk(self):
        self.doc.write_bytes(b"user saved this")
        result, calls = self.rollback(running=False)
        self.assertFalse(result["success"])
        self.assertEqual(result["changed_since_run"], [str(self.doc)])
        self.assertEqual(self.doc.read_bytes(), b"user saved this")

    def test_unsaved_at_rollback_refused_even_if_the_run_left_it_so(self):
        result, calls = self.rollback(running=True, replies=[f"unsaved|{self.doc}\n"])
        self.assertFalse(result["success"])
        self.assertEqual(result["unsaved_now"], [str(self.doc)])
        self.assertEqual(result["left_unsaved_by_run"], [str(self.doc)])
        self.assertEqual(len(calls), 1)          # only asked for the state; nothing closed
        self.assertEqual(self.doc.read_bytes(), b"script saved this")

    def test_unsaved_restored_with_discard_unsaved(self):
        result, calls = self.rollback(running=True, discard_unsaved=True,
                                      replies=[f"unsaved|{self.doc}\n", f"open|{self.doc}\n", "reopened"])
        self.assertTrue(result["success"], result)
        self.assertEqual(result["reopened"], [str(self.doc)])
        self.assertIn("SbxCloseDoc(", calls[1])
        self.assertEqual(self.doc.read_bytes(), b"before")

    def test_reopened_under_the_name_altium_had(self):
        # The snapshot was given another spelling of the path; Altium's own
        # name for the document is the one it is reopened under
        shown = str(self.doc).upper()
        result, calls = self.rollback(running=True, discard_unsaved=True,
                                      replies=[f"unsaved|{self.doc}\n", f"open|{self.doc}|{shown}\n", "reopened"])
        self.assertTrue(result["success"], result)
        self.assertEqual(result["reopened"], [shown])
        self.assertIn(shown.replace("'", "''"), calls[2])


class ReloadDocumentToolTest(unittest.TestCase):
    """main.reload_document's save and discard with Altium faked (A88)."""

    def setUp(self):
        import asyncio
        import json
        import os
        import tempfile
        from unittest import mock
        import main
        self.main, self.json, self.mock, self.asyncio, self.os = main, json, mock, asyncio, os
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.doc = Path(tmp.name) / "B.PcbDoc"
        self.doc.write_bytes(b"before")
        os.utime(self.doc, (1_000_000_000, 1_000_000_000))

    def reload(self, quick=(), bridge=(), writes=False, **kw):
        mock, main = self.mock, self.main
        quick_calls, bridge_calls = [], []

        def run_quick(_self, script, timeout=30.0, closed_dialogs=None):
            quick_calls.append(script)
            if writes and len(quick_calls) == 1:
                self.doc.write_bytes(b"saved")
            return quick[len(quick_calls) - 1]

        async def bridge_json(command, params, **_):
            bridge_calls.append(params)
            reply = bridge[len(bridge_calls) - 1]
            return (None, reply) if isinstance(reply, str) else (dict(reply), "")

        async def ensure_paths(need_script=True):
            return None
        with mock.patch.object(main.altium_bridge, "ensure_paths", ensure_paths), \
                mock.patch.object(main, "altium_limit_problem", lambda: None), \
                mock.patch.object(main, "_bridge_json", bridge_json), \
                mock.patch.object(sandbox, "altium_hung", lambda: False), \
                mock.patch.object(sandbox, "altium_dialogs", lambda: []), \
                mock.patch.object(sandbox.Sandbox, "run_quick", run_quick):
            result = self.asyncio.run(main.reload_document(None, str(self.doc), **kw))
        return self.json.loads(result), quick_calls, bridge_calls

    def test_save_that_wrote_nothing_fails_and_closes_nothing(self):
        result, quick, bridge = self.reload(quick=[f"open|{self.doc}", "unsaved"], save=True)
        self.assertFalse(result["success"])
        self.assertIn("B.PcbDoc was not saved", result["error"])
        self.assertIn("SaveDoc(S1)", quick[0])
        self.assertIn("SetModified(True)", quick[1])     # Altium cleared the flag
        self.assertEqual(bridge, [])                       # never closed

    def test_save_written_then_reloaded(self):
        reloaded = {"success": True, "path": str(self.doc), "kind": "PCB"}
        result, quick, bridge = self.reload(quick=[f"open|{self.doc}"], bridge=[reloaded], writes=True, save=True)
        self.assertTrue(result["success"], result)
        self.assertIs(result.get("saved"), True, result)      # A124: says it saved
        self.assertEqual(len(quick), 1)
        self.assertEqual([(p["discard_changes"], "step" in p) for p in bridge], [("false", False)])

    def test_saved_then_reload_failed_still_says_saved(self):
        # A124: the file was written before the reload failed
        result, quick, bridge = self.reload(quick=[f"open|{self.doc}"], writes=True, save=True,
                                            bridge=["ERROR: Closed it but could not open it again"])
        self.assertFalse(result["success"])
        self.assertIs(result.get("saved"), True, result)

    def test_reload_without_save_does_not_say_saved(self):
        reloaded = {"success": True, "path": str(self.doc), "kind": "PCB"}
        result, quick, bridge = self.reload(bridge=[reloaded])
        self.assertTrue(result["success"], result)
        self.assertNotIn("saved", result)

    def test_refusal_of_a_modified_document_names_save(self):
        # A124: the message comes from the bridge script (Altium_API.pas),
        # so it is read there; the live test calls it in Altium
        src = (Path(self.main.__file__).parent / "AltiumScript" / "Altium_API.pas").read_text(encoding="utf-8")
        body = src[src.index("function ExecuteReloadDocument"):]
        refusal = body[body.index("has unsaved changes"):]
        refusal = refusal[:refusal.index(";")]
        self.assertIn("save=true", refusal)
        self.assertIn("discard_changes=true", refusal)

    def test_save_still_modified_fails(self):
        result, quick, bridge = self.reload(quick=[f"unsaved|{self.doc}", "unsaved"], writes=True, save=True)
        self.assertFalse(result["success"])
        self.assertIn("still has it modified", result["error"])
        self.assertEqual(bridge, [])

    def test_discard_moves_the_file_time_between_close_and_open(self):
        # Always: a sheet can hold dropped edits and not be marked (A196)
        closed = {"success": True, "path": str(self.doc), "kind": "PCB"}
        result, quick, bridge = self.reload(bridge=[closed, closed], discard_changes=True)
        self.assertTrue(result["success"], result)
        self.assertEqual([p.get("step") for p in bridge], ["close", "open"])
        self.assertGreater(self.os.stat(self.doc).st_mtime, 1_000_000_000)
        self.assertEqual(self.doc.read_bytes(), b"before")

    def test_discard_says_when_the_file_time_could_not_be_moved(self):
        closed = {"success": True, "path": str(self.doc), "kind": "PCB"}
        with self.mock.patch.object(self.main.os, "utime", side_effect=PermissionError("read-only")):
            result, quick, bridge = self.reload(bridge=[closed, closed], discard_changes=True)
        self.assertFalse(result["success"])
        self.assertIn("could not be moved (read-only)", result["error"])
        self.assertEqual([p.get("step") for p in bridge], ["close", "open"])     # open again all the same

    def test_save_and_discard_refused(self):
        result, quick, bridge = self.reload(save=True, discard_changes=True)
        self.assertFalse(result["success"])
        self.assertEqual((quick, bridge), ([], []))


class HostAccessTest(unittest.TestCase):
    """Calls that reach outside Altium (issue #126)."""

    def problems(self, script):
        return sandbox.host_access_problems(script)

    def test_ordinary_scripts_pass(self):
        self.assertEqual(self.problems("""var L : TStringList; Doc : ISch_Document;
begin
    Doc := OpenSchDoc('C:\\P\\Top.SchDoc');
    L := TStringList.Create;
    L.Append('a');
    L.Assign(List1);
    ResetParameters;
    AddStringParameter('ObjectKind', 'Document');
    RunProcess('WorkspaceManager:OpenObject');
    if FileExists('C:\\P\\Top.SchDoc') then SaveDoc('C:\\P\\Top.SchDoc');
    // RunApplication('calc.exe') in a comment, and 'LoadFromFile' in a string
    ResultText := 'LoadFromFile' + L.Text;
end;"""), [])

    def test_programs_files_com_and_dlls_are_found(self):
        for code, word in (("RunApplication('calc.exe');", "RunApplication"),
                           ("runapplication('cmd.exe /c dir');", "another program"),
                           ("L.LoadFromFile('C:\\x.txt');", "LoadFromFile"),
                           ("L.SaveToFile('C:\\x.txt');", "SaveToFile"),
                           ("FindFiles('C:\\', '*.*', faAnyFile, False, L);", "FindFiles"),
                           ("AssignFile(F, 'C:\\x.txt');", "AssignFile"),
                           ("Reset(F);", "Reset"),
                           ("Rewrite (F);", "Rewrite"),
                           ("DeleteFile('C:\\x.txt');", "DeleteFile"),
                           ("O := CreateOleObject('Scripting.FileSystemObject');", "COM object"),
                           ("S := TFileStream.Create('C:\\x', 0);", "TFileStream"),
                           ("function GetTickCount : Integer; external 'kernel32.dll';", "DLL")):
            p = self.problems("begin\n    " + code + "\nend;")
            self.assertEqual(len(p), 1, code)
            self.assertIn(word, p[0], code)
            self.assertTrue(p[0].startswith("line 2:") or "external" in code, p[0])

    def test_another_script_through_a_process_is_found(self):
        p = self.problems("""begin
    AddStringParameter('Text', 'begin RunApplication(''calc.exe''); end;');
    RunProcess('ScriptingSystem:RunScriptText');
end;""")
        self.assertEqual(p, ["line 3: a ScriptingSystem process runs another script"])
        # The process name put together from two strings
        self.assertEqual(len(self.problems("begin RunProcess('Scripting' + 'System:RunScriptFile'); end;")), 1)
        self.assertEqual(len(self.problems("begin Client.SendMessage('ScriptingSystem:RunScriptFile', 'x', 255, nil); end;")), 1)

    def test_only_the_environment_allows_it(self):
        old = os.environ.pop(sandbox.HOST_ACCESS_ENV, None)
        try:
            self.assertFalse(sandbox.host_access_allowed())
            for value, allowed in (("1", True), ("true", True), ("0", False), ("", False), ("no", False)):
                os.environ[sandbox.HOST_ACCESS_ENV] = value
                self.assertEqual(sandbox.host_access_allowed(), allowed, value)
        finally:
            os.environ.pop(sandbox.HOST_ACCESS_ENV, None)
            if old is not None:
                os.environ[sandbox.HOST_ACCESS_ENV] = old


if __name__ == "__main__":
    unittest.main()
