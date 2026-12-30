"""Helpers for the live tests, which drive a running Altium Designer.

They are not in the offline set CI runs. With Altium open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_<name> -v

or, with Altium on a desktop that is not on the screen, so that it never takes
the foreground or the keyboard meanwhile (hidden_desktop.py):

    python hidden_desktop.py start
    python hidden_desktop.py run <the venv's python> -m unittest tests.test_live_<name> -v
    python hidden_desktop.py close

There the tests that need the screen (a screenshot, the foreground, the
taskbar) skip: those are run the first way.

Each test runs this checkout's scripts (no "script_path" may be set in the
config), works on boards of its own and closes them unsaved; the documents
already open in Altium are not touched. A test's folder goes by
remove_folder(), registered as its first cleanup, so that it runs last. A test
that compiles or installs a library there registers uninstall_libraries() for
the folder before it does.
"""
import asyncio
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

LIVE = os.environ.get("ALTIUM_LIVE") == "1"
SKIP_REASON = "drives Altium: set ALTIUM_LIVE=1 with Altium Designer open"

SCREEN_REASON = "needs the screen: run it on the user's desktop, not a hidden one"

if LIVE:
    import main  # noqa: E402,F401

    # The tool itself, for the tests of what it does on a hidden desktop
    screenshot = main.get_screenshot

    if main.hidden_desktop.is_hidden():
        async def _no_screen(*args, **kwargs):
            raise unittest.SkipTest(SCREEN_REASON)
        main.get_screenshot = _no_screen


def needs_screen():
    """Skip where Altium's desktop is not on the screen."""
    if main.hidden_desktop.is_hidden():
        raise unittest.SkipTest(SCREEN_REASON)


def check_scripts_are_this_checkouts():
    """Skip when the server would run another copy's scripts."""
    scripts = Path(main.altium_bridge.config.script_path).resolve()
    here = Path(main.__file__).resolve().parent
    if here not in scripts.parents:
        raise unittest.SkipTest(f"script_path {scripts} is not this checkout's; the test "
                                "would run other scripts than the ones under test")


def tool(coro):
    """Run one of the server's tools, its JSON result as a dict or list."""
    return json.loads(asyncio.run(coro))


def script(body):
    """Run a sandbox script through the server's own tool, return ResultText."""
    out = json.loads(asyncio.run(main.run_altium_script(None, body, 180)))
    if not out.get("success"):
        raise AssertionError(f"sandbox script failed: {json.dumps(out, indent=2)}")
    return out["result"].replace('{"sandbox": "no result set"}', "")


def open_documents():
    """The file name of every document open in Altium."""
    out = script("var\n  I, J : Integer;\n  M : IServerModule;\n  S : String;\nbegin\nS := '';\n"
                 "for I := 0 to Client.Count - 1 do\nbegin\n"
                 "  M := Client.ServerModule[I];\n"
                 "  for J := 0 to M.DocumentCount - 1 do S := S + M.Documents[J].FileName + '|';\nend;\n"
                 "ResultText := S;\nend;")
    return [name for name in out.strip().split("|") if name]


# The documents new_document() made that are neither closed nor saved to a path
_made = set()


def close_made():
    """Close unsaved what new_document() made and the test left open. Any
    other document with no path, the user's, is not known here and stays."""
    for name in sorted(_made):
        close(name)


