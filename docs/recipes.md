# Recipes for `run_altium_script`

Jobs no tool does, by the codes of `open_items.md`. A script here is, word for word but its
placeholders, one that a live test ran through `run_altium_script` in Altium Designer 25 and
passed with, and its section names that test and what it did not show; or its section says
*Proved by: not run yet*: composed from calls and results an item records, and not yet run
as a whole, so read its result back before relying on it. Where an item records no such
result there is no recipe (the list at the end). A section marked *No script* gives the step
or tool call that was used instead.

How to use one:

- Put your values in place of `<project>`, `<sheet>`, `<designator>`, `<kind>`, `<board>`,
  `<library>`, `<footprint>`, `<pcbkind>`, `<layer>` and `<rule>`: full long paths, and a
  quote inside a value doubled (`'` as `''`). `<kind>` is a schematic object kind,
  `<pcbkind>` a PCB object kind, `<layer>` a layer constant, as the section says. The
  values of A47's sheet settings and parameters, of A62's project option and of A101's free
  pads (positions, sizes, a net) are named in their sections.
- Call `run_altium_script(script="<the script, filled in>")`. No other argument is needed.
- A script that removes a schematic object sends `SCHM_PrimitiveRegistration` naming that
  object, one notice for each. Without it the project compile keeps the object, and the
  compile tools report success with it (A48 b).
- A script that adds an object to a board, or removes one, sends the notice by
  `Brd.DispatchMessage`, as the scripts here do. `PCBServer.SendMessageToRobots` in its
  place also marks the PCB document or library in front modified, and with none in front (a
  schematic is) every open one, though nothing in them changed; a "save all" then rewrites
  them (A147).
- An object added to a board is taken back by Undo only when that board was in front at
  `PreProcess`.

## A54 - the compiled netlist, pin by pin

Compile first: `get_erc_violations(project_path=...)`, which opens the project if needed; a
script's edit needs that compile again (A48). The script then only reads: it opens and
compiles nothing, and takes the project of that path among the open ones, whichever is
focused. Changes nothing.

Result: a first line `pins <count>`, then one line a pin, `net|designator|pin|name`, every
pin of every part of the compiled project (all the parts of a multi-part component under
its one designator; a single-pin net has a name too). `NOT OPEN` when no open project has
that path, `NOT COMPILED` when the project has no compiled netlist. The script cannot save
it: `run_altium_script` refuses a script that writes a file, so save the result with your
own tools. `compare_netlist` gives what changed between two compiles; this gives the
netlist itself, with the pin names.

A net of `?` is no net: Altium gives it to a pin that is on none (a hidden pin with no net
name, a pin of a part of a multi-part component that is not placed). Those pins are not joined
to each other: leave `?` out when counting nets or following a connection, as
`compare_netlist` does.

Proved by: `test_live_netlist_recipe`, which runs it as written on a copy of an example
project of one sheet and two multi-part components: `NOT OPEN` before the compile opened
it; after it, with the project not focused, every pin and net equal to `compare_netlist`'s
snapshot and every pin name equal to `get_schematic_pins`'. Not shown: `NOT COMPILED`
(AD25 had a netlist for every project opened, one with no sheet read `pins 0`), several
sheets, a multi-channel project, variants with alternate parts (left out, as
`compare_netlist` does), a name holding `|`, a large project.

```pascal
var
    P, Q : IProject;
    Flat : IDocument;
    C : IComponent;
    Pin : IPin;
    I, J : Integer;
begin
P := nil;
for I := 0 to GetWorkspace.DM_ProjectCount - 1 do
begin
    Q := GetWorkspace.DM_Projects(I);
    if SameText(Q.DM_ProjectFullPath, '<project>') then P := Q;
end;
if P = nil then
    ResultText := 'NOT OPEN'
else
begin
    Flat := P.DM_DocumentFlattened;
    if Flat = nil then
        ResultText := 'NOT COMPILED'
    else
    begin
        for I := 0 to Flat.DM_ComponentCount - 1 do
        begin
            C := Flat.DM_Components(I);
            if Pos('@', C.DM_UniqueId) = 0 then
                for J := 0 to C.DM_PinCount - 1 do
                begin
                    Pin := C.DM_Pins(J);
                    List1.Add(Pin.DM_FlattenedNetName + '|' + C.DM_PhysicalDesignator + '|' +
                              Pin.DM_PinNumber + '|' + Pin.DM_PinName);
                end;
        end;
        ResultText := 'pins ' + IntToStr(List1.Count) + #13#10 + List1.Text;
    end;
end;
end;
```

## A55 - a project's documents and unsaved flag, by path

The project must be open in Altium (A62 opens it); it need not be focused. Reads only.

Result: a first line `True` or `False` (the project file has unsaved changes), then one
line per document. It gives no parameters, no variants and no state of each document.
`get_project_components` and `get_erc_violations` take a `project_path` themselves.

Proved by: `test_live_pcblib_from_board` (`project_state`). Reading by path with another
project focused: the same calls in `test_live_project_setup` (`project_documents`).

```pascal
var
    P : IProject;
    I : Integer;
    S : String;
begin
P := GetWorkspace.DM_GetProjectFromPath('<project>');
S := BoolToStr(Client.GetDocumentByPath(P.DM_ProjectFullPath).Modified, True) + #13#10;
for I := 0 to P.DM_LogicalDocumentCount - 1 do
    S := S + P.DM_LogicalDocuments(I).DM_FullPath + #13#10;
ResultText := S;
end;
```

## A56 (b) - the footprint library a placed part links to

The sheet must be open. One designator per call. Reads only.

Result: one line per model, `type|name|parameters`. Of the `PCBLIB` lines, the one with
`ISCURRENT=T` is the part's footprint, and `MODELDATAFILE0` is its library; none means a
link by name only. It does not say whether that library holds the footprint.

Proved by: `test_live_symbol_footprint` (`read_models`) on a placed part, for the model's
name and current mark, and `test_live_set_footprint` (the same script, `read_model_list`)
for `MODELDATAFILE0` on a placed part: the library `edit_schematic`'s `set_footprint` linked
it to, checked against the saved sheet's record. To set the footprint and its library, that
op.

