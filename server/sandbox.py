"""Building, checking and running run_altium_script sandbox scripts.

Pure-Python parts (template filling, the variable block, the pre-run check and
line mapping) are unit-tested in tests/test_sandbox.py. The Windows parts talk
to the running Altium (X2.EXE) only through its command line and through
messages to its own dialog windows, so they never depend on which window has
the keyboard focus.

Why each run gets its own file
------------------------------
Running Sandbox.pas as a script *project* (-RScriptingSystem:RunScript with
ProjectName=...) makes Altium compile the copy it holds open in its script
editor, not the file on disk. After a failure that copy is the broken script,
so later runs repeat the old error or return an old result (see PR #13).
ScriptingSystem:RunScriptFile on a file name that was never used before has no
such copy to fall back on.

What a failing script looks like
--------------------------------
Compile errors and run-time errors (including a call on a nil interface,
which DelphiScript reports as "Undeclared identifier: <method>") both open a
#32770 dialog owned by X2.EXE whose text ends in "Continue execution?". While
it is open every later script run is ignored. Answering it with Cancel stops
the script; -REditScript:Stop then clears any paused debugger state.

Why loops are guarded
---------------------
A script that is still running cannot be stopped at all: it runs on Altium's
UI thread, and both -REditScript:Stop and answering dialogs are window
messages that thread no longer reads. A loop that never ends therefore
freezes Altium until X2.EXE is killed (issue #37). build_script makes every
while and repeat loop also call the template's SandboxTick, which ends all
loops once a deadline has passed, so the script finishes on its own.

Functions and procedures
------------------------
DelphiScript has no nested routines, and a script's statements run inside the
template. So a script is split into its var block, the functions and
procedures that follow it, and its statements. The var block becomes global,
the routines go after the template's helpers, and the statements become the
template's SbxBody, which Run calls: an Exit in the script then ends SbxBody,
and Run still writes the result (an Exit straight in Run skipped that, and
the tool waited until its timeout).

Snapshots
---------
Before a run the tool copies the Altium documents the script names in its
strings (or the paths it is given) into a per-user folder; a rollback puts
them back. The template logs whether each one had unsaved changes in Altium
before and after the script ran, and the tool records the hash of each file
once the run has ended. A rollback refuses a document that had unsaved
changes before the run (they were never on disk), one changed on disk since
the run (saved later by the user or by another run), and, unless told to, one
that has unsaved changes now that it did not have when the run ended.
"""

import ctypes
import hashlib
import itertools
import json
import logging
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import foreground
from altium_files import read_altium_text

logger = logging.getLogger("AltiumMCPServer")

BODY_BEGIN = "// === BEGIN EXPERIMENT"
BODY_END = "// === END EXPERIMENT"
VARS_BEGIN = "// === USER VARS"
VARS_END = "// === END USER VARS"
ROUTINES_BEGIN = "// === USER ROUTINES"
ROUTINES_END = "// === END USER ROUTINES"
DOCS_BEGIN = "// === SNAPSHOT DOCS"
DOCS_END = "// === END SNAPSHOT DOCS"
DOC_STATE_PREFIX = "DOC STATE: "    # logged by SbxNoteDoc
DOC_AFTER_PREFIX = "DOC AFTER: "    # logged by SbxNoteDocsAfter
EXCEPTION_PREFIX = "EXCEPTION: "   # logged by the template's except block
GUARD_PREFIX = "LOOP GUARD: "       # logged by SandboxTick when it ends the loops
UNDO_PREFIX = "UNDO GROUP LEFT OPEN: "  # logged by SbxCloseUndo
LOG_TOKEN = "%LOG_PATH%"
OUT_TOKEN = "%OUT_PATH%"
GUARD_TOKEN = "%GUARD_SECONDS%"
UNDO_TOKEN = "%UNDO_PATH%"
TEXT_TOKEN = "%TEXT_PATH%"
BODY_INDENT = " " * 8
VARS_INDENT = " " * 4

# Names a script may assign without declaring them: the template's globals and
# Run's own locals. Kept in sync with SandboxScript/Sandbox.pas by
# test_template_declares_scratch_names.
TEMPLATE_NAMES = (
    ["S%d" % i for i in range(1, 10)] + ["I%d" % i for i in range(1, 10)]
    + ["B1", "B2", "B3", "F1", "F2", "F3", "F4"]
    + ["Obj%d" % i for i in range(1, 10)] + ["List1", "List2", "List3"]
    + ["IntMan", "DbDoc", "ResultText", "LogLines", "LogPath", "OutPath", "OutLines"]
)

# Every other global name of the template: a script's var block is global
# too, so declaring one of these again is a "Duplicate identifier". Kept in
# sync with SandboxScript/Sandbox.pas by test_template_globals_listed.
TEMPLATE_GLOBALS = [
    "REPLACEALL", "SbxGuardUntil", "SbxGuardTripped", "SbxUndoDocs", "SbxUndoNames", "SbxUndoPath",
    "SandboxLog", "SandboxTick", "SbxSaveUndo", "SbxPreProcess", "SbxPostProcess", "SbxPcbPreProcess",
    "SbxPcbPostProcess", "SbxCloseUndo", "MM", "OpenSchDoc", "SaveDoc", "FmtNum", "FmtMM", "ParseNum",
    "ParseMM", "SbxSnapDocs", "SbxDocState", "SbxNoteDoc", "SbxNoteDocsAfter", "SbxCloseDoc",
    "SbxProjectUnsaved", "SbxNormPath", "SbxPathKey", "SbxFindDoc", "SbxBody", "Run",
    "SbxText", "SbxTexts", "SbxUtf8",
]

# Built-in functions the template's own code calls. The script's var block is
# global, so a variable with one of these names hides the function and the
# template stops compiling ("; expected" where it calls Round(...)). Kept in
# sync with SandboxScript/Sandbox.pas by test_template_builtins_called.
TEMPLATE_BUILTINS = ["Round", "Copy", "Length", "Pos", "Trim", "BoolToStr", "FormatFloat", "IntToStr",
                     "LowerCase", "StrToFloat", "StringOfChar", "StringReplace", "UpperCase"]

# Pascal's reserved words, and the directives and type names that failed the
# same way when used as a name, with messages such as "Error in declaration
# block" or "Label name expected" (checked in AD25 for Label, Object, Unit,
# File, Out and Property; the directives broke the production units).
RESERVED_WORDS = {
    "and", "array", "as", "asm", "begin", "case", "class", "const", "constructor", "destructor", "div",
    "do", "downto", "else", "end", "except", "exports", "file", "finalization", "finally", "for",
    "function", "goto", "if", "implementation", "in", "inherited", "initialization", "inline",
    "interface", "is", "label", "library", "mod", "nil", "not", "object", "of", "or", "out", "packed",
    "procedure", "program", "property", "raise", "record", "repeat", "resourcestring", "set", "shl",
    "shr", "string", "then", "threadvar", "to", "try", "type", "unit", "until", "uses", "var", "while",
    "with", "xor",
    # directives and type names
    "absolute", "at", "default", "index", "message", "on", "read", "stored", "variant", "write",
}

# A type: a name, or an array of one (`array[0..9] of Integer`,
# `array of String`, `array[1..N, 0..3] of Double`)
_BOUND = r"\s*-?\w+\s*\.\.\s*-?\w+\s*"
_TYPE = (r"((?i:array)(\s*\[" + _BOUND + r"(," + _BOUND + r")*\]\s*|\s+)(?i:of)\s+)*"
         r"[A-Za-z_][\w.]*")
_ONE_DECL = r"[A-Za-z_]\w*(\s*,\s*[A-Za-z_]\w*)*\s*:\s*" + _TYPE + r"\s*;"
# A declaration line: one or more `Name1, Name2 : Type;` (several may share
# a line, as in `var D: IServerDocument; P, S: String;`)
_DECL_RE = re.compile(r"^\s*(" + _ONE_DECL + r"\s*)+(//.*)?$")
# A line holding only a comment: // ..., { ... } or (* ... *)
_COMMENT_LINE_RE = re.compile(r"^\s*(//.*|\{[^}]*\}|\(\*.*?\*\))\s*$")
_ASSIGN_RE = re.compile(r"(?<![\w.\]\)])([A-Za-z_]\w*)\s*:=")
_LINE_RE = re.compile(r"at Line:\s*(\d+),\s*Char:\s*(\d+)", re.IGNORECASE)
# map_error_line's place for an error at no code of the run file (A32 (f))
QUERY_COMPILER = "Altium's query compiler, on a rule scope of the board, not this script"


@dataclass
class SplitScript:
    decls: List[str]              # declaration lines of the leading var block
    decl_src: List[int]           # 1-based line of each declaration in the submitted script
    body: List[str]
    body_offset: int              # submitted-script line number = body index (1-based) + offset
    routines: List[str] = field(default_factory=list)   # function/procedure lines after the var block
    routines_offset: int = 0      # submitted-script line number = routines index (1-based) + offset


_ROUTINE_RE = re.compile(r"^\s*(function|procedure)\b", re.IGNORECASE)
_BLOCK_RE = re.compile(r"\b(begin|case|try|asm|record|end)\b", re.IGNORECASE)