def new_document(kind):
    """A new, empty document of kind ('PCB', 'SCHLIB'), focused and in no
    project; returns its file name. One the test leaves open is closed when
    its module ends (close_made).

    Altium puts a new document into the focused project, the user's too, and
    marks it modified: it is taken out again and the project's modified flag
    put back as it was (as BuildCircuitFromSpec does, A26)."""
    before = open_documents()
    name = script(f"""var
    Proj : IProject;
    ProjDoc : IServerDocument;
    FocusedPath, DocName : String;
    WasModified, Listed : Boolean;
    I : Integer;
begin
FocusedPath := '';
WasModified := False;
Proj := GetWorkspace.DM_FocusedProject;
if Proj <> nil then
    if Pos('Free Documents', Proj.DM_ProjectFullPath) = 0 then
    begin
        FocusedPath := Proj.DM_ProjectFullPath;
        ProjDoc := Client.GetDocumentByPath(FocusedPath);
        if ProjDoc <> nil then WasModified := BoolToStr(ProjDoc.Modified, True) = 'True';
    end;
CreateNewDocumentFromDocumentKind('{kind}');
Obj1 := Client.CurrentView.OwnerDocument;
DocName := Obj1.FileName;
if FocusedPath <> '' then
begin
    Proj := GetWorkspace.DM_GetProjectFromPath(FocusedPath);
    Listed := False;
    for I := 0 to Proj.DM_LogicalDocumentCount - 1 do
        if UpperCase(Proj.DM_LogicalDocuments(I).DM_FullPath) = UpperCase(DocName) then Listed := True;
    if Listed then
    begin
        Proj.DM_RemoveSourceDocument(DocName);
        ProjDoc := Client.GetDocumentByPath(FocusedPath);
        if (ProjDoc <> nil) and (not WasModified) then ProjDoc.SetModified(False);
    end;
end;
Client.ShowDocument(Obj1);
ResultText := DocName;
end;""").strip()
    if name in before:
        raise AssertionError(f"a new {kind} document has the name of one already open: {name}")
    _made.add(name)
    unittest.addModuleCleanup(close_made)
    return name


def new_board():
    """A new, empty PCB document (new_document); returns its file name."""
    return new_document("PCB")


def open_board(path):
    script(f"Obj1 := Client.OpenDocument('PCB', '{path}');\n"
           "Client.ShowDocument(Obj1);\n"
           "ResultText := Obj1.FileName;")


def save_board_as(name, path, kind="PCB"):
    """Save the open document name to path (a new document's first save)."""
    out = script(f"Obj1 := Client.GetDocumentByPath('{name}');\n"
                 f"ResultText := BoolToStr(Obj1.DoSafeChangeFileNameAndSave('{path}', '{kind}'), True);")
    if out.strip() != "True":
        raise AssertionError(f"could not save {name} as {path}: {out}")
    _made.discard(name)


def modified(name):
    """Whether the open document name has unsaved changes."""
    out = script(f"Obj1 := Client.GetDocumentByPath('{name}');\n"
                 "ResultText := BoolToStr(Obj1.Modified, True);").strip()
    return out == "True"


def close(name):
    """Close an open document unsaved. One never saved (a bare name) leaves
    Free Documents' list too, which keeps it after the close."""
    drop = "" if "\\" in name else f"GetWorkspace.DM_FreeDocumentsProject.DM_RemoveSourceDocument('{name}');\n"
    script(f"Obj1 := Client.GetDocumentByPath('{name}');\n"
           "if Obj1 <> nil then\nbegin\n"
           "    Obj1.SetModified(False);\n"
           "    Client.CloseDocument(Obj1);\n"
           "end;\n"
           + drop +
           "ResultText := 'closed';")
    _made.discard(name)


def open_project(path):
    """Open a .PrjPcb as a project, before its board: a board opened alone
    lands under Free Documents. Returns the project's path as Altium has it."""
    return script(f"Obj1 := GetWorkspace.DM_OpenProject('{path}', True);\n"
                  "ResultText := Obj1.DM_ProjectFullPath;").strip()


def listing(folder):
    """What a folder holds, to compare before and after a call: every folder
    and file under it by its relative path, a file with its size and time."""
    out = []
    for p in sorted(Path(folder).rglob("*")):
        rel = str(p.relative_to(folder))
        if p.is_file():
            st = p.stat()
            out.append((rel, st.st_size, st.st_mtime_ns))
        else:
            out.append((rel,))
    return out


def close_all_under(folder):
    """Close unsaved every open document whose name holds folder: a project,
    its documents and the reports Altium opened for it (a report is open
    under a file:/// name, which Client.GetDocumentByPath does not find)."""
    script("var\n  I, J : Integer;\n  M : IServerModule;\n  D : IServerDocument;\nbegin\n"
           "for I := 0 to Client.Count - 1 do\nbegin\n"
           "  M := Client.ServerModule[I];\n"
           "  for J := M.DocumentCount - 1 downto 0 do\n  begin\n"
           "    D := M.Documents[J];\n"
           f"    if Pos(UpperCase('{folder}'), UpperCase(D.FileName)) > 0 then\n    begin\n"
           "      D.SetModified(False);\n"
           "      Client.CloseDocument(D);\n"
           "    end;\n  end;\nend;\n"
           "ResultText := 'closed';\nend;")