```pascal
var
    D : ISch_Document;
    It, It2 : ISch_Iterator;
    C : ISch_Component;
    Im : ISch_Implementation;
    S : String;
    Found : Boolean;
begin
D := SchServer.GetSchDocumentByPath('<sheet>');
It := D.SchIterator_Create;

It.AddFilter_ObjectSet(MkSet(eSchComponent));
S := '';
Found := False;
C := It.FirstSchObject;
while C <> nil do
begin
  if (C.LibReference = '<designator>') or (C.Designator.Text = '<designator>') then
  begin
    Found := True;
    It2 := C.SchIterator_Create;
    It2.AddFilter_ObjectSet(MkSet(eImplementation));
    Im := It2.FirstSchObject;
    while Im <> nil do
    begin
      S := S + Im.ModelType + '|' + Im.ModelName + '|' + Im.ExportToParameters + #13#10;
      Im := It2.NextSchObject;
    end;
    C.SchIterator_Destroy(It2);
  end;
  C := It.NextSchObject;
end;
D.SchIterator_Destroy(It);
if not Found then S := 'NOT FOUND';
ResultText := S;
end;
```

## A82 - a part's body locked again

Changes the sheet. It is the fix for `check_schematic`'s `body_not_locked`: a part whose
body graphics lack `IsNotAccesible=T`, so a click on the body selects the graphic. The flag
cannot be read or set by script; Altium sets it on a part's graphics when `PinsMoveable`
(Lock Primitives) changes. The script changes it and sets it back on **every** part of the
sheet, so one call serves all the sheet's issues. It saves nothing: save the sheet
(`SaveDoc('<sheet>');` in a script) before `check_schematic`, which reads the saved file.

Result: `locked <count>`, the parts it went over, not those that lacked the flag.

It also locks the pins that were not locked (bit 0x20 of a pin's `PINCONGLOMERATE` in the
saved file): 22 pins on two sheets in one run. That is no fault of the parts' bodies and
needs no step; if a pin was left unlocked on purpose, look at it after the script.

Proved by: `test_live_body_lock` (`LiveBodyFlagReportTest`), which runs it as written on a
copy of an example sheet with the flags taken off in the file: opened and saved without it
the flags stayed off; after it and `SaveDoc` every body graphic of every part had the flag
and `check_schematic` reported none. Not shown: a multi-part or `.IntLib` part, a part
saved with movable pins, Undo.

```pascal
var
    Doc, It, C : IDispatch;
    Parts : TInterfaceList;
    I : Integer;
    Moveable : Boolean;
begin
Doc := OpenSchDoc('<sheet>');
Parts := TInterfaceList.Create;
It := Doc.SchIterator_Create;
It.AddFilter_ObjectSet(MkSet(eSchComponent));
C := It.FirstSchObject;
while C <> nil do
begin
  Parts.Add(C);
  C := It.NextSchObject;
end;
Doc.SchIterator_Destroy(It);
SchServer.ProcessControl.PreProcess(Doc, '');
for I := 0 to Parts.Count - 1 do
begin
  C := Parts.Items[I];
  Moveable := C.PinsMoveable;
  SchServer.RobotManager.SendMessage(C.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
  C.PinsMoveable := not Moveable;
  C.PinsMoveable := Moveable;
  SchServer.RobotManager.SendMessage(C.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
end;
SchServer.ProcessControl.PostProcess(Doc, '');
ResultText := 'locked ' + IntToStr(Parts.Count);
Parts.Free;
end;
```

## A47 - a sheet's size, title block and document parameters

Changes the sheet and **saves it**, with whatever else in it was unsaved. No tool sets these.
`<sheet>` is the sheet's full path; it need not be open (the script opens it). `<style>` is
a standard size, e.g. `eSheetA4`, `eSheetA3` (the two proved), and a custom size is turned
off. `<titleblock>` is `True` or `False`, Altium's own title block. Each pair of `List1.Add`
and `List2.Add` lines is one parameter of the sheet (not of a part), its name and its value:
repeat the pair for more, leave one out for fewer, and give a name once. A name the sheet
has (case ignored) gets the value; one it lacks is added, hidden. The names and values are
two lists read by index: from one list's `Names` and `ValueFromIndex` the script stopped
with "Could not convert variant of type (OleStr) into type (Double)".

Result: `changed <count>, added <count>`, of the parameters. Read it back from the saved
sheet; `get_erc_violations` checks the objects against the new size.

A sheet with a template keeps the template's drawing at the old size: its frame and its own
title block stay inside the new sheet, over Altium's title block, and still say the old
size. The script does not touch the template, so this is expected. Where it matters, change
or remove the template in Altium (no script here does); with `<titleblock>` `False`, Altium's
title block at least does not lie under the template's.

Proved by: `test_live_sheet_recipe`, which runs it as written twice on a copy of an example
sheet of size B in no project: A3 with the title block on, then A4 with it off; three
parameters of the sheet set, one with a quote, and one it lacked added with a value outside
ASCII, changed and not added again by the second call; the objects in the saved file, their
places too, as a plain save had written them. Not shown: a custom size before the call, a
sheet in a project, the compile after it, Undo.

```pascal
var
    Doc, It, P, Found : IDispatch;
    I, Changed, Added : Integer;
begin
List1.Add('Title');          List2.Add('<title>');
List1.Add('DocumentNumber'); List2.Add('<number>');
List1.Add('Revision');       List2.Add('<revision>');
List1.Add('<name>');         List2.Add('<value>');
Doc := OpenSchDoc('<sheet>');
SchServer.ProcessControl.PreProcess(Doc, '');
SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
Doc.UseCustomSheet := False;
Doc.SheetStyle := <style>;
Doc.TitleBlockOn := <titleblock>;
Doc.SetState_xSizeySize;
SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
Changed := 0;
Added := 0;
for I := 0 to List1.Count - 1 do
begin
  Found := nil;
  It := Doc.SchIterator_Create;
  It.SetState_IterationDepth(eIterateFirstLevel);
  It.AddFilter_ObjectSet(MkSet(eParameter));
  P := It.FirstSchObject;
  while P <> nil do
  begin
    if SameText(P.Name, List1.Strings[I]) then Found := P;
    P := It.NextSchObject;
  end;
  Doc.SchIterator_Destroy(It);
  if Found = nil then
  begin
    P := SchServer.SchObjectFactory(eParameter, eCreate_Default);
    P.ParamType := eParameterType_String;
    P.Name := List1.Strings[I];
    P.Text := List2.Strings[I];
    P.IsHidden := True;
    Doc.RegisterSchObjectInContainer(P);
    SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, P.I_ObjectAddress);
    Added := Added + 1;
  end
  else
  begin
    SchServer.RobotManager.SendMessage(Found.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
    Found.Text := List2.Strings[I];
    SchServer.RobotManager.SendMessage(Found.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
    Changed := Changed + 1;
  end;
end;
SchServer.ProcessControl.PostProcess(Doc, '');
SaveDoc('<sheet>');
ResultText := 'changed ' + IntToStr(Changed) + ', added ' + IntToStr(Added);
end;
```