def _split_routines(lines: List[str], start: int) -> int:
    """Index of the first line after the functions and procedures that start
    at lines[start] (blank lines first allowed); `start` when there are none.

    A routine ends at the `end` that closes its first `begin`; `case`, `try`
    and `record` blocks inside it are counted along. A routine that never
    ends takes the rest of the script, and the compiler reports it.
    """
    blank = _blank_strings_and_comments("\n".join(lines)).split("\n")
    i = start
    end = start
    while True:
        while i < len(blank) and not blank[i].strip():
            i += 1
        if i == len(blank) or not _ROUTINE_RE.match(blank[i]):
            return end
        depth, opened, j = 0, False, i
        while j < len(blank):
            closed = False
            for m in _BLOCK_RE.finditer(blank[j]):
                if m.group(1).lower() == "end":
                    depth -= 1
                    if opened and depth == 0:
                        closed = True
                        break
                else:
                    depth += 1
                    opened = opened or m.group(1).lower() == "begin"
            j += 1
            if closed:
                break
        i = end = j


def split_var_block(script: str) -> SplitScript:
    """Split an optional leading `var` block, and the functions and procedures
    after it, off a script.

    The block is the word `var` on a line of its own (or followed by the first
    declaration), then declaration lines of the form `Name1, Name2 : Type;`.
    It ends at the first line that is not a declaration. Blank lines and
    lines holding only a comment may come before `var` and between the
    declarations. Routines follow it (or start the script) and end where
    their outer begin..end closes.
    """
    lines = script.split("\n")

    def skippable(line):
        return not line.strip() or _COMMENT_LINE_RE.match(line)

    i = 0
    while i < len(lines) and skippable(lines[i]):
        i += 1
    if i == len(lines) or not re.match(r"^\s*var\b", lines[i], re.IGNORECASE):
        end = _split_routines(lines, 0)
        return SplitScript([], [], lines[end:], end, lines[:end], 0)
    decls, src = [], []

    def add(line: str, number: int) -> None:
        # one declaration per entry, also when a line holds several; none
        # from a comment after them (`A : Integer; // B : String;`)
        for m in re.finditer(_ONE_DECL, strip_strings_and_comments(line)):
            decls.append(m.group(0).strip())
            src.append(number)

    first = re.sub(r"^\s*var\b", "", lines[i], flags=re.IGNORECASE).strip()
    if first:
        add(first, i + 1)
    i += 1
    while i < len(lines) and (_DECL_RE.match(lines[i]) or skippable(lines[i])):
        if not skippable(lines[i]):
            add(lines[i].strip(), i + 1)
        i += 1
    end = _split_routines(lines, i)
    return SplitScript(decls, src, lines[end:], end, lines[i:end], i)


def declared_names(decls: List[str]) -> List[str]:
    names = []
    for d in decls:
        names += [n.strip() for n in d.split(":", 1)[0].split(",") if n.strip()]
    return names


def strip_strings_and_comments(code: str) -> str:
    """Pascal source with string literals and comments blanked out (line count kept)."""
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if c == "'":
            j = i + 1
            while j < n:
                if code[j] == "'" and j + 1 < n and code[j + 1] == "'":
                    j += 2
                    continue
                if code[j] == "'" or code[j] == "\n":
                    break
                j += 1
            out.append("''")
            i = j + 1
        elif code.startswith("//", i):
            j = code.find("\n", i)
            i = n if j < 0 else j
        elif c == "{" or code.startswith("(*", i):
            end = "}" if c == "{" else "*)"
            j = code.find(end, i + 1)
            j = n if j < 0 else j + len(end)
            out.append("\n" * code.count("\n", i, j))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


# Altium reads a script file in the Windows ANSI code page, whatever the file
# says about itself (a UTF-8 file with a byte order mark is read as ANSI too).
ANSI_CODEC = "mbcs" if sys.platform == "win32" else "cp1252"


def _in_code_page(text: str) -> bool:
    try:
        text.encode(ANSI_CODEC, errors="strict")
        return True
    except UnicodeEncodeError:
        return False


def externalise_text(code: str) -> Tuple[str, List[str], List[str]]:
    """(code, texts, problems) for writing a script in the ANSI code page.

    A string literal with a character outside the code page (an omega on a
    western Windows) becomes SbxText(n), and its text goes into texts: the
    template loads those from a UTF-8 file, which Altium does read as
    Unicode. Such a character in a comment becomes '?'. Anywhere else it is
    a problem, reported with its line. Line breaks are kept, so line numbers
    still match the script as it was written."""
    out, texts, problems = [], [], []
    i, n, line = 0, len(code), 1
    while i < n:
        c = code[i]
        if c == "'":
            j = i + 1
            while j < n:
                if code[j] == "'" and j + 1 < n and code[j + 1] == "'":
                    j += 2
                    continue
                if code[j] == "'" or code[j] == "\n":
                    break
                j += 1
            closed = j < n and code[j] == "'"
            literal = code[i:j + 1] if closed else code[i:j]
            if closed and not _in_code_page(literal):
                out.append(f"SbxText({len(texts)})")
                texts.append(literal[1:-1].replace("''", "'"))
            else:
                out.append(literal)
            i = j + 1 if closed else j
        elif code.startswith("//", i) or c == "{" or code.startswith("(*", i):
            if code.startswith("//", i):
                j = code.find("\n", i)
                j = n if j < 0 else j
            else:
                end = "}" if c == "{" else "*)"
                j = code.find(end, i + 1)
                j = n if j < 0 else j + len(end)
            comment = code[i:j]
            out.append("".join(ch if _in_code_page(ch) else "?" for ch in comment))
            line += comment.count("\n")
            i = j
        else:
            if c == "\n":
                line += 1
            elif not _in_code_page(c):
                problems.append(f"line {line}: the character {c!r} (U+{ord(c):04X}) is outside a string and "
                                f"outside the Windows code page Altium reads scripts in; remove it or put "
                                f"it in a quoted string")
            out.append(c)
            i += 1
    return "".join(out), texts, problems


def _blank_strings_and_comments(code: str) -> str:
    """Pascal source with string literals and comments replaced by spaces.

    Unlike strip_strings_and_comments every character keeps its offset, so a
    position found in the result is the same position in `code`.
    """
    out = list(code)
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if c == "'":
            j = i + 1
            while j < n and code[j] != "\n":
                if code[j] == "'" and j + 1 < n and code[j + 1] == "'":
                    j += 2
                    continue
                if code[j] == "'":
                    break
                j += 1
            end = min(j + 1, n)
        elif code.startswith("//", i):
            j = code.find("\n", i)
            end = n if j < 0 else j
        elif c == "{" or code.startswith("(*", i):
            close = "}" if c == "{" else "*)"
            j = code.find(close, i + 1)
            end = n if j < 0 else j + len(close)
        else:
            i += 1
            continue
        for k in range(i, end):
            if out[k] != "\n":
                out[k] = " "
        i = end
    return "".join(out)


_LOOP_RE = re.compile(r"(?<![\w.])(while|until)\b", re.IGNORECASE)
_DO_RE = re.compile(r"\bdo\b", re.IGNORECASE)
# What can follow the condition of `until`: the statement's end
_UNTIL_END_RE = re.compile(r"[()\[\];]|\b(?:end|else|except|finally|until)\b", re.IGNORECASE)


def _until_end(blank: str, start: int) -> int:
    depth = 0
    for m in _UNTIL_END_RE.finditer(blank, start):
        tok = m.group(0)
        if tok in "([":
            depth += 1
        elif tok in ")]":
            depth -= 1
        elif depth <= 0:
            return m.start()
    return len(blank)


def guard_loops(code: str, first_line: int) -> str:
    """Make every while and repeat loop in `code` also call SandboxTick.

        while C do        ->  while SandboxTick(L) and (C) do
        repeat .. until C ->  repeat .. until (not SandboxTick(L)) or (C)

    L is the line of the loop's `while` or `until` in the submitted script
    (`first_line` is the line of the first line of `code`). The condition keeps its own lines, so line
    numbers in Altium's messages still map back to the submitted script; only
    the column moves on a line that holds a loop condition. for loops are left
    alone: their bounds are fixed when they start.
    """
    blank = _blank_strings_and_comments(code)
    edits = []
    for m in _LOOP_RE.finditer(blank):
        start = m.end()
        if m.group(1).lower() == "while":
            do = _DO_RE.search(blank, start)
            if not do:
                continue  # incomplete: leave it to the compiler
            end = do.start()
        else:
            end = _until_end(blank, start)
        while start < end and code[start].isspace():
            start += 1
        while end > start and code[end - 1].isspace():
            end -= 1
        if start == end:
            continue
        line = first_line + code.count("\n", 0, m.start())
        cond = code[start:end]
        if m.group(1).lower() == "while":
            edits.append((start, end, f"SandboxTick({line}) and ({cond})"))
        else:
            edits.append((start, end, f"(not SandboxTick({line})) or ({cond})"))
    for start, end, new in reversed(edits):
        code = code[:start] + new + code[end:]
    return code


_UNDO_RE = re.compile(r"(?<![\w.])(SchServer\s*\.\s*ProcessControl|PCBServer)\s*\.\s*(Pre|Post)Process\b",
                      re.IGNORECASE)


def track_undo(code: str) -> str:
    """Route the script's PreProcess/PostProcess calls through the template's
    SbxPreProcess/SbxPostProcess (SbxPcb... for PCBServer), which remember
    the undo groups left open so the template can close them at the end.

        SchServer.ProcessControl.PreProcess(Doc, '')  ->  SbxPreProcess(Doc, '')
        PCBServer.PostProcess                         ->  SbxPcbPostProcess

    Strings and comments are left alone, and nothing moves to another line.
    """
    blank = _blank_strings_and_comments(code)
    edits = []
    for m in _UNDO_RE.finditer(blank):
        pcb = m.group(1).lower() == "pcbserver"
        edits.append((m.start(), m.end(), f"Sbx{'Pcb' if pcb else ''}{m.group(2).capitalize()}Process"))
    for start, end, new in reversed(edits):
        code = code[:start] + new + code[end:]
    return code