def _open_under(folder, names):
    """Of names (documents, libraries), the ones in folder, whichever way
    Altium has the path: long, short (8.3) or as a file:/// name."""
    forms = {str(folder)}
    if LIVE and Path(folder).exists():
        import win32api
        forms |= {win32api.GetLongPathName(str(folder)), win32api.GetShortPathName(str(folder))}
    forms = [f.replace("/", "\\").rstrip("\\").lower() + "\\" for f in forms]
    return [n for n in names if any(f in n.replace("/", "\\").lower() for f in forms)]


def _close_exactly(names):
    """Close unsaved the open documents with these file names, as Altium has
    them (GetDocumentByPath does not find a file:/// name)."""
    wanted = "\n        or ".join("(D.FileName = '{}')".format(n.replace("'", "''")) for n in names)
    script("var\n  I, J : Integer;\n  M : IServerModule;\n  D : IServerDocument;\nbegin\n"
           "for I := 0 to Client.Count - 1 do\nbegin\n"
           "  M := Client.ServerModule[I];\n"
           "  for J := M.DocumentCount - 1 downto 0 do\n  begin\n"
           "    D := M.Documents[J];\n"
           f"    if {wanted} then\n    begin\n"
           "      D.SetModified(False);\n"
           "      Client.CloseDocument(D);\n"
           "    end;\n  end;\nend;\n"
           "ResultText := 'closed';\nend;")


def installed_libraries():
    """The libraries Altium has installed, read through Altium, in its order."""
    out = script("IntMan := IntegratedLibraryManager;\nS1 := '';\n"
                 "for I1 := 0 to IntMan.InstalledLibraryCount - 1 do\n"
                 "    S1 := S1 + IntMan.InstalledLibraryPath(I1) + '|';\nResultText := S1;")
    return [p for p in out.strip().split("|") if p]


def uninstall_libraries(folder):
    """Take out of Altium every installed library under a test's folder, each
    by the path as Altium lists it, and read the list back: one still there
    fails the clean-up by name. Registered before the call that installs, so
    that it runs also when that call raises."""
    for path in _open_under(folder, installed_libraries()):
        script("IntMan := IntegratedLibraryManager;\nIntMan.UninstallLibrary('{}');\n"
               "ResultText := 'done';".format(path.replace("'", "''")))
    left = _open_under(folder, installed_libraries())
    if left:
        raise AssertionError(f"still installed in Altium from {folder}: {', '.join(left)}")


def remove_folder(folder, seconds=10):
    """Close in Altium, unsaved, every document open from a test's folder,
    then remove the folder: in place of shutil.rmtree(..., ignore_errors=True),
    which left it behind unsaid. Altium holds an .IntLib it placed from a
    second or so longer, so the removal is tried again for some seconds.

    A document still open after that fails the test's clean-up: the next test
    would start with it. A folder still there does not, as that says nothing
    of what was tested: it is said on stderr, with the files left."""
    folder = Path(folder)
    if Path(tempfile.gettempdir()).resolve() not in folder.resolve().parents:
        raise ValueError(f"{folder} is not a test's folder: not under {tempfile.gettempdir()}")
    left = []
    try:
        names = _open_under(folder, open_documents())
        if names:
            _close_exactly(names)
            left = _open_under(folder, open_documents())
    finally:
        end = time.monotonic() + seconds
        shutil.rmtree(folder, ignore_errors=True)
        while folder.exists() and time.monotonic() < end:
            time.sleep(0.25)
            shutil.rmtree(folder, ignore_errors=True)
        if folder.exists():
            files = [str(p.relative_to(folder)) for p in sorted(folder.rglob("*")) if p.is_file()]
            print(f"\nLEFT BEHIND: {folder}, not removed in {seconds} s: {', '.join(files) or 'no file in it'}",
                  file=sys.stderr, flush=True)
    if left:
        raise AssertionError(f"still open in Altium from {folder}: {', '.join(left)}")