## A52 - an object removed, a sheet cleared, a sheet taken out of its project

Three scripts: one object removed, a whole sheet cleared, a sheet taken out of its project. No
tool does them. To build a sheet again in place, clear it and place the parts again
(`edit_schematic`): `build_schematic` takes no existing path.

**One object removed.** Changes the sheet. It removes the **last** object of `<kind>` in the
iterator's order, not one you choose, and one per call. `<kind>` is `eNoERC` or
`eSchComponent`, the two proved, and the sheet must hold one: the script was never run on a
sheet with none. It saves nothing, but it marks the sheet modified (its flag is set, and
`unsaved_in_altium` lists it): save it, or leave it unsaved on purpose.

Proved by: `test_live_compile_refresh` (`remove_by_script`, with the notice): the next
compile held neither the marker nor the part.

```pascal
var
  Doc, It, O, Found : IDispatch;
begin
  Doc := OpenSchDoc('<sheet>');
  It := Doc.SchIterator_Create;
  It.AddFilter_ObjectSet(MkSet(<kind>));
  O := It.FirstSchObject;
  while O <> nil do
  begin
    Found := O;
    O := It.NextSchObject;
  end;
  Doc.SchIterator_Destroy(It);
  SchServer.ProcessControl.PreProcess(Doc, '');
  Doc.RemoveSchObject(Found);
  SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, Found.I_ObjectAddress);
  SchServer.ProcessControl.PostProcess(Doc, '');
  ResultText := 'removed';
end;
```

**A sheet cleared.** Changes the sheet and **saves it**, with whatever else in it was
unsaved. `<sheet>` is its full path; it need not be open. Removes every object of the sheet
but its parameters (the title block's values), its free text (text strings, notes, text
frames) and its template: parts, wires, buses, net labels, ports, power ports, no-ERC
markers, sheet symbols, directives and drawn shapes and images all go. The sheet's size and
title block stay as they are.

Result: `removed <count>`, the sheet's own objects removed (a part counts once, its pins and
texts with it). Read it back from the saved sheet; `get_erc_violations` compiles the project
without what was removed.

```pascal
var
    Doc, It, O : IDispatch;
    Gone : TInterfaceList;
    I : Integer;
begin
Doc := OpenSchDoc('<sheet>');
Gone := TInterfaceList.Create;
It := Doc.SchIterator_Create;
It.SetState_IterationDepth(eIterateFirstLevel);
O := It.FirstSchObject;
while O <> nil do
begin
  if (O.ObjectId <> eParameter) and (O.ObjectId <> eLabel) and (O.ObjectId <> eNote) and
     (O.ObjectId <> eTextFrame) and (O.ObjectId <> eTemplate) then
    Gone.Add(O);
  O := It.NextSchObject;
end;
Doc.SchIterator_Destroy(It);
SchServer.ProcessControl.PreProcess(Doc, '');
for I := 0 to Gone.Count - 1 do
begin
  O := Gone.Items[I];
  Doc.RemoveSchObject(O);
  SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, O.I_ObjectAddress);
end;
SchServer.ProcessControl.PostProcess(Doc, '');
SaveDoc('<sheet>');
ResultText := 'removed ' + IntToStr(Gone.Count);
Gone.Free;
end;
```

Proved by: `test_live_sheet_clear_recipe`, which runs it as written on a copy of an example
sheet with parts, wires, power ports, junctions, a net label, text strings and a note: in the
saved file only the parameters, texts, note and template were left, texts and places as
before; the next compile held none of its parts; then `edit_schematic` placed a part on it,
and the compile after that held that part. Not shown: a multi-part component, sheet symbols,
harnesses, buses, images, hidden or locked objects, a sheet with no template, Undo.

**A sheet taken out of its project.** Changes the project and **saves the project file**, and
no other document. The project must be open (A62 opens it); it need not be focused.
`<project>` and `<sheet>` are full paths. The sheet's file is not written or deleted, and a
sheet open in Altium stays open, unsaved changes and all. **The script alone is not enough**:
the step after it is part of the recipe.

Result: `removed`. `NOT OPEN` when no open project has that path, `PROJECT NOT SAVED`, with
nothing changed, when the project file has unsaved changes, which this save would write with
the removal: save or drop those first. `NOT IN PROJECT` when the project lists no document of
that path.

The first save of a `.PrjPcb` that an older Altium saved last rewrites much more than the
sheet's section (see A62, *An option changed*): that is Altium's, not the script's.

```pascal
var
    P, Q : IProject;
    I : Integer;
    Listed : Boolean;
begin
P := nil;
for I := 0 to GetWorkspace.DM_ProjectCount - 1 do
begin
    Q := GetWorkspace.DM_Projects(I);
    if SameText(Q.DM_ProjectFullPath, '<project>') then P := Q;
end;
if P = nil then
    ResultText := 'NOT OPEN'
else if BoolToStr(Client.GetDocumentByPath(P.DM_ProjectFullPath).Modified, True) = 'True' then
    ResultText := 'PROJECT NOT SAVED'
else
begin
    Listed := False;
    for I := 0 to P.DM_LogicalDocumentCount - 1 do
        if SameText(P.DM_LogicalDocuments(I).DM_FullPath, '<sheet>') then Listed := True;
    if not Listed then
        ResultText := 'NOT IN PROJECT'
    else
    begin
        P.DM_RemoveSourceDocument('<sheet>');
        SaveDoc(P.DM_ProjectFullPath);
        ResultText := 'removed';
    end;
end;
end;
```