_PARAM_RE = re.compile(r"([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*:(?!=)")
_IDISPATCH_PARAM_RE = re.compile(r"([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*:\s*IDispatch\b", re.IGNORECASE)
_IDISPATCH_RESULT_RE = re.compile(r"(?:\)|^\s*)\s*:\s*IDispatch\s*;", re.IGNORECASE)


@dataclass
class Routine:
    name: str
    lines: List[str]
    first_line: int               # 1-based line of its header in the submitted script
    names: List[str]              # its parameters and local variables
    untyped: List[str] = field(default_factory=list)  # those declared IDispatch, and Result if it is


def routines(split: SplitScript) -> List[Routine]:
    """The script's functions and procedures with their own names."""
    found = []
    blank = _blank_strings_and_comments("\n".join(split.routines)).split("\n")
    starts = [k for k, ln in enumerate(blank) if _ROUTINE_RE.match(ln)]
    for n, k in enumerate(starts):
        stop = starts[n + 1] if n + 1 < len(starts) else len(blank)
        text = "\n".join(blank[k:stop])
        m = re.match(r"\s*(?:function|procedure)\s+([A-Za-z_]\w*)", text, re.IGNORECASE)
        head = text[m.end() if m else 0:]
        b = re.search(r"\bbegin\b", head, re.IGNORECASE)
        head = head[:b.start()] if b else head
        names = [x.strip() for g in _PARAM_RE.findall(head) for x in g.split(",")]
        untyped = [x.strip() for g in _IDISPATCH_PARAM_RE.findall(head) for x in g.split(",")]
        if _IDISPATCH_RESULT_RE.search(head):
            untyped.append("Result")
        found.append(Routine(m.group(1) if m else "", split.routines[k:stop],
                             split.routines_offset + k + 1, names, untyped))
    return found


def check_declarations(split: SplitScript, reserved_words: bool = True) -> List[str]:
    """Names the script declares that cannot compile: reserved words, and
    var-block names the template already declares. reserved_words=False
    (skip_lint) leaves out the reserved-word check, for a word it has wrong."""
    problems = []
    taken = {n.lower(): n for n in TEMPLATE_NAMES + TEMPLATE_GLOBALS}
    builtins = {n.lower() for n in TEMPLATE_BUILTINS}
    reserved = RESERVED_WORDS if reserved_words else set()
    for decl, src in zip(split.decls, split.decl_src):
        for name in declared_names([decl]):
            if name.lower() in reserved:
                problems.append(f"line {src}: '{name}' is a reserved word and cannot name a variable; "
                                f"rename it (e.g. {name}_)")
            elif name.lower() in builtins:
                problems.append(f"line {src}: a variable named '{name}' hides the built-in {name}() "
                                f"that the sandbox calls, and the script stops compiling; rename it "
                                f"(e.g. {name}_)")
            elif name.lower() in taken:
                problems.append(f"line {src}: '{name}' is already declared by the sandbox; use it without "
                                f"declaring it, or pick another name")
    for r in routines(split):
        for name in [r.name] + r.names:
            if name.lower() in reserved:
                problems.append(f"line {r.first_line}: '{name}' is a reserved word and cannot be used as "
                                f"a name in {r.name or 'a routine'}; rename it")
        if r.name.lower() in taken:
            problems.append(f"line {r.first_line}: '{r.name}' is already a sandbox name; rename the routine")
    return problems


def check_routines(split: SplitScript) -> List[str]:
    """check_script for each routine, with its parameters, local variables,
    its own name and Result as known names."""
    problems = []
    script_names = declared_names(split.decls) + [r.name for r in routines(split)]
    for r in routines(split):
        problems += check_script(r.lines, script_names + r.names + ["Result"], r.first_line - 1)
    return problems


def check_script(body_lines: List[str], extra_names: List[str], line_offset: int = 0) -> List[str]:
    """Problems that would stop the script from compiling, found before Altium sees it.

    Only assignments to plain names are checked (`X := ...`, `for X := ...`):
    a name that is neither a sandbox variable nor declared in the script's
    `var` block always fails with "Undeclared identifier". Property and array
    assignments (`Obj.X :=`, `A[i] :=`) are not checked. A script using `with`
    is not checked at all: inside `with Obj do X := ...`, X is Obj's property.
    """
    known = {n.lower() for n in TEMPLATE_NAMES + extra_names}
    code = strip_strings_and_comments("\n".join(body_lines))
    if re.search(r"\bwith\b", code, re.IGNORECASE):
        return []
    problems = []
    for lineno, line in enumerate(code.splitlines(), 1):
        for m in _ASSIGN_RE.finditer(line):
            name = m.group(1)
            if name.lower() not in known:
                problems.append(f"line {lineno + line_offset}: '{name}' is not declared. Use a sandbox variable "
                                f"or declare it in a leading var block (var {name} : Integer;)")
    return problems


# Calls that crashed Altium (AD26) in real sessions. The template's except block
# catches most run-time errors, but a script that fails between
# SchServer.ProcessControl.PreProcess and PostProcess leaves Altium's undo
# history broken until Altium is restarted, and some of these calls take Altium
# down without raising anything the script could catch.
KNOWN_CRASHES = [
    (r"\bGetState_DescriptionString\b", "crashes when called on objects from a schematic iterator"),
    (r"\bDM_PortObjects\b", "crashes"),
    (r"\bDM_PartDesignator\b", "does not exist; use DM_LogicalPartDesignator"),
    (r"\bVarArrayCreate\b", "hangs the sandbox (\"Catastrophic failure\", no result); "
     "use a TList of integers or a TStringList"),
    (r"\.Tag\b", "schematic objects have no Tag property"),
    (r"\bObj\d\s*:=\s*TStringList\.Create\b",
     "a TStringList held in an IDispatch variable (Obj1..Obj9) crashes when indexed; "
     "use List1..List3 or declare a TStringList in a var block"),
    (r"\bList[123]\s*\.\s*Free\b|\bList[123]\s*:=\s*nil\b",
     "List1..List3 are created and freed by the sandbox; empty them with .Clear"),
]


# Calls that reach outside Altium: other programs, files, COM objects, DLLs
# and other scripts. Work on a design needs none of them, and with them a
# client that may call run_altium_script could start any program and read
# any file as the logged-in user (issue #126). Refused unless the user has
# set HOST_ACCESS_ENV for the server. A method of the same name on an object
# (List.Append) is not meant, hence the look-behind on the bare procedures.
HOST_ACCESS_ENV = "ALTIUM_MCP_SCRIPT_HOST_ACCESS"
HOST_ACCESS = [
    (r"\b(RunApplication\w*|ShellExecute\w*|WinExec|CreateProcess\w*)\b", "starts another program"),
    (r"\b(CreateOleObject|GetOleObject|GetActiveOleObject|CreateComObject)\b", "creates a COM object"),
    (r"\b(LoadFromFile|SaveToFile|TFileStream|TIniFile|TMemIniFile|TRegistry|TRegIniFile)\b",
     "reads or writes a file or the registry"),
    (r"(?<![.\w])(AssignFile|Assign|Reset|Rewrite|Append|BlockRead|BlockWrite)\s*\(", "reads or writes a file"),
    (r"\b(FindFiles|FindFirst|FindNext)\b", "lists the files of a folder"),
    (r"\b(DeleteFile|RenameFile|CopyFile|MoveFile|CreateDir|ForceDirectories|RemoveDir|MkDir|RmDir)\b",
     "changes files or folders"),
    (r"\b(external)\b", "declares a function of a DLL"),
]
# Processes that run script text or a script file: the calls above could hide in there
_SCRIPT_PROCESS_RE = re.compile(r"scriptingsystem|runscript", re.IGNORECASE)


