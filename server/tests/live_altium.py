"""Helpers for the live tests, which drive a running Altium Designer.

They are not in the offline set CI runs. With Altium open, from server/:

    set ALTIUM_LIVE=1
    python -m unittest tests.test_live_<name> -v

Each test runs this checkout's scripts (no "script_path" may be set in the
config), works on boards of its own and closes them unsaved; the documents
already open in Altium are not touched.
"""
import asyncio
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

LIVE = os.environ.get("ALTIUM_LIVE") == "1"
SKIP_REASON = "drives Altium: set ALTIUM_LIVE=1 with Altium Designer open"

if LIVE:
    import main  # noqa: E402,F401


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


def new_document(kind):
    """A new, empty document of kind ('PCB', 'SCHLIB'), focused and in no
    project; returns its file name.

    Altium puts a new document into the focused project, the user's too, and
    marks it modified: it is taken out again and the project's modified flag
    put back as it was (as BuildCircuitFromSpec does, A26)."""
    return script(f"""var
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


def new_board():
    """A new, empty PCB document (new_document); returns its file name."""
    return new_document("PCB")


def open_board(path):
    script(f"Obj1 := Client.OpenDocument('PCB', '{path}');\n"
           "Client.ShowDocument(Obj1);\n"
           "ResultText := Obj1.FileName;")


def save_board_as(name, path):
    """Save the open document name to path (a new board's first save)."""
    out = script(f"Obj1 := Client.GetDocumentByPath('{name}');\n"
                 f"ResultText := BoolToStr(Obj1.DoSafeChangeFileNameAndSave('{path}', 'PCB'), True);")
    if out.strip() != "True":
        raise AssertionError(f"could not save {name} as {path}: {out}")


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