**Then, after `removed`, with your own tools**: delete the highest-numbered `[DocumentN]`
section of the `.PrjPcb` (its heading and its lines, up to the next line that starts with
`[`), keeping the file's line ends. AD25's save writes the sections from 1 up to the documents
it still has and leaves the old last one in the file: the removed sheet's own section if it
was the last, so that the sheet is back when the project is opened again, otherwise a second
section for another document. Check before deleting: its `DocumentPath` is the removed
sheet's, or also stands in a lower section; if neither, delete nothing. The project stays
open; then no section names the sheet and none is doubled. One removal, one section: do this
before the next.

Proved by: `test_live_sheet_clear_recipe`, which runs it as written on a copy of an example
project of several sheets: `NOT OPEN`, `PROJECT NOT SAVED` and `NOT IN PROJECT` with the
project file unchanged; then a sheet from the middle of the list, open and unsaved, and after
it the sheet listed last, each taken out and its stale section deleted: the sheet's section
gone, every other document listed once, the sections numbered from 1 with no gap, the sheet's
file not written and still unsaved, the next compile without its parts, and the same after a
file was deleted and the project opened again. Not shown: the last sheet of a project, a board
or library taken out, a multi-channel project, a project file whose sections are not numbered
from 1 without a gap.

**A sheet that had a sheet symbol on the sheet above** leaves that symbol there, and the ERC
then gives "Missing child sheet for sheet symbol" and an error for each of its entries.
These are expected, and they are about the symbol, not the project file. To be rid of them,
delete the symbol on the sheet above in Altium, save that sheet and compile again: neither
`edit_schematic`'s `delete_at` nor a proved script here removes one sheet symbol. With the
symbol deleted and that sheet saved, those errors go, and sheet entries of other symbols that were
wired to it then give "Unconnected Sheet Entry" warnings. Inputs elsewhere that the removed sheet
drove can give "Nets containing floating input pins" errors, which stay after the symbol is deleted.

The sheet's file is not deleted here: `run_altium_script` refuses a script that deletes a
file. Last, and only if the file is wanted gone (a sheet taken out can be added again, a
deleted file cannot): delete it with your own tools, or leave it.

## A62 - a project opened by path, and an option of it changed

A project not yet open is opened and compiled by `get_erc_violations(project_path=...)` first;
a script then only reads it (`DM_DocumentFlattened` of the project found in the workspace),
with no open and no compile of its own. A script that did both froze Altium once until it was
ended; the cause is not known (A141).

**Opened.** Where a script must open one itself, use this, not
`Client.OpenDocument('PrjPcb', ...)`, which left a project out of the workspace. Result: the
project's path as Altium has it.

```pascal
Obj1 := GetWorkspace.DM_OpenProject('<project>', True);
ResultText := Obj1.DM_ProjectFullPath;
```

**An option changed.** The project must be open; it need not be focused, and it stays open:
nothing is closed, and the `.PrjPcb` is not edited by hand. `<option>` is
`AllowSheetEntryNetNames`, `AllowPortNetNames` or `AppendSheetNumberToLocalNets`, `<on>` is
`True` or `False`. The script sets it and saves the project file, and no other document: a
sheet with unsaved changes stays open and unsaved. The project need not be opened again: the
next call of `get_erc_violations`, `get_project_components`, `compare_netlist` or
`preview_eco` with `project_path` compiles with the option, whether or not a sheet is open.
**A script's own `DM_Compile` does not**: it keeps the old net names and says nothing. Call
one of the four first, then read by script.

Result: `<before>|<after>`, as Altium has the option (`False|True`); read the line
`<option>=1` or `=0` in the `.PrjPcb` too. `NOT OPEN` when no open project has that path;
`PROJECT NOT SAVED`, with nothing changed, when the project file has unsaved changes, which
this save would write with the option: save or drop those first.

The first save of a `.PrjPcb` that an older Altium saved last rewrites much more than the
option's line; it is the one line from the second save on. On one example 21 levels of
`[Electrical Rules Check]` went from 1 or 2 to 0, with the ERC's result the same there; a
newer example lost none. A plain `SaveDoc` of the file does the same, so it is Altium's, not
the script's. Where those levels matter, keep a copy of the file and compare it afterwards.

```pascal
var
    P, Q : IProject;
    I : Integer;
    Before : String;
begin
P := nil;
for I := 0 to GetWorkspace.DM_ProjectCount - 1 do
begin
    Q := GetWorkspace.DM_Projects(I);
    if SameText(Q.DM_ProjectFullPath, '<project>') then P := Q;
end;
if P = nil then
    ResultText := 'NOT OPEN'
else if BoolToStr(Client.GetDocumentByPath(P.DM_ProjectFullPath).Modified, True) = 'True' then
    ResultText := 'PROJECT NOT SAVED'
else
begin
    Before := BoolToStr(P.DM_Get<option>, True);
    P.DM_Set<option>(<on>);
    SaveDoc(P.DM_ProjectFullPath);
    ResultText := Before + '|' + BoolToStr(P.DM_Get<option>, True);
end;
end;
```

Proved by: `test_live_project_option_recipe`, which runs both as written on a copy of an
example project of several sheets, its net labels taken off: `NOT OPEN` before it was opened;
each of the three options the one line changed in the saved file; with `AllowPortNetNames`
on, the next compile named nets after their ports, and off again gave the old names back; a
sheet with unsaved changes left as it was; `PROJECT NOT SAVED`; and the options still there
after the project was closed and opened again. `test_live_compile_option` runs it before each
of the four tools, with no sheet open, one with nothing on it, and all: the new names each
time. Not shown: a project file that cannot be
written, and what the two other options do to the nets. Probes switched
`AllowSheetEntryNetNames` on copies of three examples, and no net was renamed.