def host_access_allowed() -> bool:
    """Whether the user has allowed scripts to reach outside Altium."""
    return os.environ.get(HOST_ACCESS_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def string_literals(code: str) -> List[Tuple[int, str]]:
    """(line, text) of each string literal of Pascal source, comments left out."""
    found = []
    i, n, line = 0, len(code), 1
    while i < n:
        c = code[i]
        if c == "'":
            j = i + 1
            while j < n:
                if code[j] == "'" and j + 1 < n and code[j + 1] == "'":
                    j += 2
                    continue
                if code[j] == "'" or code[j] == "\n":
                    break
                j += 1
            found.append((line, code[i + 1:j].replace("''", "'")))
            i = j + 1
        elif code.startswith("//", i):
            j = code.find("\n", i)
            i = n if j < 0 else j
        elif c == "{" or code.startswith("(*", i):
            end = "}" if c == "{" else "*)"
            j = code.find(end, i + 1)
            j = n if j < 0 else j + len(end)
            line += code.count("\n", i, j)
            i = j
        else:
            if c == "\n":
                line += 1
            i += 1
    return found


def host_access_problems(script: str) -> List[str]:
    """What in a script reaches outside Altium, by line; empty when nothing does.

    Best effort, by name: it stops the direct routes, it is not a security
    boundary. The Altium API itself opens and saves documents wherever it is
    told, and a name can be put together at run time where the language
    allows it. Strings next to each other are read as one, so a process name
    split with '+' is still found.
    """
    problems = []
    code = strip_strings_and_comments(script)
    for lineno, line in enumerate(code.splitlines(), 1):
        for pat, why in HOST_ACCESS:
            m = re.search(pat, line, re.IGNORECASE)
            if m:
                problems.append(f"line {lineno}: {m.group(1)} {why}")
    literals = string_literals(script)
    joined = "".join(text for _, text in literals)
    if _SCRIPT_PROCESS_RE.search(joined):
        where = next((ln for ln, text in literals if _SCRIPT_PROCESS_RE.search(text)), literals[0][0])
        problems.append(f"line {where}: a ScriptingSystem process runs another script")
    return problems


_PREC_TOKEN_RE = re.compile(
    r":=|<>|<=|>=|[=<>()\[\];,]|\b(?:and|or|xor|then|do|of|else|begin|end|until|if|while|repeat|case)\b",
    re.IGNORECASE)
_NOT_CMP_RE = re.compile(r"\bnot\s+(?!\()[A-Za-z_][\w.]*(?:\([^()]*\)|\[[^\]]*\])*\s*(?:<>|<=|>=|=|<|>)",
                         re.IGNORECASE)


def precedence_problems(code: str, line_offset: int = 0) -> List[str]:
    """Comparisons that Pascal's precedence splits in the wrong place.

    `and`, `or` and `not` bind tighter than `=`, `<`, ...: `A = 1 and B = 2`
    is `A = (1 and B) = 2`, which AD25 rejects with "Then expected", and
    `not A = B` is `(not A) = B`, which runs and gives the wrong answer.
    `code` has its strings and comments stripped.
    """
    problems = []
    frames = [[False, None]]          # per parenthesis level: has comparison, line of and/or
    line = 1

    def check(frame):
        if frame[0] and frame[1] is not None:
            problems.append(f"line {frame[1] + line_offset}: a comparison next to and/or without "
                            f"parentheses: 'A = 1 and B = 2' reads as 'A = (1 and B) = 2'. Write "
                            f"'(A = 1) and (B = 2)'")

    pos = 0
    for m in _PREC_TOKEN_RE.finditer(code):
        line += code.count("\n", pos, m.start())
        pos = m.start()
        tok = m.group(0).lower()
        if tok in "([":
            frames.append([False, None])
        elif tok in ")]":
            if len(frames) > 1:
                check(frames.pop())
        elif tok in ("<>", "<=", ">=", "=", "<", ">"):
            frames[-1][0] = True
        elif tok in ("and", "or", "xor"):
            if frames[-1][1] is None:
                frames[-1][1] = line
        elif tok == ",":              # ends an argument: 'Max(A = 1, B or C)' is fine
            check(frames[-1])
            frames[-1] = [False, None]
        else:                         # a statement or clause boundary
            for f in frames:
                check(f)
            frames = [[False, None]]
    for f in frames:
        check(f)
    for lineno, text in enumerate(code.splitlines(), 1):
        m = _NOT_CMP_RE.search(text)
        if m:
            problems.append(f"line {lineno + line_offset}: '{' '.join(m.group(0).split())} ...' reads as "
                            f"'(not ...) = ...', which runs and gives the wrong answer. Write "
                            f"'not (A = B)' or 'A <> B'")
    return problems


def _record_read_re(untyped: List[str]):
    return re.compile(r"\b(" + "|".join(map(re.escape, untyped)) + r")\s*\.\s*"
                      r"(Corner|BoundingRectangle\w*)\b(?!\s*:=)", re.IGNORECASE)


def lint_script(body_lines: List[str], line_offset: int = 0, decls: List[str] = (),
                routine_list: List[Routine] = ()) -> List[str]:
    """Calls known to crash Altium, and document edits that are never closed.

    decls are the script's own declarations: a variable declared IDispatch is
    checked as Obj1..Obj9 are. So are the IDispatch parameters and locals of
    each routine in routine_list, on that routine's lines. Strings and
    comments are ignored. Returns a list of problems; empty means the script
    may run.
    """
    code = strip_strings_and_comments("\n".join(body_lines))
    untyped = ["Obj%d" % i for i in range(1, 10)] + [
        name for d in decls if re.search(r":\s*IDispatch\s*;", d, re.IGNORECASE)
        for name in declared_names([d])]
    # A record property (TLocation, TCoordRect) read through an IDispatch
    # variable crashed Altium; through a typed variable (ISch_GraphicalObject,
    # IPCB_Component, ...) it reads fine, and the production units do so
    record_read = _record_read_re(untyped)
    # Submitted-script line -> the record-read check with that routine's own names
    scoped = {}
    for r in routine_list:
        if r.untyped:
            check = _record_read_re(untyped + r.untyped)
            for n in range(r.first_line, r.first_line + len(r.lines)):
                scoped[n] = check
    problems = []
    for lineno, line in enumerate(code.splitlines(), 1):
        for pat, why in KNOWN_CRASHES:
            if re.search(pat, line, re.IGNORECASE):
                problems.append(f"line {lineno + line_offset}: {why}")
        m = scoped.get(lineno + line_offset, record_read).search(line)
        if m:
            problems.append(f"line {lineno + line_offset}: reading .{m.group(2)} through an IDispatch "
                            f"variable ({m.group(1)}) crashes; declare it with its interface type, "
                            f"e.g. ISch_GraphicalObject or IPCB_Component. Writing "
                            f"'.Corner := Point(..)' works")
    problems += precedence_problems(code, line_offset)
    # PCBServer.PreProcess is usually written without parentheses
    # Refused only when the text has fewer PostProcess than PreProcess. More
    # PostProcess than PreProcess is a group opened once and closed in each
    # branch, which runs; unmatched_postprocess_warnings says so (A53)
    pre, post = _process_counts(code)
    if post < pre:
        problems.append(f"{pre} PreProcess but {post} PostProcess call(s): an edit that is never "
                        "closed breaks Altium's undo history")
    return problems


def _process_counts(code: str) -> tuple:
    """(PreProcess, PostProcess) calls in `code`, strings and comments already stripped."""
    return (len(re.findall(r"\.PreProcess\b", code, re.IGNORECASE)),
            len(re.findall(r"\.PostProcess\b", code, re.IGNORECASE)))


def unmatched_postprocess_warnings(body_lines: List[str]) -> List[str]:
    """Warning, not a refusal, for a script with more PostProcess than
    PreProcess calls in its text: it runs when the groups balance at run time
    (a pair per document in a loop, a PostProcess in each branch of an if),
    and a PostProcess with no open group is closed by nothing (A53)."""
    pre, post = _process_counts(strip_strings_and_comments("\n".join(body_lines)))
    if post > pre:
        return [f"{pre} PreProcess but {post} PostProcess call(s) in the text: fine if the groups "
                "balance at run time; a PostProcess with no open group is not closed by anything"]
    return []


_REMOVAL_RE = re.compile(r"\.\s*(RemoveSchObject|RemoveSchComponent)\b", re.IGNORECASE)


def removal_notice_warnings(body_lines: List[str], line_offset: int = 0) -> List[str]:
    """Warnings, not refusals, for a script that removes a schematic object
    and never sends SCHM_PrimitiveRegistration: the project compile keeps the
    removed object, and the compile tools report success with it (A48).
    One warning, at the first removal. Strings and comments are ignored."""
    code = strip_strings_and_comments("\n".join(body_lines))
    if re.search(r"\bSCHM_PrimitiveRegistration\b", code, re.IGNORECASE):
        return []
    for lineno, line in enumerate(code.splitlines(), 1):
        m = _REMOVAL_RE.search(line)
        if m:
            return [f"line {lineno + line_offset}: {m.group(1)} with no SCHM_PrimitiveRegistration in the "
                    "script: the project compile keeps a removed object. Report it to the robot manager, "
                    "SCHM_PrimitiveRegistration naming the object just removed"]
    return []


_NEXT_RE = re.compile(r"\.\s*NextPCBObject\b", re.IGNORECASE)
# A modify: the object is inserted again, and the iterator that found it meets it again
_MODIFY_RE = re.compile(r"\.\s*(BeginModify|MoveToXY)\b|\b(PCBM_BeginModify)\b|\b(Scope1Expression)\s*:=",
                        re.IGNORECASE)
_BLOCK_OPEN_RE = re.compile(r"\b(begin|case|try|asm|record|repeat)\b", re.IGNORECASE)
_STMT_TOKEN_RE = re.compile(r"\b(begin|case|try|asm|record|repeat|end|until|else)\b|;", re.IGNORECASE)


def _statement_end(code: str, start: int, repeat: bool = False) -> int:
    """Offset where the statement starting at `start` ends: the `;`, `else`, `end`
    or `until` that closes it, none inside a nested block. A `repeat` body
    (repeat=True) holds many statements and ends only at its `until`."""
    depth = 0
    for m in _STMT_TOKEN_RE.finditer(code, start):
        tok = m.group(0).lower()
        if _BLOCK_OPEN_RE.fullmatch(tok):
            depth += 1
        elif tok in ("end", "until"):
            if depth == 0:
                return m.start()
            depth -= 1
        elif depth == 0 and not repeat:       # ';' or 'else'
            return m.start()
    return len(code)


def _loop_bodies(code: str) -> List[tuple]:
    """(line, body start, body end) of each while and repeat loop in `code`
    (strings and comments already stripped)."""
    loops = []
    for m in re.finditer(r"(?<![\w.])(while|repeat)\b", code, re.IGNORECASE):
        start = m.end()
        repeat = m.group(1).lower() == "repeat"
        if not repeat:
            do = _DO_RE.search(code, start)
            if not do:
                continue
            start = do.end()
        loops.append((code.count("\n", 0, m.start()) + 1, start, _statement_end(code, start, repeat)))
    return loops


def iterator_modify_warnings(body_lines: List[str], line_offset: int = 0) -> List[str]:
    """Warnings, not refusals, for a modify (BeginModify, MoveToXY, a
    PCBM_BeginModify notice, Scope1Expression set) inside a loop driven by an
    iterator's NextPCBObject: the modified object is inserted again and the
    iterator meets it again, so the loop does not end (A99). A loop that only
    collects, with the changes made in a later loop, is silent. One warning, at
    the first modify. Strings and comments are ignored."""
    code = strip_strings_and_comments("\n".join(body_lines))
    loops = _loop_bodies(code)
    for line, start, end in sorted(loops):
        # The loop's own statements: what sits in a loop nested in it belongs to that one
        own = code[start:end]
        for _, s, e in loops:
            if start <= s and e <= end and (s, e) != (start, end):
                own = own[:s - start] + " " * (e - s) + own[e - start:]
        if not _NEXT_RE.search(own):
            continue
        m = _MODIFY_RE.search(code, start, end)
        if m:
            what = next(g for g in m.groups() if g)
            return [f"line {code.count(chr(10), 0, m.start()) + 1 + line_offset}: {what} inside the loop "
                    f"over an iterator (line {line + line_offset}, NextPCBObject): the object is inserted "
                    "again and the iterator meets it again, so the loop may never end. Collect the "
                    "targets first (e.g. in a TInterfaceList), destroy the iterator, then change them"]
    return []


@dataclass
class BuiltScript:
    text: str
    split: SplitScript
    body_first_line: int          # 1-based line in `text` of the script body's first line
    vars_first_line: int          # 1-based line in `text` of the first user declaration
    routines_first_line: int = 0  # 1-based line in `text` of the first routine line
    texts: List[str] = field(default_factory=list)   # literals taken out, see externalise_text


def _pascal_string(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def build_script(template: str, script: str, log_path: str, out_path: str,
                 guard_seconds: int = 60, undo_path: str = "",
                 snapshot_docs: List[str] = (), text_path: str = "") -> BuiltScript:
    """Fill the template: user declarations, routines and script body with
    their loops guarded and their undo groups tracked, the log/result/undo
    paths, the loop guard's deadline, and the snapshotted documents whose
    state is logged before the script runs. String literals that the ANSI
    code page cannot hold are taken out of the script (see externalise_text)
    and returned in BuiltScript.texts, to be written to text_path."""
    script, texts, _ = externalise_text(script)
    split = split_var_block(script)
    decls = split.decls
    body = track_undo(guard_loops("\n".join(split.body), split.body_offset + 1)).split("\n")
    routine_lines = (track_undo(guard_loops("\n".join(split.routines), split.routines_offset + 1)).split("\n")
                     if split.routines else [])
    for begin, end, what in ((BODY_BEGIN, BODY_END, "experiment"), (VARS_BEGIN, VARS_END, "user-vars"),
                             (ROUTINES_BEGIN, ROUTINES_END, "user-routines"),
                             (DOCS_BEGIN, DOCS_END, "snapshot-docs")):
        if template.count(begin) != 1 or template.count(end) != 1:
            raise ValueError(f"template must contain the {what} markers exactly once")
    text = (template.replace(LOG_TOKEN, log_path).replace(OUT_TOKEN, out_path)
            .replace(GUARD_TOKEN, str(int(guard_seconds))).replace(UNDO_TOKEN, undo_path)
            .replace(TEXT_TOKEN, text_path))

    def fill(src, begin, end, lines, indent):
        pre, rest = src.split(begin, 1)
        marker, rest = rest.split("\n", 1)
        _, post = rest.split(end, 1)
        post_indent = re.search(r"([ \t]*)$", pre).group(1)
        block = "".join(indent + ln + "\n" if ln.strip() else "\n" for ln in lines)
        first = pre.count("\n") + 2          # line after the begin marker
        return pre + begin + marker + "\n" + block + post_indent + end + post, first

    text, vars_first = fill(text, VARS_BEGIN, VARS_END, decls, VARS_INDENT)
    # Routines keep their own indentation, so columns map back unchanged
    text, routines_first = fill(text, ROUTINES_BEGIN, ROUTINES_END, routine_lines, "")
    text, _ = fill(text, DOCS_BEGIN, DOCS_END, [f"SbxNoteDoc({_pascal_string(p)});" for p in snapshot_docs],
                   VARS_INDENT)
    text, body_first = fill(text, BODY_BEGIN, BODY_END, body, BODY_INDENT)
    return BuiltScript(text, split, body_first, vars_first, routines_first, texts)


def map_error_line(built: BuiltScript, message: str) -> Optional[dict]:
    """Translate 'at Line:N, Char:C' in an Altium error message to the submitted script.

    The returned line counts from the first line of the submitted script
    (including its var block), so it matches what the caller wrote. Char is
    the column in that line where the declaration or statement starts at
    column 1 after the tool's indentation is removed.
    """
    m = _LINE_RE.search(message)
    if not m:
        return None
    line, char = int(m.group(1)), int(m.group(2))
    sp = built.split
    k = line - built.vars_first_line
    if sp.decls and 0 <= k < len(sp.decls):
        return {"where": "var block", "line": sp.decl_src[k], "char": max(1, char - len(VARS_INDENT))}
    k = line - built.routines_first_line
    if sp.routines and 0 <= k < len(sp.routines):
        return {"where": "script", "line": k + 1 + sp.routines_offset, "char": char}
    k = line - built.body_first_line
    if 0 <= k < len(sp.body):
        return {"where": "script", "line": k + 1 + sp.body_offset, "char": max(1, char - len(BODY_INDENT))}
    # No code of the run file at that place: the position counts in a query
    # Altium compiled while the script ran, such as a rule scope of a board it
    # opened (") expected at Line:2, Char:56" on the template's "//" line)
    lines = built.text.split("\n")
    code = lines[line - 1].rstrip() if 0 < line <= len(lines) else ""
    if not code.strip() or _COMMENT_LINE_RE.match(code) or char > len(code):
        return {"where": QUERY_COMPILER}
    return {"where": "sandbox template", "line": line, "char": char}


# --------------------------------------------------------------------------- snapshots

def _remove_folder(folder: Path) -> None:
    """Remove a folder of copied documents. The copy of a read-only document is
    read-only too, and Windows deletes no such file, so the mark is taken off
    first. A folder still there is named in the log."""
    for parent, _, files in os.walk(folder):
        for name in files:
            try:
                os.chmod(os.path.join(parent, name), stat.S_IWRITE)
            except OSError:
                pass
    shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        logger.warning(f"Could not remove the old snapshot folder {folder}")

# Documents a script may change, and the kind Client.OpenDocument takes for
# each when a rollback opens it again (a project is opened as a project)
DOC_KINDS = {".schdoc": "SCH", ".pcbdoc": "PCB", ".schlib": "SCHLIB", ".pcblib": "PCBLIB",
             ".outjob": "OUTPUTJOB", ".prjpcb": "PROJECT"}
_DOC_END_RE = re.compile(r"\.(?:" + "|".join(e[1:] for e in DOC_KINDS) + r")$", re.IGNORECASE)
# One token of a script: a comment, a string literal, a character constant,
# a number, a word or a sign. A literal does not cross a line's end
_PATH_TOKEN_RE = re.compile(r"(?P<comment>\{[^}]*\}?|\(\*(?:.*?\*\)|.*)|//[^\n]*)"
                            r"|(?P<str>'(?:[^'\n]|'')*')"
                            r"|(?P<char>\#\$?[0-9A-Fa-f]*)"
                            r"|(?P<word>[^\W\d]\w*)"
                            r"|(?P<sign>:=|<>|<=|>=|\$?\d\w*|\S)", re.DOTALL)
# What stands before and after a whole expression
_BEFORE_EXPR = {"", ":=", "(", ",", "[", "="}
_AFTER_EXPR = {"", ";", ")", ",", "]", "=", "<>", "end", "else", "then", "do", "of", "until"}
# Calls that may write to a variable given to them
_VAR_PARAM_CALLS = {"delete", "insert", "setlength", "str", "val", "read", "readln", "inputquery"}
# Calls that only compare or show their text: a document's name there is no
# document the script changes
_TEXT_ONLY_CALLS = {"sandboxlog", "showmessage", "pos", "ansipos", "sametext", "comparetext",
                    "ansicomparetext", "ansisametext"}


def _path_tokens(code: str) -> List[Tuple[str, str]]:
    """(kind, text) of each token of `code`, comments left out; a literal's
    text is its value."""
    return [(m.lastgroup, m.group()[1:-1].replace("''", "'") if m.lastgroup == "str" else m.group())
            for m in _PATH_TOKEN_RE.finditer(code) if m.lastgroup != "comment"]


def _constant_variables(tokens: List[Tuple[str, str]], low: List[str]) -> Dict[str, str]:
    """The variables given one value in the whole script, by a literal or a
    join of literals, outside every loop: {lower-case name: value}. A name
    declared twice, a routine or its parameter, or one a call may write to is
    none of them."""
    count = len(tokens)

    def at(i):
        return low[i] if 0 <= i < count else ""

    def word(i):
        return 0 <= i < count and tokens[i][0] == "word"

    writers = set(_VAR_PARAM_CALLS)
    ruled_out, declared, assigned, values = set(), {}, {}, {}
    blocks = []             # "block", "loop" (or with) and "repeat", innermost last
    loops = 0               # how many of them are not a "block"
    routine = None          # the routine whose header is being read
    depth = 0

    def pop():
        nonlocal loops
        if blocks and blocks.pop() != "block":
            loops -= 1

    def end_of_statement():
        while blocks and blocks[-1] == "loop":
            pop()

    for i, t in enumerate(low):
        if t in ("procedure", "function") and word(i + 1):
            routine, depth = at(i + 1), 0
            ruled_out.add(routine)
        elif routine is not None:
            if t == "(":
                depth += 1
            elif t == ")":
                depth -= 1
                if depth <= 0:
                    routine = None
            elif depth and word(i):
                ruled_out.add(t)
                if t in ("var", "out"):
                    writers.add(routine)
            elif not depth and t == ";":
                routine = None
        if t in ("begin", "case", "try", "record", "asm"):
            blocks.append("block")
        elif t in ("for", "while", "with", "repeat"):
            blocks.append("repeat" if t == "repeat" else "loop")
            loops += 1
        elif t == "end":
            end_of_statement()
            while blocks and blocks[-1] != "block":
                pop()
            pop()
            if at(i + 1) != "else":
                end_of_statement()
        elif t == "until":
            while blocks and blocks[-1] != "repeat":
                pop()
            pop()
        elif t == ";":
            end_of_statement()
        elif t == ":":
            j = i - 1
            while word(j):
                declared[low[j]] = declared.get(low[j], 0) + 1
                if at(j - 1) != ",":
                    break
                j -= 2
        elif t == ":=":
            if word(i - 1) and at(i - 2) != ".":
                name = low[i - 1]
                assigned[name] = assigned.get(name, 0) + 1
                j, parts = i + 1, []
                while j < count and tokens[j][0] == "str":
                    parts.append(tokens[j][1])
                    j += 1
                    if at(j) != "+":
                        break
                    j += 1
                if parts and at(j - 1) != "+" and at(j) in _AFTER_EXPR and not loops:
                    values[name] = "".join(parts)
            elif at(i - 1) == "]":          # one character of a string
                j, level = i - 1, 0
                while j >= 0:
                    level += (low[j] == "]") - (low[j] == "[")
                    if not level:
                        break
                    j -= 1
                if word(j - 1):
                    ruled_out.add(low[j - 1])

    calls = []
    for i, t in enumerate(low):
        if t in ("(", "["):
            calls.append(at(i - 1))
        elif t in (")", "]"):
            if calls:
                calls.pop()
        elif calls and calls[-1] in writers and word(i) and at(i - 1) in ("(", ",") and at(i + 1) in (",", ")"):
            ruled_out.add(t)
    return {n: v for n, v in values.items()
            if assigned[n] == 1 and declared.get(n, 0) <= 1 and n not in ruled_out}


def _read_doc_names(script: str) -> Tuple[List[str], List[str]]:
    """(full paths of documents named by the script's text, document names in
    its code that are no full path and were not resolved to one). A path is
    a string literal, or a join (+) of literals and of variables of
    _constant_variables that is a whole expression."""
    tokens = _path_tokens(script)
    low = [text.lower() if kind != "str" else "'" for kind, text in tokens]
    values = _constant_variables(tokens, low)
    count = len(tokens)

    def at(i):
        return low[i] if 0 <= i < count else ""

    def value(i):
        kind, text = tokens[i]
        return text if kind == "str" else values.get(low[i]) if kind == "word" else None

    paths, names, resolved = [], [], set()
    # A path in a comment is copied too: a copy too many costs nothing
    for m in _PATH_TOKEN_RE.finditer(script):
        if m.lastgroup == "comment":
            paths += [(m.start(), text) for kind, text in _path_tokens(m.group()[1:]) if kind == "str"]
    offsets = [m.start() for m in _PATH_TOKEN_RE.finditer(script) if m.lastgroup != "comment"]
    calls, i = [], 0
    while i < count:
        kind, text = tokens[i]
        if low[i] in ("(", "["):
            calls.append(at(i - 1))
        elif low[i] in (")", "]") and calls:
            calls.pop()
        if kind != "str" and not (kind == "word" and at(i + 1) == "+"):
            i += 1
            continue
        # The chain of terms joined by + from here
        end = i + 1
        while at(end) == "+" and end + 1 < count and tokens[end + 1][0] in ("str", "word", "char"):
            end += 2
        terms = range(i, end, 2)
        parts = [value(j) for j in terms]
        if at(i - 1) in _BEFORE_EXPR and at(end) in _AFTER_EXPR and None not in parts:
            joined = "".join(parts)
            if os.path.isabs(joined):
                paths.append((offsets[i], joined))
                resolved.update(terms)
        quiet = (at(i - 1) in ("=", "<>") or at(end) in ("=", "<>")
                 or (at(i - 1) == ":=" and at(i - 2) == "resulttext")
                 or (calls and calls[-1] in _TEXT_ONLY_CALLS))
        for j in terms:
            kind, text = tokens[j]
            if kind != "str":
                continue
            if os.path.isabs(text):
                paths.append((offsets[j], text))
            elif j not in resolved and not quiet and _DOC_END_RE.search(text):
                names.append(text)
        i = end
    found = unique_paths([path for _, path in sorted(paths, key=lambda p: p[0]) if _DOC_END_RE.search(path)])
    return found, unique_paths(names)


def doc_paths(script: str) -> List[str]:
    """Absolute paths of existing Altium documents the script names (see
    _read_doc_names), in order, without repeats."""
    return [path for path in _read_doc_names(script)[0] if os.path.isfile(path)]


def unresolved_doc_names(script: str) -> List[str]:
    """Document names in the script that could not be read as a full path, so
    that no snapshot holds them."""
    return _read_doc_names(script)[1]


def file_sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def unique_paths(paths: List[str], normalise=lambda p: p) -> List[str]:
    """`paths` through `normalise`, in order, without repeats (ignoring case)."""
    found, seen = [], set()
    for p in paths:
        p = normalise(p)
        if p.lower() not in seen:
            seen.add(p.lower())
            found.append(p)
    return found


def nothing_snapshotted_note(paths_given: bool) -> str:
    """What a run's result says when it copied no document."""
    why = ("snapshot=[] was passed." if paths_given else
           "no document's full path was read from the script (a path built from parts may not be "
           "seen; a script working on GetCurrentPCBBoard or the focused document names none). "
           "Pass snapshot=[paths] to copy documents before a run.")
    return "Nothing was snapshotted, so rollback_altium_script cannot undo this run: " + why


def not_snapshotted_note(names: List[str]) -> str:
    """What a run's result says of the document names no path was read from."""
    more = f" and {len(names) - 10} more" if len(names) > 10 else ""
    shown = ", ".join(f"'{n}'" for n in names[:10]) + more
    return (f"Not snapshotted, as no full path was read for: {shown}. If the script changes one, "
            "it may have no rollback: pass snapshot=[paths].")


def take_snapshot(directory: Path, paths: List[str]) -> List[dict]:
    """Copy `paths` into `directory` and write its manifest; returns the entries."""
    directory.mkdir(parents=True, exist_ok=True)
    entries = []
    for n, path in enumerate(paths):
        copy = directory / f"{n}_{os.path.basename(path)}"
        shutil.copy2(path, copy)
        entries.append({"path": path, "copy": copy.name, "bytes": copy.stat().st_size,
                        "sha256": file_sha256(copy)})
    write_manifest(directory, entries)
    return entries


def read_manifest(directory: Path) -> Optional[List[dict]]:
    try:
        return json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def write_manifest(directory: Path, entries: List[dict]) -> None:
    (directory / "manifest.json").write_text(json.dumps(entries, indent=1), encoding="utf-8")


def record_run_end(directory: Path, log_lines: List[str]) -> List[dict]:
    """Add to the manifest what the run left: each document's state in Altium
    before and after the script (None when not logged), and the hash of the
    file on disk now. A rollback refuses a file whose hash has changed since:
    it was saved later, by the user or by another run."""
    entries = read_manifest(directory) or []
    before = doc_states(log_lines)
    after = doc_states(log_lines, DOC_AFTER_PREFIX)
    for e in entries:
        e["state_before"] = before.get(e["path"].lower())
        e["state_after"] = after.get(e["path"].lower())
        try:
            e["sha256_after"] = file_sha256(e["path"])
        except OSError:
            e["sha256_after"] = None      # the run deleted or locked it
    write_manifest(directory, entries)
    return entries


def sheets_closed_unsaved(entries: List[dict]) -> List[str]:
    """The snapshotted schematic sheets the run closed, their files as they
    were: Altium keeps such a sheet of an open project in memory, edits and
    all, until its file's time changes (A196). Not marked modified before the
    run counts too: a script's edit may not set the mark, and the run itself
    may have made the edit."""
    return [e["path"] for e in entries
            if e["path"].lower().endswith(".schdoc") and e.get("state_before") in ("open", "unsaved")
            and e.get("state_after") == "closed" and e.get("sha256_after") == e["sha256"]]


def changed_since_run(entries: List[dict]) -> List[str]:
    """Snapshotted files whose content on disk differs from when the run ended
    (or whose end state was never recorded)."""
    changed = []
    for e in entries:
        if "sha256_after" not in e:
            changed.append(e["path"])
            continue
        try:
            now = file_sha256(e["path"])
        except OSError:
            now = None
        if now != e["sha256_after"]:
            changed.append(e["path"])
    return changed


def doc_states(log_lines: List[str], prefix: str = None) -> dict:
    """Document path (lower case) -> 'closed', 'open' or 'unsaved', from the
    log lines SbxNoteDoc (before the script) or SbxNoteDocsAfter
    (prefix=DOC_AFTER_PREFIX) writes."""
    prefix = prefix or DOC_STATE_PREFIX
    states = {}
    for ln in log_lines:
        if ln.startswith(prefix):
            state, _, path = ln[len(prefix):].partition("|")
            states[path.strip().lower()] = state.strip()
    return states


def _is_project(path: str) -> bool:
    return DOC_KINDS.get(os.path.splitext(path)[1].lower()) == "PROJECT"


def norm_path(path: str) -> str:
    """As the template's SbxNormPath: lower case, backslashes, no repeated
    separators (a UNC path keeps its leading two)."""
    p = path.strip().replace("/", "\\").lower()
    lead = "\\\\" if p.startswith("\\\\") else ""
    return lead + re.sub(r"\\{2,}", r"\\", p[len(lead):])


def _skip_list(paths: List[str]) -> str:
    return "".join(f"|{norm_path(p).upper()}|" for p in paths)


def state_script(paths: List[str]) -> str:
    """A sandbox script that reports each of `paths` as 'state|path' (closed,
    open or unsaved), and for a project each open document of it with unsaved
    changes that is not in `paths`, as 'child|project|document'."""
    lines = []
    for p in paths:
        q = _pascal_string(p)
        lines.append(f"S1 := S1 + SbxDocState({q}) + '|' + {q} + #13#10;")
        if _is_project(p):
            lines += [f"S2 := SbxProjectUnsaved({q}, {_pascal_string(_skip_list(paths))});",
                      f"S1 := S1 + 'children|' + {q} + '|' + S2 + #13#10;"]
    lines.append("ResultText := S1;")
    return "\n".join(lines)


def parse_states(text: str):
    """state_script's result as ({path lower: state}, {project lower: [documents]})."""
    states, children = {}, {}
    for ln in (text or "").splitlines():
        kind, _, rest = ln.partition("|")
        if kind == "children":
            proj, _, docs = rest.partition("|")
            children[proj.lower()] = [d for d in docs.split("*") if d]
        elif kind in ("closed", "open", "unsaved"):
            states[rest.lower()] = kind
    return states, children


def close_script(paths: List[str]) -> str:
    """A sandbox script that closes `paths` in Altium without saving and
    reports, one line each, 'closed|path' (was not open), 'open|path|name'
    (was open, now closed; name is the path as Altium had it, which may be
    spelled otherwise) or 'stillopen|path'. Documents close before projects:
    closing a project first would close its sheets with it, and a sheet with
    unsaved changes would make Altium ask to save it."""
    lines = []
    for p in sorted(paths, key=_is_project):
        q = _pascal_string(p)
        lines += ["Obj1 := SbxFindDoc(" + q + ");",
                  "S2 := '';",
                  "if Obj1 <> nil then S2 := Obj1.FileName;",
                  f"S1 := S1 + SbxCloseDoc({q}) + '|' + {q} + '|' + S2 + #13#10;"]
    lines.append("ResultText := S1;")
    return "\n".join(lines)


def save_script(path: str) -> str:
    """A sandbox script that saves the open document at `path` the way the
    template's SaveDoc does (marked modified, DoFileSave('')), the way that
    wrote in every session where a script's DoFileSave('PCB') wrote nothing
    (A88), and reports 'state|name' after it: closed (not open), open or
    unsaved, and the path as Altium has it."""
    q = _pascal_string(path)
    return "\n".join([f"Obj1 := SbxFindDoc({q});",
                      "if Obj1 = nil then ResultText := 'closed|'",
                      "else",
                      "begin",
                      "    S1 := Obj1.FileName;",
                      "    SaveDoc(S1);",
                      f"    ResultText := SbxDocState({q}) + '|' + S1;",
                      "end;"])


def mark_modified_script(path: str) -> str:
    """A sandbox script that marks the open document at `path` modified, after
    a save that wrote nothing: Altium clears the flag even then (a read-only
    file, A88), and a document shown as saved is closed without a prompt."""
    q = _pascal_string(path)
    return "\n".join([f"Obj1 := SbxFindDoc({q});",
                      "if Obj1 <> nil then Obj1.SetModified(True);",
                      f"ResultText := SbxDocState({q});"])


def reopen_script(paths: List[str]) -> str:
    """A sandbox script that opens `paths` in Altium again."""
    lines = []
    for p in paths:
        q = _pascal_string(p)
        kind = DOC_KINDS.get(os.path.splitext(p)[1].lower(), "")
        if kind == "PROJECT":
            lines.append(f"GetWorkspace.DM_OpenProject({q}, True);")
        else:
            lines += [f"Obj1 := Client.OpenDocument('{kind}', {q});",
                      "if Obj1 <> nil then Client.ShowDocument(Obj1);"]
    lines.append("ResultText := 'reopened';")
    return "\n".join(lines)


# --------------------------------------------------------------------------- Windows side

WM_CLOSE = 0x0010
WM_COMMAND = 0x0111
IDCANCEL = 2


def _process_name(hwnd) -> str:
    from ctypes import wintypes
    user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = kernel32.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return os.path.basename(buf.value)
        return ""
    finally:
        kernel32.CloseHandle(handle)


def _window_text(hwnd) -> str:
    user32 = ctypes.windll.user32
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value


@dataclass
class Dialog:
    hwnd: int
    cls: str
    title: str
    text: str = ""

    @property
    def is_script_error(self) -> bool:
        return self.cls == "#32770" and "continue execution" in self.text.lower()

    @property
    def is_error_box(self) -> bool:
        """A script-error dialog, or an OK-only Error/Information box such as the
        one a refused run raises. Confirm and Warning boxes may be the user's."""
        return self.is_script_error or (self.cls == "TMessageForm" and self.title in ("Error", "Information"))


def altium_dialogs() -> List[Dialog]:
    """Visible dialog windows owned by X2.EXE that can block a script run."""
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    found: List[Dialog] = []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def top(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, cls, 64)
        if cls.value not in ("#32770", "TMessageForm", "TForm_RunScriptParameters"):
            return True
        title = _window_text(hwnd)
        if cls.value == "TMessageForm" and title not in ("Error", "Warning", "Information", "Confirm"):
            return True
        if _process_name(hwnd).lower() != "x2.exe":
            return True
        parts = []

        def child(h, __):
            c = ctypes.create_unicode_buffer(32)
            user32.GetClassNameW(h, c, 32)
            if c.value == "Static":
                t = _window_text(h).strip()
                if t:
                    parts.append(t)
            return True

        user32.EnumChildWindows(hwnd, proto(child), 0)
        found.append(Dialog(int(hwnd), cls.value, title, " ".join(" ".join(parts).split())))
        return True

    user32.EnumWindows(proto(top), 0)
    return found


def altium_hung() -> bool:
    """True while Altium's UI thread is not answering window messages.

    That is the case while a script (or a long command) is still running, and
    for good when a script loops forever. Nothing sent to Altium then has any
    effect: script launches queue up, and dialogs cannot be answered.
    """
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    hung = []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def top(hwnd, _):
        if user32.IsWindowVisible(hwnd) and _process_name(hwnd).lower() == "x2.exe":
            if user32.IsHungAppWindow(hwnd):
                hung.append(hwnd)
                return False
        return True

    user32.EnumWindows(proto(top), 0)
    return bool(hung)


def snapshot_dialog(d: Dialog, directory: Path, keep: int = 50) -> Optional[str]:
    """Save a picture of a dialog before it is answered; return the file path.

    Altium's own message boxes (TMessageForm) draw their text as a label that
    is not a window, so the message cannot be read from outside Altium - the
    picture is the only record of it. PrintWindow lets the dialog paint itself
    into a bitmap, so windows covering it do not end up in the picture.
    """
    from ctypes import wintypes
    from PIL import Image
    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    # Physical pixels, so the bitmap is not cropped on scaled displays
    old_ctx = user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
    try:
        rect = wintypes.RECT()
        user32.GetWindowRect(d.hwnd, ctypes.byref(rect))
    finally:
        if old_ctx:
            user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(old_ctx))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    if w < 20 or h < 20:
        return None
    # A freshly opened dialog may not have painted yet
    # (RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW)
    user32.RedrawWindow(d.hwnd, None, None, 0x0001 | 0x0080 | 0x0100)
    time.sleep(0.15)
    hdc_win = user32.GetWindowDC(d.hwnd)
    hdc = gdi32.CreateCompatibleDC(hdc_win)
    bmp = gdi32.CreateCompatibleBitmap(hdc_win, w, h)
    old = gdi32.SelectObject(hdc, bmp)
    try:
        if not (user32.PrintWindow(d.hwnd, hdc, 2) or user32.PrintWindow(d.hwnd, hdc, 0)):  # 2 = PW_RENDERFULLCONTENT
            return None

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD),
                        ("biCompression", wintypes.DWORD), ("biSizeImage", wintypes.DWORD),
                        ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
                        ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]

        bi = BITMAPINFOHEADER()
        bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bi.biWidth, bi.biHeight = w, -h          # negative height: rows top-down
        bi.biPlanes, bi.biBitCount = 1, 32
        buf = ctypes.create_string_buffer(w * h * 4)
        gdi32.GetDIBits(hdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
        img = Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1)
        # A window that is not per-monitor DPI aware paints at its logical
        # size and leaves the rest of the bitmap black
        box = img.getbbox()
        if box:
            img = img.crop(box)
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"dialog_{time.strftime('%Y%m%d_%H%M%S')}_{d.hwnd}.png"
        img.save(path)
    finally:
        gdi32.SelectObject(hdc, old)
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(hdc)
        user32.ReleaseDC(d.hwnd, hdc_win)
    try:
        pics = sorted(directory.glob("dialog_*.png"), key=lambda p: p.stat().st_mtime)
        for p in pics[:-keep]:
            p.unlink()
    except OSError:
        pass
    return str(path)


def answer_dialog(d: Dialog) -> None:
    """Cancel a script-error dialog; close any other dialog."""
    user32 = ctypes.windll.user32
    if d.is_script_error:
        user32.PostMessageW(d.hwnd, WM_COMMAND, IDCANCEL, 0)
    else:
        user32.PostMessageW(d.hwnd, WM_CLOSE, 0, 0)
    foreground.box_closed()


# One counter per server process: a Sandbox is created for every call, so a
# per-instance counter would restart at 1 and two calls within the same
# second would get the same file names
_RUN_COUNTER = itertools.count(1)


def read_when_ready(path: Path, reader, timeout: float = 5.0) -> str:
    """Read a file Altium may still have open for writing.

    The result file exists as soon as SaveToFile creates it, and while Altium
    still holds it the read fails with PermissionError, so retry briefly.
    """
    end = time.time() + timeout
    while True:
        try:
            return reader(path)
        except PermissionError:
            if time.time() > end:
                raise
            time.sleep(0.2)


@dataclass
class RunFiles:
    script: Path
    log: Path
    result: Path

    @property
    def undo(self) -> Path:
        """Undo groups the script has open, one per line, kept current by the
        template while it runs."""
        return self.script.with_name(self.script.stem + "_undo.txt")

    @property
    def text(self) -> Path:
        """String literals the script file cannot hold, one per line, UTF-8
        with a byte order mark (see externalise_text)."""
        return self.script.with_name(self.script.stem + "_text.txt")

    @property
    def held(self) -> Path:
        """There once the script was left waiting on a message: the
        template's loop guard then starts its time again (SandboxTick)."""
        return self.log.with_name(self.log.name + ".held")

    def hold(self) -> None:
        try:
            self.held.write_text("", encoding="ascii")
        except OSError:
            pass

    @property
    def run_id(self) -> str:
        return self.script.stem