Not covered: the other options. A probe also set and saved `P.DM_SetHierarchyMode(2)` (read
by `P.DM_HierarchyMode`) and `P.DM_SetNetlistSinglePinNets(True)`; AD25 has no
`DM_SetNameNetsHierarchically` and no `DM_SetPowerPortNamesTakePriority` ("Undeclared
identifier"). For those, sessions closed the project, edited the `.PrjPcb` and opened it
again; no script for that close is proved, and one closed another project than the one it
named: ask the user to set the option in Altium (Project Options) instead. A `.PrjPcb` an
example shipped with LF line ends had CR LF throughout after AD25 saved it: an edit keeps the
ends the file has.

## A34 (f) - stop the resident bridge

*No script*, and no `run_altium_script` call: the bridge closes on a file.

1. `get_server_status`: take the `tag` of each entry in `resident_bridge.windows`.
2. Write a file named `stop`, its text `stop`, in
   `C:\Users\Public\altium_mcp\resident\<tag>\`.

The form closes within about 3 s; `get_server_status` then lists no such window. The next
tool call that uses the bridge starts it again.

Proved by: sessions that did it by hand, and `test_live_resident` (`stop_all_residents`).

## A51 - net labels with a justification

*No script.* Leave the labels out of `build_schematic` and add them in one `edit_schematic`
call after it, an `add_net_label` op each, with its `justification` (0 to 8).

Proved by: a session that drew nine sheets so.

## A67 - what three descriptions leave out

- (a) *No script.* `get_component_data` reads the board only. A schematic's parts are read
  by `get_project_components` or `get_schematic_data`.
- (b) *No script.* `edit_schematic`'s `add_power_port` shows the net name by default. On a
  sheet whose ports hide it, pass `"show_net_name": false`.
- (c) An object to act on later is kept in an `IDispatch` variable, as `Found` in A52's
  script, never in a `TStringList` by `AddObject`: read back it cannot be called, and a
  removal with it removes nothing.

## A69 (d) - a part swapped for another symbol (in part)

*No script.* One `edit_schematic` call per sheet: `delete_component`, `place_component` at
the old origin (moved by the difference of the two symbols' origins), then `move_text` for
the Designator and Comment. Compare the pins' nets after it.

Proved by: sessions that swapped parts so, the netlist unchanged.

## A100 (a), (b) - numbers: no decimal text, no wide MilsToCoord

Reads nothing and changes nothing. Two faults that report success with a wrong number:

- (a) `FloatToStr` and `FormatFloat` write the Windows decimal separator (`11566,496`), and
  `StrToFloat('-130.73')` raises EConvertError where it is a comma. Carry coordinates as
  integers (internal units, or hundredths of a mil), write text with `FmtNum` and `FmtMM`
  and read it with `ParseNum` and `ParseMM`.
- (b) `MilsToCoord(XC) / 100` with `XC` an integer above 214748 overflows the 32-bit
  coordinate with no error (parts landed at x 325 where 4620 was asked, the script reporting
  success). Divide inside the call: `MilsToCoord(XC / 100)`.

Result: `46200000|4620`, the coordinate of 4620 mil and the same read back as text (`FmtNum`
drops trailing zeros).

Proved by: the scenario test of build `0.8.0-20261206-133918` (A136), which ran it once as
written, on a copy: the coordinate read `46200000`, the text `4620`. The facts are the
item's (A100 (a), (b)).

```pascal
var
    Hundredths, Coord : Integer;
begin
Hundredths := 462000;
Coord := MilsToCoord(Hundredths / 100);
ResultText := IntToStr(Coord) + '|' + FmtNum(CoordToMils(Coord), 2);
end;
```

## A100 (e) - a board by its path, after `run_drc`

After `run_drc` the report has the focus, so `PCBServer.GetCurrentPCBBoard` is nil and the
first call on it stops with "Undeclared identifier: BoardIterator_Create". Take the board by
its path. It must be open in Altium (nil if not). Reads only.

Result: the number of tracks, e.g. `127 tracks`.

Proved by: the scenario test of build `0.8.0-20261206-133918` (A136), which ran it once as
written, on a copy: it read a track count. The premise above did not show on that build:
right after `run_drc` the board stayed `GetCurrentPCBBoard` (no report opened, A96's fix),
so the fact is the item's (A100 (e)), from 2026-11-14, and the by-path call is only
needed where a report does take the focus.

```pascal
var
    Brd : IPCB_Board;
    It : IPCB_BoardIterator;
    O : IPCB_Primitive;
    N : Integer;
begin
Brd := PCBServer.GetPCBBoardByPath('<board>');
It := Brd.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
N := 0;
O := It.FirstPCBObject;
while O <> nil do
begin
  N := N + 1;
  O := It.NextPCBObject;
end;
Brd.BoardIterator_Destroy(It);
ResultText := IntToStr(N) + ' tracks';
end;
```

## A100 (g) - a dot, as a full-circle arc

A track with `X1 = X2` and `Y1 = Y2` added by script never reaches the board, the script
reporting its count. A full-circle arc stands in: a dot of diameter D is an arc of radius D/4
and width D/2, which covers the circle from the centre out to D/2 (D = 10 mil here).
Changes the board and saves nothing: save it, or leave it unsaved on purpose. `<layer>` is a
layer constant, e.g. `eTopOverlay`. Read the arcs' count back (the script above, with
`eArcObject`). The coordinates are absolute, Altium's own, not the board's: (1000, 1000) mil
lies off a board whose origin is elsewhere, so the script adds `Brd.XOrigin` and
`Brd.YOrigin`, and the dot lands 1000 mil right of and above the board's origin. Put your
own position in their place. The board must be open; the script brings it in front, so that
one Undo takes the dot back.

Result: `added`.

Proved by: `test_live_other_documents_unmodified`, which runs it as written with a schematic
in front and another board and a library open: one arc more, its centre 1000 mil from the
board's origin both ways, taken back by one Undo and brought again by Redo, and only its
own board marked modified (A147). The scenario test of build `0.8.0-20261206-133918` (A136)
ran it before without the origin and with `SendMessageToRobots`: the arc read back radius
2.5, width 5, angles 0 to 360. The fault and the stand-in are the item's (A100 (g)); that the
dot covers its circle is this recipe's arithmetic, not a measured result.

```pascal
var
    Brd : IPCB_Board;
    A : IPCB_Arc;
begin
Client.ShowDocument(Client.GetDocumentByPath('<board>'));
Brd := PCBServer.GetPCBBoardByPath('<board>');
PCBServer.PreProcess;
A := PCBServer.PCBObjectFactory(eArcObject, eNoDimension, eCreate_Default);
A.Layer := <layer>;
A.XCenter := Brd.XOrigin + MilsToCoord(1000);
A.YCenter := Brd.YOrigin + MilsToCoord(1000);
A.Radius := MilsToCoord(2.5);
A.LineWidth := MilsToCoord(5);
A.StartAngle := 0;
A.EndAngle := 360;
Brd.AddPCBObject(A);
Brd.DispatchMessage(Brd.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, A.I_ObjectAddress);
PCBServer.PostProcess;
ResultText := 'added';
end;
```

## A100 (j) to (m) - what served where the first call did not

*No script.* Each line is what a session met on build `0.7.0-20261115-172812` and what
served. A call that finds nothing here reports success, so read a count back.

- (j) `AddFilter_LayerSet(MkSet(eMultiLayer))` with `MkSet(ePadObject, eRegionObject)`
  returned nothing on a board whose free pads and region read `Layer = 74`.
  `AddFilter_LayerSet(AllLayers)` and, for a free pad, `not P.InComponent` found all five.
  The first script ran its undo group on nothing and reported success.
- (k) A `String` variable is a variant until it is assigned: `S := S + ...` before any
  assignment stops the script with "Could not convert variant of type (OleStr) into type
  (Double)". Write `S := '';` first. The step log points at the line only where
  `SandboxLog` calls bracket it. The same message came, not isolated, from
  `Comp.Rotation := StrToInt(F[3])` with `SendMessageToRobots(... PCBM_BeginModify ...)`
  in a placement loop: read the fields into `Integer` variables first and use
  `Comp.BeginModify` and `EndModify` (it moved 258 parts). Keep two lists by index, not
  `Names` and `ValueFromIndex`. Whether a script stopped so left the undo history open was
  not checked.
- (l) Names undeclared on AD25, and what served: `Brd.BoardModified` and `Client.Documents`
  (`Client.GetDocumentByPath(...).Modified` reads the flag); `IPCB_ObjectClass.MemberCount`
  (`IsMember` over an iterator); `DM_SourceDocument` on a compiled component;
  `IPCB_ObjectClass.RemoveMemberByName` (`RemoveMember`); `FontManager.GetFontName`;
  `ComponentLocked` (`PinsMoveable := False` is the Lock Primitives box);
  `eImplementationPCBModel`; `c_BroadcastID` (`c_BroadCast`); `REPLACEALL`, which is
  `StringReplace`'s flag, not a function; `IPCB_Component.ParameterCount`. And
  `PCBServer.PCBObjectFactory(eClassObject, ...)` returns nil (`PCBClassFactoryByClassMember`
  works), while `AddMemberByName` adds a member already in the class a second time.
- (m) The regions of a poured polygon come back from a board iterator with `Net = nil`.
  Read by polygon instead: `O.Net`, then its `GroupIterator` regions and their `Holes[]`.

## A64 (d) - an object removed from an existing library footprint

Changes the library and saves it. The library must be open and in front (`RunProcess` acts
on the document in front; `Client.OpenDocument` opens it and shows it). It removes the
**last** object of `<pcbkind>` in the footprint's order, one per call. `<pcbkind>` is
`eRegionObject`, the one kind removed so (a region on Mechanical 15, regions 2 to 1). A 3D
body was not tried this way: bodies were deleted by hand, or the footprint was removed
(`Lib.RemoveComponent`) and made again by `create_footprints_batch`.

Why not the plain call: `Fp.RemovePCBObject` and `Lib.Board.RemovePCBObject`, with or
without `PCBM_BoardRegisteration`, in or out of `PreProcess` and `PostProcess`, drop the
object in the script and report success, and it is back after the save or in the next
script. What held is the selection and `PCB:Clear` on the library's board, after
`SetState_CurrentComponent`.

To add a primitive, the same way round: `Lib.SetState_CurrentComponent(Fp)`, then
`Lib.Board.AddPCBObject(T)` and `Lib.Board.DispatchMessage(Lib.Board.I_ObjectAddress,
c_Broadcast, PCBM_BoardRegisteration, T.I_ObjectAddress)`, in board units (the library
origin included), then `SaveDoc`. A track added so was there after a save and a reopen, and
no other document was marked modified (A147, a probe, no test). A track added by
`Fp.AddPCBObject(T)` is counted in the script, saved, and gone from the file.

Read it back by `get_footprint_primitives`, not by the script's own count.

Result: `removed`, or `NOT FOUND` when the footprint holds no such object.

Proved by: the scenario test of build `0.8.0-20261206-133918` (A136), which ran it once as
written, on a copy: a new footprint with two regions on Mechanical 15, saved; the script
gave `removed`, and after `reload_document` `get_footprint_primitives` read one region from
the saved file. The calls are the item's (A64 (d)), which held first time on a second
library in the session that found them.

```pascal
var
    Lib : IPCB_Library;
    Fp : IPCB_LibComponent;
    Bd : IPCB_Board;
    It : IPCB_GroupIterator;
    O, Found : IPCB_Primitive;
begin
Client.OpenDocument('PCBLIB', '<library>');
Lib := PCBServer.GetPCBLibraryByPath('<library>');
Fp := Lib.GetComponentByName('<footprint>');
Lib.SetState_CurrentComponent(Fp);
Bd := Lib.Board;
Found := nil;
It := Fp.GroupIterator_Create;
It.AddFilter_ObjectSet(MkSet(<pcbkind>));
O := It.FirstPCBObject;
while O <> nil do
begin
  Found := O;
  O := It.NextPCBObject;
end;
Fp.GroupIterator_Destroy(It);
if Found = nil then
  ResultText := 'NOT FOUND'
else
begin
  Bd.SelectedObjects_Clear;
  Found.Selected := True;
  ResetParameters;
  RunProcess('PCB:Clear');
  SaveDoc('<library>');
  ResultText := 'removed';
end;
end;
```

## A92 - a text changed by script, then `run_drc`

*No script.* A script that sets a text's `Size`, `Rotation`, `XLocation` and `YLocation`
between `PCBM_BeginModify` and `PCBM_EndModify` leaves the text's `BoundingRectangle` at the
old place (about 4 mm off in the probe), and the batch `run_drc` checks it there: 5
violations where the board saved, closed and opened again gave 14.

After the change, outside any iterator's loop (A99), on that text: `Txt.BeginModify;
Txt.SetState_XSizeYSize; Txt.EndModify;`. The DRC then gave the 14.
`set_designator_positions` does the same rebuild for the designators it moves. A move by
`MoveByXY` between the notices, with no rebuild, stayed right. A free text changed by script
and measured by `BoundingRectangle` or `PrimPrimDistance` is stale the same way.

Proved by: a probe of the batch DRC against a reopened board (A92's record), not through
this recipe.

## A114 (a) - a rule's net scope, or its scope, changed

Changes the board and saves nothing: save it, or leave it unsaved on purpose. `<rule>` is
the rule's name. `create_pcb_rule` takes no net scope, and no tool changes an existing
rule's scope. The statement in the script sets Any Net, which a rule on objects with no net
needs (a clearance around unplated mounting holes caught nothing under the default
Different Nets Only); AD25's values are `eNetScope_DifferentNetsOnly` (0),
`eNetScope_SameNetOnly` (1) and `eNetScope_AnyNet` (2); the shorter `...DifferentNets` is
not declared ("Undeclared identifier"), and `...SameNet` was not tried. To
change the scope expression instead, put `R.Scope1Expression := '<scope>';` in its place. A
mistyped keyword may match every object, so read what the rule matches afterwards
(`which_rule`, or a `run_drc` filtered to the rule).

The last loop keeps the DRC's order right. The batch DRC orders a kind's rules by a value of
its own, not by `Priority`, and a script that changes rules leaves that value as it was
(A38). `SetState_Priority(Priority)` on each rule of the kind sets it to the `Priority` that
`get_pcb_rules` reads and changes no `Priority`. A rule made by `create_pcb_rule` gets this
step itself, so a new rule is better made there than by script.

Result: the kind's rules as `name=priority;`. Compare it with `get_pcb_rules` read before: a
scope change can move priorities (a rule changed went to 1 and the rule `create_pcb_rule`
had put at 1 went to 2). If they moved, the order is not the one asked. `Rule.Priority :=
n` raises an exception with an empty message and is no way to set it: remake the rule with
`create_pcb_rule` (`replace`, `priority`).

Proved by: the scenario test of build `0.8.0-20261206-133918` (A136), which ran it once as
written, on a copy: a clearance rule's net scope read 0 before and 2 after. On a rule
already Any Net, the call with no value changed moved that rule from priority 4 to 1 of its
kind, as the result note above warns. The calls are the item's (A114 (a), (b)):
`Rule.NetScope := eNetScope_AnyNet` saved and read back after a reopen, and three scopes
changed by `Scope1Expression`; the priority step is A38's `RefreshRuleOrder`.

```pascal
var
    Brd : IPCB_Board;
    It : IPCB_BoardIterator;
    O, R : IPCB_Rule;
    S : String;
begin
Brd := PCBServer.GetPCBBoardByPath('<board>');
R := nil;
It := Brd.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRuleObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do
begin
  if O.Name = '<rule>' then R := O;
  O := It.NextPCBObject;
end;
Brd.BoardIterator_Destroy(It);
if R = nil then
  ResultText := 'NOT FOUND'
else
begin
  PCBServer.PreProcess;
  PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
  R.NetScope := eNetScope_AnyNet;
  PCBServer.SendMessageToRobots(R.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
  PCBServer.PostProcess;
  S := '';
  It := Brd.BoardIterator_Create;
  It.AddFilter_ObjectSet(MkSet(eRuleObject));
  It.AddFilter_LayerSet(AllLayers);
  It.AddFilter_Method(eProcessAll);
  O := It.FirstPCBObject;
  while O <> nil do
  begin
    if O.RuleKind = R.RuleKind then
    begin
      O.SetState_Priority(O.Priority);
      S := S + O.Name + '=' + IntToStr(O.Priority) + ';';
    end;
    O := It.NextPCBObject;
  end;
  Brd.BoardIterator_Destroy(It);
  ResultText := S;
end;
end;
```

## A114 (b) - a rule deleted

Changes the board and saves nothing. No tool deletes a rule. `<rule>` is the rule's name.
Undo does not bring the rule back, with the board in front or not: note the rule first
(`get_pcb_rules`).
The DRC-order step of the section above follows the removal, and the result is read the
same way.

Result: the kind's remaining rules as `name=priority;`, empty if none.

Proved by: `test_live_other_documents_unmodified`, which runs it as written with a schematic
in front and another board and a library open: one rule fewer, and only its own board marked
modified (A147). The scenario test of build `0.8.0-20261206-133918` (A136) ran it before
with `SendMessageToRobots`: the kind's other four rules left at priorities 1 to 4. The
call is the item's (A114 (b)): three rules removed by `RemovePCBObject`; the notice and the
priority step are as `create_pcb_rule`'s code has them.

```pascal
var
    Brd : IPCB_Board;
    It : IPCB_BoardIterator;
    O, R : IPCB_Rule;
    K : Integer;
    S : String;
begin
Brd := PCBServer.GetPCBBoardByPath('<board>');
R := nil;
It := Brd.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRuleObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do
begin
  if O.Name = '<rule>' then R := O;
  O := It.NextPCBObject;
end;
Brd.BoardIterator_Destroy(It);
if R = nil then
  ResultText := 'NOT FOUND'
else
begin
  K := R.RuleKind;
  PCBServer.PreProcess;
  Brd.RemovePCBObject(R);
  Brd.DispatchMessage(Brd.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, R.I_ObjectAddress);
  PCBServer.PostProcess;
  S := '';
  It := Brd.BoardIterator_Create;
  It.AddFilter_ObjectSet(MkSet(eRuleObject));
  It.AddFilter_LayerSet(AllLayers);
  It.AddFilter_Method(eProcessAll);
  O := It.FirstPCBObject;
  while O <> nil do
  begin
    if O.RuleKind = K then
    begin
      O.SetState_Priority(O.Priority);
      S := S + O.Name + '=' + IntToStr(O.Priority) + ';';
    end;
    O := It.NextPCBObject;
  end;
  Brd.BoardIterator_Destroy(It);
  ResultText := S;
end;
end;
```

## A101 - free pads placed, moved and listed

No tool places or moves a free pad (a mounting hole, plated or not). Three scripts: place,
move, list. A free pad is one that belongs to no component; a component's pads are neither
moved nor listed. Every position and size is in mils, positions from the board's origin,
written with a dot. The board must be open. The first two change it and save nothing: save
it, or leave it unsaved on purpose. The third reads only.

Place: one round, through pad per call, on Multi Layer, at `<x>`, `<y>`, with a hole of
`<hole>` and a copper diameter of `<size>` (the same as the hole for a bare hole).
`<plated>` is `True` or `False`. `<net>` is the net's name, or nothing (`''`) for no net.
Result: `placed`, or `NOT FOUND` when the board has no net of that name, and then nothing is
placed.

```pascal
var
    Brd : IPCB_Board;
    It : IPCB_BoardIterator;
    N, Net : IPCB_Net;
    P : IPCB_Pad;
begin
Client.ShowDocument(Client.GetDocumentByPath('<board>'));
Brd := PCBServer.GetPCBBoardByPath('<board>');
Net := nil;
It := Brd.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
N := It.FirstPCBObject;
while N <> nil do
begin
  if N.Name = '<net>' then Net := N;
  N := It.NextPCBObject;
end;
Brd.BoardIterator_Destroy(It);
if ('<net>' <> '') and (Net = nil) then
  ResultText := 'NOT FOUND'
else
begin
  PCBServer.PreProcess;
  P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);
  P.Layer := eMultiLayer;
  P.X := Brd.XOrigin + MilsToCoord(<x>);
  P.Y := Brd.YOrigin + MilsToCoord(<y>);
  P.HoleSize := MilsToCoord(<hole>);
  P.TopShape := eRounded;
  P.MidShape := eRounded;
  P.BotShape := eRounded;
  P.TopXSize := MilsToCoord(<size>);
  P.TopYSize := MilsToCoord(<size>);
  P.MidXSize := MilsToCoord(<size>);
  P.MidYSize := MilsToCoord(<size>);
  P.BotXSize := MilsToCoord(<size>);
  P.BotYSize := MilsToCoord(<size>);
  P.Plated := <plated>;
  if Net <> nil then P.Net := Net;
  Brd.AddPCBObject(P);
  Brd.DispatchMessage(Brd.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, P.I_ObjectAddress);
  PCBServer.PostProcess;
  ResultText := 'placed';
end;
end;
```

Move: every free pad whose centre lies in the box `<x1>`, `<y1>` to `<x2>`, `<y2>` (lower
left to upper right, the edges counted) moves by `<dx>`, `<dy>`. A box around one pad moves
that pad alone. The pads are collected first and moved after the iterator is destroyed: a
loop that moved a pad under its iterator met the same pad again, without end. Result:
`moved <count>`; `moved 0` when the box holds none.

```pascal
var
    Brd : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Pad;
    Pads : TInterfaceList;
    I : Integer;
begin
Client.ShowDocument(Client.GetDocumentByPath('<board>'));
Brd := PCBServer.GetPCBBoardByPath('<board>');
Pads := TInterfaceList.Create;
It := Brd.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePadObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
  if not P.InComponent then
    if (P.X >= Brd.XOrigin + MilsToCoord(<x1>)) and (P.X <= Brd.XOrigin + MilsToCoord(<x2>)) and
       (P.Y >= Brd.YOrigin + MilsToCoord(<y1>)) and (P.Y <= Brd.YOrigin + MilsToCoord(<y2>)) then
      Pads.Add(P);
  P := It.NextPCBObject;
end;
Brd.BoardIterator_Destroy(It);
PCBServer.PreProcess;
for I := 0 to Pads.Count - 1 do
begin
  P := Pads.Items[I];
  P.BeginModify;
  P.MoveByXY(MilsToCoord(<dx>), MilsToCoord(<dy>));
  P.EndModify;
end;
PCBServer.PostProcess;
ResultText := 'moved ' + IntToStr(Pads.Count);
Pads.Free;
end;
```

List: one line per free pad, `x|y|hole|size|plated|net` (`size` the top layer's X size, `net`
empty for none). An empty result: the board has no free pad. A mil is 10000 internal units:
the numbers are divided so, as `CoordToMils` gave 940.945 for 9409449 units.

```pascal
var
    Brd : IPCB_Board;
    It : IPCB_BoardIterator;
    P : IPCB_Pad;
    S, N : String;
begin
Brd := PCBServer.GetPCBBoardByPath('<board>');
S := '';
It := Brd.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePadObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
  if not P.InComponent then
  begin
    N := '';
    if P.Net <> nil then N := P.Net.Name;
    S := S + FmtNum((P.X - Brd.XOrigin) / 10000) + '|' + FmtNum((P.Y - Brd.YOrigin) / 10000) + '|' +
         FmtNum(P.HoleSize / 10000) + '|' + FmtNum(P.TopXSize / 10000) + '|' +
         BoolToStr(P.Plated, True) + '|' + N + #13#10;
  end;
  P := It.NextPCBObject;
end;
Brd.BoardIterator_Destroy(It);
ResultText := S;
end;
```

Proved by: `test_live_free_pads`, which runs the three as written here, on a copy of an
example board with a second board and a library open: a plated pad with a net, one without
and an unplated one, read back by script and by `get_layout(include_pads)`; all the free
pads moved by one call, each once, then one alone by a small box; no component's pad moved
or listed; no other open PCB document marked modified; and the pads read the same after a
save, close and reopen. Not shown: Undo, a pad that is not round, a slot or a square hole, a
pad on one layer, and solder mask or paste settings, which stay the pad's defaults.

## No proved script

A59 (sheet symbols, ports, harnesses), A63 (library parts copied, deleted, extracted), A64
(a footprint edited, except (d)), A65 (a symbol's colours, Comment, pins) and A69 (a) to
(c). `open_items.md` keeps the calls sessions named for each, and what is missing. A script written from those calls is not
proved: read its result back, from the saved file where it saves one.