# Run file name prefix of a user's script; helper, probe and undo runs have their own
SCRIPT_TAG = "Sbx"


@dataclass
class Sandbox:
    """One Altium instance's sandbox: where run files go and how Altium is started.

    Run files go to runs_dir, which Altium must be able to read. Snapshots
    hold copies of the user's documents and only this server reads them, so
    they go to a per-user folder (snapshots_dir), not to the shared one.
    """
    altium_exe: str
    template: Path
    runs_dir: Path
    keep_runs: int = 20
    snapshots_dir: Optional[Path] = None
    dialogs_dir: Optional[Path] = None
    # called right before Altium is started (the server watches the
    # foreground then, see foreground_guard.py)
    on_launch: Optional[Callable[[], object]] = None

    def _launching(self) -> None:
        if self.on_launch is not None:
            try:
                self.on_launch()
            except Exception:
                pass

    def snapshot_dir(self, run_id: str) -> Optional[Path]:
        """Copies of the documents taken before a run, with manifest.json."""
        if self.snapshots_dir is None or not re.fullmatch(r"[\w-]+", run_id or ""):
            return None
        return self.snapshots_dir / run_id

    def new_run_files(self, tag: str = SCRIPT_TAG) -> RunFiles:
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        stem = f"{tag}_{time.strftime('%Y%m%d_%H%M%S')}_{os.getpid()}_{next(_RUN_COUNTER)}"
        return RunFiles(self.runs_dir / f"{stem}.pas", self.runs_dir / f"{stem}_log.txt",
                        self.runs_dir / f"{stem}_result.txt")

    def write(self, files: RunFiles, script: str, guard_seconds: int = 60,
              snapshot_docs: List[str] = ()) -> BuiltScript:
        built = build_script(self.template.read_text(encoding="utf-8"), script, str(files.log),
                             str(files.result), guard_seconds, str(files.undo), snapshot_docs,
                             str(files.text))
        if built.texts:
            files.text.write_text("\n".join(built.texts) + "\n", encoding="utf-8-sig")
        # In the ANSI code page: that is how Altium reads the file
        files.script.write_text(built.text, encoding=ANSI_CODEC, errors="replace")
        return built

    def run_quick(self, script: str, timeout: float = 30.0,
                  closed_dialogs: Optional[list] = None) -> Optional[str]:
        """Run a small helper script; its ResultText, or None when it did not finish.

        With closed_dialogs (a list), any other Altium dialog that opens while
        the script runs is closed too and added to it, as {"title", "picture"}:
        a helper that closes documents must not hang on a Save prompt. Closing
        such a prompt is its Cancel, so the document stays open and nothing is
        saved or lost.
        """
        files = self.new_run_files("Helper")
        if not self._run_until_done(files, script, timeout, closed_dialogs):
            return None
        return read_when_ready(files.result, read_altium_text)

    def launch(self, files: RunFiles) -> None:
        cmd = (f'"{self.altium_exe}" -RScriptingSystem:RunScriptFile('
               f'FileName={files.script}^|ProcName=Run)')
        self._launching()
        subprocess.Popen(cmd, shell=True)

    def stop_debugger(self) -> None:
        self._launching()
        subprocess.Popen(f'"{self.altium_exe}" -REditScript:Stop', shell=True)

    def _run_until_done(self, files: RunFiles, script: str, timeout: float,
                        closed_dialogs: Optional[list] = None) -> bool:
        # Dialogs open before the launch are the user's; leave them alone
        before = {d.hwnd for d in altium_dialogs()} if closed_dialogs is not None else set()
        seen = set()
        self.write(files, script)
        self.launch(files)
        end = time.time() + timeout
        while time.time() < end:
            if files.result.exists():
                return True
            for d in altium_dialogs():
                if d.is_error_box:
                    answer_dialog(d)
                elif closed_dialogs is not None and d.hwnd not in before:
                    if d.hwnd not in seen:
                        seen.add(d.hwnd)
                        picture = None
                        if self.dialogs_dir is not None:
                            try:
                                picture = snapshot_dialog(d, self.dialogs_dir)
                            except Exception:
                                picture = None
                        closed_dialogs.append({"title": d.title, "picture": picture})
                    answer_dialog(d)
            time.sleep(0.5)
        return False

    def probe(self, timeout: float = 15.0) -> bool:
        """Run a trivial script and report whether it finished."""
        return self._run_until_done(self.new_run_files("Probe"), "ResultText := 'probe';", timeout)

    def close_leftover_undo(self, files: RunFiles, timeout: float = 15.0) -> List[str]:
        """Close the undo groups a script left open when it died before its
        end (stopped in the debugger), from the list it kept in files.undo.
        Returns what was closed."""
        try:
            open_groups = [ln.strip() for ln in files.undo.read_text(encoding="utf-8", errors="replace")
                           .splitlines() if ln.strip()]
        except OSError:
            return []
        if not open_groups:
            return []
        lines = []
        for entry in reversed(open_groups):
            kind, _, path = entry.partition("|")
            if kind == "PCB":
                lines.append("PCBServer.PostProcess;")
            else:
                quoted = path.replace("'", "''")
                lines += [f"Obj1 := SchServer.GetSchDocumentByPath('{quoted}');",
                          "if Obj1 <> nil then SchServer.ProcessControl.PostProcess(Obj1, '');"]
        lines.append("ResultText := 'closed';")
        if self._run_until_done(self.new_run_files("Undo"), "\n".join(lines), timeout):
            return open_groups
        return []

    def recover(self, attempts: int = 3) -> dict:
        """Answer Altium's error boxes, stop the debugger and confirm with a probe run.

        Not only "Continue execution?" is answered: after a syntax error Altium
        follows that dialog with an Error box, and a refused run leaves an
        Information box; any of them blocks all later script runs. Confirm and
        Warning boxes are left alone - they may be the user's.
        """
        for n in range(1, attempts + 1):
            for _ in range(3):
                found = [d for d in altium_dialogs() if d.is_error_box]
                for d in found:
                    answer_dialog(d)
                if not found:
                    break
                time.sleep(0.7)
            self.stop_debugger()
            time.sleep(2.0)
            if self.probe():
                return {"recovered": True, "attempts": n}
        return {"recovered": False, "attempts": attempts}

    def prune(self) -> None:
        """Keep only the newest run files, and the snapshots of the newest
        script runs. Helper, probe and undo runs are kept apart, so they never
        push a script run's snapshot out."""
        def newest_first(paths):
            return sorted(paths, key=lambda p: p.stat().st_mtime, reverse=True)

        try:
            runs = list(self.runs_dir.glob("*.pas"))
            scripts = newest_first([p for p in runs if p.stem.split("_", 1)[0] == SCRIPT_TAG])
            others = newest_first([p for p in runs if p.stem.split("_", 1)[0] != SCRIPT_TAG])
            for old in scripts[self.keep_runs:] + others[self.keep_runs:]:
                for p in (old, old.with_name(old.stem + "_log.txt"), old.with_name(old.stem + "_result.txt"),
                          old.with_name(old.stem + "_undo.txt"), old.with_name(old.stem + "_log.txt.held")):
                    try:
                        p.unlink()
                    except OSError:
                        pass
            # Snapshots used to be kept beside the run files, readable by every account
            for old in self.runs_dir.glob("*_snapshot"):
                _remove_folder(old)
        except OSError:
            pass
        if self.snapshots_dir is None:
            return
        try:
            snaps = newest_first([p for p in self.snapshots_dir.iterdir() if p.is_dir()])
            for old in snaps[self.keep_runs:]:
                _remove_folder(old)
        except OSError:
            pass
