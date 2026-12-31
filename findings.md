# Findings

What sessions found using `altium-mcp`, this fork's server, written by them without being
asked, one dated entry per session at the end of this file. Those sessions mostly run in
other repos: by the owner's Git rule they write here and never commit. The paragraph that
tells them to is in the owner's global `CLAUDE.md`.

What an entry holds:

- a call that failed, or that reported success while the result was wrong (these matter
  most: the server's value is that its checks can be trusted);
- a workaround the session needed, and what it cost (calls, a document thrown away, an
  undo in Altium);
- a tool or option that was missing for the task at hand;
- a call pattern that wasted tokens (many calls for one thing, a large result read once);
- what the session learned about using the server on Altium Designer 25 that the next
  session should know.

Check [`open_items.md`](open_items.md) first: when a point bears on an item, name it
(`A3, met again`). A session with no findings writes no entry.

One entry: heading `**YYYY-MM-DD: <what was done, in general terms>**`, then a line naming
the release (the `bin\<v>-<stamp>` folder that `get_server_status` shows in `script_path`),
then numbered points. Each point names the tool, what happened against what was expected,
the workaround if any, and whether the server reported success.

**The problem only, never its source** (owner's rule; this fork is public). An entry does
not say where the problem was met:

- no repo, project or client name;
- no file, schematic, board, library or part number of the owner's, and no path;
- no report, section or session reference.

It describes the design in general terms ("a 4-layer board with a split ground plane",
"a schematic symbol with 120 pins on four sides"). It gives the tool calls and the numbers
that show the fault, and nothing that identifies the design. The same holds for the items
in `open_items.md` and `closed_items.md` and for an issue or PR sent upstream.

**Sorting.** A session in this repo sorts the entries into `open_items.md`, and adds a line
under each entry it sorted, naming where each point went by the entry's own numbers:
`Sorted into A6 (1, 3); A2 (2). Not filed (4): one-off.` Nothing here is decided until it
is an item there. An entry is not edited once its session has ended, and none is deleted.

---

**2026-11-12: scenario test of a release on a small 2-layer board (read, edit, silkscreen, footprint library, output job)**

Release `bin\0.7.0-20261112-101037` (build line `0.7.0-ad25-20261112-101037 fb7cb6d`).

1. `get_server_status` (A1, held): returns `version` 0.7.0 and `build` equal to the line in
   the release folder's `BUILD.txt`; `script_path` in the same folder.
2. `get_pcb_layer_stackup` reports success with a wrong stackup. On a 2-layer board with a
   60 mil FR-4 core and 0.4 mil solder mask on each side, it returns `total_layers` 2,
   `total_thickness_mils` 2.8 (the two 1.4 mil coppers only), and `dielectric_type`
   "No Dielectric", height 0, for both copper layers. The core and both masks are missing.
   A script walking `Board.LayerStack_V7` with `First/Next(eLayerClass_Dielectric)` lists all
   three (core h=60 mil, er=4.8, FR-4; masks h=0.4 mil, er=3.5).
3. `get_unrouted_connections` reports success with `connection_count` 0 for a net that is
   open. After `delete_pcb_objects` removed the only track between two pads of a 3-pad net,
   Altium's batch DRC (`run_drc`) reported one Un-Routed Net violation for that net, while
   `get_unrouted_connections(nets=[that net])` returned 0, four times, also after saving,
   closing and reopening the board. A script doing what the tool does (`Board.AnalyzeNet`,
   then a board iterator on `eConnectionObject`, all layers) finds 0 connection objects on
   that board; every net has `ConnectsVisible` true and the connection layer is displayed.
   The board was shown in 3D view throughout; whether that matters was not checked. Not
   seen on a board that had an open connection from the start: both boards tried were fully
   routed. Workaround: `run_drc(nets=[...])`, which gives the open connection with its ends.
4. `get_unrouted_connections` leaves the board marked modified: on a freshly opened board,
   `get_project_info` gave state "open" before the call and "modified" after it, with the
   per-layer primitive counts of `get_board_summary` unchanged. A read call then makes Altium
   ask to save on close, and fails the "nothing unsaved" check that `get_project_info` is
   meant for. Likely the `AnalyzeNet` pass.
5. Read calls write into the project folder: `run_drc` writes `Design Rule Check - <board>.drc`
   and `.html` beside the board or in `Project Outputs for <project>` (documented, but no
   option to send the report elsewhere), and compiling (`get_erc_violations`,
   `get_project_components`) leaves a `<project>.PrjPcbStructure`. On a reference project that
   must stay untouched they had to be deleted by hand afterwards.
6. Wasteful: `get_layout(designators=[two small chip parts], include_touching=true)` returned
   8.6k characters, most of it the full outlines of two board-wide ground pours that only
   reach into the area. `get_pcb_rules` is 9.3k characters for 38 rules (each rule's scope
   repeated in `descriptor` and in `filter1`/`filter2`).
7. Missing tool: no way to make a PcbLib from a board. `RunProcess('PCB:MakeLibrary')` and
   `Client.SendMessage('PCB:MakeLibrary', ...)` from `run_altium_script` returned success and
   did nothing (no document, no dialog); it was done by hand through the menu.

Sorted into A1 (1); A2 (2); A3 (3); A4 (4); A5 (5); A6, A7 (6); A8 (7).

**2026-11-12: fixing three read tools, with live tests on new boards and copies of Altium's examples**

A checkout of `ad25` driven from its live tests (`ALTIUM_LIVE=1`), not a release.

1. A3, met again, on a copy of a small example board Altium installs, freshly opened
   (the view not checked): every free track, arc and via of a 2-pad signal net removed by a script,
   then `get_unrouted_connections(nets=[it])` with the nets analyzed returned
   `connection_count` 0 and success, while `run_drc(nets=[it])` gave the one Un-Routed Net
   between its two pads. A board iterator on `eConnectionObject` found none on the whole
   board, before and after `AnalyzeNet`. On a 16-layer example board the same iterator
   found 564 after one net was analyzed.
2. `run_altium_script` refused a script before running it, "'Net' is not declared", for a
   leading `var Board : IPCB_Board; Net : IPCB_Net; i : Integer;` on one line: the check
   reads only the first declaration of a line. One declaration per line passed.
3. A new PCB document saved by script with `IServerDocument.DoSafeChangeFileNameAndSave(path,
   'PCB')` returned True and wrote no file; `DoFileSave('PCB')` after it also returned True
   and wrote nothing. `DoFileSave('')` on a board opened from a file did write it.
4. A net a script creates (`PCBObjectFactory(eNetObject, ...)`, `AddPCBObject`, pads and
   tracks given it) holds until the board is saved: after save, close and reopen the pads
   and tracks have no net, and the net is gone. A test that needs a net uses one the board
   already has.
5. Three opens of a 16-layer example board in one Altium run brought Altium to 3.7 GB
   (7 GB machine), and the server refused every further call until Altium was restarted
   (its memory guard, as designed).

Sorted into A3 (1); A9 (2). Not filed (3, 4, 5): lessons for live tests, in the
paragraph on live tests at the top of `open_items.md`.

**2026-11-12: scenario test of a release fixing four read tools, on a small 2-layer board (read, edit, short checks of silkscreen, footprint library, output job)**

Release `bin\0.7.0-20261112-120520` (build line `0.7.0-ad25-20261112-120520 31e7047`).

1. `get_pcb_layer_stackup` (A2, held): the stack top to bottom, mask 0.4 / copper 1.4 /
   core 60 (FR-4, er 4.8) / copper 1.4 / mask 0.4, `total_thickness_mils` 63.6,
   `dielectric_layers` 3. Matches a `LayerStack_V7` walk; the core's type is unset there
   (0), so "Dielectric" is right.
2. `get_pcb_rules` (A7, held): 38 rules, the scope once in `filter1`/`filter2`, `filter2`
   only on binary rules, `constraint` without the scope. The reply went from 9.3k to 8.5k
   characters (about 9 % less, some 220 per rule): what is left is mostly the key names and
   the indentation repeated on every rule, not the scope.
3. `get_unrouted_connections` (A4, held): on a freshly opened board `analyzed` false and
   the board still "open" in `get_project_info` after the call; on a board with unsaved
   changes `analyzed` true.
4. `get_layout(designators=[two small chip parts], include_touching=true)` (A6, held):
   5.0k characters, was 8.6k; the two board-wide ground pours come as `beyond_area`
   entries (net, layer, bbox, vertex count), the tracks and vias as before.
5. `run_drc` leaves the board marked modified. On a freshly reopened board, after
   `get_board_summary`, `get_pcb_layer_stackup` and `get_all_nets` the state was still
   "open"; after one `run_drc` it was "modified". It happened on a call that reported
   `ran` false too (point 6), so it is something the tool does before Altium's check runs.
   Same effect as A4: a read makes Altium ask to save on close and fails the "nothing
   unsaved" check. Whether Altium's own DRC from the menu also marks the board was not
   checked. Workaround: close the board with its modified flag cleared.
6. `run_drc` returned `success` false, `ran` false, "the Design Rule Checker dialog never
   appeared", on the first DRC after the board was closed unsaved and reopened by script;
   the same call repeated at once ran normally. Reported as a failure, as it should be, but
   the reply still carried `report` with its per-rule counts and `violation_count` 4: that
   report was the file a previous run had left, not marked as stale, and it looks like a
   result. Workaround: call again.
7. A3, met again, without `AnalyzeNet`: a board saved with one connection open (DRC gave
   1 Un-Routed Net before the save), closed and reopened, then
   `get_unrouted_connections(nets=[it])` returned `analyzed` false and `connection_count` 0,
   and a board iterator on `eConnectionObject` found none on the whole board. Before the
   save, on the modified board, `analyzed` true also gave 0. The board was in 3D view
   throughout (2D not tried). So the ratsnest built at open lacks the connection objects
   too, not only the analyzed one.

Sorted into A2 (1); A7 (2); A4 (3); A6 (4); A17 (5); A18 (6); A3 (7).

**2026-11-14: fixing `run_drc` (A17, A18), with live tests on copies of Altium's examples**

A checkout of `ad25` driven from its live tests (`ALTIUM_LIVE=1`), not a release.

1. After `run_drc`, a `run_altium_script` that takes the board from
   `PCBServer.GetCurrentPCBBoard` fails, "Undeclared identifier: BoardIterator_Create" (a
   call on nil): the report Altium opens is the focused document then.
   `PCBServer.GetPCBBoardByPath(<board>)` works.
2. A18, the variant that was reproduced: of sixteen checks of a small example board, one
   (the first after a save, close and reopen) came back `ran` false, "could not be started
   and was closed", with a report written by that very check. The "never appeared" message
   of the scenario test's entry was not seen.

Sorted into A18 (2). Not filed (1): a lesson for scripts after `run_drc`, in the paragraph
on live tests at the top of `open_items.md`.

**2026-11-14: scenario test of a release fixing `run_drc` (A17, A18), on a small 2-layer board (read, edit, short checks of project, silkscreen, footprint library, output job)**

Release `bin\0.7.0-20261114-145312` (build line `0.7.0-ad25-20261114-145312 1abba5f`).

1. `run_drc` (A17, held): on a freshly opened board with no unsaved change, after
   `get_board_summary`, `get_pcb_layer_stackup` and `get_all_nets`, one full `run_drc`
   gave `ran` true, 4 violations (the baseline), `board_modified` false; the board stayed
   "open" in `get_project_info`, Altium's own document flag read 0 by script, and a board
   iterator still found the 4 violation objects. On the same board with unsaved changes
   (5 tracks deleted) `board_modified` true, and true again after a route was added, as
   the tool says. After a save, close and reopen, `board_modified` false again.
2. `run_drc` (A18, held as far as met): three times the board was closed unsaved and
   reopened by script, and the first `run_drc` after it gave `ran` true each time, with
   the report rewritten by that call (file times after the call's start; the third time
   the old report was deleted first and the call wrote a new one). The `ran` false path
   was not met, so "no `report` when the check did not run" was not seen live.
3. New, near A17: the first `run_drc` after a project is opened leaves the **project
   file** (`.PrjPcb`) marked modified, while the board is not. Saved, the project file's
   diff is a new `[GeneratedDocument1]` section naming the DRC report's `.html` in the
   project's output folder, plus two existing sections moved. Clearing the project's
   flag and running `run_drc` again did not mark it again (the entry is there already),
   also after the output folder was deleted; a fresh open of the project marked it again
   on its first `run_drc`. `get_project_info` does not show it: `modified_document_count`
   0 and no entry for the project file, so the "nothing unsaved" check reads clean while
   closing the project would ask to save it. Workaround: close the project with its flag
   cleared (`SetModified(False)` on the `.PrjPcb` document). Expected: either the tool
   leaves the project as it found it, as it does the board, or `get_project_info` reports
   the project file's own state.
4. Wasteful, small: `run_drc(rules=[one kind])` whose filter matched 0 still returned the
   whole per-rule report, 14 rules, about 2.1k characters each call; nine `run_drc` calls
   were 26k of the session's 47k characters. A filter could narrow the report to the
   rules asked for, or the report to the rules with violations.
5. Lesson for scripts that open a project: `Client.OpenDocument('PrjPcb', <path>)` then
   opening its board put the board under "Free Documents" (`get_project_info` named Free
   Documents); `GetWorkspace.DM_OpenProject(<path>, True)` before opening the board
   works. After `run_drc`, `Client.GetDocumentByPath(<report .html path>)` returns nil
   (the report is open under a `file:///` name), so a script cannot close it that way.

Sorted into A17 (1); A18 (2); A19 (3); A20 (4). Not filed (5): a lesson for scripts that
open a project, in the paragraph on live tests at the top of `open_items.md`.

**2026-11-14: scenario test of a release fixing `run_drc` and `get_project_info` (A19, A20, A5), on a small 2-layer board (read, edit, short checks of project, silkscreen, footprint library, output job)**

Release `bin\0.7.0-20261114-163431` (build line `0.7.0-ad25-20261114-163431 d7e5c32`).

1. A19, held: on a project freshly opened with `DM_OpenProject` and its board, the first
   full `run_drc` gave `project` and `project_modified` false, `board_modified` false, and
   the `.PrjPcb` document's own flag read 0 by script; so did the filtered checks after it.
   With the project file marked modified by script beforehand, `get_project_info` gave
   `project_modified` true and `modified_document_count` 1, and `run_drc` left it modified
   (`project_modified` true). Saved, the project file gained the `[GeneratedDocument1]`
   entry naming the report's `.html` (deleted by then) and the two sections moved, as the
   item says; closed and reopened, a full `run_drc` brought up no dialog and left project
   and board unmodified.
2. A20, held: `rules=["Un-Routed Net"]` gave one report entry and `rules_omitted` 13, the
   totals (4 violations) the whole check's; `rules=["Clearance"]` the electrical clearance
   entry only, not Hole To Hole Clearance; a rule's own name (the solder mask sliver rule,
   4 violations) kept its kind's entry. A filtered call was 0.66–0.89k characters against
   2.1k before; a full call is still 5.8k (4 violations listed).
3. A5, held: after a full and three filtered `run_drc` on a project folder holding only
   the project's documents, the listing (names, sizes, times) was the same as before,
   `report.deleted` true and no `path`. `keep_report=true` kept both files and named the
   `.drc`; the next check without it gave `restored` true and the earlier report's bytes
   (hash) and times were unchanged. A board with unsaved changes (5 tracks deleted) gave
   `board_modified` true, the report narrowed and 1 unrouted connection, and still deleted
   and restored. The `.PrjPcbStructure` appeared when the project was closed, as the
   usage line says, and was deleted by hand.
4. Small, not a fault in what is checked: the folder's **own** modification time changes
   each check (the output folder is made and removed inside it), so a listing that
   includes `.` differs while every file in it is the same. Worth one line in the tool's
   description or the item, so a caller comparing folders by time is not misled.

Sorted into A19 (1); A20 (2); A5 (3, 4), all three Closed.

**2026-11-14: scenario test of a release fixing `get_unrouted_connections`, the script checker and `run_drc`'s repour message (A3, A9, A21), on a small 2-layer board (read, edit on a copy)**

Release `bin\0.7.0-20261114-180059` (build line `0.7.0-ad25-20261114-180059 bb0eeee`).

1. A3, held: on a copy of the board, the 5 tracks between two pads of a 3-pad net deleted
   with `delete_pcb_objects`, `get_unrouted_connections(nets=[it])` gave
   `connection_count` 1, its ends those of the one Un-Routed Net violation `run_drc(nets=[it])`
   gave (a track end to a pad, 34.67 mil). After save, close and reopen by script the same
   call gave the same 1, and `get_project_info` kept the board "open" (A4 still held).
   A whole-board call on the original gave 0, as the board is fully routed. `route_track`
   over the gap brought the whole board's count to 0. A second net, a bottom track between
   two vias deleted, gave its 1 connection (via to via, 240 mil), as DRC did. `analyzed` is
   gone from the result, as the item says.
2. A9, held: a script beginning `var WS : IDispatch; Prj : IDispatch; Doc : IDispatch; i, n : Integer;`
   on one line ran, all five names used. A leading line `var A : Integer; Bx, Cx : Integer; // E : Integer;`
   with `E` assigned in the body was refused before Altium was called, "'E' is not
   declared", so the comment is not read as a declaration and an undeclared name is still
   caught.
3. A21, held: the one bottom-layer track of a signal net under a board-wide bottom ground
   pour deleted, `run_drc(rules=["Un-Routed Net", "Modified Polygon"])` returned within
   seconds with `ran` true, `repour_prompt` true and the `repour_note`; Un-Routed Net 1
   and Modified Polygon 1 ("Polygon Not Repour After Edit"). The pour was unchanged (its
   region's hole count and outline points read by script the same before and after), no
   message was left up (the next script ran at once), `board_modified` true (the deletion
   unsaved), `project_modified` false. A full check after gave the same prompt and 7 in
   all: the 4 known, Un-Routed 1, Modified Polygon 1 and Net Antennae 1. On the unchanged
   board a full `run_drc` gave no `repour_prompt` field, as the item says.
4. Small, not wrong: with `nets` only, `get_unrouted_connections` gives `from_pad` and
   `to_pad` null even where an end is a pad's centre; the same connection read with
   `designators` names both ends, the track-end side by the pad that track leaves from. As
   the description says (pads are named with `designators`), but a caller reading by net
   cannot tell the pad without a second call. Naming a pad whenever an end lies on one, or
   a line in the description, would settle it.

The deleted copper and the test copy were closed unsaved (the copy saved once, with its net
routed again). `.PrjPcbStructure` appeared on closing each project, as the A5 usage line
says, and was deleted. 30 calls, 0 errors, 24k characters (9 `run_altium_script` for
opening, closing and checks; 4 `run_drc` 8.4k).

Sorted into A3 (1); A9 (2); A21 (3), all three Closed; A23, new (4).

**2026-11-14: scenario test of a release adding project and board-shape tools and a symbol's footprint (A10, A16), on a new project and library made for it, with short checks on a small 2-layer board**

Release `bin\0.7.0-20261114-210622` (build line `0.7.0-ad25-20261114-210622 b4da4cc`).

1. A10, held for the most part: `create_project` made its folder and a 29 kB project with
   no documents (`project_modified` false); a second call was refused ("not overwritten").
   With another project in focus (its board in front), `add_project_document(create=True)`
   of a new sheet gave `detached_from` that project, which kept its documents and stayed
   unmodified (flag read by script 0, its file byte-equal); a new board was not taken by
   it. A library in a sibling folder was added and saved relative (`..\<folder>\<lib>`); the
   same add again gave `already_in_project` true, `project_saved` false and a byte-equal
   project file; a missing document and an existing file with `create` were refused, the
   files byte-equal. `set_board_shape` refused a symmetric bow-tie ("encloses no area"), an
   asymmetric crossing outline ("crosses itself"), an arc with unequal radii (both radii
   given) and an empty mechanical layer, each leaving the board as it was. A rounded
   rectangle drawn out of order on Mechanical 1 (4 tracks, 4 arcs) plus a stray line became
   an 8-vertex shape, the stray line listed in `not_closed` with its ends; with one edge
   removed the call was refused, both gaps' ends given. Read back through Altium
   (`AreaSize`, `PointInPolygon`) on a reopened board: right (592.27 mm², corner out, middle
   in; a rounded 50 × 40 mm shape 1994.63 mm²).
2. Wrong, reported success: `set_board_shape` on a board just made by
   `add_project_document(create=True)` (origin at absolute 0, 0) returned the outline and
   box asked, `get_board_summary` agreed and the board was drawn right, but Altium's region
   of the outline was not: a 50 × 40 mm shape with one 5 mm rounded corner gave `AreaSize`
   1486.6 mm² (expected 1994.6), `PointInPolygon` false at (1, 1) and (25, 20) mm and true
   at (60, 20) mm, outside the board; a following plain 50 × 40 mm rectangle at
   (10, 10) mm gave 2200 mm² and (5, 5) mm inside. `Board.UpdateBoardOutline` called again
   from a script changed nothing. After save, close and reopen: 2000 mm², the points
   right, and later calls on that board right. Anything that reads the board's region in
   the same session (a pour, a DRC check against the outline, a placement test) may see a
   wrong shape. Workaround: save, close and reopen a new board before use. The live test
   checked `PointInPolygon` on a copied board, not on a new one. Bears on A10.
3. Wrong flag: `build_schematic(project_path, sheet_path)` with another project in focus
   took its sheet back from that project (`project.detached_from` names it) but left that
   project's file flag set: 0 before, modified after, twice in a row (its file not
   written). `add_project_document(create=True)` in the same state puts the flag back. The
   top-level `detached_from` of the same result is `""` while the nested one names the
   project. Bears on A10 ("a call must not change a project it was not given").
4. A16, held: a batch of three symbols, two with `FOOTPRINT` records (one model linked by
   name, its name with spaces), returned per symbol what the saved library holds when read
   apart from the server (`MODELDATAFILE0`, `ISCURRENT`); the symbol with none had no
   `footprints` entry. Specs with two `1`, a `.SchLib` as library and a relative library
   were refused, "nothing was made", and no symbol of theirs is in the saved file.
   `EDITSYMBOL` with `1` moved the mark and gave the by-name model its library; a `0` on
   the current footprint plus a new record left the new one current. `create_schematic_symbol`
   stored two footprints with the asked mark, and refused a name given twice. Parts placed
   by `build_schematic` without `footprint` carried the library's models and marks.
5. Wrong, reported success: `build_schematic` with `footprint` on a part whose library
   symbol already has a current footprint adds the named model (by name, no library) as
   current and leaves the library's current one as it is: the placed part holds two
   current PCB footprints (`IsCurrent` 1 on both through the API, `ISCURRENT=T` twice in the
   saved sheet). Rare before A16, as the server's own symbols had no footprint; now the
   common case. Expected: the footprint given becomes the only current one (the mark moved
   when the symbol already has a model of that name). Bears on A16.
6. Small: `build_schematic`'s `sheet` gives the unsaved name (`Sheet1.SchDoc`) while
   `sheet_path` gives the file it was saved as.
7. Missing, small: an empty `.SchLib` (or `.PcbLib`) cannot be made by a tool;
   `create_symbols_batch`'s `LIBRARY` needs an existing file and `add_project_document`'s
   `create` makes sheets and boards only. Done by script in three statements
   (`CreateNewDocumentFromDocumentKind('SCHLIB')`, `DoSafeChangeFileNameAndSave`, then
   `SetModified(True)` and `DoFileSave('')`); the new library went into the project in
   focus, as A10's probe found for a sheet, and that project had to be closed unsaved.

Short checks: `get_server_status` (version and build as the release), `get_project_info`
(4 documents, `project_modified` false) and `get_board_summary` (as the baseline) on the
small board; `get_layout` of an area on a copy gave the 5 tracks expected (the shared
`LayoutSegment`). The copies were closed with their flags cleared; the reference project's
`.PrjPcbStructure` appeared on closing and was deleted. 58 calls, 0 errors, 33k characters
(25 `run_altium_script` for opening, closing, a library made and checks through the API).

Sorted into A10 (1), Closed; A25, new (2); A26, new (3, 6); A16 (4), Closed; A27, new
(5); A28, new (7).

**2026-11-14: scenario test of a release keeping the foreground and answering Altium's messages (A22, A24), with short checks on a small 2-layer board**

Release `bin\0.7.0-20261114-225815` (build line `0.7.0-ad25-20261114-225815 62aa16d`).
A window of another process (a small Tk window) was put in front, and every foreground change
logged by a WinEvent hook plus a poll of `GetForegroundWindow` every 20 ms. Messages were put
up by `run_altium_script` (`MessageDlg`), as a message inside a bridge command cannot be
raised from the user's side; so the bridge's watch was met only with a message already open
when the call began.

1. A22, held for ordinary calls: `get_project_info`, `get_board_summary`,
   `run_drc(rules=[…])` (its Design Rule Checker dialog included), `get_layout`,
   `check_silkscreen`, and `run_altium_script` opening a project: Altium in front 5 to 31 ms
   per call, the foreground back on the other window after each, the server log saying
   "gave the foreground back from Altium N time(s)". `get_screenshot`: 1.15 s, as its
   description says.
2. A22, the guard is off when no window is in front at the start. `ForegroundGuard` keeps
   nothing when `GetForegroundWindow` is 0, so for that whole call Altium is not sent back:
   here it took the foreground in the middle of a `run_altium_script` (its recovery's
   `-REditScript:Stop`) and kept it 4 minutes, until it was taken back by hand; every call
   after it found Altium in front and left it there, by design. The 0 came from the server's
   own path: each probe launch of `run_altium_script`'s recovery, refused by a busy Altium,
   raised an "Information" box ("There is another instance of running, but it is busy at the
   moment…"); the guard gave the foreground back, then the box was closed and the
   foreground fell to no window, for 15 s, 15 s and 31 s. So after a call that met a message,
   the user's window no longer has the keyboard either. A guess at a fix: keep the last
   window that was not Altium's (from the previous call) when the start reads 0, and give
   it back once more after a box is closed.
3. A22, partly: a `run_altium_script` that closes one project and opens another
   (`DM_OpenProject`, `Client.OpenDocument`, `Client.ShowDocument`) left Altium in front
   about 3.4 s in all, 2.75 s of it with no foreground event at all (only the poll saw
   Altium there); the guard reacts to events only. The same opening without closing a project
   first: 7 ms.
4. A24, held: with a Yes/No message open in Altium, `get_board_summary` and `run_drc` were
   refused within a second, "Not run: '…' would wait behind a message Altium is showing that
   waits for an answer: 'Confirm' (#32770, buttons: Yes, No); its text cannot be read from
   outside Altium, see the picture …"; the picture shows the text. Small: each refusal wrote
   a new picture of the same window, and the `altium_messages` list does not reach these
   tools' replies (the error text only).
5. A24 does not reach `run_altium_script`, which answers messages its own way, against
   A24's rule for messages with choices. (a) A script's own `MessageDlg` with Yes and No is
   closed after 6 s with `WM_CLOSE`: the script gets 2 (Cancel, not one of its buttons) and
   the call reports `success` true; only `dialogs_dismissed` 1 and a picture say so.
   (b) A call made while such a message is open (left by an earlier call) is launched
   anyway, and closes that message after 6 s, answering it Cancel: the earlier script then
   ran on to its end with that answer. The call itself said "no result after 20 s … Altium
   never started the script: a script of ours was stuck and has been stopped", `recovered`
   true. Expected, as for the bridge: not run, the message named. Bears on A24, A29.
6. Wrong diagnosis: `run_altium_script` with a timeout shorter than a message's wait (4 s, the
   script waiting on its `MessageDlg`) returned after about 55 s "no result after 4 s", "The
   debugger has been stopped, so it is no longer running", `executor_wedged` true,
   `recovered` false (3 attempts); the message was not named. The script had not stopped: it
   went on to its end when its message was closed 78 s later.
7. A24 not met: an OK-only message open before a bridge call, a script waiting on it. The
   check before the launch lets an OK-only message through (it leaves it to the watch),
   Altium refuses the launch as busy (a new modal "Information" `TMessageForm` over the
   message), and the watch never runs, as it starts only once the command has started.
   `get_board_summary` ended after 46 s with "Altium did not start the command (not
   executed). A script of ours was stuck in Altium's debugger and stopping it did not free
   Altium…": the message neither pressed nor named, two boxes left open. A click posted to
   the message did nothing while the busy box was over it; the busy box first, then the
   message, closed both, and the waiting script ended ("answered 1"). A guess at a fix:
   before the launch, press a lone OK (topmost first) or refuse naming it, as for a message
   with choices. Bears on A24.

Short checks, as the baseline: `get_server_status` (version and build as the release),
`get_project_info` (4 documents, `project_modified` false), `get_board_summary`,
`run_drc(rules=["Un-Routed Net"])` (`ran` true, 4 in all, 13 rules omitted, report deleted),
on a copy `get_layout` of an area (5 tracks) and `check_silkscreen` (0 to fix, 3 checked),
`get_outjob_settings` (2 containers, 1 output). The reference project's `.PrjPcbStructure`
appeared on closing and was deleted. 22 calls, 0 errors, 15k characters (8
`run_altium_script`: opening, closing, the messages).

Sorted into A22 (1), Closed; A31, new (2, 3); A24 (4), Closed, its small point into A29;
A32, new (5, 6); A33, new (7).

**2026-11-15: scenario test of a release serving calls from a resident bridge and answering Altium's messages (A30, A29), with the read and edit scenarios on a small 2-layer board**

Release `bin\0.7.0-20261115-114630` (build line `0.7.0-ad25-20261115-114630 f1b1559`), Altium
just started (it reopened the last project by itself). A window of another process in front,
every foreground change logged by a WinEvent hook plus a 20 ms poll, as in the A22 test. The
read and edit scenarios (move a part, placement check, delete and route a track, DRC, a via,
silkscreen check) ran on a copy of the project; the copy was closed unsaved.

1. A30, held. The first call started the resident ("none of this build is running", taken in
   2.92 s), and every bridge request after it, 26 of them (24 tool calls), was taken by it in 0.015 to 0.14 s,
   no launch (`get_server_status`: `last_call.mode` `resident`, one form `this_build`
   `alive`). Results the same as before on every tool used: project and board summary, layout
   of an area, `run_drc` filtered by rule and by net (`ran` true, the counts as before,
   report deleted, project left unmodified), component data, `move_components` there and
   back, `check_placement` (4 overlaps, then 1 clearance), `delete_pcb_objects` (dry run and
   real), `get_unrouted_connections` (1 connection = the DRC's), `route_track`, `place_vias`,
   `check_silkscreen`. The form is off-screen with `WS_EX_TOOLWINDOW` and without
   `WS_EX_APPWINDOW`. It outlived a `run_altium_script` recovery (3 attempts, two
   `-REditScript:Stop`) and a message answered by hand, and served the next call. The focused
   design project is the one the tools report, not the resident's script project (which shows
   in Altium's Projects panel).
2. A30, partly: Altium still came in front during calls the resident served, each time given
   back by A22's guard. (a) The start: the main window about 1.5 s, seen by the poll only (no
   foreground event, A31), then the resident form itself took the foreground once (5 ms).
   (b) The first `get_board_summary` after the start: the main window 25 ms; the same call
   again: never. Guess: the board is shown (brought to view) the first time a tool uses it.
   (c) Each `run_drc`: the Design Rule Checker dialog, then the main window, 24 ms each, as the
   tool says. (d) After `answer_altium_message` pressed a button: the resident form, then the
   main window, about 10 ms (closing the modal hands activation to the next window of
   Altium's, the form first). Small next to the 2 s per call before; (a) and (d) are new with
   the form.
3. `run_altium_script` is not served by the resident: each call is still a launch. A script
   that closes one project and opens another kept Altium in front 2.9 s, the closing script
   1.6 s, both with no foreground event (poll only): A31 met again, and A30's gain does not
   reach this tool. Not said in A30 whether that is meant; the tool's description still says
   `RunScriptFile`.
4. A32 met again, unchanged: `run_altium_script` with a `MessageDlg` (Yes/No) and
   `timeout_seconds=4` returned after about 55 s "no result after 4 s", "The debugger has been
   stopped, so it is no longer running", `executor_wedged` true, `recovered` false (3
   attempts), the message not named; its probes raised six "Information" (busy) boxes, and
   the guard gave the foreground back 20 times in the call. The message stayed open.
5. A29, held. `answer_altium_message()` listed the open message: title "Confirm", class
   `#32770`, buttons Yes and No, a picture showing its text (the picture cuts the buttons at
   the bottom; `text` empty, as it cannot be read). With the message open, `get_board_summary`
   was refused in 0.3 s, no request written, naming the message, its picture and
   `answer_altium_message`; the refusal reused the listing's picture (one picture per window,
   A29's small point held). `button="Cancel"`: "'Confirm' has no button 'Cancel': its buttons
   are Yes, No. Nothing was pressed." (`success` false, the message still open).
   `button="No"`: `success` true, the window gone, the next `get_board_summary` taken by the
   resident in 0.031 s with the guarded window still in front.
6. Small, A29 with A32: answering the message a `run_altium_script` of this server left open
   gave `outcome` "no_command_waiting" with the note "No call of this server was waiting on it
   (it may be a script of the user's own, another session's command, or one from before this
   server started)". It was this server's script, whose call had already ended with "no
   result"; the script's own answer (its `ResultText`) is read by no one. The note could say
   so when the window belongs to a sandbox run of this server.

41 calls, 0 errors, 35k characters (3 `run_altium_script`: opening, closing, the message; 11
`get_server_status`). The reference project's `.PrjPcbStructure` appeared again on closing and
was deleted (A5's usage).

Sorted into A30 (1), Closed; A34, new (2 (b) and (d), 3 as (d), 5's picture as (c)); A31
(2 (a), 3), met again; A32 (4, 6), met again; A29 (5), Closed. 2 (c), the DRC dialog, is
as the tool says.

**2026-11-15: scenario test of a release adding stack, rule-kind, rule-preset and output-job tools (A35, A13, A14, A12), on a copy of a small 2-layer board, with short checks**

Release `bin\0.7.0-20261115-143551` (build line `0.7.0-ad25-20261115-143551 cc1015d`). The
stack, rule and output steps ran on a copy of the project, closed unsaved at the end (the
stack and rules after a save and reopen in between). The session's server was restarted
once midway (the client reconnected); same release, same resident.

1. A35, held. Before the first call a resident of tag `9f6d405bbefc` was already alive (left by
   the fork's live tests from the checkout); the release's `get_server_status` gave the same
   tag, `this_build` true, and its first call was taken by it (`mode` resident, "alive", 0.078
   s): no start, no launch. Offline, `Resident.prepare` on the checkout, on the release copy
   and on a copy of the release with every `.pas`/`.dfm`/`.PrjScr` turned to LF gave the same
   tag, `9f6d405bbefc`, all three. A second resident project of another tag (`adc685c40861`,
   no live form) was still listed in Altium's Projects panel, from an earlier build.
2. A13, held. `set_pcb_layer_stackup` with the read passed back: `changed` 0,
   `board_modified` false. Preset `4_layer_1.6mm_7628`: Mid-Layer 1 and 2 added, the stack
   read back equal (63.79 mil with masks), `differences` []; a track routed on Mid Layer 1;
   after a save and reopen, Altium's own stack lists 4 signal layers and the track is there.
   Preset `2_layer_1.6mm` then refused with `layers_in_use` (Mid Layer 1, 1 object), nothing
   changed; the track deleted, both inner layers removed, read back equal. Refused before
   Altium: a 1600 mil dielectric ("outside (0, 250.0] mil"), a `|` in a layer name, two
   dielectrics between two copper layers.
3. Small, A13: the dry run of the 4-layer preset on the 2-layer board listed in
   `would_change` only the two outer coppers' thickness (1.4 → 1.378); the call then reported
   `changed` 15. The existing core between the outer layers became the top prepreg (type,
   material, height 60 → 7.874 mil, constant 4.8 → 4.4), and the new layers' values were set:
   neither is in the dry run, which therefore understates what the call does to the
   existing dielectric.
4. A14, held for the values. All eleven new kinds made with values read back equal to those
   sent (`differential_pair` with uncoupled length, `routing_layers`, `length`,
   `matched_length`, `plane_connect`, `component_clearance` at priority 2, `silk_to_silk`,
   `silk_to_solder_mask`, `hole_to_hole` at the lowest priority, `annular_ring`,
   `solder_mask_sliver`), and in the saved file after a reopen (58 rules, the priorities as
   set). Refused: priority 99 ("out of range: 1 (the highest) to 2"), a routing layer the
   board does not have ("Its signal layers: Top Layer,Bottom Layer"), min gap above max gap.
   `create_pcb_rules_preset("jlcpcb_2layer_1oz")`: dry run without width (width in
   `skipped`, 10 `not_set` with why), then with a width: 9 rules, each read back equal, the
   priorities as the plan said (above the board's catch-all of its kind, or above a rule of
   the same scope); a second call refused by name.
5. **A14, failed in a way the read cannot show: a priority set by the tools is not what the
   batch DRC uses until the board is reopened.** A via-scoped annular ring rule of 5 mil
   (`IsVia`) was made first; the preset then put its 1.97 mil via ring rule (same scope) at
   priority 1, the 5 mil rule at 2 (`get_pcb_rules`, a board iterator's `Priority`, and
   `FindDominantRuleForObject` for every via all agree: the preset's rule dominates all 17
   vias). `run_drc` in the same session nevertheless reported 14 violations of the 5 mil rule
   ("Minimum Annular Ring: (4mil < 5mil)", every 20/12 mil via), `success` true. Saved, closed,
   reopened: the same check, 0. Then, on the reopened board, a 6 mil rule of the same scope
   made at priority 4 (the lowest; `create_pcb_rule` read back 4): `run_drc` reported 17
   violations of it, all vias, the report listing it first. So the add at 1 and the
   remove-and-add-again moves give the property the right order, but the DRC in that session
   checks by the order the rules were added (the last added winning), and a preset or a
   low-priority rule changes what the DRC reports until the board is reopened. Workaround:
   save, close and reopen before `run_drc`. A check after the moves that the DRC agrees (or
   whatever Altium call refreshes its rule order) would be needed for `priority` to hold.
6. A12, held. `write_outjob(preset="fab_jlcpcb")` on a new file, `add_project_document`, then
   `run_output_jobs(["JLCPCB Outputs"])`: the folder holds nine Gerbers (`%FSLAX44Y44*%`
   `%MOMM*%`, `.GM` outline), the plated drill file (`;FILE_FORMAT=2:5`, `INCH`; the board has
   no non-plated hole, so no `-NonPlated` file), the BOM CSV with Comment, Designator,
   Footprint, LCSC Part # (12 rows, part number empty) and the pick and place in mm.
   `make_assembly_files`: BOM 12 rows, CPL 16, all 16 named in `missing_part_number` with a
   warning, a flat zip of the nine Gerbers and the drill file, Altium's reports in
   `not_zipped`. The OutJob then edited (Gerber inch 2:5, pick and place mil, another folder)
   and opened in Altium: the run gave `outjob_reloaded` true and `%FSLAX25Y25*%` `%MOIN*%`,
   Center-X in mil; the offline step on the mil file gave the same Mid X/Y as from the mm file
   (difference 0.0000 mm), a two-row rotation table applied (an exact name +90 on Top, a
   `RESC*` pattern +180 on both: 3 parts turned), and `part_number_parameter="Comment"` filled
   the part number. Refused: a preset over the existing file without `overwrite`, a part
   number column the BOM lacks (naming the columns it has).
7. Wasteful, A12 and A13: every `write_outjob` returns the whole read of the file, about 10k
   characters, 7k of them the Gerber's 55 plotted layers listed one by one (all 30 mid layers
   and 16 planes, as the preset plots every copper layer); an edit of two settings returned
   the same 10k. `set_pcb_layer_stackup` returns `requested` and `stack` both (3 to 5k for a
   2- or 4-layer board). A summary (`plotted_layers`: "every copper layer" plus the others by
   name; the stack only when it differs) would do for a check.
8. Met at the start, source unknown: Altium had the reference project focused with
   `project_modified` true and a fifth document, `Sheet1.SchDoc` (no path, not open, not on
   disk); the project file on disk was unchanged. A new schematic taken into the focused
   project by an earlier call or test and never detached is the likely cause (A10's
   `detached_from` covers `add_project_document` and `build_schematic`); nothing in this
   session made it. Closed unsaved, the project reopened clean (4 documents, not modified).

60 calls, 0 errors, 110k characters (8 `run_altium_script`: opening, closing, checks through
Altium; the largest `get_pcb_rules` 13k, `write_outjob` 11k and 10k, `run_drc` 9k). The
reference project's `.PrjPcbStructure` was there before the session and was deleted (A5's
usage).

Sorted into A35 (1), A13 (2), A12 (6), Closed; A14 (4), Closed but its priority; A34 (e)
(1, the resident project of an earlier build listed); A37 (3), A38 (5), A39 (7), new; A26
(8), possibly met again.

**2026-11-15: scenario test of a release placing parts from integrated libraries, searching a database library and making a PCB library from a board (A40, A8), on copies of a small 2-layer board, with short checks**

Release `bin\0.7.0-20261115-172812` (build line `0.7.0-ad25-20261115-172812 de0620d`). The
resident bridge of this build was already running (`this_build` true). Short checks held:
`get_project_info`, `get_board_summary` (same as the baseline), `get_layout` of an area,
`check_silkscreen`, `get_outjob_settings`.

1. A40, held for the search. `search_dblib` on a test DbLib over CSV files (Access engine):
   three tables (two enabled, one by `UserWhereText`, one by `Key=`), listed with their key;
   a term found in the enabled tables only, with `all_tables` also in the disabled one; a
   quote (`O'Brien`), a `%` and an `_` in the term taken literally; `part_number` found in an
   enabled and in a disabled table, all fields; an unknown part number `null` with a note; an
   unknown `table` refused naming the tables; a table the database lacks reported with the
   engine's message; no path with no DbLib installed refused ("no DbLib is installed in
   Altium"). `get_installed_libraries` listed Altium's seven installed libraries, all
   `IntLib`, `exists` true.
2. A40, held for placing. `build_schematic` with `project_path`: two parts from one installed
   `.IntLib` (one rotated 180 and mirrored, with a comment), one from another `.IntLib`, one
   from a `.SchLib`. Read back through Altium and from the saved file: each `.IntLib` part
   has its library reference, the library's file name as library name, the Design Item ID,
   the place, rotation, mirror and comment asked for, and the library's models (footprint
   current, simulation, signal integrity); every pin's connection point equal to `pin_map`.
   `edit_schematic` `place_component` from both `.IntLib`s (rotation 90 with mirror, a
   comment), saved, reopened: equal. A symbol not in the `.IntLib` reported per operation
   ("not found in …"), the others applied; a `.PcbLib` refused before Altium, a missing
   `.IntLib` and a bare file name reported as "library not found". `build_schematic` with a
   missing `.IntLib` refused before Altium.
3. **Found, A26 and its "possibly met again" explained: `build_schematic` puts its new sheet
   into whatever project is focused, also without `project_path`.** With a saved, unmodified
   project focused (its board in front), `build_schematic(parts)` with no `project_path`, the
   case the description calls "a new, unsaved free document", left a `Sheet1.SchDoc` (no
   path) in that project's documents and its file flag set (0 → -1); `success` true,
   `detached_from` "". The same with `project_path` but a part missing: the call failed
   (`missing_parts` in the error string), and the unsaved sheet stayed in the focused project
   with the flag set, not mentioned. With `project_path` and every part found, the sheet was
   taken out of the focused project (`project.detached_from` names it) but that project's
   flag stayed set (A26 as reported). This is the `Sheet1.SchDoc` met at the start of this
   session and of the last one in the reference project: a sheet built by an earlier call
   or live test while it was focused. Expected: the sheet in no project (Free Documents)
   without `project_path`, in none after a failure, and the focused project's flag as found
   in all three cases.
4. A8, held. `make_pcblib_from_board` on the open board in front (16 components, 12
   patterns): 12 footprints in the saved file, pads and primitive counts per footprint equal
   to a library made by hand with Design > Make PCB Library from the same board (pads,
   tracks, arcs, texts, 3D bodies), `problems` []; the board and project file unmodified, the
   project folder's files unchanged, nothing written beside the board, the library closed.
   `footprints` in lower case, two names: 2 footprints, `removed_by_filter` 10, the document
   that was in front (another library) in front again. A board with an unsaved move:
   `board_modified` true after. A board not open, its project not open: 3 footprints asked,
   3 written, the board closed again, nothing left open, its folder unchanged. Refused: a file
   already at `library_path`, a pattern not on the board ("Not on the board: …. Nothing was
   made."), a board not found, a `.SchDoc` as board, a path without `.PcbLib`, a board with
   no components ("The board has no components. Nothing was made.").
5. **A8, reported success with less than the board has: the footprints' descriptions are
   lost.** Six of the twelve components carry a footprint description on the board
   (`IPCB_Component.FootprintDescription`, e.g. "Chip Resistor, 2-Leads, Body …"), and the
   library made by hand from the menu has them; in every library the tool made, read back
   with `get_footprint_primitives`, every description is "". The result's comparison with
   the board checks pads and patterns only, so `problems` stays []. Expected: each
   footprint's description as the board has it (set before the save), or the difference
   listed.
6. Minor, A40: `edit_schematic` with only a `place_component` whose symbol is not in the
   `.IntLib` (`applied` 0, `saved` false) left the sheet marked modified; nothing on it
   changed. A part placed from a `.SchLib` is still saved with library name, library path
   and target file name `*` and no Design Item ID, where an `.IntLib` part is now linked to
   its library: the two ways differ.
7. Minor, A40: `search_dblib` with exactly 20 matches and the default `max_rows` 20 says "a
   table reached max_rows (20): narrow the term or raise max_rows", though there is no
   21st (fetching one row more would tell). Every reply repeats the `tables` list (about
   0.3k characters); a search of 20 matches is 8k.
8. Seen in Altium, from tests run before this session: a temporary `Parts.SchLib` of a
   live test's folder in Free Documents, and two resident script projects of different
   tags open (A34 (e)).

64 calls, 0 errors, 54.5k characters (18 `run_altium_script`: opening, closing, checks
through Altium; the largest `search_dblib` 8k). The reference project's
`.PrjPcbStructure`, written by Altium on close, was deleted (A5's usage).

Sorted into A40 (1, 2), A8 (4), Closed; A26 (3), met again and widened; A41 (5), A42 (6),
A43 (7), A44 (8, the temporary library), new; A34 (e) (8, the resident projects), met again.

**2026-11-18: preparing to draw two schematics from parts in installed libraries, stopped before the first sheet**

Release `bin\0.7.0-20261115-172812`.

1. `get_symbol_primitives` in inventory mode (no `symbol_name`) on a 418-symbol `.SchLib`
   returned 91k characters, over the tool result limit, so it was saved to a file and read
   by script. Every symbol's record carries its per-type counts; to find the generic parts
   (resistor, capacitor, diode, connector) only name and description were needed. Missing:
   a `name` or `term` filter, or an inventory of names and descriptions only. Reported
   success.
2. Missing: a read of several symbols' pins in one call. A layout needs each symbol's pin
   designator, name, location, orientation and length; `get_symbol_primitives` gives one
   symbol per call with all its graphics. Done instead by one `run_altium_script` over the
   library's components for a list of 27 names, then again for 6 in a second library:
   2 calls in place of 33.
3. Seen before drawing, not met yet: a sheet of some 60 parts and 150 wires has to go into
   `build_schematic` and `edit_schematic` as inline JSON (about 20k characters a sheet).
   `create_symbols_batch` takes a spec file; the sheet tools take none. A `spec_file` on
   `build_schematic` and `edit_schematic` would spare a large payload per sheet.

4 calls, 0 errors, about 100k characters (91k of them point 1's result).

Sorted into A57 (1, 2), new; A58 (3), new.

**2026-11-18: a 9-sheet schematic of 294 parts drawn from a connection table, checked against it**

Release `0.7.0-20261115-172812`.

1. `build_schematic` with a multi-part symbol (6 parts) placed part A only; its `pin_map` listed
   the pins of all six parts, all at part A's origin, and `success` was true. Nothing says the
   other parts were not placed; `edit_schematic`'s `place_component` has no `part` either.
   Workaround: the symbol made single-part. New.
2. `build_schematic`'s `pin_map` is keyed by pin name: pins sharing a name (several `GND`, two
   shield pins, five `VDD`) collapse to one entry, the last. Pin numbers would keep them apart.
   New.
3. A26, met again: a free document from an earlier `build_schematic` call (no `project_path`)
   was taken into the project by the next call with `project_path`; `detached_from` `""`.
   Removing it by script (`DM_RemoveSourceDocument`, then saving the project) left the project
   file with two `[DocumentN]` sections for the same sheet: Altium rewrites the sections it
   knows and keeps the stale last one. Fixed by hand in the file.
4. A28, met again: the project's library made with `run_altium_script`
   (`Client.OpenNewDocument('SCHLIB', ...)`, `SetFileName`, `DoFileSave`).
5. No tool sets a sheet's size, title block or document parameters (Title, DocumentNumber,
   Revision): `build_schematic` makes the sheet in Altium's default size. Done by
   `run_altium_script` on each sheet (`SheetStyle := eSheetA3`, parameters by iterator), 9 calls.
   New.
6. `get_erc_violations` then reported 852 "Object not completely within sheet boundaries", every
   one beyond x 11500 or y 7600, A4's bounds, though each sheet reads `SheetStyle` A3,
   `SheetSizeX/Y` 15500 x 11100, saved, and draws A3 on screen. A second run gave the same.
   Either the compile keeps the size the sheet was created with, or the check reads it from
   elsewhere. Not resolved. New.
7. `get_erc_violations` returned 155k characters (capped at 1000 violations) and failed the
   tool-result limit: read from the saved file. No `type`, `level` or `limit` filter. New.
8. `build_schematic`'s `net_labels` take no justification: every sheet's labels went in a second
   call through `edit_schematic`'s `add_net_label`. A `justification` key would save that call.
   New.
9. `build_schematic` echoes the whole `pin_map` (a 71-part sheet: about 20k characters) when the
   caller already computed every pin. An option to leave it out would help. New.
10. No tool removes a document from a project or deletes its file: a sheet rebuilt from scratch
    needed `run_altium_script` (`DM_RemoveSourceDocument`, `DeleteFile`) each time (3 times).
    New.
11. `run_altium_script`: a local `procedure` with its own `var` block is refused by the lint
    ("not declared"), and declared globally Altium refuses `procedure` itself ("Unknown
    identifier"). Loops with `List1` and globals work. Lesson.
12. A netlist read for checking (nets with pin number and name) needed `run_altium_script`
    (`DM_Compile`, `DM_DocumentFlattened`, `DM_Nets`, `DM_Pins`) saved to a file; no tool
    returns the compiled netlist. New.
13. `check_schematic` found every readability fault the drawing had (text overlaps, wires
    ending past the last tap, a pin used as a branch point, a wire through a body) and its
    `clear: true` suggestions applied cleanly with `move_text`. Lesson: worth running after
    every sheet.

About 150 calls, 4 failed or refused (point 11's twice, a property missing on an interface, the
ERC result's size).

Sorted into A45 (1), new; A46 (2, 9), new; A26 (3), met again; A28 (4), met again; A47 (5), new; A48 (6), new; A49 (7), new; A51 (8), new; A52 (10), new; A53 (11), new; A54 (12), new. Not filed (13): a lesson, `check_schematic` after every sheet.

**2026-11-19: audit of a 9-sheet schematic already drawn: ERC, netlist against its source table, drafting check, footprints**

Release `bin\0.7.0-20261115-172812`.

1. `get_erc_violations(project_path)`: none of the 852 "Object not completely within sheet
   boundaries" of the 2026-11-18 entry's point 6 (A4's bounds on A3 sheets) came back, in a new
   Altium session on the same saved sheets, with nothing changed in their size. So the check read
   the size the sheets were created with, in that session only; a save, close and reopen clears
   it. Lesson. Bears on that point 6; no item yet.
2. `get_erc_violations` returned 273 violations, about 150 of them "Duplicate nets" from one
   sheet of unannotated parts, the rest to be found among them. Point 7 of the 2026-11-18 entry
   met again: a `type` or `level` filter, or a count per type with the details on request,
   would have made it one short read.
3. The compiled netlist (net, pin number, pin name) again needed `run_altium_script`
   (`DM_Compile`, `DM_DocumentFlattened`, `DM_Nets`, `DM_Pins`, saved to a file), 1 call.
   Point 12 of the 2026-11-18 entry met again.
4. `get_project_info` with no project focused returned `"project_path": "Free Documents"` and
   nothing else; it takes no `project_path`, unlike `get_erc_violations` and
   `get_project_components`. A `project_path` argument would let it read a project not in
   focus. New.
5. `check_schematic` on the `.PrjPcb` with `max_issues_per_sheet: 0` gave the counts of all 10
   sheets in one short reply. Lesson: the cheap way to re-check a drawn project.
6. A footprint added to a library symbol with `create_symbols_batch` (`FOOTPRINT`, read back
   right) does not reach the part already placed from it, and no tool updates a placed part from
   its library or sets its footprint: `run_altium_script` (`AddSchImplementation`,
   `AddDataFileLink`), 1 call, then `get_project_components` showed it. Checking the footprint's
   pad names against the symbol's pins took another script (no tool returns a footprint's pad
   names short of the full dump of `get_footprint_primitives`). Bears on A16 (closed: the
   library side) and A11. New.

11 calls, none failed.

Sorted into A48 (1), new; A49 (2), new; A54 (3), new; A55 (4), new; A56 (6), new; A57 (6), new. Not filed (5): a lesson, `max_issues_per_sheet: 0` on the project.

**2026-11-19: a ten-sheet schematic made hierarchical with signal harnesses**

Release `bin\0.7.0-20261115-172812`.

1. No tool places a sheet symbol or sheet entry, a port, a harness connector with its entries,
   or a signal harness, and `edit_schematic` has no op for them (it has wires, net labels,
   power ports). All of it went through `run_altium_script`: 8 harness connectors, 14 harness
   lines, 14 ports, 9 sheet symbols with 14 entries, about 300 stub wires and labels. A data
   file per sheet read by one interpreter script kept each call short. New.
2. `ISch_HarnessConnector` has no `Side` nor `HarnessConnectorSide` property in DelphiScript
   ("Undeclared identifier"); the file's `HARNESSCONNECTORSIDE` is set by
   `HC.Mirror(Point(centre_x, top))` after the connector is registered, which puts the harness
   on the left and the entries on the right. The type label comes out mirrored and
   right-justified past the connector: `HarnessConnectorType.IsMirrored := False`,
   `Justification := 0` and its `Location` set again put it back. `DistanceFromTop` and
   `PrimaryConnectionPosition` take coordinates (`MilsToCoord(100)` for one grid). Lesson.
3. A signal harness from `SchObjectFactory(eSignalHarness, eCreate_Default)` gets the smallest
   line width. Drawn between two sheet entries on a top sheet, compile gave 7 fatal "Missing
   Harness Type on Signal Harness", "Unconnected line" for each, and one "Multiple Harness
   Types on harness" naming all seven types: every sheet entry carried the members of every
   harness. The flattened netlist was still right, by member names that happened to be unique.
   `LineWidth := eMedium` (Altium's default) on the same lines: 0 fatal, each net joined only
   through its own harness. The same smallest width between a harness connector and a port on
   a lower sheet connected without complaint. The scripts reported success. New; a tool placing
   harnesses would set the width.
4. A script's `CreateNewDocumentFromDocumentKind('SCH')` for a scratch sheet put it into the
   focused project and left the project modified; taking it out needed
   `DM_RemoveSourceDocument` and closing the document. A copied file opened by path stays a
   free document. A26 met again in kind (a new sheet joining the focused project).
5. `get_erc_violations` on a project with 199 violations returned about 100,000 characters,
   over the client's limit three times, read back from the saved file with a script. Most of
   it was 99 warnings of one kind and 30 of another. A summary option (counts by type, the
   first few of each) would serve a check. New.
6. `get_screenshot` for a schematic has no fit option (`zoom_to` is PCB only); a script with
   `RunProcess('Sch:Zoom')` and `Action=Document` did not fit the sheet, `Sch:ZoomFit` did.
   New.
7. DelphiScript lessons: names are case-insensitive (`F` and `f` declared together: "Identifier
   redeclared"); an interface variable not assigned is not `nil`, so `if SS <> nil` passed and
   the call on it failed; set it to `nil` first. `TStringList.StrictDelimiter` exists. Lesson.
8. `check_schematic` read the harness objects right: no wire ending on a harness entry or
   connector edge was flagged, and its `sheet_entry_margin` caught the eight sheet symbols. It
   also made the occupancy search for free space possible from the saved files (its `Sheet`
   and `Checker.obstacles`). Lesson.

About 50 calls, 6 failed (script errors on the API names in 2 and 7).
9. Changing a project option had no tool: the project was closed by `run_altium_script`
   (`WorkspaceManager:CloseObject`, ObjectKind Project), its file edited, and reopened by
   `get_erc_violations(project_path)`; `Client.OpenDocument('PrjPcb', path)` in a script did not
   put it back in the workspace (the next call found no project). New.

Sorted into A59 (1, 3), new; A26 (4), met again; A49 (5), new; A60 (6), new; A62 (9), new. Not filed (2, 7, 8): DelphiScript and `check_schematic` lessons, point 2's API notes kept in A59.

**2026-11-19: a module footprint made in a new project footprint library and given to a symbol and its placed parts**

Release `bin\0.7.0-20261115-172812`.

1. A28 met again: the new `.PcbLib` was made by `run_altium_script`
   (`Client.OpenNewDocument('PCBLIB', '', '', False)`, `DoSafeChangeFileNameAndSave`,
   `SetModified(True)`, `DoFileSave('')`), 1 call; with no project in focus ("Free Documents") it
   joined none, and `add_project_document(create=False)` then added it cleanly. The new library
   holds Altium's empty default footprint `PCBComponent_1` beside the one made; no tool deletes a
   footprint, so it stays. New (a `create` for libraries would make it empty, or remove it).
2. `create_pcb_footprint` takes no hole, so a through-hole footprint went through
   `create_footprints_batch` instead: 18 plated pads, tracks on two mechanical layers and the
   overlay, one arc, in one call, no problems. Layer names as `get_footprint_primitives` prints
   them ("Multi Layer", "Mechanical Layer 15", "Top Overlay") were taken as they are. Lesson: read
   a library footprint of the same kind first and copy its layers, widths and pad stack.
3. The previous entry's point 6 met again: `create_symbols_batch` `FOOTPRINT` linked the library
   symbol (read back right), and the five parts already placed from it needed
   `run_altium_script` (`AddSchImplementation`, `AddDataFileLink`, `IsCurrent`), 1 call; a second
   script read them back current in memory. But `get_project_components` (which compiles in
   memory, "nothing is saved") and a script's own `DM_Compile` both gave the five parts an empty
   `footprint`. The script had left the sheet's `Modified` false (PreProcess/PostProcess and
   `SCHM_PrimitiveRegistration` do not set it), so the owner's Save All skipped the sheet and the
   change stayed in memory only; `Client.GetDocumentByPath(path).SetModified(True)` marked it.
   Saved then, and even closed and reopened from disk (the records there, read back with
   `ExportToParameters`, the same as a part whose footprint the compile does show), the compile
   still gave an empty `footprint`. Only one more script edit on the sheet (one part's datafile
   link rewritten, `SetModified(True)`) made it give the footprint, for all five parts, the four
   untouched included. So the project compile keeps a sheet's components from before a script
   edit until a change it is told of. Reported success with a stale result. Lesson: after a script
   edit, set the document modified and make a tracked change before reading the compile. A tool
   setting a placed part's footprint would do it. New; bears on that point 6 and A16 (closed, the
   library side).
4. `get_component_data` on schematic parts with no board placement: `"No component data found"`.
   It reads the board only, which its description does not say; `get_project_components` is the
   schematic-side read. Lesson.
5. DelphiScript: `ISch_Document` has no `Modified` property ("Undeclared identifier:
   Modified"); the `IServerDocument` from `Client.GetDocumentByPath` has it. Lesson.

6. `create_footprints_batch` `EDITFOOTPRINT` with `MODEL3D` (a Y-up STEP, rotation X 90, z offset
   and x|y offset, embedded) worked first time; `get_footprint_primitives`' standoff and overall
   height confirmed the orientation before saving, the rotations null until saved, as described.
   Lesson: read the STEP's pin positions first (an OCCT read) to set the offset.

7. `edit_schematic` `delete_at` with `kind: no_erc` at a point holding two markers removed both
   (34 to 22 for six points), while it says it removes "the object located there". Reported 6
   applied. New: one object per op, or the count removed in the result.
8. No-ERC markers placed by `edit_schematic` (and others placed by script earlier) exactly on the
   ends of three unconnected input pins, `SuppressAll` true, did not suppress ERC's "Nets
   containing floating input pins" for those pins ("Unconnected Pin ... at" the same mils),
   compiled both from disk and from memory; the marker reads "All violations" in Altium's
   properties. Not resolved; cause unknown. New.
9. No tool sets a placed part's Comment (`edit_schematic` `set_parameter` creates a parameter by
   name; Comment is the part's own property): `Comp.Comment.Text` by script, with
   `SetModified(True)` per point 3. New (small).

35 calls, 4 failed (point 4, the script of point 5, two scripts on DM violation names).

Sorted into A28 (1), met again; A48 (3), new; A56 (3), new; A67 (4), new; A68 (7), new; A50 (8), new; A69 (9), new. Not filed (2, 5, 6): lessons.

**2026-11-19: no-ERC markers that seemed not to suppress, traced to the ERC reader**

Release `bin\0.7.0-20261115-172812`.

1. `get_erc_violations` lists violations that Altium has suppressed. Six "Nets containing
   floating input pins" errors on unconnected input pins, each with a no-ERC marker exactly on
   its end (raw coordinates equal, `IsActive` and `SuppressAll` true), and their six "no driving
   source" and six "Unconnected Pin ... at" warnings, are in the tool's result (95: 6 errors,
   89 warnings); Altium's own Messages panel after a GUI compile does not show them: it opens
   on the first warning, which is No. 7 in the tool's list, the list being the compile's order.
   A test marker added by `edit_schematic` on another net's pin left that net's "IO Pin and
   Output Pin" warning in the tool's list too. `GetERCViolations` (other_utils.pas) reads every
   `Project.DM_Violations(I)` with no suppression test; the project file's
   `ReportSuppressedErrorsInMessages=0` says the compile keeps suppressed ones and only the
   panel hides them. Reported success, with errors that are not there. Resolves the 2026-11-19
   entry's point 8 (cause found). New: filter the suppressed ones, or report them apart
   (`suppressed: n`); the property that tells them is not known yet (the DM names tried in that
   entry failed).
2. A diagnostic test marker left the sheet modified after it was deleted again, with no net
   change: the owner chooses to save or revert. Lesson.

11 calls (6 `run_altium_script`, 2 `edit_schematic`, 2 `get_erc_violations`, 1 status), 1 failed: a script reading `Location` on every object kind ("Undeclared identifier: Location", the sandbox caught it).

Sorted into A50 (1), new. Not filed (2): a lesson.

**2026-11-19: a vendor part (symbol and footprint with an embedded 3D model) copied from an extracted `.IntLib` into a project's own libraries**

Release `bin\0.7.0-20261115-172812`.

1. `run_altium_script`'s helper `OpenSchDoc(path)` given a `.SchLib` opens it as a schematic:
   `Client.GetDocumentByPath(...).Kind` is `SCH`, the document's `ObjectId` 32 (a library
   opened as a library reads 33). From then on, until that document is closed, every call that
   needs it as a library fails: `SchLibIterator_Create` and `AddSchComponent` give "Undeclared
   identifier" (5 scripts), and `create_symbols_batch` with `LIBRARY|<that path>` returns
   "Could not open and focus ... - nothing was created or edited", because `OpenDocument('SchLib',
   ...)` only focuses the document already open as SCH. Workaround: `Client.CloseDocument` (it was
   not modified) and `Client.OpenDocument('SchLib', path)`. The cause took 7 failed calls to
   find: nothing says which kind a document is open as. New: `OpenSchDoc` refuses a `.SchLib` (or
   opens it as one), and the batch tool's "could not open and focus" names the kind it found.
2. `ISch_Component.Replicate` of a symbol in one `.SchLib`, added to another with
   `AddSchComponent` and `SCHM_PrimitiveRegistration`, copies the symbol's parameters, Comment,
   Designator and footprint model but **none of its lines and pins**: the script succeeded and
   the saved copy had 0 primitives (`get_symbol_primitives`). Only the inventory showed it
   (`"other": 2`, no `pins`). Workaround: replicate the children of kinds `eLine`, `ePin` one
   by one and `AddSchObject` them to the copy (12 added, then identical to the source in
   `get_symbol_primitives`). Lesson for scripts; new for a tool (point 4).
3. Copying a footprint between two `.PcbLib`s by script works, embedded 3D body included:
   `CreatePCBLibComp`, `RegisterComponent`, then each primitive of the source's
   `GroupIterator` `Replicate`d, moved by minus the source library's `Board.XOrigin`/`YOrigin`
   (the source footprint is the one shown, so it is held offset by the origin; the new one is
   not) and `AddPCBObject`ed. `get_footprint_primitives` on both saved files: the same pads,
   tracks, arcs, and `bodies_3d` (model embedded, rotation, standoff). Lesson.
4. Missing tools, met together: extract an `.IntLib`'s sources (done by
   `IntegratedLibraryManager.ExtractSources(path)`, which writes a folder beside the
   `.IntLib`), and copy a symbol or a footprint from one library into another (points 2, 3).
   Bears on A15 (parts from local libraries only) and A28 (library making); neither covers a
   copy. New.

5. No tool gives a placed part a footprint: `edit_schematic` has no such op (A16 covers a
   symbol's, in its library). Done by script on 11 placed parts across two sheets:
   `AddSchImplementation`, `ModelType 'PCBLIB'`, `AddDataFileLink`, `IsCurrent`, inside
   `SCHM_BeginModify`/`EndModify`; `get_project_components` then read the footprints, and the
   compiled netlist was unchanged. New (small).
6. `run_altium_script`'s pre-check refuses a script whose nested procedure declares its own
   `var` block ("'X' is not declared"): it reads only the leading block. Workaround: all
   variables in the leading block, the procedure inlined. New (small).

37 calls (23 `run_altium_script`, 3 `get_symbol_primitives`, 2 `get_footprint_primitives`, 2 `create_symbols_batch`, 7 other), 8 failed: 1 script of the session's own error, 5 scripts and 1 `create_symbols_batch` from point 1, 1 script refused by point 6.

Sorted into A70 (1), new; A63 (2, 3, 4), new; A56 (5), new; A53 (6), new.

**2026-11-19: releasing Altium for the owner's own library search, between sessions**

Release: not read (no tool called this session); the live resident's tag `07987973414d`.

1. Missing: a way to close the resident bridge on purpose. The owner asked to stop the
   server's script so they could search parts in Altium themselves before moving to a new
   session. No tool does it, so the session wrote the `stop` file by hand into
   `C:\Users\Public\altium_mcp\resident\07987973414d\`, from the README's account of how a
   resident of another build is told to close. Whether the form closed was not seen: the
   `stop` file stays in the folder (as in the two older tags' folders), and reading
   `get_server_status` to check was not tried for fear it starts the resident again. A
   tool, or a `get_server_status` option, that closes the resident and reports it gone
   would serve. Bears on A34 (e), the resident's project left in the Projects panel.

Sorted into A34 (1), part (f).

**2026-11-19: footprints put on placed placeholder parts, and footprint sources surveyed**

Release: `0.7.0-20261115-172812`.

1. Met again (the 2026-11-19 entry's point 5, no tool gives a placed part a footprint):
   `run_altium_script` (`AddSchImplementation`, `ModelType 'PCBLIB'`, `AddDataFileLink`,
   `IsCurrent`, the placeholder parameter removed, inside `SCHM_BeginModify`/`EndModify`,
   then `SaveDoc`) on 6 parts across two sheets, 1 call. This time `get_project_components`
   read the 6 footprints at once: the stale compile of that entry's point 3 did not recur
   with `SaveDoc` (which marks the document modified) right after the script. A16.
2. Missing: a read of which library each placed part's footprint links to. Done by script
   (each current PCBLIB implementation's `DatafileLink[0].Location`), 2 calls. It showed
   parts linked to a library file that does not hold their footprint (an older copy of a
   vendor library at another path), which nothing else reports: `get_project_components`
   gives the footprint name only, and a compile raises nothing. A `footprint_library` field
   in `get_project_components`, and a flag when the linked file lacks the footprint, would
   serve. New (small); bears on A16.
3. `edit_schematic` `delete_component` on two parts the owner had placed only to bring their
   library in was refused by the client's own permission check, not the server: nothing to
   fix here, noted so a session expects it.
4. Missing: a tool that turns or moves a footprint's 3D body (a vendor model lying across
   its pads). `IPCB_Model.GetState(RX, RY, RZ, DZ)` through `run_altium_script` returned 3 in
   every variable (var parameters are not filled through the script's late binding), so the
   rotation could not be read there; `get_footprint_primitives`' `bodies_3d` read it from the
   saved file. Turning the body with `RotateAroundXY(origin, 90)` between
   `PCBM_BeginModify`/`EndModify`, then `SaveDoc`, held: read back rotation Z 90, X kept. New;
   bears on A28 (library making).
5. Copying a footprint from a large vendor `.PcbLib` into a project library, the previous
   entry's point 3 method with `SetBoardToComponentByName` on the source first, held: 15
   primitives, the embedded body included, read back the same. Repointing placed parts from
   one footprint to another needed `RemoveSchImplementation` and a new implementation (no
   setter for a link's location found). A16, the earlier entry's points 3 and 5.
6. A vendor `.IntLib` whose footprint had no 3D body and whose STEP came as a separate file:
   extracted (`ExtractSources`), footprint and symbol copied as before (the symbol's children
   replicated one by one, 8 of 8 held), then `create_footprints_batch` `EDITFOOTPRINT` with a
   `MODEL3D` record added the body, `create_symbols_batch` `EDITSYMBOL` `FOOTPRINT` relinked
   the symbol: all held. The model's orientation had to be read from the STEP's points outside
   Altium (Y-up, base at y 0, so rotation X 90); a tool reporting a STEP's extents and up axis,
   or `bodies_3d` giving the body's bounding box once placed, would spare that. New (small).
7. Met again (the entry "releasing Altium for the owner's own library search"): the owner
   asked for the server's script to be stopped at the end so they could use the vendor's
   library loader in Altium. Done by writing the resident's `stop` file by hand; no tool does
   it. A34 (e).

About 20 calls (9 `run_altium_script`, 10 `get_symbol_primitives`/`get_footprint_primitives`
reads, 1 refused `edit_schematic`, 3 `get_project_components`, 1 `add_project_document`); none
failed in the server; one script's `GetState` read was useless (point 4). Reading a
whole footprint library's inventory (`get_footprint_primitives` without a name) overflowed the
client's result limit at about 60 KB; a name filter would serve.

Sorted into A56 (1, 2, 5), new; A63 (5, 6), new; A64 (4, 6), new; A34 (7), part (f). Not filed (3): the client's own permission check, not the server.

**2026-11-19: placeholder parts swapped to library parts, a part added to a sheet, symbols deleted from a library**

Release `0.7.0-20261115-172812`.

1. `edit_schematic` `delete_component` then `place_component` from a project `.SchLib`, at the
   same point, on a symbol whose pins sit where the old one's did: held, the wires kept their
   connection, the netlist read back equal. `place_component` from a `.SchLib` left Altium's
   focus on that library: the next `get_screenshot(view_type="sch")` was refused ("Altium has a
   SCHLIB document focused"), twice in the session, each time one `run_altium_script` of
   `Client.ShowDocument` on the sheet before the screenshot. Reported success both times. New;
   near A26 (a tool leaving the focus elsewhere). Local: the edit puts the sheet back in front.
2. `edit_schematic` `add_power_port` shows the net name by default; every other port on the
   sheet had it hidden, so the new GND read differently. Redone with `show_net_name: false`
   (`delete_at` + `add_power_port`, held). Not a fault: noted so a session passes the sheet's
   own style. A line in the description ("match the sheet's ports") would spare the second call.
3. Missing, met again: setting a placed part's footprint (a placeholder given a footprint copied
   into the project library) and copying a footprint between libraries, both by
   `run_altium_script` as the earlier entries did (`RemoveSchImplementation` + a new
   implementation; `Replicate` of each primitive), both held. Also by script, no tool for it:
   removing a part's parameter (`Remove_Parameter`, held), changing a free text label's text
   and adding a second one (`Replicate` + `RegisterSchObjectInContainer`, held), deleting two
   symbols from a `.SchLib` (`RemoveSchComponent` on the `SchLibIterator`'s component, then
   `SaveDoc`, held: read back gone). A28 (library making) for the last; the others new.
4. `run_altium_script`: parts collected into a scratch `TStringList` with `AddObject` and read
   back with `Objects[K]` cannot be called (`Undeclared identifier: I_ObjectAddress` on the
   first call), and `RemoveSchObject` on them did nothing. The sandbox caught it and closed the
   undo group it left open, as it says. Redone by finding the part again in a fresh iterator for
   each deletion (bounded `for`), held. Lesson for the description's script notes: keep
   `IDispatch` variables, not `TStringList` objects.

5. `create_symbols_batch`, six symbols copied from dumped ones (`get_symbol_primitives` ->
   PIN, GRAPHIC with a label, COMMENT, SYMPARAM, FOOTPRINT): held, one read back identical to
   its source. Missing: moving placed parts onto another library symbol in place. Done by
   script, setting `LibReference`, `DesignItemId`, `SourceLibraryName`, `LibraryPath` and
   `ComponentDescription` on 21 placed parts whose drawing matched the new symbol: held, the
   compiled project read the new references and the netlist was unchanged. `delete_component`
   + `place_component` would have lost each part's text positions. New.
6. Met again (A34 (e)): at the session's end the owner asked to stop the server's script. The
   `stop` file written by hand into the resident's folder; checked this time without
   `get_server_status`: an `EnumWindows` search from PowerShell for a window titled
   `altium-mcp resident` found none 3 s later, so the form closed. The check is cheap and does
   not wake the resident; a tool doing both would still serve.

About 30 calls (17 `run_altium_script`, 4 `edit_schematic`, 4 `get_footprint_primitives` and
`get_symbol_primitives`, 4 screenshots, 2 `check_schematic`, 1 `get_erc_violations`, 2
`get_project_components`); none failed in the server.

Sorted into A61 (1), new; A67 (2, 4), new; A56 (3), new; A63 (3), new; A69 (3, 5), new; A34 (6), part (f).

**2026-11-19: comparing a vendor footprint against a stand-in, then releasing Altium**

Release `0.7.0-20261115-172812`.

1. Met again (A34 (e)): the owner asked for the server's script to be stopped so they could
   use the vendor's library loader in Altium. The `stop` file written by hand into the
   resident's folder; an `EnumWindows` search from PowerShell for `altium-mcp resident` found
   none 3 s later. The `stop` file was still there afterwards; whether the next start clears
   it was not checked. No tool does it. The next `run_altium_script`, later in the session,
   started the resident again without a problem, so the leftover `stop` file did not block it.
2. Met again (the earlier entry's "extract an `.IntLib`'s sources"): with Altium released to
   the owner, a vendor `.IntLib`'s footprint was read outside Altium: its `PCBLib/0.pcblib`
   stream, zlib-compressed, inflates to a whole `.PcbLib` compound file that Altium opens. Python
   with `olefile` and `zlib`; the same file parsed for pads, tracks, arcs and bodies (record
   layout as KiCad's Altium importer reads it) gave the numbers to compare without a call. New
   for a tool: reading an `.IntLib`'s footprint, or `get_footprint_primitives` taking an
   `.IntLib` path.
3. Held again: three footprints copied by script from those `.PcbLib`s into a project library,
   embedded 3D bodies included (the earlier entries' method), read back with
   `get_footprint_primitives`; then existing tracks and arcs moved in place by `BeginModify`,
   coordinate change, `EndModify`: held, saved.
4. Failed silently, no error: adding a new track to an **existing** footprint of a `.PcbLib`.
   `PCBObjectFactory` track (or a `Replicate` of one of the footprint's tracks) added with
   `Comp.AddPCBObject(T)`, `Comp` from `GetComponentByName` or from `CurrentComponent` after
   `SetBoardToComponentByName`, with and without `SendMessageToRobots(Comp.I_ObjectAddress,
   c_Broadcast, PCBM_BoardRegisteration, T.I_ObjectAddress)`: the comp's `GroupIterator` count
   rose inside the same script, `SaveDoc` saved, yet the track was not in the saved file and
   gone from the comp in the next script. Four script runs lost that way. Held:
   `Board.AddPCBObject(T)` on `PcbLib.Board` after `SetBoardToComponentByName`, coordinates
   offset by `Board.XOrigin`/`YOrigin`, then `SendMessageToRobots(Board.I_ObjectAddress, ...)`;
   read back from the saved file. `create_footprints_batch` `EDITFOOTPRINT` takes only
   `MODEL3D`, so no tool adds or moves primitives of an existing footprint. A28 (library
   making); the silent loss is new.
5. `get_screenshot` `view_type "pcb"` captured the project's `.PcbDoc` while a `.PcbLib` was
   the document the scripts had focused: no way to look at a library footprint. Small, new.

About 15 calls (`get_server_status`, `get_installed_libraries`, 3 `get_footprint_primitives`,
8 `run_altium_script`, 1 `get_screenshot`); none failed in the server, one pattern lost its
work silently (point 4).

Sorted into A34 (1), part (f); A63 (2, 3), new; A64 (4), new; A60 (5), new.

**2026-11-19: three terminal symbols made, eight placed parts moved onto them, a symbol deleted from a library**

Release `0.7.0-20261115-172812`.

1. `create_symbols_batch`, three symbols copied by hand from a downloaded symbol's placed
   instance (a filled body, pins on one side): held, footprints read back linked. Missing: the
   GRAPHIC `rectangle` record takes no line or fill colour, and no record places the symbol's
   Designator or Comment. Both done by `run_altium_script` on the `SchLibIterator`'s component
   (`ISch_Rectangle.Color` / `AreaColor`, `Designator.Location`, `Comment.Location`, inside
   `SCHM_BeginModify` / `SCHM_EndModify`): held, parts placed afterwards carried both. Local: a
   colour field on the rectangle (and polygon) record, a `DESIGNATOR|x|y|justification` record
   and `COMMENT` with x|y. New; near A28 (library making).
2. `edit_schematic` `delete_component` + `place_component` (with `mirror` for two of them) at
   the old pin-1 point, then `move_text` for the Designator and Comment, in one call per sheet:
   held, every pin read back where it was, the netlist compared unchanged, texts where they
   were. Answers the earlier entry's point 5 (text positions lost by delete and place): the
   `move_text` ops in the same call restore them, so delete and place serves a swap whose
   drawing differs. Still missing: a swap op that keeps the part's place and text.
3. `get_component_data` with schematic designators on a project whose board holds no parts
   returned `{"error": "No component data found"}`: it reads the board only, which its
   description ("Get all data for components in Altium") does not say. Read with
   `get_schematic_data` instead. Small, new: a line in the description.
4. `run_altium_script`'s lint refused a script reading `.Corner` through an `IDispatch`
   variable before Altium was called, and said to declare `ISch_Rectangle`: held, one call lost.
5. Met again (A28): a symbol deleted from a `.SchLib` by `RemoveSchComponent`, held, read back
   gone.
6. Missing: changing an existing footprint's 3D body placement (rotation, offset) and a pad's
   stack. A body copied earlier by script into a library kept only its X rotation and lay
   turned and off the pads; `get_footprint_primitives` reads the placement from the saved file
   only, so an unsaved change cannot be checked with it. Done by `run_altium_script`:
   `Model := Body.Model; Model.SetState(90, 0, 270, 0); Body.Model := Model;
   Body.SetState_FromModel; Body.MoveByXY(...)` inside `PreProcess`/`PostProcess`, read back
   through an `IPCB_ComponentBody` variable's `BoundingRectangle` (the rotations applied X
   first, then Z): held. `Pad.Mode := ePadMode_Simple`, `TopShape := eRectangular`: held. Local:
   an EDITFOOTPRINT record to set a body's rotation and offset, and the body's extent in
   `get_footprint_primitives` read live. New.

About 15 calls (`get_server_status`, 2 `get_symbol_primitives`, `get_schematic_data`,
`get_component_data`, `create_symbols_batch`, 3 `edit_schematic`, 8 `run_altium_script`,
`get_footprint_primitives`,
`get_erc_violations`); none failed in the server.

Sorted into A65 (1), new; A69 (2), new; A67 (3), new; A63 (5), new; A64 (6), new. Not filed (4): the lint refused as meant, its message naming the fix.

**2026-11-19: placed parts selected as a rectangle; two connectors swapped onto another symbol**

Release `0.7.0-20261115-172812`.

1. Placed parts whose own primitives could be selected alone: a click on the part's body
   selected its rectangle (Properties showed a rectangle, not a part). In the saved sheet a
   placed part's child primitives carry `IsNotAccesible=T` (Altium's spelling); on 24 parts
   across nine sheets the body rectangle (on two diodes their six lines) did not. All 24 had
   been placed or placed again by script or by the server's tools in earlier sessions; parts
   placed from a library in Altium's own UI all had it. Not reproduced: `edit_schematic`
   `place_component` today set the flag on both parts it placed. The flag is not readable
   from DelphiScript: `Obj.IsNotAccesible` and `Obj.IsNotAccessible` on a child rectangle both
   gave "Undeclared identifier". Found only by reading the saved file's records. Workaround,
   held: per part, inside `PreProcess`/`PostProcess` and `SCHM_BeginModify`/`SCHM_EndModify`,
   `Comp.PinsMoveable := True; Comp.PinsMoveable := False;` then save: every child primitive
   carried the flag after, nothing else in the records changed, the netlist unchanged. Local:
   `check_schematic` (it reads the saved file) could report a placed part with a child
   primitive lacking the flag, its fix the toggle; and the place and build tools checked for
   setting it. New.
2. `ISch_Component.Locked` in a script: "Undeclared identifier: Locked". Small, a lesson:
   the component's lock is not under that name; `PinsMoveable` is the Lock Primitives box.
3. `edit_schematic` `delete_component` + `place_component` + `move_text` in one call, swapping
   two 3-pin connectors onto a symbol of the same pin geometry at the same origin: held again
   (the earlier entry's point 2), pins read back on their nets, texts where they were,
   `check_schematic` no issue.

About 17 calls (`get_server_status`, 11 `run_altium_script`, `get_project_components`,
`edit_schematic`, `check_schematic`, `get_erc_violations`); none failed in the server.

Sorted into A71 (1), new. Not filed (2, 3): a lesson (`PinsMoveable` is the Lock Primitives box); a swap that held again.

**2026-11-19: a second project's libraries made from another's, a symbol and footprint added, one sheet drawn**

Release `bin\0.7.0-20261115-172812`.

1. `run_altium_script`'s helper `OpenSchDoc(path)` on a `.SchLib` opened the library as a
   schematic sheet (document kind `SCH`, `ObjectID` 32, a sheet border and zones shown), not
   as a library. A second script's `Client.OpenDocument('SCHLIB', path)` returned the same
   sheet, and an iterator call on it (`SchLibIterator_Create`) failed, the next run hung for
   120 s. Closed unsaved by script; `get_symbol_primitives(library_path)` then opened it as a
   library (`ObjectID` 33). Had the sheet been saved, the library file would have been
   overwritten as a schematic. The helper's description says it returns the ISch_Document;
   it does not refuse a library. Local: `OpenSchDoc` opens by the file's extension, or
   refuses a `.SchLib`. New.
2. Deleting a symbol from a `.SchLib` and a footprint from a `.PcbLib` has no tool:
   `RemoveSchComponent` and `RemoveComponent` by script, both held after save. A library
   for a new project was made as a file copy of another project's, then pruned that way.
   Bears on A28 (no tool makes an empty library).
3. A footprint copied between two PcbLibs by script (`CreatePCBLibComp`,
   `RegisterComponent`, each source primitive's `Replicate` added with `AddPCBObject` and
   registered with `PCBM_BoardRegisteration`, to the component's and in a second try to the
   library board's address) showed its primitives in `get_footprint_primitives`' inventory
   before save and none after; both runs reported success. `create_footprints_batch` from
   the source's dump made it right, the STEP taken out of the source library's embedded
   models (`Library/Models/<n>`, zlib) since `MODEL3D` needs a file. A tool copying a
   footprint, 3D body included, between libraries would serve. New.
4. `get_footprint_primitives` on the footprint just made and saved gives its 3D body's
   rotations and z offset as null, "not in the saved library file", the body's model named by
   the full STEP path given to `MODEL3D`; not seen whether the rotations given were applied.
   New.
5. Setting a sheet's size and its title block parameters has no tool: a script set
   `SheetStyle` and each document parameter's `Text`. A first try reading names and values
   from one TStringList (`Names`, `ValueFromIndex`) failed with "Could not convert variant
   of type (OleStr) into type (Double)"; two lists by index worked. Lesson.

About 30 calls, 4 failed (points 1 and 5, the replicate's two runs reported success).

Sorted into A70 (1), new; A63 (2, 3), new; A64 (4), new; A47 (5), new.

**2026-11-19: a sheet drawn, a library symbol's pins moved, the sheet drawn again**

Release `bin\0.7.0-20261115-172812`.

1. `check_schematic` reported a sheet clean while a placed symbol's own pin names crossed:
   a top pin's vertical name ran down over the left pins' names, and three bottom pins'
   names over the right side's last pin names. Seen only in `get_screenshot`. Local: a
   `pin_name_overlap` issue, each visible pin name's box (by its pin's orientation and the
   font) against the others' of the same part, with the library symbol named as the fix.
   New.
2. Moving a pin of a library symbol has no tool: `create_symbols_batch` `EDITSYMBOL` leaves
   pins and graphics alone, as its description says. Done by script: the pins iterated
   inside the component, `MoveByXY`, and the body rectangle's `Corner` set directly (a write;
   the lint did not refuse it), between `SCHM_BeginModify`/`SCHM_EndModify`, then
   `SaveDoc` on the `.SchLib`; `get_symbol_primitives` read it back as asked. Local: an
   `EDITSYMBOL` record to move or replace a pin (`MOVEPIN|<number>|x|y`), and a rectangle's
   resize. New.
3. Taking a sheet out of a project has no tool, and `build_schematic` refuses an existing
   path, so a sheet built wrongly cannot be built again in place. Workaround held: every
   component, wire, net label, power port, junction and no-ERC removed by script (title
   block parameters and notes kept), then the whole sheet placed again by one
   `edit_schematic` call of 209 operations (25 `place_component`, 98 `add_wire`, 35
   junctions, 23 power ports, 22 labels, 6 no-ERC): applied 209, no error, the netlist then
   as asked. `edit_schematic` has no op for a free text note, so the notes had to be kept.
   Local: `build_schematic` with `replace: true` on a sheet of the project, keeping its
   sheet style and parameters; or an `add_note` op. New.
4. `get_screenshot` captures the current zoom only; a script's
   `Client.SendMessage('SCH:Zoom', 'Action=Document', 255, Client.CurrentView)` fitted the
   sheet first. Local: a `fit` option for `sch`. Small, new.

About 20 calls (`get_server_status`, `get_symbol_primitives` 3, `build_schematic`,
`edit_schematic` 3, `check_schematic` 3, `get_screenshot` 2, 7 `run_altium_script`); none
failed in the server.

Sorted into A72 (1), new; A65 (2), new; A52 (3), new; A69 (3), new; A60 (4), new.

**2026-11-19: a sub-sheet of eight repeated output channels drawn, then a five-sheet hierarchy with two signal harnesses**

Release `bin\0.7.0-20261115-172812`.

1. `build_schematic` without `project_path`, used as the description says for a parts-only
   call to read the pin map, put its `Sheet1.SchDoc` into the focused project and left the
   project modified; `DM_FreeDocumentsProject` did not list it. Taken out by script
   (`DM_RemoveSourceDocument`, the document closed unmodified). Reported success. A26, met
   again.
2. `run_altium_script` refused a script that opens several sheets in turn: "1 PreProcess but 2
   PostProcess call(s)". The script closes each sheet's group before opening the next (one
   `PostProcess` in the branch that opens a sheet, one after the loop), so the groups were
   balanced at run time; `skip_lint=True` ran it with no group left open. The lint counts
   calls in the text. Local: refuse only when the text has fewer `PostProcess` than
   `PreProcess`, or recognise a `PostProcess` before a `PreProcess` in the same branch. New.
3. Sheet symbols with entries, harness connectors with entries, signal harnesses, ports, free
   text notes and document parameters were all placed by script, no tool doing it: one
   interpreter script reading a line file, 146 lines for three sheets in one call. The
   earlier 2026-11-19 entry's point 1, met again.
4. After that call, `get_erc_violations(project_path)` gave 2 fatal "Missing Harness Type on
   Signal Harness", "Unconnected line" for both harnesses on the top sheet, one "Multiple
   Harness Types on harness", every sheet entry carrying both harnesses' members, and 16
   "Invalid Connection to a Harness Connector" on the two connectors whose entries face left,
   though their saved records match a working sheet's field for field. `LineWidth := eMedium`
   set on every signal harness (the earlier entry's point 3) and the sheets saved: the same 36
   violations. The project closed by script (`WorkspaceManager:CloseObject`) and opened again
   by `get_erc_violations(project_path)`: 0 fatal, every harness violation gone, the netlist
   as asked. The compile read connectivity made in that session, not what the saved sheets
   hold, and reported it as the design's. Which of the two changes was needed is not
   separated: the width was set before the reopen. Local: a `reload` option on
   `get_erc_violations` (close and reopen the project's sheets first), or a tool that places
   harness objects and refreshes connectivity. New.
5. A project option (sheet entries naming nets) changed with no tool, as in the earlier
   entry's point 9: project saved and closed by script, the `.PrjPcb` edited, reopened by
   `get_erc_violations(project_path)`. The file Altium writes is LF only; an edit that adds a
   CR leaves it mixed. Lesson.
6. Altium adds a `<sheet>.Harness` document to the project for each sheet holding a harness
   connector, and the project shows modified until saved. Lesson.
7. `RunProcess('Sch:Zoom')` with `Action=Document` did not fit an A3 sheet before
   `get_screenshot`: the bottom quarter was cut off. The earlier entries' zoom point, met
   again.

About 25 calls (`build_schematic` 2, `edit_schematic`, `check_schematic` 4, `get_screenshot`
4, `get_erc_violations` 3, `get_project_info` 3, `add_project_document`, 9
`run_altium_script`); one refused by the lint (point 2), none failed in Altium.

Sorted into A26 (1), met again; A53 (2), new; A59 (3), new; A48 (4), new; A62 (5), new; A60 (7), new. Not filed (6): a lesson.

**2026-11-19: an isolator sub-sheet drawn in place on an existing sheet, one block of it moved**

Release `bin\0.7.0-20261115-172812`.

1. `check_schematic` reported a sheet clean while two power ports of neighbouring circuits
   overlapped: a ground port (symbol below its hot spot, net name shown under it) 300 mil
   above a rail port (bar, net name above it) at the same x, twice on the sheet. Seen only
   in `get_screenshot`. `text_overlap` lists a port's text against wires, pins, parts and
   other text, but neither port's graphic and the other's text were taken as colliding.
   Local: each power port's box, its symbol and its shown name, against the other ports'
   boxes and part bodies. New; the same kind as the earlier 2026-11-19 entry's point 1 (an
   overlap seen only in a screenshot).
2. Moving one block of a drawn sheet (a part, its two decoupling capacitors, 11 wires, 3
   junctions, 6 power ports, 2 labels, a no-ERC) 300 mil down has no tool:
   `move_component` moves the part only, its wires stay. Done in one `edit_schematic` of 51
   operations, built by diffing the sheet's old and new operation lists: 23 `delete_at` (a
   wire by its first segment's midpoint), 3 `move_component`, 25 adds; applied 51, no error,
   the netlist then as before. Local: `move_component` with `drag: true` (Altium's drag,
   wires following), or a `move_region` op moving everything inside a rectangle. New.
3. `edit_schematic` has no op for a free text note: four notes placed by
   `run_altium_script` on the existing sheet, the three old ones removed by `delete_at`
   kind `note` (which held). The earlier 2026-11-19 entry's point 3, met again.
4. After `edit_schematic` with `move_component`, the last part moved stayed selected in
   Altium (its handles in the next `get_screenshot`). Harmless; small, new.
5. `get_screenshot` at the current zoom cut the bottom of an A3 sheet. The earlier entry's
   point 4, met again.

About 22 calls (`get_server_status`, `search_library_symbol`, `get_symbol_primitives` 3,
`get_project_info`, `get_schematic_data`, `edit_schematic` 3, `check_schematic` 3,
`get_screenshot` 3, `get_erc_violations` 2, 4 `run_altium_script`); none failed in the
server.

Sorted into A72 (1), new; A69 (2, 3), new; A61 (4), new; A60 (5), new.

**2026-11-20: two library symbols drawn again in a project's style, three parts swapped onto them, a connector symbol restyled in two libraries**

Release `bin\0.7.0-20261115-172812`.

1. The missing `IsNotAccesible=T` on a placed part's body (the 2026-11-19 entry's point 1,
   "not reproduced" then), reproduced: one `edit_schematic` call with three
   `place_component` from a project `.SchLib` (two of a 16-pin symbol, one of an 8-pin
   symbol, both made minutes before by `create_schematic_symbol`, each body a rectangle
   and a line). The two 16-pin parts carried the flag on both body primitives; the 8-pin
   part on neither, so a click took its rectangle. Reported success. Found only by reading
   the saved file. The same read of the project's other sheets, drawn earlier by
   `build_schematic` and `edit_schematic`, found 19 more parts without it (a 28-pin IC's
   rectangle, diodes' six lines each). Workaround held again: `PinsMoveable` True then
   False inside `PreProcess`/`PostProcess`, saved, flag set. Local as before: set it in
   `place_component` and `build_schematic`, and `check_schematic` reporting it.
2. `create_schematic_symbol` cannot set the symbol's Comment or add a parameter: the
   symbols came out with Comment `*` and no designator prefix or part-number parameter,
   where the library's own symbols carry them. Comment set by `run_altium_script` on the
   library (`Comp.Comment.Text`); the part number set on the placed parts by
   `edit_schematic` `set_parameter` instead, since the sandbox says never to register
   objects into a library. Local: `comment` and `parameters` [{name, value, visible}]
   arguments. New.
3. `get_screenshot` for `sch` has no zoom: the earlier entries' point (fit), met again,
   now for a part rather than the sheet. `RunProcess('Sch:Zoom')` and
   `Client.SendMessage('SCH:Zoom', 'Action=Selected', 255, Client.CurrentView)` with three
   parts selected both left the view where it was. The parts were checked by data instead.
   Local: `zoom_to` designators for `sch` as for `pcb`. Met again.
4. Swapping three parts onto a symbol of other geometry with every pin where it was: one
   `edit_schematic` (3 `delete_component`, 3 `place_component` at the old origin plus the
   offset between the two symbols' origins, 3 `set_parameter`), then `move_text` for the
   designators `check_schematic` suggested; nets unchanged against the reference netlist.
   Held.
5. `create_schematic_symbol` with `footprints: ["<name>"]` (no library) reported the
   footprint linked, `problems` empty, but the parts placed from the symbol had no
   footprint in Altium: the footprint was in an installed vendor `.PcbLib`, not in the
   project's libraries, and the link held no location. Found by the owner. Fixed by
   setting `DatafileLink(0).Location` to the `.PcbLib` path on the library symbol and on
   the placed parts by `run_altium_script`. Reported success with a wrong result. Local:
   resolve a name-only footprint at creation and put it in `problems` when no project
   library holds it, or fill the location from the installed library that does. The
   caller's error too: the library path should have been given. New.

6. Point 1 met a third time, later the same day: one `edit_schematic` `place_component`
   of a 2-pin symbol (four arcs) left all four body primitives without the flag. So it is
   not one symbol's fault: of six parts placed by `place_component` today, three came in
   without it. Fixed by the same toggle.
7. The owner asked to stop the resident bridge. No tool does it; done by writing the
   `stop` file in `resident\<tag>\` as the README describes, and `get_server_status`
   then showed no window. The next call started it again. Local: a `stop_resident` tool,
   or a line in `get_server_status`'s description saying how. New.

About 40 calls (`get_server_status` 2, `get_symbol_primitives` 6, `get_schematic_data` 2,
`create_schematic_symbol` 2, `edit_schematic` 2, `check_schematic` 2,
`get_erc_violations`, `get_screenshot` 4, 13 `run_altium_script`); one script failed on
"Undeclared identifier: IsNotAccesible", as the earlier entry said it would.

Sorted into A71 (1, 6), new; A65 (2), new; A60 (3), new; A66 (5), new; A34 (7), part (f). Not filed (4): a swap that held, a lesson.

**2026-11-22: token cost of seventeen design sessions, measured from their transcripts**

Release `bin\0.7.0-20261115-172812` (the sessions of 2026-11-18 to 20).

1. Read from the `usage` of every reply in the transcripts of seventeen schematic and
   library sessions that called the server: 343.5M tokens of context sent in all, peaks of
   160k to 420k context, and one session of 208 turns, never compacted, that grew from 71k
   to 880k and sent 99M by itself. Most of that is the session's length, every turn sending
   the whole context again; the server's results are the part that is its own. Where they
   were largest, in characters of result summed over the seventeen sessions: A49 met again,
   `get_erc_violations` up to 105k in one session (6 calls) and 76k in another (2 calls);
   A46 and A58 met again, `build_schematic` 142k of results and 171k of input over 14 calls
   in one session, the inline sheet going in and the whole pin map coming back each time;
   A57 met again, `get_symbol_primitives` and `get_footprint_primitives` 20k to 44k in a
   session each, `get_project_components` 63k in one (7 calls). Seven `get_screenshot`
   images in one session were next to nothing beside them. Lesson: these four items are
   where the server's share of a design session's cost sits; a summary by default with the
   detail on request (A49's proposal) is the pattern for each.

Sorted into A49 (1), met again; A46 (1), met again; A58 (1), met again; A57 (1), met again.

**2026-11-23: scenario test of a release grouping ERC results, leaving out suppressed violations and refreshing the compile (A49, A50, A48)**

Release `bin\0.7.0-20261123-001227` (build `0.7.0-ad25-20261123-001227 891ee59`), Altium
Designer 25, resident bridge `this_build` from the first call. 30 calls, 0 errors, 30.4k
characters of results (10 `get_erc_violations` 1.1k to 1.8k each, 15 `run_altium_script`).

1. A49, held. A test project of eight copies of one small sheet (net scope set so each
   sheet keeps its own nets): 400 violations, 239 listed in 5 groups, 161 suppressed.
   `get_erc_violations` returned 1.6k to 1.8k characters; the same reply in the old
   format, built from the full-list file, is 45k. Group counts sum to `total` and to
   `errors` (235) and `warnings` (4); `compile=false` gives the same groups; the full-list
   file holds all 400, each marked. Reported success, rightly.
2. A49, small: `first` often holds one text three times. A violation's detail does not
   name its sheet, so on repeated sheets the first three of a group read the same
   ("Net X has only one pin (Pin J1-4)" x3, "Duplicate Net Names Wire X" x3): two of the
   three lines tell nothing. Local: the first three distinct details, or the sheet with
   each. New.
3. A50, held. A sheet with 23 active no-ERC markers (`SuppressAll`) on unused connector
   pins: earlier releases listed 23 "Nets with only one pin" errors there (27 in all), and
   a test baseline had counted them as real; now `total` 4, `suppressed` 23, and Altium
   counts exactly 23 active markers. With the markers removed from four of the eight
   copies of item 1 (and the project reopened, see 5), 92 of those errors moved from
   `suppressed` to the list. A second project with no markers: 5 warnings, 0 suppressed,
   as before.
4. A48, held for edits. A placed part's current footprint renamed through its
   implementation by script, no notices, modified flag left false:
   `get_project_components` gave the new name; the control, the same edit read through a
   script's own `DM_Compile`, gave the old one. A custom sheet size of 2000 x 2000 mil set
   directly: `get_erc_violations` gave 100 "Object not completely within sheet
   boundaries". The sheet's and the project's modified flags stayed 0 through both tools.
5. A48 does not reach objects a script removed. A no-ERC marker removed with
   `RemoveSchObject` inside `PreProcess`/`PostProcess` and no notice for the removed
   object, sheet open: `get_erc_violations` still compiled it in, its violation still
   suppressed. At scale: 92 markers removed from four open sheets and the sheets saved,
   `suppressed` stayed 345 over two calls; only after the project was closed and reopened
   did it read 161 with 92 more listed. A marker removed with
   `SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast,
   SCHM_PrimitiveRegistration, O.I_ObjectAddress)` after the removal came through at once.
   Reported success with a stale result. The refresh sends end notices for the objects the
   sheet still holds, so a removed one is never named. Local: the removal notice in
   `run_altium_script`'s description beside the one for new objects, and a usage line
   under A48; or a check of the compile's object count against the sheet's. New.
6. Lesson, sandbox: an object stored in `List1.AddObject` and read back as
   `List1.Objects[j]` is not the interface. `Doc.RemoveSchObject(List1.Objects[j])` ran
   with no error and removed nothing (the script reported 23 removed per sheet, the sheets
   saved with all 23), and `List1.Objects[j].I_ObjectAddress` failed "Undeclared
   identifier: I_ObjectAddress", the sandbox's diagnosis reading it as a call on nil.
   Re-iterating for the first object each time worked. Reported success with nothing done.
   Local: a line in the description that `List1..3` keep strings, not objects. New.
7. At the start, the project Altium had in focus, a user's design (not a test project),
   was modified, its document list holding three `PCBn.PcbDoc` and one `Sheet1.SchDoc`
   with no path, unsaved; and the Projects panel held two `MCPResident.PrjScr`, this
   build's and an earlier tag's. Left as found. The pathless sheet is A26's leftover again;
   the three pathless boards are new of their kind (some tool or test made boards while a
   user's project had focus). A26, A34, met again.

Sorted into A74 (2), new; A48 (5), failed; A75 (6), new; A26 (7), met again; A34 (7), met again; A44 (7), met again. Held: A49 (1); A50 (3); A48 (4).

**2026-11-23: scenario test of a release listing distinct ERC details and telling scripts to send the notice for a removed object (A74, A48 (b) in part)**

Release `bin\0.7.0-20261123-031122` (build `0.7.0-ad25-20261123-031122 6aa0661`), Altium
Designer 25. 37 calls, 0 errors, 31.0k characters of results (14 `run_altium_script`, 13
`get_erc_violations` 0.6k to 2.1k each).

1. A74, held. On eight copies of one small sheet, checked against the full-list file where
   it was read: groups of 35 (5 distinct texts), 127 (28) and 92 (23) each gave three
   different lines where their first three violations were one text; a group of 4 with one
   distinct text gave one line and `count` 4. No `first` repeated a text in any of the 13
   replies, the group counts summed to `total` in each, and `compile=false` gave the same
   groups.
2. A48 (b), the part built held: the notice the description names
   (`SCHM_PrimitiveRegistration` naming the object just removed) is enough. 92 no-ERC
   markers removed by script from four open sheets (4, then 88 in one process per sheet),
   nothing saved: the next `get_erc_violations` followed each time (`suppressed` 345, 337,
   161). Saved, the project closed and reopened: the same list of errors and suppressed
   violations. The notice worked for a marker sent inside the process and after it, and
   for a removed part inside it (`get_project_components` dropped it at once).
3. A48 (b), still open as written: with no notice a removed marker stayed compiled in
   (its violation still suppressed) and a removed part stayed listed (15 components where
   the sheet held 14), both reported success with a stale result. The item's usage (save
   the sheet, close it, open it again) cured both, so it holds for a part too, which the
   item marks as not probed.
4. A48 (b), no gap seen in the server's own removals: `edit_schematic`'s `delete_at` of a
   no-ERC marker and `delete_component`, unsaved, were both in the next compile. A48's
   refresh for edits held again (a footprint and a sheet size set by script with no
   notice, the modified flags still 0).
5. New, small, cause not looked for: Altium's component revision warnings ("Can't perform
   revision status validation: Failed to connect to server") come and go between compiles.
   In 2 of 12 compiles all four were absent: `total` 235, then 239 for the same sheets
   after the project was reopened; on another copy 1, where 5 was expected. Reported
   success. Lesson: compare two compiles by `errors` and their groups, not by `total`.
6. New, small: after the test's projects were closed by script, the focused project was
   the resident's own `MCPResident.PrjScr` (Free Documents at the start, the resident not
   yet started), which is what a tool called without `project_path` takes. Seen in a
   workspace read, no tool called so. Bears on A34.

Sorted into A76 (5), new; A48 (2, 3, 4), checked; A34 (6), met again. Held: A74 (1).

**2026-11-23: scenario test of a release mapping pins by number, taking spec files, placing parts of multi-part symbols, leaving the focused project as found and setting a placed part's footprint (group 2)**

Release `bin\0.7.0-20261123-103915` (build `0.7.0-ad25-20261123-103915 8f57314`), Altium
Designer 25. 42 calls, 0 errors, 39.6k characters of results (14 `run_altium_script`, 8
`build_schematic`, the largest 9.5k: a map of 162 pins with no wires).

1. A46, held. A build with no wires of five parts (two 2-pin parts, a 2-pin part, a large
   multi-part FPGA symbol as part A and another as part B) gave `pin_map` keyed by number:
   162 pins, 32 of one part's pins sharing the name `I/O` all kept, each point equal to the
   saved file's pin end. With wires: `pin_counts` and `pin_map_file` only (1.3k characters),
   the file's points equal to the sheet's.
2. A58, held. `build_schematic(spec_file=...)` built a sheet into a project from a file (two
   parts, a parameter that is not ASCII, two wires, a net label, a power port, a note), each
   read back from the saved file; `edit_schematic(spec_file=...)` in mm moved a part and
   placed a no-ERC marker, saved. Refused before Altium: a relative `spec_file`; a file
   holding `wire` ("not an argument it can give"); `wires` inline and in the file; `unit`
   inline and in the file for `edit_schematic`.
3. A45, held. A symbol saved showing part C was placed as part A with no `part`, and
   `warnings` named parts B, C; `part="B"` placed part 2 only; `place_component` with
   `part="C"` placed part 3; `part="G"` refused in both tools ("has no part G (its parts are
   A to C)"), in the build as a missing part.
4. A45, new, failed: the parts of one component placed by the two tools do not compile as
   one. Part B placed by `build_schematic` and part C, same designator and library, by
   `edit_schematic` `place_component` on the same sheet: ERC "Duplicate Component
   Designators" for it and "unused sub-part(s) (1) and (2)" and "(1) and (3)", and
   `get_project_components` lists the designator twice. Parts B and C both placed by
   `place_component` compile as one. In the saved file the build's part has
   `DESIGNITEMID` set, `SOURCELIBRARYNAME` `*` and no `LIBRARYPATH`; `place_component`'s
   has `LIBRARYPATH` and `SOURCELIBRARYNAME` the library's file name and no
   `DESIGNITEMID`. `edit_schematic`'s `warnings` treated them as one component ("part A
   not placed on this sheet"). Reported success. Local: one way of filling the library
   fields in both tools. New.
5. A26, held. Another project focused (unmodified, its board in front): a build into a new
   project (twice), a build with no `project_path` (the sheet a free document), and a
   build into the new project with a missing part (the sheet left a free document, named
   in the error, the target project unchanged) each left the focused project's flag 0,
   its four documents, and its files' md5 as they were. `detached_from` is the full path,
   `sheet` the path saved.
6. A26, A61, new, small: after a `build_schematic` the focused project is Free Documents.
   The symbol library the build used, already open, is left in front, where the other
   project's board was before. A tool called without `project_path` next reads Free
   Documents (`get_project_info` did). Not reported in the result. Local: the document
   that was in front shown again at the end.
7. A27, held. A footprint given for a symbol whose library footprint is current became
   the only current one (added by name, no library), the library's mark gone; a name the
   symbol already holds, given in another case, was made current, not added again.
8. A71, held. A symbol shown in the library editor while placed, by `build_schematic` and
   by `place_component`: every body graphic of both parts `IsNotAccesible=T` in the saved
   file, as on every other part placed in the test.
9. A56 (a), held. `set_footprint` made the footprint given the only current one, linked to
   the `.PcbLib` given (`MODELDATAFILE0` in the saved file), the part's other three kept
   not current; a footprint the part already had was linked to the new library, not added
   twice. Refused before Altium, the whole call: a `.SchLib` as the library, a footprint
   the saved `.PcbLib` does not hold, a library not there. An unknown designator failed
   that operation only, the rest applied.
10. Recipes and A75, held for the file: `run_altium_script`'s description names the recipes
    file by a path that exists, and says `List1..3` keep strings. Three recipes run as
    written, placeholders filled: A55 on a project not focused gave its flag and three
    documents, as the build had them; A34 (f), the `stop` file closed the form within
    about 7 s and the next call started it again, the file gone; A52 with `eNoERC` on a
    sheet with one marker: the next compile dropped it (`suppressed` 1 to 0, the
    single-pin violation it hid listed). Small: A52's section says the script "does not
    mark the sheet modified", but the sheet was modified after it (flag set, listed in
    `unsaved_in_altium`), as the notice does. Local: that sentence corrected.

Sorted into A77 (4), new; A61 (6), met again; A78 (10), new; A34 (10), checked; A52 (10), checked. Held: A46 (1); A58 (2); A45 (3); A26 (5); A27 (7); A71 (8); A56 (9, 10); A75 (10); A55 (10), usage.

**2026-11-23: scenario test of a release trimming library reads, resolving name-only footprints, keeping footprint descriptions, opening a symbol library as one, making empty libraries, fitting a sheet's capture and filling a placed part's library fields one way (group 3)**

Release `bin\0.7.0-20261123-140004` (build `0.7.0-ad25-20261123-140004 049670b`), Altium
Designer 25. 49 calls, 0 errors, 49.0k characters of results (19 `run_altium_script`: open,
close, flags, A70's and A52's scripts; the largest 8.7k, a dump of two footprints).

1. A57, held. Inventory mode gives `name`, `description` and `pins` (or `pads`) per entry,
   one a line: 39 symbols 2.9k characters, 12 footprints 1.2k. Several comma-separated names
   (any case, spaces after the comma) dump each into `symbols` / `footprints` with
   `symbol_count` / `footprint_count` and `not_found` for the missing one; a symbol whose
   own name holds a comma (`<word>, 2-Pin`) is dumped whole. The libraries at hand were
   small (39 symbols, 12 footprints), so the size of an inventory of hundreds is the fork's
   live test's measure, not this one's.
2. A41, held. A library made from a 2-layer board of 16 components (12 patterns): the six
   footprints whose components carry a description have it in the saved file, each equal
   to the one in a library made from the same board by Altium's menu; the six without
   stay empty in both. With `footprints` (three names in mixed case): the same for those
   three. `problems` [] both times.
3. A66, held. `create_symbols_batch` with `FOOTPRINT|<name>` and no library: linked to the
   saved `.PcbLib` of the symbol library's project that holds it, current, `problems` [].
   `create_schematic_symbol` with three names: one held by that `.PcbLib` (given in lower
   case) linked to it and current; one held only by an installed `.IntLib` and one held
   nowhere both linked by name, each with its line in `problems` ("... is in no saved
   .PcbLib of the project or installed in Altium; linked by name only (give its library)").
   The saved library holds the same. Small: the model name is stored as typed (lower
   case), not as the library has it; the compile lists the part's footprint in that case.
   Whether a board update resolves it was not tried.
4. A70, held. `OpenSchDoc` on a closed `.SchLib`: ObjectId 33, kind `SCHLIB`, unmodified.
   The same file opened first as a sheet by script (`Client.OpenDocument('SCH', ...)`):
   the helper returned the sheet (ObjectId 32) and logged "is open as a schematic sheet, not
   a library; close it unsaved and call again"; `create_symbols_batch` refused, "... - it is
   open as kind SCH (a schematic sheet, not a library; close it unsaved and call again) -
   nothing was created or edited". Closed unsaved as the message says, the same batch
   created the symbol; the file on disk unchanged (md5).
5. A28, held. Another project focused (unmodified, its board in front):
   `add_project_document(create=True)` made an empty `.SchLib` (`detached_from` that
   project, whose files kept their md5) and an empty `.PcbLib` in the project named, both
   in its saved `.PrjPcb`, both read back with 0 symbols / 0 footprints; a second `create`
   refused ("A file already exists ... not overwritten"). One footprint by
   `create_footprints_batch` and one symbol by `create_symbols_batch`, saved, closed and
   read again: each library holds only that one (no `Component_1`, no `PCBComponent_1`).
6. A60 (a), held. A sheet zoomed in three times by `SCH:Zoom` `Action=ZoomIn`, then
   `get_screenshot(view_type="sch", zoom_to=[<a part>])`: the whole A4 sheet, its border
   and title block, in a 2418 x 1308 image of the whole window (the panels on the right
   not cut), and `warnings: ["zoom_to is for PCB only; the sheet was fitted whole"]`.
7. A77, held. Part B of a multi-part symbol by `build_schematic` and part C, same
   designator and `.SchLib`, by `edit_schematic` `place_component`: one component in
   `get_project_components`, no "Duplicate Component Designators", only "unused sub-part(s)
   (1)" for the part not placed. The saved file gives both parts the same `DESIGNITEMID`,
   `SOURCELIBRARYNAME` (the library's file name) and `LIBRARYPATH`.
8. A78, held. A52's section now says the script marks the sheet modified; run on a saved
   sheet with one no-ERC marker, the flag went 0 to -1, the sheet was listed in
   `unsaved_in_altium`, `suppressed` 1 to 0.
9. New, small: `build_schematic(project_path=P, sheet_path=...)` while P itself is the
   focused project returns `detached_from: P`, the project the sheet was added to, as if
   it had been taken out of another one. The sheet is in P and in its saved file; only the
   field is wrong. Bears on A26.
10. Lesson, the memory guard: at the session's start Altium held 3.7 GB (running since
    the release's live tests) and every bridge call was refused ("Altium is using 3.7 GB
    of memory ... restart it"), the script that would list each open document's unsaved
    flag too, so what was unsaved could not be read before the restart. Done instead:
    `get_project_info` on the focused project (clean), files of the open projects hashed,
    Altium's main window closed (no save prompt, 6 s), started from its exe; hashes equal
    after. A session starting on an Altium of a long live run should restart it first.

Sorted into A79 (3), new; A80 (9), new, bears on A26; A81 (10), new. Held: A57 (1); A41 (2); A66 (3); A70 (4); A28 (5); A60 (6), (a) only; A77 (7); A78 (8).

**2026-11-23: setting up an existing empty board: outline, stack, mounting holes**

Release `0.7.0-20261115-172812`.

1. `set_board_shape` (A25, met again in another form): on a saved empty board, opened by
   script, the outline was moved from Altium's default 152.4 x 101.6 mm at (25.4, 25.4) to
   160 x 100 mm at the origin; reported success and the board shape read back right, but
   the board's `Default Layer Stack Region` (a region on Multi Layer, kind 3) stayed on
   the old outline, drawn as a dashed box over the new shape, half the board outside it.
   Not saved and reopened, so whether a reopen rebuilds it is not known. Workaround by
   script: `R.SetOutlineContour` with the new outline inside BeginModify/EndModify; read
   back right, the dashed box on the outline. Proposed: the tool sets the default stack
   region's contour to the new shape too, or reports it as differing.
2. Missing tool: a free pad (mounting hole, NPTH or plated) is placed only by
   `run_altium_script`; `place_copper` takes tracks, arcs, vias, fills, regions and pours,
   not pads.
3. A11, met again: no tool runs the ECO; the parts go onto the board by hand.

Sorted into A25 (1), met again; A101 (2), new; A11 (3), met again.

**2026-11-23: placing about 270 parts on a four-layer board from an offline plan**

Release `0.7.0-20261115-172812`.

1. `run_drc` on a placed, unrouted board: Un-Routed Net violations fill Altium's 500 limit
   first (`complete: false`, said plainly), so the Clearance and Component Clearance rules
   never appear in the report, with or without `rules: ["Clearance", "Component
   Clearance"]` (`listed_by_rule: {}`, `matching_count: 0`). As the description says (the
   whole check runs), but the tool cannot check placement clearances before routing.
   Missing: an option to leave rule kinds out of the run (Un-Routed Net here), or to raise
   Altium's limit for the call. Workaround: `check_placement` only.
2. `run_drc`, first call: `"deleted": false, "delete_error": "[WinError 32] The process
   cannot access the file ... Design Rule Check - <board>.html"`; the call had made the
   output folder, and folder and `.html` were left behind. A second call then reported
   `"deleted": true, "restored": true`, and the `.html` of the first call was still there;
   removed by hand with its folder. Reported success both times. Proposed: retry the delete
   after the report's document is closed, or say in the result that the folder the call
   made is left.
3. `check_placement` lists as violations (`bounding_box_overlap`) pairs whose measured
   `distance_mils` is 35 to 174, well over the 6 mil asked: the boxes of two footprints
   reach far past their pads because of a text on a mechanical layer. 14 of 25 violations
   were these. Expected: a pair measured at or over the clearance is not a violation, or
   is listed apart as box-only.
4. Missing: a component's bounding rectangle relative to its origin. `get_component_data`
   gives `width` and `height` only, and connectors, module sockets and SOT-223 are far
   off-centre. Done in one `run_altium_script` call for all parts, the variable typed
   `IPCB_Component` and `BoundingRectangleNoNameComment` read into a `TCoordRect`: the lint
   let it through (it refuses the same read through an `IDispatch` variable) and Altium ran
   it. Bears on A53 only as a note that the typed form passes.
5. Wasteful: `place_components` returns every placed part with x, y, rotation, layer and
   locked: three calls of about 90 parts returned some 45k characters that repeat the
   request. A count, plus only the parts whose final position differs from the one asked,
   would do.
6. Lesson: `get_layout` over the whole board with `include_pads` and `out_file` gave every
   pad with its net in one call, enough to plan the whole placement offline (overlaps
   checked against the boxes of point 4) and send it in three `place_components` calls;
   `check_placement` on all 296 parts after, one call.

Sorted into A95 (1), new; A96 (2), new; A97 (3), new; A98 (4), new; A105 (5), new. Nothing to file (6): held.

**2026-11-23: a second board's project library made from the first's, five schematic sheets built and a hierarchy of eight sheets under a top sheet**

Release `0.7.0-20261115-172812`.

1. A63 met again, (d) with its scripts: a symbol library and a footprint library made as
   file copies of another project's, then pruned by `run_altium_script`: ten symbols removed
   by `RemoveSchComponent` (a bounded `for` of 12, each pass a fresh `SchLibIterator`
   finding the next name in a drop list), five footprints by `RemoveComponent` the same way
   (the library made current with `Client.OpenDocument('PCBLIB', path)` and
   `Client.ShowDocument`, checked by `PCBServer.GetCurrentPCBLibrary.Board.FileName` before
   any removal), each followed by `SaveDoc`. Held: the listing after the removal showed what
   was kept, and the files shrank on disk (symbols 70 kB to 45 kB, footprints 2.5 MB to
   1.6 MB). In the same symbol script, `DatafileLink(0).Location` set on each kept symbol
   whose footprint pointed at the source project's library, held. Not done: a read-back from
   disk in a later session, which the item asks for before a recipe.
2. No item found: setting a placed part's footprint. A part placed from a vendor symbol
   library carried the vendor's footprint name; it was relinked to the project library's
   footprint by `run_altium_script`, the part's PCBLIB implementation changed in place
   (`ModelName`, `DatafileLink(0).EntityName`, `DatafileLink(0).Location`, between
   `SCHM_BeginModify` and `SCHM_EndModify`), held, `IsCurrent` true after. One call; a
   `set_footprint` op in `edit_schematic` would take it.
3. A53 (b) met again: a script writing harness connectors, sheet symbols and title-block
   parameters into eight sheets in turn, one `PreProcess`/`PostProcess` pair per sheet at
   run time, refused with "1 PreProcess but 2 PostProcess call(s)"; `skip_lint=True` ran
   it, no group left open.
4. Wasteful, the caller's pattern but the tool's result: that script called `SandboxLog`
   once per input line, 297 lines, and every step came back in `steps`, about 7 k
   characters of a result read once. Lesson: log per document, not per line. Local, if
   wanted: cap `steps` in the result (first and last N, the count) when the script
   succeeded.
5. A62 met again: the project option that lets sheet entries name nets had to be turned off.
   Done by closing the project by script (`ResetParameters`,
   `AddStringParameter('ObjectKind', 'FocusedProject')`, `RunProcess('WorkspaceManager:CloseObject')`
   after `Client.ShowDocument` of one of its sheets; no save prompt, the project gone from
   `DM_Projects` after), editing `AllowSheetEntryNetNames=0` in the `.PrjPcb`, and reopening
   with `get_erc_violations(project_path)`. Held: the compile after named each net by its
   label only.
6. A47 met again: sheet size (A3), title block on and the title-block parameters of eight
   sheets set by `run_altium_script` (`SheetStyle`, `TitleBlockOn`, document parameters).
7. A51 met again: two net labels placed by `build_schematic` at a wire's right free end hung
   off it; `check_schematic` flagged them (label_justification), fixed by `delete_at` and
   `add_net_label` with `justification` 2 in `edit_schematic`.
8. A60 met again, a workaround: before each `get_screenshot(view_type='sch')` the sheet was
   shown and fitted by `run_altium_script` (`Client.ShowDocument`, then `ResetParameters`,
   `AddStringParameter('Action', 'Document')`, `RunProcess('Sch:Zoom')`), one call a sheet.
   Held on six sheets.
9. Lesson: a flow-through ESD array drawn with its two pins of one line on either side (pins
   1 and 6, 3 and 4, joined inside the part) gave two nets per line, the connector side
   unnamed; `check_schematic` and ERC are silent on it, the netlist comparison against the
   source table found it. A net label of the same name on both sides joins them.

Sorted into A63 (1), a line in (d); A53 (3), met again; A105 (4), new; A62 (5), met again; A47 (6), met again; A51 (7), met again. Before its fix: A56 (2); A60 (8). Not filed (9): a design lesson, a part's pins of one line not joined on the sheet, not the server's.

**2026-11-23: two sheets drawn onto existing sheets, eight library symbols and a footprint**

Release `0.7.0-20261115-172812`.

1. No item found: `edit_schematic`'s `place_component` and `move_component` do not say in
   which order `rotation` and `mirror` apply. Altium rotates first, then mirrors in x: a
   three-pin part placed at `rotation` 90 with `mirror` true had the two pins a layout
   expected below its origin land above it (a pin at symbol (400, 300) ends at (300, 400),
   not (-300, -400)). Reported success; `check_schematic` found it as 8 dangling wire ends
   and 8 wires through bodies on four parts; fixed by `move_component` to `rotation` 270,
   `mirror` true. `build_schematic`'s `orientation` and `mirror` are not described either.
   Local: one sentence in both descriptions ("rotated first, then mirrored about the
   part's vertical axis"), and the pin offsets after each in `build_schematic`'s
   `pin_map`, as it gives now; `edit_schematic` returns none, so a caller placing parts
   there cannot check before the sheet check.
2. A60 met again: `get_screenshot(view_type='pcb')` with a footprint library in front
   answered "Failed to focus the correct document type: No PCB document found in any open
   project"; a new footprint's 3D body could not be looked at. The model's size was read
   from its STEP file instead (the `VERTEX_POINT`s' extent).
3. A63 and A64 met again: a vendor footprint wanted with new pads and its embedded 3D
   model. No tool copies a footprint with its body between libraries or extracts the
   model. Workaround: the model read out of the library file with olefile (stream
   `Library/Models/<n>`, zlib), the footprint made with `create_footprints_batch` and the
   STEP. A trap: the names in `Library/Models/Data` do not index the streams one to one
   (one record there is not a file name, so the names after it are one ahead); the first
   model taken was another part's, found only by its extent. Match a model by its size or
   by the record's own index, not by counting names. The wrong footprint was removed by
   `run_altium_script` (`RemoveComponent`, no tool) and made again.
4. Wasteful, the caller's: `run_altium_script` refused two library-reading scripts before
   Altium was called ("reading .Corner through an IDispatch variable (P) crashes"), right
   both times; a script that reads lines or rectangles declares its loop variable
   `ISch_GraphicalObject` from the start, or reads them with `get_symbol_primitives`.

Sorted into A67 (1), part (d); A60 (2), met again; A63 (3), part (e). Not filed (4): the lint was right both times, the caller's.

**2026-11-25: a transceiver's part number changed on two boards, and an input circuit redrawn on an existing sheet with four new parts and a symbol copied between project libraries**

Release `0.7.0-20261115-172812`. Note: a release older than the newest in `bin\`
(`0.7.0-20261123-140004`), so points 1 and 3 may be fixed there; the project the session ran
in had kept the older registration.

1. A70 met again (fixed in a later release): `run_altium_script`'s `OpenSchDoc` on a
   closed `.SchLib` opened it as a sheet (`ObjectId` 32, document kind `SCH`); the next
   statement, `SchLibIterator_Create`, failed "Undeclared identifier". After that,
   `get_symbol_primitives(library_path=<that .SchLib>)` answered "No schematic library is
   open (provide library_path or open a .SchLib)" with the path given, twice: the file
   stayed held as a sheet, which the message does not say. Workaround: by script,
   `Client.GetDocumentByPath`, `Modified := False`, `Client.CloseDocument`, then
   `Client.OpenDocument('SCHLIB', path)`: kind `SCHLIB`, `ObjectId` 33, and the library
   edits went through; the file on disk unchanged before that (its date). Proposed: local;
   `get_symbol_primitives` says when the path is open as a sheet, as A70's fix made
   `create_symbols_batch` say.
2. No item found: `get_screenshot(view_type='sch')` returned the schematic library editor
   (the symbol last created, in front) while its result said `captured_kind` `SCH`,
   `captured_document` the sheet asked for, `foreground_confirmed` true; twice, on two
   sheets. Before each, a script had run `WorkspaceManager:OpenObject` on the sheet and
   `Client.CurrentView.OwnerDocument.FileName` named the sheet, yet the sheet had no tab in
   Altium's window. Reported success with a picture of another document. The sheets were
   checked by `check_schematic` instead. Proposed: local; the capture reads the document
   from the window it copied and refuses, or opens the sheet visibly, when they differ.
3. Missing, A67 (a) beside it: `get_schematic_data` gives a placed part's position and only
   `Designator_Prefix` and `Comment`, not its other parameters (manufacturer part number, a
   distributor code), description, symbol name or footprint link; `get_component_data`
   reads the board. Reading those took a script each time (four scripts in the session).
   Proposed: local; `get_schematic_data` lists every parameter, the description, the
   symbol and library, and the footprint models with their library path.
4. A65, scripts proved (saved and read back): in a `.SchLib`, a symbol's `Comment.Text`,
   `ComponentDescription`, `Designator.Text`, and its rectangle's `Color`, `AreaColor`,
   `IsSolid`, `LineWidth` set on the component found by `SchLibIterator_Create`, then
   `SaveDoc`; `get_symbol_primitives` read the new comment and description back. On a
   placed part, `LibReference`, `DesignItemId` and an implementation's `ModelName` set
   between `SCHM_BeginModify` and `SCHM_EndModify` changed a resistor to another package's
   symbol name and footprint with its `UniqueId` kept (so a board update changes it in
   place); the compiled netlist was unchanged.
5. Lesson: Altium started from `X2.EXE` stays "not responding" for about 40 s while it
   loads; `run_altium_script` in that time answers "Not run: Altium is not responding. A
   script or a long command is still running in it ...". Waiting for the process to
   respond with its main window titled was enough. Proposed: usage; the message names a
   start-up as one cause.

Sorted into A90 (2), new; A107 (3), new; A65 (4), a line; A69 (4), a line in (d); A106 (5), new. Before its fix: A70 (1).

**2026-11-25: BOM export and distributor parameters on three multi-sheet projects**

Release `0.7.0-20261115-172812`.

1. Missing, A39 beside it: `write_outjob` writes a new file only from a preset, and the one
   preset (`fab_jlcpcb`) adds Gerber, NC Drill and Pick Place beside the BOM, all connected
   to the container. A BOM-only OutJob took a hand edit of the file: the three other outputs
   removed and the BOM renumbered as output 1. Reported success, as asked. Proposed: local;
   a preset `bom` (or `outputs: ["bom"]` on a new file) that writes only the groups given.
2. Reported success while the result was wrong: after removing only the
   `OutputEnabledN_OutputMedium1` lines of the three unwanted outputs, `get_outjob_settings`
   read them with `connected_containers` `[]`, yet the next `run_output_jobs` (its
   `outjob_reloaded` false, the file not yet open in Altium before `add_project_document`)
   wrote the Gerbers, the drill files and the pick and place into the BOM's folder. After
   the outputs were removed whole, the run (`outjob_reloaded` true) wrote the BOM only.
   Either the read of "connected" is not what Altium runs, or the first run used an older
   copy. Proposed: local; probe which, and make `get_outjob_settings`' `connected` the rule
   Altium applies.
3. Lesson: a BOM run also writes `Status Report.Txt` into the output folder, beside the CSV.
4. Missing, A69 and A65 beside it: no tool sets or adds a placed part's parameters. Four
   hidden parameters (distributor code, manufacturer, manufacturer part number, assembly)
   on 540 parts over 18 sheets took one script, run once per project: parameters found by
   an iterator on the component, changed between `SCHM_BeginModify` / `SCHM_EndModify`, new
   ones from `SchObjectFactory(eParameter)` with `IsHidden`, `AddSchObject` and
   `SCHM_PrimitiveRegistration`, each sheet in `PreProcess` / `PostProcess`, then `SaveDoc`;
   the values read by `TStringList.LoadFromFile` and `Values[designator]`. Proved: the BOM
   output read every value back, the compiled netlist and the ERC unchanged. Proposed:
   local; `edit_schematic` op `set_parameters` {designator: {name: value}}, hidden by
   default, over every sheet of a project.
5. Wasteful: `run_altium_script` takes the script body only, so the same 110-line body was
   sent three times (about 2.5k tokens each), changed in two strings. Proposed: local; a
   `script_path` with `defines` to substitute.
6. Wasteful: `get_erc_violations` returns every violation; checking "no new error" against
   a run before took two full listings of 70 violations (about 7k tokens each) where the
   counts and their groups would do. Proposed: local; `summary: true` gives counts by level
   and type, with the full list behind it.

Sorted into A104 (1), new; A91 (2), new; A69 (4), part (e); A108 (5), new. Before its fix: A49 (6). Not filed (3): Altium's own, a BOM run writes its status report.

**2026-11-25 (second): one parameter set on every part of three multi-sheet projects**

Release `0.7.0-20261115-172812`.

1. Missing, A69 and A65 beside it, the same day's entry point 4 met again, now with
   removal: seven hidden parameters given to 540 parts over 18 sheets, ten other names
   removed, 2801 parameters removed in all (the set's old copies included), by one script. A parameter of a placed part came out by
   `Comp.RemoveSchObject(Par)` followed by `SCHM_PrimitiveRegistration` sent to the
   component's address, between the component's `SCHM_BeginModify` / `SCHM_EndModify`, the
   sheet in `PreProcess` / `PostProcess` and `SaveDoc`, one parameter per pass of a bounded
   loop (removing inside the iterator was not tried). Proved: a read back of every part, the
   BOM output, the compiled netlist byte-identical and the ERC unchanged after; A48's stale
   compile not met. Reported success, rightly.
2. Lesson: a component's `eParameter` iterator gives its parameters in the order they were
   added, but `Comment` always last, whatever was added after it. A set in a fixed order is
   therefore made by removing the old copies and adding all of it anew; a field changed in
   place keeps its old place.
3. Wasteful, the same day's points 5 and 6 met again: the 120-line body sent three times
   (dry run, one sheet, all), changed in three strings; ERC compared before and after by two
   full listings each of 70, 4 and 17 violations (31k characters of 54k the session's server
   results took).
4. A39 met again: `write_outjob` changing only the BOM columns returned the whole settings
   read back, about 3.4k characters a file, three files.
5. A54 met again: the compiled netlist read by the usual `DM_Nets` / `DM_Pins` script, for
   a before and after compare of three projects in one run.
6. Missing, with a workaround: a library footprint's pads cannot be read while the owner
   has Altium in use, every read going through the bridge. The resident was stopped by
   its `stop` file (the window gone in about 3 s; the file left in place, deleted by hand
   before the next call, which then ran normally) and the pads read from the `.PcbLib` on
   disk: `olefile`, the footprint's `Data` stream, pad records (type 2, six length-
   prefixed blocks; designator in block 0; in block 4 x, y at offset 13, top size at 21,
   hole at 45, shape at 49, rotation double at 52, in 1e-4 mil). Matched the datasheets.
   Proposed: local; an offline mode of `get_footprint_primitives` that reads the file, or
   a usage line on stopping and restarting the resident.

Sorted into A69 (1, 2), part (e); A108 (3), new; A39 (4), met again; A54 (5), met again; A34 (6), met again; A109 (6), new. Before its fix: A49 (3).

**2026-11-25 (third): two substituted parts given library entries of their own in two projects, the placed parts relinked in place, every part's library checked against its part number**

Release `bin\0.7.0-20261115-172812` (build line `0.7.0-ad25-20261115-172812 de0620d`).

1. `run_altium_script` (A53, met again, a new form): a script whose first line was a
   `{ ... }` comment, its `var` block after it, was refused before Altium with "'Ws' is not
   declared" for every variable of that block. The same script with the comment moved inside
   `begin` ran. The lint looks for the leading block only at the very top. Reported as a
   refusal, nothing run.
2. No tool copies a footprint between two PcbLibs with its embedded 3D model (nor a symbol
   between SchLibs): `create_footprints_batch`'s `MODEL3D` needs a STEP file on disk, and the
   model existed only embedded. Workaround, 2 calls: the STEP read out of the source PcbLib
   with `olefile` (`Library/Models/Data` holds length-prefixed records, the `n`-th record's
   model in stream `Library/Models/<n>`, zlib-compressed), then `MODEL3D` with the source
   body's rotations, z offset and x/y from `get_footprint_primitives`. The saved body read back
   equal to the source's on every field.
3. `get_footprint_primitives` after that save (reported success, partly wrong): `bodies_3d`
   gave `model_file` as the full path the STEP was read from, and `placement: "not in the
   saved library file"` with rotations and z offset null, though the library was saved and its
   body record holds them (`MODEL.NAME` the bare file name, `MODEL.3D.ROTX` etc. all present,
   read with `olefile`). The lookup seems keyed on the reported name, the full path.
4. A69 (a part swapped in place), met again: a placed part moved onto another symbol and
   footprint keeping its unique id (so an Update PCB changes the footprint in place) by
   `run_altium_script`: `LibReference`, `DesignItemId`, `SourceLibraryName`, `LibraryPath`,
   `ComponentDescription`, then the current `PCBLIB` implementation's `ModelName`,
   `ClearAllDatafileLinks` and `AddDataFileLink(name, path, 'PCBLIB')`. The instance's body
   graphic does not follow the library, so a round rectangle body was replaced by an
   `ISch_Rectangle` (typed variables, the lint refusing `.Corner` on `IDispatch`). Five parts,
   compile and netlist unchanged, saved file read back.
5. `get_screenshot` `view_type "sch"` (A60, met again): after `Client.ShowDocument` of one
   sheet plus `Sch:Zoom` `Action=Document`, the result's `captured_document` named that sheet
   while the image showed another project's sheet, on two tries. Reported success. Checked
   the sheets with `check_schematic` and a read of the saved file instead.
6. Wasteful: `get_footprint_primitives` with no `footprint_name` on a 148-footprint vendor
   library returned the whole inventory (about 20k characters) to learn whether one name was
   there. A name filter or wildcard on the inventory would answer in one line.
7. A useful read-only pattern: one script listing every placed part of every open project
   with its symbol library and the current footprint's `DatafileLink(0).Location` found five
   parts linked to a PcbLib path that no longer exists, which compile and ERC do not report.

Sorted into A53 (1), part (c); A63 (2), part (e); A64 (3), met again; A69 (4), a line in (d); A90 (5), new. Before its fix: A57 (6); A56 (7).

**2026-11-25 (fourth): a read-only survey of three boards before their placement**

Release `0.7.0-ad25-20261115-172812` (build de0620d5), from a subagent, read-only.

1. `get_board_summary` counted 5 free Multi Layer objects on a board where
   `get_layout` with `include_pads` listed 4 free pads; the fifth was not identified by
   any read. Reported as success. The count and the list should agree, or the summary
   should say what the extra object is.
2. No tool lists a board's net classes: `get_pcb_rules` gives the rules and the
   "Schematic Supply Nets" class's members, nothing lists the classes themselves. A plan
   that must know whether classes exist had to leave it unread.
3. `get_screenshot` with `zoom_to` on six connectors spread along two edges of a PCB cut
   off one edge's row: the zoom did not fit the whole set in the frame. Reported as
   success. Related to A60's (b), which is about sheets.
4. Lesson: the tools with no `board_path` (`get_board_summary`, `get_pcb_rules`,
   `get_pcb_layer_stackup`, `get_all_designators`, `check_placement`, `get_screenshot`)
   act on the focused board; a cheap `get_layout(area=[0,0,10,10], board_path=...)`
   first focuses the right one, and held on three boards in one project group.
   `get_layout` refuses an area beyond +-100000 mil (`area must lie within +-100000
   mil`), by design.

Sorted into A25 (1), met again; A103 (2), new; A67 (4), part (e). Before its fix: A60 (3).

**2026-11-25 (fifth): setting up an existing board to four layers with mounting holes, then placing connectors on its edges (a placement run)**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. `set_board_shape` (A25, met again): on a saved board still on Altium's default outline,
   four calls (the width changed three times) each returned the outline and box asked and
   `get_board_summary` agreed; the board's `Default Layer Stack Region` (the free Multi
   Layer object, kind 3) stayed on the old default outline each time. Reported success, the
   region wrong. Workaround by script, `SetOutlineContour` between BeginModify and
   EndModify, once per width change. Same proposal as the earlier entry: the tool moves
   that region too, or reports it. It also answers the 2026-11-25 (fourth) entry's point 1:
   the fifth free Multi Layer object `get_board_summary` counted beside four pads was this
   region, so the summary could name what it counts.
2. `set_pcb_layer_stackup` with an explicit `layers` list (new inner layers carrying
   `layer_name` "GND" and "PWR") worked in one call on a two-layer board: two layers added,
   copper 1.378 / 0.689 mil, 7628 prepreg and 1.095 mm core as the preset gives, names read
   back right, `differences` empty. A `preset` call cannot name the inner layers, so the
   explicit form is the way when they are to be named. Not a fault.
3. Missing tool, again: a free pad (an NPTH mounting hole) is placed only by
   `run_altium_script`; `place_copper` takes tracks, arcs, vias, fills, regions and pours.
4. Wasteful, a script pattern: a `BoardIterator` over `ePadObject` whose loop body moves
   the pad it is on (BeginModify, `Pad.x :=`, EndModify) did not advance: 2000 passes
   (the bound I had set) listed the same two free pads alternately, and a third was never
   reached. Collecting the targets first, destroying the iterator, then modifying fixed it.
   A line in the `run_altium_script` description (do not move objects inside the iterator
   that finds them) would save the retry.
5. `check_placement`'s "clearance" counts the footprint's Mechanical 15 courtyard
   as a primitive: two pluggable terminals 486 mil apart, with 468 mil of silkscreen
   body each, were reported at 1.35 mil, where silkscreen alone is 18 mil apart; the
   `bounding_box_overlap` type appeared first at 480 mil (box 484.65). Correct as the
   description says (every primitive), but a caller choosing a pitch from silkscreen is
   surprised: the result's violation could say which layers the two nearest primitives are on.
6. A script reading `Comp.BoundingRectangle` on a typed `IPCB_Component` returned the box
   with the designator text included (a 463 mil body read 485 mil wide, 638 mil deep): no
   tool returns a part's bounding box, and `get_layout` gives pads only, so edge placement
   by a footprint's real extent needs a script. A `bbox` per component in `get_layout`
   would remove it. Missing tool, new.

Sorted into A25 (1), met again; A101 (3), new; A99 (4), new; A97 (5), new; A98 (6), new. Nothing to file (2): held.

**2026-11-25 (sixth): placing every block of a board in one computed pass (a placement run)**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. `check_placement` reported 17 `bounding_box_overlap` violations whose own
   `distance_mils` was 37-44 (6 asked): a two-pin diode footprint's box is 460 mil wide around
   a 244 mil body, because its Mechanical 13 designator special string sits 229 mil off the
   origin; an LED footprint's box takes a "+" text on the same layer. Correct by the
   description (the box is the parts' outline), but the clearance asked does not decide, and
   nothing in the result says which object made the box. Proposed: name the layer and object
   kind of each box's far edge, or a flag to judge by primitive distance only. New; bears on
   the fifth entry's points 5 and 6.
2. Missing tool, met again (fifth entry, point 6): no tool returns a part's box with its
   offset from the origin. `get_component_data` gives `width` and `height` only, so the box's
   position was worked out from the overlap figures of the violations in point 1. A `bbox`
   (x1, y1, x2, y2 from the origin, at the placed rotation) per component would have saved a
   placement pass and a second `check_placement`.
3. Missing tool: no tool saves a PcbDoc; done by `run_altium_script` with `SaveDoc(path)`,
   which worked (the file's date changed, git saw it modified).
4. Wasteful: `get_component_pins` on ten parts returned about 20k tokens (every pin with
   eleven fields, the parts' 28-pin QFNs and SOICs). One `run_altium_script` writing every
   part's pads, tracks and arcs (102 parts, 1167 lines) to a file, parsed outside, cost one
   short result. An `out_file` option, or a compact form (pin, net, dx, dy), would match it.
   Bears on A83.
5. Lesson: in a script, `FloatToStr` follows the Windows locale; here it wrote a decimal
   comma (`11566,496`), so a dump parsed elsewhere needs integer internal units
   (`IntToStr(Obj.x - Board.XOrigin)`) or the comma handled.
6. Not a fault: 92 parts moved in one script (`Comp.Rotation :=` then `Comp.MoveToXY`
   between `PCBM_BeginModify` and `PCBM_EndModify`, inside one `PreProcess`/`PostProcess`)
   landed within 0.0005 mil of the computed plan, pads read back by a second dump; far
   cheaper than 92 `set_component_position` calls.

Sorted into A97 (1), new; A98 (2), new; A88 (3), new; A105 (4), new; A100 (5), new. Nothing to file (6): held.

**2026-11-25 (seventh): fine-tuning a placed board, eight parts moved (a placement run)**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. Missing tool, met again (sixth entry, point 3): no tool saves a PcbDoc; done by
   `run_altium_script` with `SaveDoc(path)`, which worked (git saw the file modified).
2. Wasteful, met again (sixth entry, point 4; bears on A83): `get_component_pins` on 13
   parts (two SOICs, a SOIC-8, a 14-pin header, nine two-pin parts) returned about 12k
   tokens, where the pin order of the two ICs was all that was needed. A compact form
   (pin, net, x, y) or `out_file` would match `get_layout(include_pads, out_file)`, which
   gave every pad of the board to a file for one short result.
3. Not a fault: `set_component_position` with a rotation landed each part exactly (pads
   read back by `get_layout`), and `check_placement` on all 102 parts answered in one call
   (209 close pairs measured, 0 violations).

Sorted into A88 (1), new; A105 (2), new. Nothing to file (3): held.

**2026-11-25 (eighth): a read-only check of a placed board against placement figures (outline, corners, holes, barrier, repeated blocks)**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. Missing tool: no read gives a placed part's extent with its position. `get_layout`'s
   components carry x, y and rotation only; `get_component_data` gives `width` and `height`
   (in the board's frame, rotation applied) but not where the box sits against the origin,
   which on a connector or an asymmetric body is not the pad centre; `get_component_primitives`
   lists primitive types, layers and sizes but no coordinates. Checking every part inside
   the outline, clear of the corners and of the mounting holes therefore assumed each box
   centred on its pads' extent, an estimate. `run_altium_script` was not tried: its lint
   refuses `.BoundingRectangle` through an IDispatch variable. Proposed: the box
   `[x1, y1, x2, y2]` (courtyard or the bounding rectangle `check_placement` already uses) in
   `get_layout`'s components or `get_component_data`.
2. Not a fault: `get_layout(area, include_pads, out_file)` gave all 102 parts and 312 pads,
   each with its net, to a file for one short result, enough to compute cap-to-pin
   distances, block distances and the repeated blocks' offsets outside; `check_placement`
   on all 102 in one call (209 close pairs, 0 violations).

Sorted into A98 (1), new. Nothing to file (2): held.

**2026-11-25 (ninth): two parts of a placed block moved and turned, then the whole board checked (a placement run)**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. Wasteful: `check_placement` has no "all parts" form. Called with no designators and
   nothing selected it answers "No components to check (no designators given and no
   components selected)", as its description says, so checking a whole board took
   `get_all_designators` first and then the 102 names sent back in the call. Proposed: an
   `all: true` argument, or an empty list meaning every part.
2. Missing tool, met again (sixth and seventh entries): no tool saves a PcbDoc; done by
   `run_altium_script` with `SaveDoc(path)`, which worked (the file's time changed).
3. Not a fault: `check_placement`'s `bounding_box_overlap` gave each overlap's x and y size,
   enough to compute the move that clears it in one step (three moves to clean); and
   `get_layout(designators, include_pads, out_file)` gave the block's pads with their nets
   to a file for the distance figures in one short result.

Sorted into A97 (1), new; A88 (2), new. Nothing to file (3): held.

**2026-11-25 (tenth): a board setup that could not start, every call refused by the memory guard**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. A81, met again: at the session's start `get_layout` answered, but `get_board_summary`,
   `get_pcb_layer_stackup`, `get_project_info` and `run_altium_script` (a script that only
   sets a string) were each refused with "Altium is using 3.7 GB of memory (7 GB in the
   machine); its script engine leaks memory on every call and it will run out. Ask the user
   to save their work in Altium and restart it." Nothing could be read, so nothing could be
   checked as saved before a restart. The session's own attempt to close Altium's main window
   was refused by the permission check, so the job did not start. `get_layout` passing while
   the others are refused is itself odd: the guard does not cover every tool, so the refusal
   is not a reliable signal of which calls reach Altium. Proposed, as A81: the guard lets a
   read of the modified flags through; and the refusal names the safe restart (save, close the
   window, no kill).

Sorted into A81 (1), met again.

**2026-11-25 (eleventh): a four-layer board setup, a footprint made from a borrowed one, and connectors placed on a restarted Altium**

Release `0.7.0-ad25-20261115-172812`, from a subagent.

1. The server's memory guard did not refuse anything this time: on an Altium restarted a few
   minutes before, `get_layout` answered "Altium is not responding. A script or a long
   command is still running in it..." for about two minutes while Altium was still loading its
   projects, then every tool worked (about 45 calls in the session, none refused). During
   that time `get_server_status` said `"server": "Running"` with `altium_found` true and
   `last_call` `get_layout` `"why": "alive"`, so it could not tell a session whether Altium
   would answer. Proposed: `get_server_status` says whether Altium answered a probe (a
   `responding` field), so a session waits on that and not on a refused call. Not a fault of
   a result.
2. A25, met again, on an existing board that had been saved and had never been reshaped: after
   `set_board_shape` (160 x 80 mm, from a default 152.4 x 101.6 mm) the board's one free
   Multi Layer object (a region, kind 3) still lay on the old default outline, read by
   `run_altium_script` through the region iterator and `MainContour`. The call reported
   success. Fixed in one script by writing `Cont.x[i]`/`Cont.y[i]` of the four vertices
   inside `PCBServer.PreProcess`/`PostProcess` and `Obj.BeginModify`/`EndModify`; read back
   equal. The usage line of A25 (save, close and reopen first) was not followed and the
   region was wrong all the same, so the region is wrong whenever the shape changes, not only
   on a new board.
3. A37, met again: `set_pcb_layer_stackup` dry run on a 2-layer board, asked for a 4-layer
   stack with explicit layers, gave `would_add` and an empty `would_change`; the real call
   then reported `changed` 18. The dry run is not a reliable list of what changes.
4. Missing tool, met again: nothing places a free pad (a mounting hole) or reads the board's
   free objects. Done by `run_altium_script`: `PCBServer.PCBObjectFactory(ePadObject,
   eNoDimension, eCreate_Default)`, `Plated := False`, `HoleSize`, the three `*Shape` and
   `*XSize`/`*YSize` set to the hole's size, `Board.AddPCBObject` and
   `SendMessageToRobots(... PCBM_BoardRegisteration ...)`; read back by `get_layout(include_pads)`
   (4 pads, hole 125.98 mil = 3.2 mm, no net). `get_board_summary`'s `layer_contents` showed
   the free Multi Layer count going 1 to 5, which was the only check of the region and pads
   together.
5. `run_altium_script`: a script declaring `array[0..3] of Double` in its `var` block was
   refused at compile with `"; expected at Line:214, Char:14"` and `location` line 4, char 6:
   the first number is the line in the sandbox's wrapper file, the second in the caller's
   script, and the tool does not say which is which. DelphiScript here has no usable array
   var; plain variables and an `if` per value worked. Proposed: the compile error gives the
   caller's line only, and a line on arrays in the tool description.
6. `get_footprint_primitives` after `create_footprints_batch` (a footprint with a `MODEL3D`
   record) and a save of the library by `SaveDoc`: `bodies_3d` gave `model_file` as the full
   path of the STEP the body was made from (a scratch path) and `placement` "not in the saved
   library file" with the rotations `null`, though the saved file did hold the model (its
   embedded record, `ROTX=0 ROTY=0 ROTZ=0 DZ=0`, `NAME=<the STEP's name>`, read with `olefile`).
   Already reported for the batch tool (2026-11-19 points 3 and the one after); this is the
   same with the library saved before the read: the read comes from the open document, not
   from the file, so a caller cannot read the saved body's rotations through the tool.
7. Missing tool, met again (seventh and eighth entries): no tool copies a footprint's 3D
   model between two libraries, so the STEP was read out of the source `.PcbLib` with
   `olefile` (`Library/Models/Data` records, the n-th model in stream `Library/Models/<n>`,
   zlib-compressed; the record named the file and the rotations) and handed to `MODEL3D`.
   One call to extract, one to build; the earlier workaround held. A `PcbLib` of 148
   footprints holds the models in a list where the n-th record is found by `NAME=` in its
   text, not by the footprint's name; two models whose names differ by one letter belonged to two different footprints, and the one read first was the wrong
   one (the footprint listing names a model only through `get_footprint_primitives` of each).
8. Missing, met again (fifth entry): no read gives a part's or a footprint's outline box on
   a board. Placing 11 connectors took one `get_footprint_primitives` per footprint (four
   calls, each 3-8 KB, the courtyard tracks read by eye) and the rotation worked by hand
   (rotation 180: the footprint's local y runs the other way; 270 maps local -y to global -x).
   Proposed as before: `get_component_data` or `get_layout` gives each part's courtyard box
   after its rotation.
9. A64 bears on the footprint just made: its courtyard was drawn from another footprint's
   figures by mistake and could be fixed only by making the footprint again (no tool edits a
   track), so it was left, 3.5 mil each side wider than needed.

Sorted into A106 (1), new; A25 (2), met again; A37 (3), met again; A101 (4), new; A100 (5), new; A64 (6, 9), met again; A63 (7), part (e); A98 (8), new.

**2026-11-30: a four-layer board routed by hand-planned copper, with split grounds, inner power pours and a QFN at 0.5 mm**

Release `0.7.0-ad25-20261115-172812`.

1. `route_connections` with `layers: ["Top Layer"]`, `width_mils: 10`, `dry_run: true`, 18 nets
   of a resistor array at a 0.5 mm QFN: `success: true`, 20 routed, 6 failed ("no path keeps the
   clearance"), and the routed ones used `Mid Layer 2` and `Bottom Layer` tracks with 12 vias,
   layers the call did not allow. Two of the vias stood 4 mil from the centre of an 0603 pad of
   the same net, inside it. The routed tracks also carried 0.5 to 2.5 mil stubs at each pad (a
   grid snap), so `check_routing` would have counted right angles. Not used; the nets were
   planned by hand. Reported success with a wrong result (the layer limit ignored).
2. Missing tool, and work lost for it: no tool saves a board, closes it or reopens it, though A38's
   usage asks for exactly that before `run_drc`. A script `Client.GetDocumentByPath(<board>)`,
   `DoFileSave('PCB')`, `Client.CloseDocument`, `Client.OpenDocument` returned "saved, closed,
   reopened; modified=False" with no error, but the file's time on disk was unchanged: nothing
   was written, and the close dropped every edit of the session (about 400 tracks, 250 vias, 8
   pours, 9 rules, 3 net classes), the reopened board as it was before. The sandbox's
   `SaveDoc(<path>)` did write the file (its time changed at once) on the next tries. Rebuilt
   from the session's own plan in about 15 `place_copper` calls. Lesson: read the file's time
   after a save and before any close. Proposed: a `save_document` tool (or an op on an existing
   one) that saves, checks the file was written, and optionally closes and reopens, so A38's
   usage needs no script.
3. A38, met again, and the usage held: after `create_pcb_rule` made three class width rules
   at priority 1 and the `All` width rule fell to 4, `run_drc` gave 156 width violations of the
   `All` rule on 30 and 100 mil tracks ("Target Width = 10mil"); after a save (by `SaveDoc`),
   close and reopen, 0.
4. `run_drc` left a folder in the project: "Project Outputs for <project>" did not exist before
   the first call; twice the result said `"deleted": false` with `delete_error` "[WinError 32]
   ... being used by another process" for the `.html` report, which Altium had open. The folder
   stayed with the report. Workaround: delete by hand once Altium let go of it. Proposed: close
   the report document before deleting it, or report the folder as made by the call.
5. Wasteful pattern: `run_drc` with `rules: ["Minimum Solder Mask Sliver", "Width"]` and
   `max_violations: 100` returned 76,413 characters (about 750 a violation) and was cut by the
   client. A summary mode (counts by rule and by the kinds of the two primitives, via-via,
   via-pad, pad-pad) would have answered the question. Over the session `run_drc` was 87k of
   260k characters of results in 7 calls.
6. `delete_pcb_objects` with `area` matches only objects whose extent, width included, lies in
   the area: an area enclosing a 15 mil track's centreline by 5 mil matched 0 in a dry run.
   As the description says ("lying inside"), but a line saying the width counts would save a
   dry run.
7. Missing: no check of planned copper before it is placed. The session dumped every pad by
   script (designator, pin, net, centre, size, rotation, layer, shape) and checked its
   tracks, vias and fills offline against them and each other: 0 clearance, short or angle
   violations in DRC afterwards for about 650 objects. Proposed: `place_copper` with
   `dry_run` that reports clearance against the board's copper by its rules. Also met: a
   script's `FloatToStr` writes a decimal comma on this machine's locale, so a CSV it writes
   needs the comma read as a point.
8. Lesson, held: `place_copper` with `transform` (`dx`) and `rename_nets` repeated a channel's
   11 tracks seven times and a half-block's 48 tracks and 8 vias once, each in one call,
   exactly where the copies belonged.

Sorted into A89 (1), new; A88 (2), new; A38 (3), met again; A96 (4), new; A105 (5), new; A67 (6), part (f); A110 (7), new; A100 (7), new. Nothing to file (8): held.

**2026-11-30: silkscreen of a dense four-layer board: passive designators hidden, the rest at 40 mil, free texts and a dashed barrier line, vias tented**

Release `0.7.0-ad25-20261115-172812`.

1. `run_altium_script`, a `BoardIterator` over vias (`eViaObject`, `AllLayers`, `eProcessAll`)
   that set `IsTenting_Top` and `IsTenting_Bottom` inside `PCBM_BeginModify`/`EndModify` on each
   via as it walked: the loop guard stopped it after 110 s with 275,148 iterations on a board of
   251 vias (the modify re-inserts the via and the iterator meets it again), and every via read
   back `False`. On one via, `IsTenting := True` and `IsTenting_Top := True` both read back
   `False` at once: AD25 ignores these setters from a script. The guard worked: Altium was free
   and nothing else changed. Workaround: `create_pcb_rule` `solder_mask_expansion` scope `IsVia`,
   `expansion_mils: -30`, which closes every via up to 60 mil and dominates each via
   (`FindDominantRuleForObject`). Lesson: collect the objects first, change them after the walk.
2. Missing option: `create_pcb_rule`'s `solder_mask_expansion` takes `expansion_mils` only, not
   the rule's tented top and bottom; a negative expansion stands in. Proposed: a `tented` value.
3. `check_silkscreen`, `view_silkscreen`, `get_designator_options` and
   `set_designator_positions` (its verify) treat tented vias as open: after the rule of point 1,
   with `refresh: true`, they still report "over 1 open via" and "3.0 mil from via (needs 10.1)"
   and steer the options around vias, though Altium's own Silk To Solder Mask rule (scope
   `IsPad`) does not check vias and its DRC gave 0. Reported as problems that are not. Proposed:
   read each via's mask from the dominant rule and leave tented vias out.
4. `run_drc` run twice on a board left unchanged between the two calls: first 286 violations,
   185 of them Silk To Solder Mask on designators hidden a few calls before by
   `set_designator_positions` with `visible: false`; then, with a `rules` filter, 101 and none on
   hidden designators. After a save, close and reopen the result matched the second (silk
   violations 0 on texts once the remaining footprint silk was dealt with). Both reported
   success. Near A38 (a check before a reopen differs), but no rule priority changed here. Usage
   held: reopen before trusting a DRC.
5. Missing tool: no tool places or moves free silkscreen texts or lines (a board name, a label
   per connector, polarity marks, a dashed line, a pin-1 mark). Done by one
   `run_altium_script` (32 texts and 38 tracks from a list, one undo step) and a second one to
   move a text by 3 mil. Proposed: a `place_silk` tool for texts, lines and arcs on an overlay,
   with a dry run against the silk rules as `set_designator_positions` has.
6. After `run_drc`, the next script's `PCBServer.GetCurrentPCBBoard` returned nil (the report
   had taken the focus): "Undeclared identifier: BoardIterator_Create". Workaround:
   `PCBServer.GetPCBBoardByPath(<board>)`.
7. Previous entry's point 4, met again, with a twist: the first `run_drc` left the report folder
   (`"deleted"` with `delete_error` "[WinError 32]" for the `.html`); the last call reported
   `"deleted": true, "restored": true`, i.e. it put back the first call's leftover as if it were
   an earlier report of the user's. The folder held only that file, deleted by hand.
8. Previous entry's point 5, met again: `run_drc` with `max_violations: 60` returned 54,222
   characters and with `rules` and `max_violations: 500` 93,417, both cut by the client and read
   from the saved file by script. 92 of the 101 were the footprints' own silk against their own
   pads; a summary by rule and by owner (footprint, designator, free object) was all that was
   needed.
9. Previous entry's point 2, the missing save tool: save, close and reopen by the sandbox's
   `SaveDoc`, `Client.CloseDocument`, `Client.OpenDocument`; the file's time on disk read after
   the save: written. Held.
10. Lesson, held: `auto_place_silkscreen` placed 40 of 40 at a fixed 40 mil, but in eight
    identical columns at a fixed pitch its labels sat between columns and read as the
    neighbour's (`check_silkscreen` "reads as ...'s label"). Done instead: `get_designator_options`
    on one column, its spots repeated at the pitch by `set_designator_positions` (`dry_run` first),
    each label set by its edge on the part's side, since a centred label of three characters
    reaches the part on its other side.

Sorted into A99 (1), new; A100 (1, 6), new; A93 (2, 3), new; A92 (4), new; A102 (5), new; A96 (7), new; A105 (8), new; A88 (9), new. Not filed (10): a layout lesson the check caught (`check_silkscreen` named it).

**2026-11-30: fabrication outputs (Gerber, drill, pick and place) for a 4-layer board**

Release `0.7.0-20261115-172812`.

1. `write_outjob` with `preset: "fab_jlcpcb"` on a new file adds and connects a BOM output
   with no way to leave it out: the preset's four outputs are all written, and no option drops
   or disconnects one. A project that keeps its BOM in another OutJob gets a second BOM in the
   fab folder. Its column `LCSC Part #` is also not the parameter the project's parts carry
   (`LCSC`), so the BOM it wrote had that column empty on every row; the description says a
   parameter's name gives its column, but the preset fixes the name. Reported success.
   Workaround: the file edited by hand, the BOM output's `OutputEnabled3_OutputMedium1` line
   removed and `OutputEnabled3=0`. Proposed: an `outputs` list (which of the preset's to
   write), and the BOM's LCSC column named from the project's parameters or left to `bom`.
2. `run_output_jobs` on that OutJob, after the `OutputEnabled3_OutputMedium1` line was
   removed on disk and before the file was added to the project: `outjob_reloaded: false`,
   success, and the BOM was generated anyway, though `get_outjob_settings` would read it as
   unconnected. With `OutputEnabled3=0` set as well, the second run reported
   `outjob_reloaded: true` and no BOM was written. Which change mattered (the enable flag, or
   the reload) is not separated. Reported success with outputs the file did not ask for.
   Usage until looked at: after editing an OutJob on disk, check the folder's file list, not
   the result, which lists containers only (`output_verified: false` for GeneratedFiles).
3. A39, met again: `write_outjob` returned about 10k characters, most of it the Gerber's 55
   plotted layer IDs (every possible mid layer and plane), for a board with four copper layers.

Sorted into A104 (1), new; A91 (2), new; A39 (3), met again.

**2026-11-30: placement of 115 parts on a 4-layer board in one pass**

Release `0.7.0-20261115-172812`.

1. No read gives a part's box as `check_placement` measures it (without the name and comment),
   and `place_components` takes its list only inline, so 115 parts are sent in the call and all
   come back in the result. Done instead by `run_altium_script`: one script writing
   `BoundingRectangleNoNameComment` and the pads of every part to a file, one reading a file of
   placements; a placement computed outside from the first file had exactly the violations
   `check_placement` then gave, none new. Proposed: the box in `get_layout`'s components, and an
   `in_file` on `place_components`. A usage note in the meantime.

Sorted into A98 (1), new; A111 (1), new.

**2026-11-30: a board made smaller and its placement done again**

Release `0.7.0-20261115-172812`.

1. `run_altium_script`: a script that changed free pads while a board iterator was still running
   cycled through them without end (stopped by its own count of 3000, one of four pads and a region
   not done, 30k characters returned). Collect the objects first, change them after. Success
   reported. A usage note.
2. `run_altium_script`, 73 parts moved with `MoveToXY` between BeginModify and EndModify: the
   ratsnest lines on screen stayed at many parts' old places, also after
   `get_unrouted_connections`, `ConnectivelyInValidate` on every net with
   `ConnectivelyValidateNets`, and a full redraw. Not tried: closing and reopening.
3. A25 met again: `set_board_shape` on a board with no copper left the default layer stack region to
   be set by script, and has no option to carry the corner mounting holes along.
4. `get_screenshot` with `zoom_to` of five parts at the board's corners did not fit them in the frame
   (the right and bottom edge cut off). Success reported.
5. `get_component_pins` on a 100-pin part and a six-pin part returned about 30k characters; no
   filter by net or connected pins.

Sorted into A99 (1), new; A94 (2), new; A25 (3), met again; A105 (5), new. Before its fix: A60 (4).

**2026-11-30: a footprint drawn with an adapted 3D body, and a placed part relinked to it**

Release `0.7.0-20261115-172812`.

1. A64, met again: `get_footprint_primitives` on the footprint just made by `create_footprints_batch`
   and saved by `SaveDoc` gave its 3D body's rotations and z offset as null, "not in the saved library file",
   and the model named by the full path given to `MODEL3D`. Read straight from the saved file, the body was
   there, the model under its file name alone and the rotations 0. The read's lookup, not the save, is off
   until the library is closed and reopened. The extents it gave (standoff, overall height) were right.
2. No tool takes a STEP out of a library's embedded models. Read outside Altium (`Library/Models/<n>`,
   zlib), by the route an earlier entry gives. Needed to adapt a vendor body. A63's proposals cover a copy,
   not this; new (small).
3. A56 (a) `set_footprint` is not in this release: the registered build is older than the fix. Repointing a
   placed part took a script (`RemoveSchImplementation`, `AddSchImplementation`), which held.
4. `create_footprints_batch` `MODEL3D` took a STEP with no colour in it and reported `models_added` 1, no
   problem; the body shows white in 3D. A STEP with no `COLOUR_RGB` could be named under `problems`. New (small).

Sorted into A64 (1), met again; A63 (2), part (e). Before its fix: A56 (3). Not filed (4): the STEP's own content; Altium draws a body with no colour as it should, and the caller chose the file.

**2026-11-30: a placement of 138 parts audited and 83 of them moved**

Release `0.7.0-20261115-172812`.

1. `place_components` with `designator_text: {"visible": false}` alone: refused, "placements[31] designator_text needs x",
   the whole batch of 81 with it, sent again whole. The description lists `visible` as a key of its own and
   `set_designator_positions` takes `visible` alone. Nothing placed, and said so. New (small).
2. Missing tool: no tool lists or removes a room (`get_pcb_rules` shows one as "Room Definition"). An Update PCB had made
   one, and every part of its sheet stood in violation. Removed by script (the rule object of kind 22, `RemovePCBObject`),
   read back as none left. New (small).
3. Wasteful: `get_component_pins` on a 100-pin part again gave 28k characters, met again; `place_components` gives every part
   back (81 parts, about 12k characters) where a count and the ones not as asked would do. `get_layout` with
   `include_pads` and `out_file` served the whole audit in one call.

Sorted into A111 (1), new; A103 (2), new; A105 (3), new.

**2026-11-30: the owner's reading of the stale ratsnest after scripted moves**

Release `0.7.0-20261115-172812` (the moves of the entry "a board made smaller", point 2).

1. Bears on that entry's point 2, no open item yet. The owner: after parts were moved through the
   server, the ratsnest lines stayed broken until a part was nudged by hand in the PCB editor; the
   nudge brings that part's lines up to date. So an interactive move rebuilds what `MoveToXY`
   between `PCBM_BeginModify` and `PCBM_EndModify` does not, where `Net.Rebuild`,
   `ConnectivelyInValidate` with `ConnectivelyValidateNets` and a full redraw did not either.
   `set_component_position` and `move_components` move the same way (`pcb_utils.pas`), so likely
   the same; not checked through them. A test for the fix: move a part by the tool, then read the
   connection lines' end points against its pads.

Sorted into A94 (1), new.

**2026-11-30: a footprint copied between two project libraries and a placed part repointed to it**

Release `0.7.0-20261115-172812`.

1. `run_altium_script`: the sandbox's `OpenSchDoc(path)` given a `.SchLib` opened it as kind SCH, with no
   refusal; the script then failed on `SchLibIterator_Create` ("Undeclared identifier", a call on nil). The
   library stayed open as SCH, and `create_symbols_batch` on it then failed twice with "Could not open and
   focus <path> - nothing was created or edited", **without** the "it is open as kind SCH" note that
   `OpenKindNote` is written to give. Workaround: the document found by walking `Client.ServerModule[i].Documents`
   (module SCH, kind SCH), closed unmodified by script, then the batch ran. Proposed: `OpenSchDoc` refuses a
   `.SchLib`, and the batch's error finds the open document the same way the walk did. New (small).
2. A48, met again, and wider than its usage line: a placed part's footprint changed by script
   (`RemoveSchImplementation`, `AddSchImplementation` with a path, `PrimitiveRegistration` for the new one only),
   the sheet saved by `SaveDoc` and the file read back right on disk. `DM_Compile` still gave the old footprint;
   the sheet then closed unmodified and the project compiled again: still the old one. Update PCB followed the
   stale compile: first no change, then, after the part was deleted from the board by hand, an ECO adding it with
   the old footprint, which was no longer in the library: Check passed and Execute failed, with every pin
   "Unknown Pin". Only closing and reopening the project helped (by hand). Proposed: the relink sends
   `SCHM_BeginModify` / `SCHM_EndModify` on the component around the removal (not tried), and a tool that changes
   a placed part's footprint closes and reopens the project, or says it must be.
3. A63, met again: a footprint copied from one project library into another took `get_footprint_primitives`, a
   spec written by hand off its dump and `create_footprints_batch`; its embedded STEP had to come from a file left on
   disk by an earlier session, no tool takes it out of the source library. Deleting the old footprint took a script
   (`RemoveComponent`).

Sorted into A63 (3), met again. Before its fix: A70 (1); A48 (2).

**2026-11-30: a placement of about 300 parts on a four-layer board, moved and checked**

Release `0.7.0-20261115-172812`.

1. **No tool places many parts at absolute positions in one call.** `move_components` moves a list by one shared
   offset; `set_component_position` takes one part a call. Moving 187, then 120, 21, 6 and 3 parts each to its own
   position and rotation went through `run_altium_script`, reading `designator,x,y,rotation` lines from a file
   (`MoveToXY`, `Rotation`, inside PreProcess/PostProcess with BeginModify/EndModify). It worked; a tool taking a
   list of {designator, x, y, rotation} would save the script and its two pitfalls (point 3). Not an existing item.
2. **`check_placement` reports bounding-box overlaps as violations whatever their real distance.** On 300 parts, 31
   of 31 "violations" were `bounding_box_overlap` with `distance_mils` 7.1 to 174, above the 6 mil asked; the result
   is 30k chars over 7 calls and `violation_count` counts them all, so the real ones are found only by reading every
   entry. Proposed: list as violations only pairs under the clearance, the box overlaps as a count or behind an option.
   Reported success; the figures themselves right.
3. **Two DelphiScript pitfalls on this machine, both lessons for the recipes.** (a) `StrToFloat('-130.73')` raises
   EConvertError: the OS locale takes a comma; values passed as integers in hundredths and divided. (b)
   `MilsToCoord(XC) / 100` with XC an integer above 214748 overflows the 32-bit coordinate without an error: parts
   landed at x 325 and 954, y -2050 where 4620, 5249, 2245 were asked, and the script reported success.
   `MilsToCoord(XC / 100)` is right. Found by reading the positions back, which every batch move needs.

Sorted into A111 (1), new; A97 (2), new; A100 (3), new.

**2026-11-30: silkscreen and design rules of a four-layer board of about 300 parts, before routing**

Release `0.7.0-20261115-172812`.

1. **`run_drc` cannot check the silkscreen of an unrouted board, and its text boxes were stale after
   `set_designator_positions`.** With `rules` set to the three silk kinds, Altium stopped at its 500-violation limit
   (the unrouted nets fill it, `complete: false`), so the filter returned 3 of an unknown number. All three were
   designators moved earlier by `set_designator_positions`, measured from their old place: a text at (1948, 20) mil
   reported 8.2 mil from a pad at (2060, 415). `check_silkscreen` in the same minute: 0 DRC on all 86. Reported
   success. Bears on A38 (state reaching `run_drc` only after a reopen); new for text rectangles. Usage: save, close
   and reopen before a DRC after designator moves; before routing, check silk with `check_silkscreen` and a script.
2. **No tool places or checks free silkscreen text and lines.** Terminal labels, a board name, pin-1 triangles (43
   texts, 6 lines) went through `run_altium_script` (`eTextObject`, `UseTTFonts := False`, Size, Width, XLocation and
   YLocation at the text's lower left); `check_silkscreen` covers designators only. Checked by script: for each free
   overlay object, a spatial iterator over its box, `Board.FindDominantRuleForObjectPair(T, P, eRule_SilkToSilkClearance)`
   and `eRule_SilkToSolderMaskClearance`, then `Rule.ActualCheck(T, P)`; it found 8 real clashes (pin-1 dots, pads)
   and 0 after the fix. Proposed: a tool for free silk text (string, size, x/y with a justification) and
   `check_silkscreen` taking free silk too. A stroke-font character advances about 0.95 x its height (38 mil at 40):
   the width needed for a centred label. Not an existing item.
3. **`auto_place_silkscreen` and `check_silkscreen` list every hidden designator by name in every result.** 214
   names in `auto_hidden` and again in `hidden` in each of three checks, about 2k chars a call read for nothing.
   Proposed: a count, the names behind an option. Wasteful pattern.
4. **A script that moves the object its `BoardIterator` is on visits it again.** Moving 20 texts by +10 mil inside
   the loop ran until the loop guard (110 s): 100,685 moves, the texts thrown off the board; the guard cut it and
   PostProcess ran. Recovered with a bounded loop that finds the first match, destroys the iterator, then sets an
   absolute position and a marker so it is not matched again. Lesson for the recipes; the lint could warn on
   `XLocation :=` / `MoveToXY` inside a `BoardIterator` loop. The loop guard worked as described.
5. **A53, met again**: a nested `procedure` refused by the lint ("'Tx' is not declared"), then by Altium
   ("Unknown identifier: procedure") once its variables were made global. Inlined with a TStringList of specs.
6. **After `run_drc`, `PCBServer.GetCurrentPCBBoard` returned nil** in the next script ("Undeclared identifier:
   BoardIterator_Create", a call on nil): focus had left the board. `PCBServer.GetPCBBoardByPath(path)` worked.
   New; a line in `run_altium_script`'s description would do.
7. **No tool makes differential pair objects**, which `create_pcb_rule`'s `differential_pair` scope
   (`InDifferentialPairClass('All')`) needs when the schematic has none. Made by script: `eDifferentialPairObject`,
   Name, PositiveNet and NegativeNet set to the `IPCB_Net`s, `AddPCBObject`, registered; read back. New.
8. **No way to see what a rule's scope matches.** `IPCB_Rule.Scope1Includes(P)` in the sandbox stops with
   "Undeclared identifier: InPad" for a scope `InPad('X-MH')`, so whether it takes both pads of one name was not
   read. Proposed: a tool returning the objects a query expression matches (Altium's own query engine). New.

Sorted into A95 (1), new; A92 (1), new; A102 (2), new; A105 (3), new; A99 (4), new; A53 (5), met again; A100 (6), new; A103 (7, 8), new.

**2026-11-30: fabrication outputs of two unrouted four-layer boards for a price quote**

Release `0.7.0-20261115-172812`.

1. `get_unrouted_connections` on a whole board with `max_connections: 5`: `connections` held 5, but `by_net` listed
   every net with a count, about 250 lines on a board of 733 connections, about 8k characters for one figure (is the
   board routed). Reported success, correct. Proposed: a `by_net` cut to the largest few with a count of the rest,
   or an option to leave it out. New. The same call, with neither `designators` nor `nets`, gave `from_pad` and
   `to_pad` null at both ends (A23, met again: the whole-board read names no pad either).
2. Lesson: an OutJob copied from another project of the same stack, its `OutputDocumentPath` lines changed to the
   board's file, then `add_project_document` and `run_output_jobs`, ran first time on both boards (two calls a
   board), with no `write_outjob`.

Sorted into A105 (1), new; A23 (1), met again. Nothing to file (2): held.

**2026-11-30: BOM comments and an assembly field set on three projects, a footprint copied into two project libraries, BOM and fabrication outputs run again**

Release `bin\0.7.0-20261115-172812`.

1. `run_altium_script`, the third call of the session (two small reads before it), refused: "Altium is using 3.7 GB
   of memory (7 GB in the machine); its script engine leaks memory on every call and it will run out." Altium had
   run the owner's earlier work the same day, not a live run. The user saved, closed and restarted it; the rest of
   the session (about 15 calls, scripts over 24 sheets among them) ran without a refusal. A81, met again: the
   guard's refusal came mid-session, after an Altium that only a working day had grown, so "a session that starts
   on an Altium of a long live run restarts it first" does not cover it.
2. `get_footprint_primitives` on a vendor library: a footprint's designator text dumped as `"text": "'.Designator'"`,
   quotes included, and `"rotation": 360`. Fed back to `create_footprints_batch` as it reads, the copy would carry a
   text with the quotes in it, not the special string. The record was written by hand as `.Designator`, rotation 0,
   and read back so. Reported success. New; bears on A63 (c), the copy from a dump.
3. `create_footprints_batch` with `MODEL3D` (embed 1) into a project library, then the library saved by
   `run_altium_script` `SaveDoc` (file time and the model's name in the file both checked): `get_footprint_primitives`
   after the save still gave `rotation_x/y/z` and `model_z_offset` null, "not in the saved library file", the model
   file named by its full source path. A64 (c), met again, here after the save, so the save is not what that reading
   waits for.
4. Lesson: no tool saves a library that `create_footprints_batch` leaves modified; `run_altium_script` with
   `SaveDoc(<path>)` per library saved both (one call). Bears on A63.
5. Lesson: setting `Comment.Text` on placed parts by script, with `SCHM_BeginModify`/`SCHM_EndModify` sent on the
   Comment object, inside one `PreProcess`/`PostProcess` per sheet, then `SaveDoc`, reached the BOM output run right
   after (`run_output_jobs`, no project reopen): every changed comment read in the exported BOM.

Sorted into A81 (1), met again; A63 (2), a line in (c); A64 (3), met again; A88 (4), new; A69 (5), a line in (b).

**2026-11-30: two fabrication panels built from embedded board arrays of three boards, by script, and their Gerbers run**

Release `bin\0.7.0-20261115-172812`.

1. `run_altium_script`: setting `Pad.SolderMaskExpansionMode := eMaskExpansionMode_Manual` on a new pad (made by
   `PCBObjectFactory(ePadObject, ...)`, not yet added to the board) stopped the script with Altium's dialog "Access
   violation at address ... in module 'ScriptingSystem.DLL'. Read of address 0000000000000038", met twice. The tool
   answered the dialog within seconds but returned only at its 120 s timeout ("no result after 120 s"), the step
   log naming the last `SandboxLog`. Workaround: a fiducial as two zero-length round tracks, copper on the top
   layer and a wider one on the top solder layer; no pad property set by script. New. Not reported as success.
2. Both failed scripts had died between `PCBServer.PreProcess` and `PostProcess`, as the tool's description warns.
   Afterwards `SaveDoc` on that board, and `IServerDocument.DoFileSave`, raised Altium's "A command is currently
   active and save cannot be completed at this time. Do you want to save copy of current document?", answered by
   the tool; the board stayed modified, while `run_altium_script` returned success with `"modified=True"` in its
   own text. Only that board: another board, opened fresh, saved. Workaround without a restart: the board's
   `Modified` set False, closed, opened again, drawn again; it then saved. A restart of Altium by the session was
   not possible (the permission check refused closing the process). Bears on the description's PreProcess
   warning and A53 (b): the lint refused a script of two bare `PostProcess` calls meant to close the dangling group.
   New: a tool that reports a board it cannot save, or a `close_document` without saving, would have served.
3. A board holding embedded board arrays (`eEmbeddedBoardObject`, one per copy, `DocumentPath`, `XLocation`,
   `YLocation`, `RowCount`/`ColCount` 1), with a Gerber output whose plot set lists every mid-layer and every
   internal plane (as an OutJob copied from a 4-layer board has it): the output wrote, beside the four copper
   layers, seven empty mid-layer files (`.G6`, `.G10` ... `.G30`) and four negative plane files (`.GP4` ... `.GP16`,
   about 17 kB each, a clearance per hole of the child boards), none of them in the panel's 4-layer stack. A child
   board run alone with the same plot set writes only its own layers. Workaround: the plot set cut to the four
   copper layers and the six overlay, paste and mask layers; the output then had only those. Reported success.
   New: a fabricator reads the layer count from the files.
4. The same output's board profile (`PlotBoardProfile=True`): the board cutouts (regions of kind board cutout)
   come out as filled `G36`/`G37` regions in the `.GM`, the outer shape as a stroked line. Not a fault of the
   server; a lesson for a panel's routed slots, where a fabricator reads the outline as lines.
5. Lesson: embedded boards placed by script land where `XLocation`/`YLocation` say, the child's origin on that
   point: every drill hit of each child found in the panel's drill file at the asked offset (1877 of 1877). A
   screenshot of the whole panel misled the eye by about 5 mm; the drill files settle it.
6. Lesson: `StrToFloat` in a script reads the locale's decimal comma; a data file read by the script carried
   micrometres as integers (`StrToInt(...) / 1000`) instead. Altium's Pick Place output of the panel lists every
   child's parts at panel coordinates, with the children's designators repeated, so a fabricator's CPL needs
   them renamed per copy.
7. Wasteful: `set_pcb_layer_stackup` returns the requested and the read-back stack in full (9k characters for two
   calls on a 4-layer preset). Bears on A67.

Sorted into A32 (1), part (e); A100 (1, 6), new; A88 (2), new; A39 (7), met again. Not filed (3, 4, 5): Altium's own output for the plot set the OutJob gave, and lessons on embedded boards.

**2026-11-30: two panel boards of embedded boards redrawn at new sizes, two at 90 degrees**

Release `bin\0.7.0-20261115-172812`.

1. `set_board_shape` on a board made by `add_project_document(create=True)`: returned the outline asked and its box,
   `success: true`, but the board's own region of kind board cutout (layer Multi-Layer, the one region of a board
   that matches its outline on every board where the shape is right) kept Altium's default shape, a 152.4 x 101.6 mm
   rectangle with its corner at 25.4, 25.4 mm from the origin. It stayed so through two `set_board_shape` calls of
   other sizes, a save, a close and an open, and an Altium restart hours earlier: so not only in the session the
   board was made, as A25 has it, and A25's usage line (save, close and reopen before relying on the shape) did not
   help. Effects: the editor drew that rectangle as a dashed box over the children, read by the owner as the board
   looking wrong; and the Gerber profile (`.GM`) drew the outline's four sides and then, in place of the closing
   segment back to the first vertex, a diagonal to 25.4, 25.4, the stale region's first point, so the outline sent
   to a fabricator was open. Workaround, held: in a script, the region found by a `BoardIterator` on
   `eRegionObject` (the only one of kind board cutout and 4 points before anything else was drawn), its contour
   set to the outline with `SetOutlineContour` between `PCBM_BeginModify` and `PCBM_EndModify`, then
   `UpdateBoardOutline`; the next profile closed on the first vertex. `Board.BoardOutline` itself is another
   object (another `I_ObjectAddress`) and has no `MainContour`. A25, met again, wider: a check of that region
   against the outline after the call, or the region set by the tool, would have caught it; a `.GM` read for a
   closing segment off the first vertex would too.
2. Lesson: an embedded board's `Rotation` (set by script, 90) turns it counter-clockwise about `XLocation`,
   `YLocation`: a child of width w and height h placed at L lies from L.x - h to L.x and from L.y to L.y + w, read
   back from its `BoundingRectangle`. So a copy whose bottom-left corner should be at X, Y at 90 degrees is placed
   at X + h, Y, and a child point (x, y) lands at (X + h - y, Y + x). Every drill hit of five turned copies found
   in the panel's drill file at those points (1877 of 1877 for the panel).
3. Lesson: emptying a board by script before a redraw (embedded boards, regions, free pads and tracks, collected
   with a `TInterfaceList` and removed after the iteration) left that board region in place by testing for it;
   removing it with the rest would have removed the board's region of its outline.

Sorted into A25 (1, 3), met again. Not filed (2): a lesson on an embedded board's rotation, no tool involved.

**2026-11-30: two panel boards emptied and redrawn by script, tabs and outline fixed for upload**

Release `bin\0.7.0-20261115-172812`.

1. `run_altium_script`: zero-length tracks (`eTrackObject`, `X1 = X2`, `Y1 = Y2`, on the top copper and top mask,
   added with `AddPCBObject` and `PCBM_BoardRegisteration`) never reached the board: the script reported success
   and its own count, a later iterator over `eTrackObject` found none, and no flash at their points came out in the
   copper or mask Gerbers. Workaround, held: a full-circle arc (`StartAngle` 0, `EndAngle` 360) with `Radius`
   half its `LineWidth` draws a filled disc of diameter twice the width; it is in both Gerbers. A lint warning on
   a zero-length track added by script, or a read-back count in the result, would have caught it.
2. `run_altium_script`: a variable named `Near` in the `var` block failed to compile ("Error in declaration block at
   Line:199, Char:9"; the tool mapped it to the script's line 9 correctly). Renamed, it ran. A lint line for
   DelphiScript's reserved words in declarations would save the round trip.
3. Lesson, met again (the earlier 2026-11-30 entry, point 3, not read first): a script that empties a board of its
   regions before a redraw removes the board's own region with them. On one board it was gone after the redraw
   (no region with the outline's box), on the other one was back; both documents were closed unsaved, reopened and
   redrawn keeping the region whose bounding box equals `Board.BoardOutline`'s. A session redrawing what an earlier
   one drew should read the earlier entry here first.
4. Lesson: a `BoardIterator` filtered on `AllObjects` also returns the document's classes (ObjectId 15) and rules
   (16), and `IPCB_Board` has no `IsModified` ("Undeclared identifier: IsModified"); closing a PCB unsaved by script
   works with the server document's `Modified := False` then `Client.CloseDocument`, no dialog.

Sorted into A100 (1, 2, 4), new; A25 (3), met again.

**2026-12-01: a second board's project made from the first's library, two sheets and a hierarchy drawn, a sheet of the first board drawn again in place**

Release `bin\0.7.0-20261115-172812`.

1. `run_altium_script` hung on closing a project: `Client.ShowDocument` of its top sheet, then
   `ResetParameters`, `AddStringParameter('ObjectKind', 'FocusedProject')`,
   `RunProcess('WorkspaceManager:CloseObject')` (A62's recipe, which held in an earlier session).
   Moved to the background after 120 s, then `"no result after 120 s"`, `"executor_wedged": true`,
   `"recovery": {"recovered": false, "attempts": 3}`, no dialog snapshot. The next
   `get_screenshot` refused: "A script of ours was stuck in Altium's debugger and stopping it
   did not free Altium. Check the Altium window for an open dialog". The owner freed Altium by
   hand; the project was then closed, the `.PrjPcb` edited and reopened by
   `get_erc_violations(project_path)`. What Altium showed was not reported. A62, met again;
   the hang is new.
2. Lint false positive: a line-file script that opens one undo group per document (PreProcess in
   a `DOC` branch inside the loop, PostProcess both there for the previous document and once
   after the loop) refused with "1 PreProcess but 2 PostProcess call(s)". It counts the calls in
   the text, not per path. `skip_lint` ran it cleanly. A53, met again.
3. A nested `procedure` in the script body: the lint first reported its locals as undeclared
   ("'I' is not declared ... (var I : Integer;)"), and with them moved to the top var block
   Altium refused to compile, "Unknown identifier: procedure at Line:213", the tool's location
   line 2. The sandbox wraps the body, so no procedure can be declared in it. Rewritten inline.
   A100 (a pitfall its description does not name), met again.
4. No op adds, moves or retexts a free text note, sets a sheet's title parameter or renames a
   sheet symbol: done by `run_altium_script` (labels by location, `SheetName.Text`). A69, A47,
   met again.
5. Wasteful, the caller's: a line-file script logged once per line, 221 steps returned in the
   result (the earlier lesson, log per document, met again).
6. Held: `build_schematic` placed 51 parts with every pin where predicted; `edit_schematic` ran
   240 ops in one call (deletes, moves with rotation, placements, wires, labels, ports,
   junctions) with no error; a removal by script sent with `SCHM_PrimitiveRegistration` left the
   compile right without a reopen (the netlist equal to the tables after it).

Sorted into A112 (1), new; A62 (1), met again; A53 (2, 3), met again; A69 (4), A47 (4), A59 (4), met again; A105 (5), met again. Nothing to file (6): held.

**2026-12-01: a vendor's footprint copied into two project libraries, its 3D body set right**

Release `0.7.0-20261115-172812`.

1. A 3D body removed from a library footprint by `run_altium_script` does not stay removed.
   `Fp.RemovePCBObject(P)` with `PCBM_BoardRegisteration`, inside PreProcess/PostProcess, then a
   fresh `GroupIterator` on the footprint counted 0 bodies; after a save the body was there again,
   and in a library whose footprint was the one shown in the editor the count never dropped
   (also after `Lib.Board.RemovePCBObject`, and after `SetBoardToComponentByName` to another
   footprint). Every script reported success. The owner deleted the bodies by hand; a whole
   footprint removed by `Lib.RemoveComponent` and made again by `create_footprints_batch` held.
   A63 (d), met again, now for a body.
2. `IPCB_Model.SetState(rx, ry, rz, dz)` with `SetModel` on an existing body succeeded and left
   `StandoffHeight`/`OverallHeight` unchanged: no way seen to rotate a placed body by script.
   Done by a new body (`create_footprints_batch` `EDITFOOTPRINT` + `MODEL3D`). Missing: a way to
   set a body's rotation and offset, and to remove one.
3. `run_altium_script` with `RunProcess('PCB:ChangeViewMode')` (ViewMode=3D) then
   `RunProcess('PCB:Zoom')` with no parameters hung: moved to the background, "no result after
   120 s", `"executor_wedged": true`, `"recovery": {"recovered": false, "attempts": 3}`; the next
   `get_screenshot` refused. The owner freed Altium by hand (Esc). Most likely `PCB:Zoom` waiting
   for a click. Missing: a 3D screenshot of a library footprint (F6-type checks), which would
   have avoided the script.
4. Held: `IntegratedLibraryManager.ExtractSources(path)` extracted an `.IntLib` beside it (A63 a,
   now proved once: the folder read back with its `.PcbLib` and `.SchLib`);
   `get_footprint_primitives` on the extracted library; `create_footprints_batch` with a
   forward-slash `FPLIB` path, though `SaveDoc` with the backslash path then said "not open" (the
   document is held under the forward-slash name; `Client.GetDocumentByPath` with
   `Lib.Board.FileName` saved it). The resident bridge stopped by the `stop` file (A34 f) for the
   owner's library loader.

Sorted into A64 (1, 2), part (d), (b) met again; A112 (3), new; A60 (3), met again; A63 (4), a line in (a); A36 (4), met again; A34 (4), met again.

**2026-12-01: a library footprint's 3D body checked before a board layout**

Release `0.7.0-20261115-172812`.

1. `get_footprint_primitives` on a saved library, a footprint with one embedded STEP body: `bodies_3d`
   gave `rotation_x/y/z` and `model_z_offset` null, `"placement": "not in the saved library file"`,
   `model_file` the full path the STEP was once read from. The file holds the body: a raw byte scan
   of the `.PcbLib` found `MODEL.NAME=<bare STEP name>`, `MODEL.3D.ROTX=0.000`, `ROTY=0.000`,
   `ROTZ=0.000`, `MODEL.3D.DZ=184mil`, beside the standoff and overall heights the tool did report
   right. Same on a second library holding the same footprint. Reported success. A64 (c), met
   again: the lookup keyed on the full path, as that item supposes. Workaround: `olefile` was not
   installed, so the records were found by a regex over the file's bytes, `MODEL\.NAME=<name>` and
   1.5 kB before it; it worked because the record was not split across sectors.
2. No way to see the footprint in 3D: a `run_altium_script` with `Client.OpenDocument('PCBLIB', ..)`,
   `Client.ShowDocument`, `Lib.SetState_CurrentComponent` and `Client.SendMessage('PCB:Zoom',
   'Action=All', ..)` succeeded (no hang, unlike `RunProcess('PCB:Zoom')` with no parameters), but
   the next `get_screenshot(view_type='pcb')` captured another project's open `.PcbDoc`
   (`"captured_document"` named it), not the library just shown. Reported success. A60 (b), met
   again; the 3D look left to the owner by hand.
3. Held, no tool for it: an Update PCB run by mistake on the wrong project (ten documents modified,
   none saved) undone by `run_altium_script`: per document `Client.GetDocumentByPath`,
   `SD.SetModified(False)`, `Client.CloseDocument(SD)` closed it with no save dialog; then
   `Client.OpenDocument('SCH'|'PCB', path)` and `Client.ShowDocument`; a walk of
   `GetWorkspace.DM_Projects(i).DM_LogicalDocuments(j)` with `SD.Modified` found none left
   modified, and the files' times on disk were unchanged. Missing: a tool to list the open
   documents with unsaved changes across projects (`get_project_info` reads the focused project
   only) and to revert one. The ECO itself was by hand (A11).

Sorted into A64 (1), met again; A60 (2), met again; A88 (3), met again; A11 (3), met again.

**2026-12-01: a new board's stack, shape and mounting holes set**

Release `0.7.0-20261115-172812`.

1. A25, met again, a third time on a saved board never reshaped (an ECO had run on it, no room
   made): `set_board_shape` from Altium's default 152.4 x 101.6 mm at (25.4, 25.4) to 160 x 80 mm at
   the origin reported success and the outline read back right, but the free Multi Layer region
   (kind 3, the default layer stack region) stayed on the old outline. Workaround as before:
   `Cont.x[i]`/`Cont.y[i]` of its `MainContour` written inside `PCBServer.PreProcess`/`PostProcess`
   and `Obj.BeginModify`/`EndModify`; read back right, and again after a save, close and reopen. One
   script call.
2. A101, met again: four NPTH mounting holes placed by `run_altium_script` (`PCBObjectFactory(
   ePadObject, ...)`, `Plated := False`, `Board.AddPCBObject`, `PCBM_BoardRegisteration`); no tool
   places a free pad. Read back by the same script; `get_board_summary` then counts 5 free Multi
   Layer objects (the region and the four pads) without naming them.
3. Held: `set_pcb_layer_stackup` with an explicit four-layer list (two inner signal layers named, no
   dry run) on a two-layer board: `differences` empty, the stack read back equal after a save, close
   and reopen.

Sorted into A25 (1), met again; A101 (2), met again. Nothing to file (3): held.

**2026-12-01: a second board of a project group placed from a first board's block offsets**

Release `0.7.0-20261115-172812`.

1. A67 (e), met again, with a tool its line does not name: `get_layout(board_path=<board A>)`,
   read to copy a block's offsets, made board A the target; the next `get_component_pins`, which
   has no `board_path`, read board A's parts while board B was the one being placed. Its result
   names no board, so the wrong board's pads (another part under the same designator) were only
   seen by their nets. Reported success. Workaround as (e): `get_layout(board_path=<board B>)`
   first, then the call read board B. Proposed: `get_component_pins` and
   `get_net_connections` name the board they read in their result, or take `board_path`; and
   (e)'s list gains them.
2. Held: `place_components` with `board_path`, 51 parts in one call, every position and
   rotation read back as given, one undo step; `check_placement` on the 51 after it, 12
   bounding-box lines, every one with real clearance of 9.3 mil or more.
3. A25, met again on a board saved, closed and reopened before: `set_board_shape` from 160 x 80
   to 140 x 80 mm read the outline back right and left the board's layer stack region (the free
   Multi Layer region, kind 3) at 0,0 to 160,80 mm. Reported success. Workaround: the region's
   contour set by script (`SetOutlineContour`), read back 0,0 to 140,80. So a saved board does not
   escape it: the tool would set the region with the outline, or say it did not.
4. A script lesson, not a fault: a `BoardIterator` loop that changes a free pad's `X` returned the
   same pad again on every `NextPCBObject`, so the loop ran until the loop guard cut it at 110 s
   (11,800 log lines, a 131k-character result the caller could not read). The guard held: Altium
   free, the board unchanged but for the one pad. Collecting the objects into a list first, then
   changing them, ran in one pass. A line in the `altium-script` skill would save the next caller
   the run.

Sorted into A67 (1), met again; A97 (2), met again; A25 (3), met again; A99 (4), met again. Nothing to file (2): held.

**2026-12-01: a board's outline cut after placement**

Release `0.7.0-20261115-172812`.

1. A25, met again: `set_board_shape` from 140 x 80 to 140 x 72 mm reported success and read the
   outline back right; the board's layer stack region (the free Multi Layer region, kind 3)
   stayed at 0,0 to 140,80 mm. Workaround as before: its `MainContour` points written by script
   inside `PCBServer.PreProcess`/`PostProcess` and `BeginModify`/`EndModify`, read back 0,0 to
   140,72. The two free pads used as mounting holes had to be moved by script too: no tool moves
   a free pad (A101's kind).
2. A script lesson, not a fault: `It.AddFilter_LayerSet(MkSet(eMultiLayer))` with
   `MkSet(ePadObject, eRegionObject)` returned no object on a board whose free pads and region
   read `Layer = 74`; `AddFilter_LayerSet(AllLayers)` and `not P.InComponent` found all five. The
   first script ran its `PreProcess`/`PostProcess` on nothing and reported success with an empty
   result. A line in the `altium-script` skill would save the next caller the run.

Sorted into A25 (1), A101 (1), met again; A100 (2), part (j).

**2026-12-01: a footprint's courtyard region replaced by tracks in two PcbLibs**

Release `0.7.0-20261115-172812`.

1. A64, met again, a step further than its point (a): the edit was 4 tracks added and 1 region
   (Mechanical 15) removed in an existing footprint. `run_altium_script` with
   `Lib.GetComponentByName(...)`, then `Fp.AddPCBObject(T)` and `Fp.RemovePCBObject(Reg)`
   (registration to the component) and `SaveDoc`: the same script counted 1 region and 37 tracks,
   reported success and saved; the next script and `get_footprint_primitives` read 2 and 33. Lost.
   Taking the footprint from `LibraryIterator_Create` instead held in-script and was lost too.
2. Held for the add: `Lib.SetState_CurrentComponent(Fp)`, then `Lib.Board.AddPCBObject(T)` with
   `PCBM_BoardRegisteration` to the board, coordinates from the region's `MainContour` (already in
   board units, the library origin included). Saved and read back.
3. Failed for the remove, reported success: `Lib.Board.RemovePCBObject(Reg)` left the region on the
   board's iterator in the same script; `Fp.RemovePCBObject(Reg)` after `SetState_CurrentComponent`
   dropped it in-script and across scripts, and `SaveDoc` saved, but `get_footprint_primitives`
   read it back afterwards. Held: `Bd.SelectedObjects_Clear; Reg.Selected := True;
   ResetParameters; RunProcess('PCB:Clear')`, then `SaveDoc`, read back by
   `get_footprint_primitives` (regions 2 -> 1). Applied in one script on a second library, held
   first time. A candidate for A64's recipe in `docs/recipes.md`: add on `Lib.Board` after
   `SetState_CurrentComponent`, remove by selection and `PCB:Clear`.
4. Wasteful: `get_footprint_primitives` with a footprint name has no layer or type filter; a 40-pad
   footprint's dump is ~25k characters, read three times here to see one region (71k over 7 calls,
   the inventory mode included). A `layers` or `types` filter, or counts per layer in the
   inventory, would have answered each check in a line. 13 `run_altium_script` calls for an edit
   that, with the recipe known, was one per library.

Sorted into A64 (1, 2, 3), part (d), with a line in (a); A105 (4), part (g).

**2026-12-01: a mistaken ECO undone, and a rule's scope**

Release `0.7.0-20261115-172812`.

1. A88 bears. An Update Schematics run by mistake changed schematic documents in memory; the
   owner closed them unsaved and reopened them, but Altium kept the changed copies: a later Update
   PCB compiled them, while the files on disk held the old values (a parameter of the same
   UniqueID read different in memory and on disk). In `run_altium_script`, neither
   `Client.CloseDocument(SD)` (after `SD.Modified := False`) nor `SD.DoFileLoad` (returned True)
   reloaded a document of an open project: the same values read back after both. Only closing the
   project and opening it again did. `get_project_info` reported every sheet "open", not
   "modified", throughout, so nothing showed the divergence. A `reload_document` that works on a
   project's documents, or a check of memory against the file, would have caught it.
2. New: `run_altium_script` with a doubled single quote inside a string literal (a query text,
   `'InComponent(''B1'') And IsPad'`) failed before running: ") expected at Line:2, Char:86",
   location "sandbox template", with an undo group closed. The script never ran; the same text is
   ordinary DelphiScript. Not reported as success.
3. A rule made the day before (by `create_pcb_rule` or a script, not recorded) with the scope
   `InPad('B1-MH')` was accepted and saved; AD25
   does not know `InPad` and said so a day later, at an ECO: "Undeclared identifier: InPad at
   Line:10, Char:53. Continue execution?". A check of a rule's query when it is made (a count of
   the objects it matches) would have caught it.

Sorted into A88 (1), met again; A32 (2), part (f); A113 (3), new.

**2026-12-01: a rule's scope tested, and the DRC's violation limit**

Release `0.7.0-20261115-172812`.

1. Correction to the entry before this one, point 2 ("a doubled quote in `run_altium_script`"):
   the same dialog, ") expected at Line:2, Char:86. Continue execution?", came again in this
   session from a script that only opened a board (`Client.OpenDocument`), its steps reaching
   "open": it is Altium's query compiler on a rule scope holding `(HoleSize > 2mm)`, compiled when
   the board loads. The tool reports it as `run-time error`, location "sandbox template", line 2,
   which points at the sandbox, not at the rule. With the scope `(HoleSize > 80)` (mil) the board
   opened without it. A line in the result naming a query-compiler dialog (its text has no script
   line of the caller's) would have saved the misreading; and a rule's scope compiled when it is
   made (A103).
2. A103 bears: no way was found to read what a rule's scope matches from a script.
   `IPCB_Rule.Scope1Includes(Pad)` returned False for every pad on the board, a valid rule's too;
   `Board.FindDominantRuleForObjectPair(Pad, Via, eRule_Clearance)` returned the default
   clearance rule for a pad and a via on the same net, and nil for any pair with a pad on no net
   whatever the rule's net scope; `Client.SendMessage('PCB:RunQuery', ...)` from the sandbox
   raised "Another script executing now. Scripting system is not able to execute more than one
   script sim[ultaneously]" (answered by the tool, nothing selected). What worked: a test via near
   each object and `run_drc` filtered to the rule.
3. A95 bears: on an unrouted board `run_drc` with `rules` = one clearance rule gave
   `matching_count` 0, `stopped` true, the report's per-rule list empty: Altium stopped at its 500
   on Un-Routed Net before checking any clearance rule. `success` true; nothing in the result says
   the filtered rule was never reached (`complete` false says only that more may exist). A line
   "the rules asked for were not reached before the limit" would. Workaround: the Un-Routed Net
   rule's `DRCEnabled := False` by script, saved, the board closed and opened again (A38): then 2
   violations of the rule, as expected, 138 in all. `Enabled := False` set the same way read back
   True after the reopen: it was not saved; `DRCEnabled` was.
4. New: `create_pcb_rule` takes no net scope. A clearance keepout around unplated mounting holes
   (on no net) needs Any Net: with Altium's default Different Nets Only it caught nothing. Set by
   script (`Rule.NetScope := eNetScope_AnyNet`), saved and read back after a reopen.
5. New, not separated: `modify_pcb_objects` with `new_net` on two vias with no net reported
   `changed` 2, and a script read the vias on the new net at once; after a save, close and
   reopen, `run_drc` and `delete_pcb_objects` both gave them no net. Whether the change was not
   registered for the save, or Altium dropped the net of a via touching nothing on open, was not
   looked at.
6. A96 bears: `run_drc` (`keep_report` false) left the report folder with the `.html` once
   ("delete_error": WinError 32, Altium holding it); a later run said `"restored": true`.
7. Script lesson: moving a pad (`MoveToXY`) inside a board iterator's loop makes the iterator
   meet it again; the loop guard stopped it (`loop guard`, the moves idempotent, nothing broken)
   and skipped the rest of the script's loops. Collect the objects first, then change them.

Sorted into A32 (1), part (f); A113 (1), new; A103 (2), met again; A95 (3), met again; A114 (4), new; A115 (5), new; A96 (6), met again; A99 (7), met again.

**2026-12-01: free silkscreen labels added by script, and their clearance measured**

Release `bin\0.7.0-20261115-172812`.

1. A92 bears, for free texts: a free text on Top Overlay made by script, then changed by
   script (rotation 90 to 0, size 60 to 40 mil, moved, inside `PCBM_BeginModify` /
   `PCBM_EndModify`), kept its old `BoundingRectangle` (180 x 80 mil about 100 mil left of the
   text as drawn), and `Board.PrimPrimDistance` measured from that rectangle: 0 mil to a
   footprint's silk the text is in fact 13 mil from (read from the track's coordinates and
   the text's location). The screenshot drew it right. Workaround: clearance worked out by
   hand from the coordinates. No tool places or checks a free silk text: `check_silkscreen`
   and `set_designator_positions` take designators only, so labels such as `+24V` and `FAN`
   took `run_altium_script` (no tool), and a rotated stroke text's extent had to be found by
   screenshot (rotation 90 put the text's body left of `XLocation`, not right of it).
2. `view_silkscreen` draws a rotated free text unrotated beside a rotated box, so its
   position cannot be read from the image; `get_screenshot` showed it right.
3. `check_placement` reported two parts' courtyards (Mechanical 15) 2.6 mil apart as
   `"layer": "Top Layer"`, `"type": "clearance"`, under the 6 mil default: the layer named is
   not the layer measured, so a caller reads a copper clearance problem. Found by
   `PrimPrimDistance` per primitive in a script. Reported success.

Sorted into A92 (1), A102 (1, 2), met again; A97 (3), met again.

**2026-12-01: an existing four-layer board of about 260 parts placed again at a new size**

Release `0.7.0-20261115-172812`.

1. `run_altium_script`, A100, a pitfall not in its list: a `String` variable used in
   `s := s + ...` before any assignment stops the script with "Could not convert variant of
   type (OleStr) into type (Double)" (an unassigned variable is a variant, so `+` goes numeric).
   The step log points at the line only when `SandboxLog` calls bracket it: four failed calls
   bisecting a short read of free pads before `outS := ''` at the top fixed it. Reported
   failure, the message misleading.
2. `run_altium_script`, A100, not isolated: a placement script doing `Comp.Rotation :=
   StrToInt(F[3])` and `PCBServer.SendMessageToRobots(Comp.I_ObjectAddress, c_Broadcast,
   PCBM_BeginModify, c_NoEventData)` stopped with the same message inside the loop, after
   `PCBServer.PreProcess`; the version with the CSV fields first in `Integer` variables and
   `Comp.BeginModify` / `Comp.EndModify` moved 258 parts. Two failed calls stopped between
   `PreProcess` and `PostProcess`, and neither result named an `undo_groups_closed`, which the
   description says it reports. Whether the undo history was left open was not checked.
3. Missing tool, a call pattern: no tool places many parts at absolute positions with a
   rotation in one call. `set_component_position` takes one part a call (258 here);
   `move_components` changes the rotation only when it is not 0, so a part cannot be turned to
   0 with it (two parts were, by script). Workaround: a CSV of designator, x, y, rotation in
   internal units under `C:\Users\Public\altium_mcp`, read by one script; then
   `get_layout(out_file)` to check the positions and pad nets. New.
4. A101, met again: two mounting holes added by script, `Replicate` of an existing free hole
   pad, `Name`, `MoveToXY`, `Board.AddPCBObject`, `PCBM_BoardRegisteration`; read back by
   `get_layout(include_pads)`. Held.
5. A25, met again: after `set_board_shape` on an existing board the default layer stack region
   (free Multi Layer region, kind 3) was set to the new outline by script, `SetOutlineContour`
   with a contour from `PCBServer.PCBContourFactory`, as the usage says. Whether the call had
   moved it was not checked.
6. A97, met again: `check_placement` on all 258 parts listed 21 "violations", every one a
   bounding-box overlap with 7.1 mil or more of real clearance; the two real ones (3.2 and 4.3
   mil) had to be picked out by `distance_mils`.

Sorted into A100 (1, 2), part (k); A111 (3), met again; A101 (4), A25 (5), A97 (6), met again.

**2026-12-02: two input channels added to a drawn sheet, a symbol's pins moved, harness entries added**

Release `0.7.0-20261115-172812`.

1. `edit_schematic` `place_component` from a downloaded vendor `.SchLib` (in one library
   folder) linked the part's footprint to a `.PcbLib` of the same name in another folder (the
   user's Documents), not the one beside the `.SchLib` that its sibling parts on the sheet use.
   Reported success; seen only by reading the placed part's `PCBLIB` implementation by script.
   Fixed by `ClearAllDatafileLinks` and `AddDataFileLink(name, path, 'PCBLib')` (A69 (d)'s
   way). A part from an `.IntLib` came with the library's footprint, as the description says.
   New: the tool could link the model to the `.PcbLib` beside the `.SchLib` it was given, or
   return the linked path so a caller sees it.
2. A65 and A69, met again: seven pins of a placed MCU symbol moved by script, the same moves
   on the library symbol and on the placed instance (`Pin.Location` between `SCHM_BeginModify`
   and `SCHM_EndModify`, `SaveDoc`), so a later update from the library changes nothing. Held:
   `check_schematic` clean, the compiled netlist right. No tool moves a pin, on a symbol or a
   placed part.
3. A59, met again: two harness entries added to an existing harness connector on each of two
   sheets, its size and primary connection changed, by script (`SchObjectFactory(eHarnessEntry)`,
   `HC.AddSchObject`, `SCHM_PrimitiveRegistration`). `edit_schematic` has no op to add, move or
   resize a harness entry or connector.
4. A48, met again: the first `get_erc_violations` after (3) gave 6 errors and 9 warnings that
   were not there (duplicate nets, one-pin nets, nets with multiple names, wires "inside
   Harness Connector ... not connected to any of its Harness Entries", an unconnected entry):
   the compile read the entries at their old offsets. The project closed by script
   (`WorkspaceManager:CloseObject`) and compiled again by `get_erc_violations(project_path)`:
   all gone, the netlist right. Reported success both times.
5. A60, met again: to see a whole sheet, `Sch:Zoom` with `Action=Document` by script before
   `get_screenshot`; the tool's own zoom is PCB only.

Sorted into A116 (1), new; A65 (2), A69 (2), A59 (3), met again. Before its fix: A48 (4), A60 (5), both on build `0.7.0-20261115-172812`.

**2026-12-02: four boards of one project group read for an audit, read only, one subagent a board**

Release `0.7.0-20261115-172812`.

1. A54, met again, on all four boards: the compiled netlist (pins per net) came from a
   read-only `run_altium_script` over `GetWorkspace.DM_FocusedProject.DM_DocumentFlattened`
   (`DM_Nets`, `DM_Pins`). `get_all_nets` and `get_net_connections` read the PCB only, so a
   schematic-against-board comparison needs the script. 932, 76, 79 and 143 pins/nets read
   this way, the boards' pad nets equal to it.
2. A103, met again: the board's net classes, component classes and differential pairs read
   by a script over `eClassObject` (`MemberName[i]`; `IPCB_ObjectClass.MemberCount` is
   undeclared on AD25, `IsMember(net)` over a net iterator serves). No tool lists them, and
   the finding that mattered (classes and pairs emptied by an earlier board update, every
   width rule matching nothing) was visible only this way.
3. A98, met again: `get_component_primitives` on five diodes returned pads and overlay tracks
   with no coordinates, so a polarity mark against pad 1 could not be checked; a script with
   `GroupIterator` reading X/Y served.
4. A67 (e), met again: `get_board_summary`, `get_pcb_rules`, `get_pcb_layer_stackup`,
   `get_component_pins` act on the focused board only. A second board was read by
   `PCBServer.GetPCBBoardByPath`, which returns nil until that board is opened; the project
   was opened by `get_erc_violations(project_path)`, there being no tool that opens a project
   without compiling it.
5. New: no read-only DRC read. `run_drc` writes (and deletes) a report inside the project
   folder, so a session under a no-write rule cannot use it. Workaround: iterate
   `eViolationObject` and `eConnectionObject` to read the board's saved markers and its
   connection lines. Near A95 and A96.
6. New: no read of a pad's paste or mask override, nor of a placed 3D body's model name (a
   body's `Identifier` read blank by script). A pad set to the paste rule at 0 mil, where a
   solder jumper wants none, was found only by script.
7. A53 (a), met again: the lint refused a nested procedure with its own `var` block ("line 9:
   'j' is not declared"); inlined. Also refused `Pin.DM_PartDesignator` ("does not exist; use
   DM_LogicalPartDesignator"): the suggestion was right.
8. A100, met again and new pitfalls: (a) `FloatToStr` with a decimal comma, again; new:
   `Brd.BoardModified`, `Client.Documents`, `IPCB_ObjectClass.MemberCount` and, on a compiled
   component, `DM_SourceDocument` are undeclared on AD25; the regions inside a poured polygon
   come back from a board iterator with `Net = nil`, read by polygon instead (`O.Net`, then
   its `GroupIterator` regions and their `Holes[]`).

No call failed and no success result read was wrong. Four subagents, about 278k, 197k, 241k
and 229k tokens, 37 to 67 tool calls each, most of them scripts filling the gaps in 1-6.

Sorted into A54 (1), A103 (2), A98 (3), A67 (4), met again; A117 (5), new; A118 (6), new; A53 (7), met again; A100 (8), part (l), part (m).

**2026-12-02: a board's nets named, net classes and pairs carried as schematic directives, its rules brought in line (no placement change)**

Release `0.7.0-20261115-172812`.

1. A50, met again, on a release older than its fix. The design project's own `altium-mcp`
   registration still points at `0.7.0-20261115-172812`, while `bin` holds four later
   releases, `0.7.0-20261123-001227` (A50's fix) among them. `get_erc_violations` gave 6
   errors ("Nets containing floating input pins") and 12 warnings on six unused input pins
   that carry active no-ERC markers (`SuppressAll`, exactly on the pin ends, on disk since
   two days); a read of `DM_Violations(i).DM_IsSuppressed` by script gave 18 suppressed, 0
   errors. An earlier read-only audit had counted them as real errors and asked for markers
   that were already there; this session removed and re-placed one marker before finding
   the cause. Reported success with errors that are not there. New: a design repo whose
   registration is not moved on keeps meeting closed items; `get_server_status` could say
   when a newer release than its own exists.
2. A11, met again: no tool runs Update PCB. The ECO's content (39 net renames, three net
   classes, two differential pairs) was put on the board by script instead: each renamed
   net's pads first read against the compiled netlist (39 of 39 equal), then `IPCB_Net.Name`
   set, classes by `PCBServer.PCBClassFactoryByClassMember(eClassMemberKind_Net)` +
   `AddMemberByName` + `AddPCBObject`, pairs as A103 (b). Read back. The project's class
   generation (`NetClassManualEnabled=1`) should make the owner's next Update PCB find
   them equal; not run.
3. New, a result reported ok that is wrong: `create_pcb_rule`'s description gives
   `InDifferentialPairClass('All')` as the `differential_pair` scope. On AD25 the built-in
   class is "All Differential Pairs": a rule made with the example matched no pair
   (`Scope1Includes` false on both pair objects and their four nets), so its width and gap
   would never apply. `InDifferentialPairClass('All Differential Pairs')` (or `All`)
   matched the two pairs and their nets. Proposed: the description's example, and the tool
   reading back how many objects the scope matches.
4. A103 (d), corrected: `IPCB_Rule.Scope1Includes(obj)` works on AD25 and reads what a
   scope matches (a rule with a known scope matched its two pads). Its "Undeclared
   identifier: InPad" is the query engine refusing a keyword, not the method: `InPad` is not
   a query keyword here. Worse, an unknown keyword did not always raise: in one run
   `InPad('X')`, `PadName Like ...`, `Designator Like ...` and `IsFreePrimitive` each matched
   every pad on the board (944), silently; in another run an unknown keyword raised the
   error. `Name Like 'X*'` parsed and matched no pad. `IsComponentPad` and `HoleSize > n`
   work: a mounting-hole rule scoped `IsPad And (Not IsComponentPad) And (HoleSize > 120)`
   matched exactly the six free NPTH pads. So a rule with a mistyped keyword may apply to
   every object. Proposed as A103 (d): a read of what a scope matches, and
   `create_pcb_rule` refusing a scope that matches everything or nothing.
5. A99, met again, on rules: `Scope1Expression` set between `PCBM_BeginModify` and
   `PCBM_EndModify` inside the `BoardIterator` over `eRuleObject` revisited the two rules
   until the loop guard (110 s), about 15,000 lines returned (992k characters, saved to a
   file by Claude Code). The values were right; later rules in the loop were not reached.
   Workaround as A99: find the rule, destroy the iterator, then modify.
6. New: no tool deletes a PCB rule or changes an existing rule's scope or priority
   (`create_pcb_rule` with `replace` remakes it). Three rules removed and three scopes
   changed by script (`RemovePCBObject`, `Scope1Expression`). Setting `IPCB_Rule.Priority`
   by script raised an exception with an empty message; left as it was (the three rules
   involved match disjoint objects). `create_pcb_rule` with `priority: 1` put the new rule
   at 1; a later `Scope1Expression` change on another rule of that kind moved that rule to 1
   and the new one to 2. Near A38.
7. New: no tool places schematic directives (a Net Class or Differential Pair parameter
   set). Made by script: `SchObjectFactory(eParameterSet)`, `Name`, `Orientation`, a child
   `eParameter` (`ClassName` = the class, or `DifferentialPair` = `True`) added with
   `AddSchObject`, `RegisterSchObjectInContainer`, `SCHM_PrimitiveRegistration`. A child
   parameter left at its default location draws a dashed line from the set to the sheet's
   origin: set its `Location` to the set's (and `IsHidden`). Read back in the saved file
   (RECORD=43 and its RECORD=41 children). `edit_schematic` could take an `add_directive` op.
8. New: `edit_schematic`'s `add_net_label` takes no font; one label's font made smaller by
   script (`SchServer.FontManager.GetFontSpec` to read, `GetFontID(size, 0, ...)` to get one,
   `FontId` set). `FontManager.GetFontName` is undeclared on AD25.
9. A60, met again: `Sch:Zoom` with `Action=Selected` or `Action=Selection` after setting
   `Selection := True` by script did not zoom; whole-sheet screenshots only, too small to
   check a directive's glyph.
10. A53, met again: the lint refused a local `function` using `Result` ("'Result' is not
    declared"); inlined.
11. New: `PCBServer.PCBObjectFactory(eClassObject, eNoDimension, eCreate_Default)` returns
    nil on AD25 (the next property read stops with "Undeclared identifier: MemberKind");
    `PCBClassFactoryByClassMember` works. `IPCB_ObjectClass.RemoveMemberByName` is
    undeclared; `RemoveMember(component)` works. `AddMemberByName` adds a member already in
    the class a second time (duplicates listed by `MemberName[i]`). For A100.
12. `create_net_class` has no `board_path` while two boards were open; done by script on the
    board named by path instead. Near A67 (e).

The compiled netlist before and after the sheet edits was read by script (A54): the same
pin groups, only 39 names changed. No call corrupted anything; the loop in 5 cost one long
result.

Sorted into A119 (1), new; A11 (2), met again; A113 (3, 4), new; A103 (4), met again; A99 (5), met again; A114 (6), new; A69 (7, 8), part (f), part (g); A60 (9), part (c); A53 (10), met again; A100 (11), part (l); A67 (12), met again. Before its fix: A50 (1), on build `0.7.0-20261115-172812`.

**2026-12-02: a jumper put in series with a placed resistor on an existing sheet, a wire run lowered to make room**

Release `0.7.0-20261115-172812`.

1. `get_schematic_data(["R109", ...])` answered `{"error": "No schematic data found"}` twice:
   once with only a vendor SchLib focused, and again right after
   `get_erc_violations(project_path)` had compiled the project, its sheets closed. The
   message does not say that the parts' sheets must be open or the project focused, so it
   reads as "no such designators". Workaround: an offline reader of the SchDoc for
   positions, and `run_altium_script` for pin locations and lengths. Near A60's family of
   reads that depend on what Altium has open; no item names this one.
2. `run_altium_script` with `RunProcess('Sch:Zoom')`, `Action=Rectangle` and
   `Location1/2` in coordinates, reported success, and the next `get_screenshot(sch)`
   showed the sheet at the same whole-sheet zoom. A sheet screenshot of a small area
   therefore has no working path; the whole A3 sheet at 1934 px leaves 0603 parts a few
   pixels wide. A60, met again (a zoom target for `sch`).
3. `edit_schematic` in one call: `delete_at` of two wires, one stub, two junctions and a
   label, `add_wire` of the new run and two stubs, `add_junction`, `place_component` from
   an IntLib (mirrored), `set_parameter` x7: 21 applied, no error, and the compiled
   netlist read back exactly as meant. Held, a lesson: a run can be re-laid in one call.
4. Lesson: the component's Lock Primitives box in a script is `PinsMoveable := False`
   (`ComponentLocked` is undeclared, as `Locked` was in an earlier entry).

Sorted into A67 (1), part (g); A60 (2), part (c); A100 (4), part (l). Nothing to file (3): held.

**2026-12-02: parts added to two existing sheets, Altium with two editor windows**

Release `0.7.0-20261115-172812`.

1. New: `edit_schematic` `place_component` from an `.IntLib`, on a sheet that sits in Altium's
   second editor window (the documents split over two windows). The first call, right after a
   script's `Client.ShowDocument` of that sheet, placed its part. The next call, one more
   `place_component` with 16 wire and power-port ops: `success` false, `applied` 17, every
   `place_component` "could not bring the sheet to the front to place ... from ...IntLib",
   the wires and ports placed (so the stubs stood with no parts for a while). Two retries,
   each after `Client.ShowDocument` by script, failed the same; `Client.CurrentView` named
   another document each time (a sheet a script had opened by `OpenSchDoc`, a library
   `search_library_symbol` had opened, a board), never the sheet shown. Workaround: by script,
   `Replicate` of a part already on the sheet with the same symbol, `MoveToXY`,
   `RotateBy90(..., eRotate180)`, the designator and comment set,
   `RegisterSchObjectInContainer`: each copy got a new `UniqueId`, kept the library link and
   `PinsMoveable` false, and compiled right. 11 parts placed so, on two sheets. Near A61 and
   A90; no item names a sheet in a second window.
2. A90, met again, with a difference: `get_screenshot(view_type='sch')` captured the other
   window's sheet twice, after a script had shown the sheet wanted; here `captured_document`
   named the sheet it did capture, honestly, not the one asked for. No screenshot of the two
   edited sheets could be taken; `check_schematic` and the compiled netlist were the checks.
3. A61, met again: `search_library_symbol` with `library_path` left the vendor `.SchLib` open
   and as Altium's current view; a later script's `Client.CurrentView` still named it. Closed
   by script (`Client.CloseDocument`, not modified).

Sorted into A120 (1), new; A90 (2), met again; A61 (3), met again.

**2026-12-02: a borrowed footprint and a new symbol into a project's libraries, one part placed**

Release `0.7.0-20261115-172812`.

1. New: a project closed by script closed another one. `run_altium_script` with
   `ResetParameters; AddStringParameter('ObjectKind', 'Project'); AddStringParameter('FileName',
   <a script project's .PrjScr>); RunProcess('WorkspaceManager:CloseObject')` succeeded and
   closed the focused design project instead (its `.PrjPcbStructure` written that second), the
   named one still open. No save dialog, nothing lost; reopened by `WorkspaceManager:OpenObject`
   with `ObjectKind=Project` and `FileName`. What held: `Client.ShowDocument` of a document of
   the wanted project, `GetWorkspace.DM_FocusedProject` checked, then `ObjectKind=FocusedProject`.
   Missing: a tool to close a project by path. No item names it.
2. A34 (f), met again, twice: the resident stopped by its `stop` file so the owner's library
   loader (another script) could run; the next call started it again with no trouble.
3. A60, met again: `Client.SendMessage('SCH:Zoom', 'Action=Rect|Location1.X=..|..', 255,
   Client.CurrentView)` after `Client.ShowDocument` of the sheet returned, and the next
   `get_screenshot(view_type='sch')` showed the whole sheet unzoomed (it did capture the right
   sheet and named it).
4. A64 (c), met again: a footprint made by `create_footprints_batch` with `MODEL3D` from a STEP,
   saved: `bodies_3d` gave `rotation_x/y/z` and `model_z_offset` null, "not in the saved library
   file", `model_file` the STEP's full path.
5. Held: A63 (c)'s route, a vendor footprint copied by `get_footprint_primitives`, a spec and
   `create_footprints_batch` with the STEP, read back equal; `create_schematic_symbol` with
   `footprints` linked by path, the placed part's model read back with `MODELDATAFILE0` (A56 b's
   recipe); `edit_schematic` `place_component` from a project `.SchLib` in one call with a wire
   and a port deleted, a port, a wire and a label added, 6 applied.
6. Lessons for `run_altium_script`: `REPLACEALL` is `StringReplace`'s flag, not a function
   (`REPLACEALL(P, '\', '/')` is a compile error); `eImplementationPCBModel` and `c_BroadcastID`
   are undeclared (`c_BroadCast` is the name); a `var` block declaring `T : String` and
   `Near : Boolean` failed "Error in declaration block", and compiled once renamed.

Sorted into A62 (1), met again; A34 (2), met again; A60 (3), part (c); A64 (4), met again; A100 (6), part (l). Nothing to file (5): held.

**2026-12-02: a board updated from its schematic, read back against the compiled netlist**

Release `bin\0.7.0-20261115-172812`.

1. A11, met again: Update PCB run by the owner by hand. The ECO added a new two-pin part with one
   pad on its net and the other on none, where the compiled netlist (`DM_DocumentFlattened`, same
   session, one copy of the project open) puts that pin on an existing four-pin net. A second
   Update PCB answered "No differences detected" with the pad still on no net. Found only by
   reading every component pad's net and comparing with the compiled netlist. Fixed by script:
   `Net.AddPCBObject(Pad)` between `PCBM_BeginModify` and `PCBM_EndModify`; a third Update PCB
   again "No differences detected". Altium's behaviour, not the server's, but a tool for A11
   should end with that pad-against-netlist comparison rather than the ECO's own marks.
2. `get_component_property_values('LCSC')` returned `[]`, reported as success, where the parts on
   the schematic carry that parameter (set the same day). Its description does not say whether it
   reads the board or the sheets; `get_component_data` returns no parameters either. New.
3. Lesson for `run_altium_script`: `IPCB_Component.ParameterCount` is "Undeclared identifier"
   in DelphiScript on AD25; a board component's parameters are not read that way.

Sorted into A11 (1), met again; A107 (2), met again; A100 (3), part (l).

**2026-12-05: scenario test of a release merging upstream 0.8.0 (A84), every closed item's scenario briefly and each new upstream tool once, on a small 2-layer board and its one-sheet project**

Release `bin\0.8.0-20261205-114339`.

1. A84, held: the short check and a one-step regression of every scenario section of the
   closed items gave their baselines: project info, components, grouped ERC with suppressed
   markers (A49, A50) on two projects, the schematic checker, the script checker's comment rule
   (A9); board summary, stack (A2), 38 rules (A7), nets, unrouted 0, full and filtered DRC with
   the report deleted and the folder as before (A5, A17, A19, A20); move, placement check,
   delete, unrouted 1 (A3), route, via; silkscreen; PcbLib inventory and PcbLib from the board
   (A8, A41); OutJob read and run; resident bridge (A30, A35); stack set back unchanged (A13);
   fabricator rule preset dry run (A14); OutJob preset (A12); DbLib search (A40); new project and
   a sheet built into it from a SchLib, the focused project's file unchanged by hash (A10, A26,
   A27). The twenty new tools each ran once and did what their descriptions say, but for
   points 2 to 4.
2. `render_pcb`, reported success, picture wrong: the whole board came out one flat grey, no
   track, pad or pour to be seen, with `drawn` counting 67 Top Layer objects; the same with
   `layers=["Top Layer"]` alone (its `drawn` still lists 35 "multi layer"). The board holds one
   region on Multi Layer the size of the outline that is not copper (`IPCB_Region.Kind` 3, no
   net, not in a polygon, not a keepout): it is painted over everything. `objects_in_area`
   lists the same object as a plain `region` on Multi Layer with no kind. New.
3. `get_altium_windows` lists the resident bridge's own off-screen form (`TScriptForm`,
   "altium-mcp resident <tag> <time>") as `kind` "dialog", `modal` false, and `modal` true while
   a message box was open. `dismiss_dialog` takes any window that list gives, so it could close
   the resident form (not tried). It bears on the plan to let a wedged script's recovery call
   `dismiss_dialog` on what `get_altium_windows` finds. New; near A34.
4. `route_path` with `via_size` and `via_hole` left at 0 took the board's routing via style
   rule's preferred values and placed a via 15 mil across with a 15 mil hole (no ring); `check`
   passed it, no warning, `success` true. The rule was the board's own odd one, but a via no
   fabricator can make went in silently. New, small.
5. A88, met again on this release: after `edit_schematic` `delete_component` on a sheet of an
   open project (left unsaved), `reload_document(discard_changes=true)` answered success with
   the file's unchanged size and time, and the part stayed gone: `get_schematic_pins` gave it no
   pin, `compare_netlist` still listed its two pins removed, the sheet's flag read 0; closing and
   opening the sheet by script did not bring it back either; closing and opening the project did.
   By contrast, `rollback_altium_script(discard_unsaved=true)` on a sheet of the same open
   project, after a script had changed a part's Comment, did restore it (read back by script and
   by `get_project_components`): whatever it does to reopen may serve A88's reload. Also the
   lesson of A88 again: a script's `DoFileSave('PCB')` on the board wrote nothing (file time
   unchanged), and the close after it dropped the board's edits.
6. A96: `run_drc` deleted its report each time (`"deleted": true`, folder as before), but
   Altium kept the report's `.html` open as a document: `list_open_documents` gave one per board
   checked, kind `PICKATASK`, path `file:///…\Design Rule Check - <board>.html`, after the file
   was gone. Closed by script with `Client.CloseDocument`. Closing it in `run_drc` may also
   settle A96's WinError 32.
7. A32, met again: `run_altium_script` with a Yes/No `MessageDlg` and `timeout_seconds=4` took
   about 58 s, "The debugger has been stopped, so it is no longer running", `executor_wedged`
   true, `recovered` false, the message still open. Workaround that worked: `get_altium_windows`
   listed "Confirm" (`#32770`, modal), `dismiss_dialog("Confirm")` closed it, the resident lived
   on and the next script ran.
8. A61, met again: after `build_schematic` into another project, the symbol library it used
   was the active document.
9. Lessons: `query_objects` gives a via's box with its mask expansion (a 24 mil via, bounds 32
   mil across) where `objects_in_area` gives its size, 24. `list_open_documents` lists every
   project, script project and document open across Altium, about 5.4k characters with four
   other projects open. The sandbox's `ResultText` starts as `{"sandbox": "no result set"}`, so
   `ResultText := ResultText + …` keeps that text in front. `write_outjob` with a preset still
   returns about 10.8k characters (the plotted-layer list of every possible copper layer).

Sorted into A121 (2), new; A122 (4), new; A112 (3), a line; A88 (5), met again; A96 (6), met again; A32 (7), met again; A61 (8), met again; A100 (9), part (n); A105 (9), part (h); A67 (9), part (h); A39 (9), met again. Held: A84 (1).

**2026-12-05: scenario test of a release saving and truly discarding in `reload_document` (A88), setting the board's own region in `set_board_shape` (A25) and keeping a via's new net (A115), on a small 2-layer board, its one-sheet project, a new board and two footprint libraries**

Release `bin\0.8.0-20261205-162656`.

1. A88, held: on a board edited by tools (shape, four vias) `reload_document(save=true)` wrote the
   file (size and time changed) and the edits read back by script after the reload and again after
   the project was closed and opened; on a footprint library with a footprint just added by
   `create_footprints_batch` the same (the footprint in the file); on a sheet of the open project
   a new parameter set by `edit_schematic` saved and read back by `get_project_components` and in
   the file. A read-only library: refused, "was not saved (its file's time and size did not
   change); it is left open with its unsaved changes", left open and modified with its new
   footprint. `discard_changes=true` on a sheet of the open project after `delete_component`
   brought the part back (`get_schematic_pins` 2 pins, `compare_netlist` against a snapshot taken
   before: "The netlist is the same"); on the read-only library it dropped the footprint, its
   content unchanged by hash, its time moved although read-only. No argument on a modified
   document, and `save` with `discard_changes`, refused. Small: the first refusal still says "Save
   it first, or pass discard_changes=true" without naming `save=true`, and a successful save
   returns only the file's size and time, nothing saying it was saved.
2. A115, held: two vias touching nothing and two on a track of a net, placed with no net and given
   a net by `modify_pcb_objects` (`changed` 2 each), kept their nets after `reload_document(save=true)`
   and after the project was closed and opened by script; `delete_pcb_objects` (dry run, by net)
   and `run_drc` saw them on those nets.
3. A25, held for the region, not for the title's symptom. The board's own region (Multi Layer,
   board cutout) now follows every `set_board_shape`, read by script (area and points inside and
   outside its contour): a saved board, 1994.63 mm² for a 50 x 40 mm shape with one 5 mm corner,
   then for the same shape moved 10 mm from the origin; a board just made by
   `add_project_document(create=True)`, 1994.66; a 30 x 20 mm shape from a mechanical layer, 600;
   it stayed after save and reopen. But `Board.BoardOutline`'s own polygon, what the entry of
   2026-11-14 measured, is still wrong in the session after the call, reported success: on the
   board just made `AreaSize` 1486.63 mm² with (25, 20) mm outside and (60, 20) mm inside, the very
   numbers of that entry; on the saved board the second reshape, and on the new board the first
   reshape after a save and reload, gave 2194.63 for 1994.63 with points left of and below the
   shape inside (a grid of `PointInPolygon` shows a left side running diagonally from the origin
   and a bottom strip reaching past the right edge); the mechanical-layer shape 300 for 600.
   `UpdateBoardOutline` from a script changed nothing; a save and reload (`reload_document(save=true)`)
   healed it every time. Altium draws the shape right. Why it matters: the server's own
   `auto_place_silkscreen` keeps a label on the board by `BoardOutline.PointInPolygon`
   (`silk_autoplacer.pas`), so after a reshape in the same session it may take an off-board place
   for on-board or the reverse (not tried); a script or a check reading the outline does too. The
   item's live test checks the region's contour only, and the result's `outline_area` (1994.635
   while Altium's `AreaSize` read 2194.63) is the asked outline's area, not Altium's, so the call
   cannot see it. Proposed: read `BoardOutline.AreaSize` back too and, when it differs, save and
   reload the board (or say so in the result and the description).
4. A96, met again: after one `run_drc` on the board, its report's `.html` stayed open in Altium
   (`list_open_documents`, kind `PICKATASK`) when the file was gone; closed by script.
5. Lesson: `modify_pcb_objects` with `area` takes only objects wholly inside it, as
   `delete_pcb_objects` says: a 24 mil via with its centre 10 mil inside the box's edge matched nothing ("No object
   matched the filters", `success` true); a larger box took it.

Sorted into A124 (1), new; A25 (3), failed; A96 (4), met again; usage in open_items.md's intro (5). Held: A88 (1); A115 (2).

**2026-12-05: scenario test of a release rebuilding Altium's board outline in `set_board_shape` (A25)**
Release: `bin\0.8.0-20261205-170140` (build `0.8.0-ad25-20261205-170140 bb636d5`).

1. A25 held. After every `set_board_shape` in the same session, `Board.BoardOutline.AreaSize`
   and `PointInPolygon`, read by script, match the shape asked, on a grid of 1736 points 2 mm
   apart with none on an edge (0 points wrong each time). A saved 2-layer board, five reshapes
   in a row without a save: 50 x 40 mm with one 5 mm corner, the same moved 10 mm from the
   origin (2194.63 in the last release), a 60 x 40 mm rectangle twice (5 vertices to 4), then
   one 8 mm corner: 1994.63, 1994.63, 2400, 2400, 2386.25 mm². A board just made by
   `add_project_document(create=True)`: the first reshape 1994.63 (1486.63 before), a second
   without a save, a 30 x 20 mm shape from a mechanical layer 600 (300 before), and the first
   reshape after `reload_document(save=true)` 1994.63 (2194.63 before). The board's own region
   followed each time, and the result's `outline_area` equals the `AreaSize` read by script.
2. `auto_place_silkscreen` after a reshape in the same session, on the board with the 8 mm
   corner (not rectangular, so its `PointInPolygon` test runs), `unhide_all=true`: 14 of 16
   placed, each label wholly inside the shape, one beside the rounded corner; the 2 failed
   belong to parts the new edge left outside, restored. The off-board place the last entry
   feared (its point 3) did not happen.
3. Minor: with `unhide_all` false, `auto_place_silkscreen` counts a hidden designator as placed
   without trying it (`APS_PlaceSilkscreen` returns true for `IsHidden`): on a board with 13 of
   16 designators hidden it reported `placed_count` 16 and `failed` [], and one hidden label
   was left lying across the new board edge. Harmless in print, but the count reads as 16
   labels placed. Proposed: leave hidden ones out of `placed_count` and give them as a count
   (A105 (e) already lists them by name).

Sorted into A105 (3), a line in (e). Held: A25 (1, 2).

**2026-12-05: scenario test of a release making the DRC follow the rule priorities the tools set (A38), counting and compiling a rule's scopes in `create_pcb_rule` (A113) and rewording `reload_document`'s refusal and save result (A124), on a small 2-layer board**
Release: `bin\0.8.0-20261205-194401` (build `0.8.0-ad25-20261205-194401 5465a99`).

1. A38 held. On a 2-layer board with 17 vias (rings 4 and 5 mil): an `IsVia` ring rule of 5 mil
   made at 1, then `create_pcb_rules_preset("jlcpcb_2layer_1oz")`, which put its 1.97 mil via
   ring rule at 1 and the 5 mil rule at 2: `run_drc(rules=["Minimum Annular Ring"])` in the same
   session gave 0 (14 in build `143551`). A 6 mil `IsVia` rule at priority 4 (the lowest): 0
   (17 before). A new 6 mil rule at 1: 17 violations, all of that rule. The same rule moved to
   3 with `replace`: 0. A script read the ring rules' `Priority` 1 to 5 in the order asked and
   `FindDominantRuleForObject` = the preset's rule for every via. After `reload_document(save=true)`
   the DRC still gave 0.
2. A124 held. A modified board with no argument: "has unsaved changes. Pass save=true to save it
   first, or discard_changes=true to drop them."; both together still refused; `save=true` gave
   `"saved": true` and a new size and time; a reload of the clean board and one with
   `discard_changes=true` carry no `saved`.
3. A113 held for a scope met the first time in a session: `InPad('X')`, `IsFreePrimitive` and
   `(HoleSize > 2mm)` refused with "No rule was made: " and Altium's message, the board left
   unmodified; one net's scope "11 of 485" (= `query_objects`' 11); a misspelt net "0 of 485"
   with a warning, rule kept; `(IsVia) Or (Not IsVia)` "485 of 485" with a warning; a clearance
   with two scopes gave `{"scope1": "11 of 485", "scope2": "0 of 485"}` and a warning naming
   scope2. With a differential pair added by script, the description's
   `InDifferentialPairClass('All Differential Pairs')` matched 23 of 486 (= `query_objects`), and
   `InDifferentialPairClass('All')` 0 with a warning.
4. A113 failed: the same scope Altium cannot compile, given to `create_pcb_rule` a second time
   in the session, passes the check and the rule is added, `success` true. `InPad('Z')` twice in
   a row on a clean board: the first refused, the second "484 of 486", no warning (not every
   object, so none). Likewise `InPad('X')` (also through `replace=true`, which then replaced a
   good rule with the bad scope) and `IsFreePrimitive`, each "483 of 485"; a second
   `(HoleSize > 2mm)` gave "0 of 485" with the "matches no object" warning instead of a refusal.
   `query_objects` with the same expression was refused every time (twice tried), so it is the
   count's path, not the expression. Worse, once the `(HoleSize > 2mm)` rule was on the board,
   every later `create_pcb_rule` and `query_objects`, with good scopes such as `InNet('<net>')`,
   failed with that rule's message (") expected at Line:4, Char:54"), so no rule could be made
   until the changes were thrown away (`reload_document(discard_changes=true)`). An
   undeclared-identifier rule on the board did not do that (`query_objects("IsVia")` 17 and a
   DRC ran, the rule reporting 0 violations). The item's (a) and (b) so come back on a retry,
   the likely move of a user or agent who sees the refusal.
5. Minor: `query_objects` lists a differential pair object as `"object 18"` in `by_kind`.
6. Minor: a `priority` out of range is refused only after the scope count has run (one query
   call for nothing); the range is known before.

Sorted into A113 (3, 4, 6), back to Open; A125 (5), new. Held: A38 (1), A124 (2).

**2026-12-05: scenario test of a release refusing a rule scope Altium cannot compile every time, not only the first (A113 again (2)), on a small 2-layer board**
Release: `bin\0.8.0-20261205-201347` (build `0.8.0-ad25-20261205-201347 1c1def6`).

1. A113 held this time. On a clean board, `create_pcb_rule` with `InPad('X')` three times in a
   row, `(HoleSize > 2mm)` twice and `IsFreePrimitive` twice: every call refused with "No rule
   was made: " and Altium's message, the board left unmodified (`list_open_documents`). After a
   good ring rule (`IsVia`, "17 of 485") was made, `replace=true` on it with `InPad('X')` twice
   and with `(HoleSize > 2mm)` once: refused each time, the rule kept with `IsVia` (read by
   script). A scope first compiled by `query_objects` (`InPad('Q')`, refused) and then given to
   `create_pcb_rule`: refused. A clearance with a good scope1 and `InPad('X')` as scope2:
   refused. `InPad('Z')` twice later in the session, with seven new rules on the board: refused
   both. `query_objects("InPad('X')")` twice and `which_rule(object_a="InPad('X')")` twice:
   refused each time. Afterwards the board held 38 + the 7 rules made, no temporary query rule,
   and good scopes still worked: one net "11 of 485" (= `query_objects` 11), a misspelt net
   "0 of 485" with the warning, `(IsVia) Or (Not IsVia)` "485 of 485" with the warning, a
   two-scope clearance `{"scope1": "11 of 485", "scope2": "0 of 485"}` with a warning naming
   scope2, a differential pair's `InDifferentialPairClass('All Differential Pairs')` "23 of
   486", `'All'` "0 of 486" with the warning, all as in build `194401`. A batch DRC ran with
   those rules (`ran` true).
2. A113's point 6 held: a priority out of range, or a name already taken, is refused before the
   scope is looked at. With the scope `InPad('X')`, `priority=99` gave "priority 99 is out of
   range: 1 (the highest) to 4 for this kind, which has 3 other rule(s)" and an existing name
   without `replace` "A rule named ... already exists (...). Pass replace=true ...", not the
   scope's error. With `replace=true` and `priority=9` the range counts the other rules less the
   one replaced (1 to 3 with 2 others), right.
3. Minor: a size with a unit in a rule scope is refused by `create_pcb_rule` ("`)` expected")
   while `query_objects` takes the same text and converts it (`(HoleSize > 2mm)` runs as
   `(HoleSize > 78.740157)`, 0 matched). The refusal is right, as the rule would store the text
   as given, but the two tools read one expression two ways and the refusal does not say why.
   Proposed: the refusal says a scope takes a bare number in the engine's unit (mil here), or
   `create_pcb_rule` converts as `query_objects` does and stores the converted text.
4. Minor: a two-scope rule's refusal does not say which scope failed: the clearance with a bad
   scope2 gave the same message as a bad scope1 would.
5. Minor: the message's position refers to the server's own query text, not the scope given:
   `InPad('X')` at the scope's first character is reported "Line:2, Char:50" (49 in build
   `194401`, moved by this build's fresh text), `(HoleSize > 2mm)` "Char:55". Of no use to the
   caller as it stands; drop it, or map it back to the scope.
6. Minor: `priority=-1` is refused with "priority is a whole number: ...", which -1 is; the
   message lacks the "No rule was made: " the other refusals carry.
7. Met again: A34, two resident script projects open at the start and the focus on one of them,
   no design project open; A96, the DRC report tab left open after `run_drc`; A125, a
   differential pair object still listed as `"object 18"` in `query_objects`' `by_kind`.

Sorted into A126 (3 to 6), new, into the run's group 4; A34, A96, A125 (7). Held: A113 (1, 2).

**2026-12-05: scenario test of a release bringing the ratsnest to moved parts (A94), routing only on the layers given (A89), leaving tented vias out of the silk tools (A93), closing the DRC report's document (A96), keeping a hidden designator's turn (A123) and naming the failing scope (A126), on a small 2-layer board**
Release: `bin\0.8.0-20261205-234756` (build `0.8.0-ad25-20261205-234756 fe9d4a5`).

1. A94 held. One connection opened (a short track deleted), then a 2-pad part moved by
   `move_components` (+100 mil): the board's connection objects, read by script, ended at the
   pads' new centres, for the opened net and for a second net whose track the move left
   behind (from the pad to the nearest copper of the net). `set_component_position` to another
   place turned 90: the same, at the new, turned pads. A via given the net by `place_vias`,
   touching nothing, kept its net after the part was moved back, and the ratsnest joined it.
   `place_components` not tried.
2. A89 held. The copper of four nets around a small regulator deleted (16 tracks, 2 vias);
   `route_connections` dry run with `layers: ["Top Layer"]`: 5 routed, 15 tracks all on Top,
   no via; with `["Bottom Layer"]` (SMD pads only): 0 tracks, each connection failed by net
   with "an end is on Top Layer, not on a routing layer". With a no-net track laid across one
   net's path as a wall: Top only (real) routed four nets and failed that one by name ("no
   path keeps the clearance on the routing layers"); Top and Bottom routed it with 2 vias,
   neither on a pad (nearest 0.87 mil from its own pad's edge, not touching; 30 mil from the
   others). Read from the board by script: every track on its layer, every route ending at a
   pad centre; `check_routing` clean (22 segments, 0 off-angle, no sharp corner); DRC
   Un-Routed 0.
   Minor: two 45-degree legs of 0.10 and 0.17 mil, inside the pads, where two pad centres lie
   0.07 and 0.12 mil out of line (an 0603 part's pads against its neighbours'); a straight
   0/45/90 run cannot meet both centres, so not a fault, but it is what the old stubs looked
   like to a reader of `track_list`.
3. A93 held. A 24 mil and an 80 mil via at two visible designators' centres: both "over 1 open
   via" before; after `create_pcb_rule solder_mask_expansion` -30 `IsVia`, `check_silkscreen`
   reported only the 80 mil one (its 20 mil opening), `get_designator_options` gave "overlaps
   via" only for it and offered the other's own spot, `view_silkscreen` drew only the small
   opening, and `set_designator_positions` onto the closed via verified `ok` with no problem.
4. A96 held. `run_drc` twice: `"deleted": true` each, no `restored`, the project folder as
   before (no outputs folder), and `list_open_documents` with no report document. With
   `keep_report=true` and then a plain call: the second `"restored": true`, the kept report's
   files back with their times as left (right: the caller kept it), and no report document
   open after.
5. A123 held. A part turned to the bottom side by script, its designator shown at rotation 90
   by `set_designator_positions`, then hidden with only `visible: false` (rotation 90 by script,
   hidden) and shown again with only `visible: true`: rotation 90 and the same centre.
6. A126 holds for one bad scope, not for two. Right: a bad scope2 ("Altium could not evaluate
   scope2 InPad('X'): Undeclared identifier: InPad."), a bad scope1 likewise, a syntax error in
   scope2 ("... scope2 InNet('GND': ) expected."), a unit in a scope ("... write it in mil on
   this board: (HoleSize > 78.740157)", and that scope then made a rule), `priority=-1` ("No
   rule was made: priority -1 is out of range: ..."). Wrong: a clearance with **both** scopes
   bad, `InPad('X')`/`InPad('Y')` or `InNet('A'`/`InNet('B'` (syntax), returned "No rule was
   made: Not run: 'count_rule_scopes' would wait behind a message Altium is showing that waits
   for an answer: 'X2' (#32770, buttons: OK, Cancel): Undeclared identifier: InPad at Line:2,
   Char:50. Continue execution?. Answer it with answer_altium_message ..." (syntax case: ")
   expected at Line:2, Char:103"), and left that script error box open in Altium, together
   with an "Information" box "There is another instance of running, but it is busy at the
   moment" (OK). Every later call is refused until both are answered (`answer_altium_message`
   Cancel, then OK). Three times: once among parallel calls, twice alone. No rule was made and
   no temporary rule was left (rules read by script). It reads as the recount of scope1 alone
   starting while the first count's second error box, cancelled by a posted message, is still
   up. Reported success false, but with a message about a box the server itself left, and the
   server's own text position the item meant to drop.
7. Minor: `query_objects` still gives the server's own position in its refusal ("Undeclared
   identifier: InPad at Line:2, Char:50"), as A126 changed `create_pcb_rule` only.
8. Met again: A23, `get_unrouted_connections` and `route_connections`' failed list give
   `from_pad`/`to_pad` null for ends that are pads.

Sorted into A126 (6), failed; A126 (7), a line; A23 (8), met again. Held: A94 (1), A89 (2), A93 (3), A96 (4), A123 (5).

**2026-12-06: scenario test of a release answering the boxes a stopped scope count raises (A126 again (2)), on a small 2-layer board**
Release: `bin\0.8.0-20261206-022148` (build `0.8.0-ad25-20261206-022148 ac50e63`).

1. A126 held. `create_pcb_rule clearance` with both scopes bad, each alone with nothing in
   between: `InPad('X')`/`InPad('Y')` gave "No rule was made: Altium could not evaluate scope1
   InPad('X'): Undeclared identifier: InPad."; a syntax error in each (`InNet('A'`/`InNet('B'`)
   "... scope1 InNet('A': ) expected."; mixed, undeclared in scope1 and syntax in scope2, and
   the other way round, each named scope1 with its own message. After every refusal
   `answer_altium_message` listed no open message and `get_altium_windows` only the resident
   script form. One bad scope still right: a good scope1 with `InPad('Y')` named scope2, a
   bad scope1 with a good scope2 named scope1. No `Line:n, Char:m` in any of them.
   `query_objects("InPad('X')")` and `query_objects("InNet('GND'")` refused without the
   position ("Altium could not evaluate the expression: ) expected."). A good clearance right
   after was made (`scope_matches` 11 and 35 of 485); the board's rules read by script: the
   38 it had plus that one, no temporary rule. 20 calls, 7.4k characters, no call refused.
2. Lesson: at the session's start two boards from temporary `a126probe_*` folders were still
   open in Altium (not modified), left by the probe that found the cause. Harmless here, but
   a later `board_path`-less call takes the focused board, and they hold memory: a probe
   closes its boards.

Sorted into the run's lessons in open_items.md (2). Held: A126 (1).

**2026-12-06: scenario test of a release refusing a view_type capture of another window's document (A90), reading an output's place in a container as Altium does (A91), and fixing the footprint batch's optional body offset (A127) and unknown layer names (A128), on a small 2-layer board and a new footprint library**
Release: `bin\0.8.0-20261206-041220` (build `0.8.0-ad25-20261206-041220 9a2d8b6`).

1. A90 held. Two sheets of two projects, one in Altium's main window, the other in a second,
   smaller editor window (`Client:NewDocumentForm`) and focused there (read by script; the
   windows' titles read from outside). `get_screenshot(view_type="sch")` refused: "Nothing was
   captured: Altium has <second sheet> focused, but its main window, which a view_type capture
   copies, shows <first sheet>; ... Capture a document of the main window with
   target=\"document:<name>\" ...". With the first sheet focused in the main window the same
   call captured it and named it. `target="document:<first sheet>"` captured the main
   window's sheet (picture checked), switched and put the focused second sheet back
   (`restored_document`, read by script after); `target="document:<second sheet>"` was
   refused, "No visible editing area ... Visible documents: <first sheet>" (A120's split).
2. Minor, A90: the refused `view_type="sch"` call leaves Altium's focus moved. Before it the
   second window's sheet was focused (script); after the refusal ("Nothing was captured") the
   main window's sheet was (script), twice out of two. A following `target="document:..."`
   capture of the main window's sheet then reported `switched_document` false and
   `restored_document` null, true for the state it met but not the state the user left.
   Reported failure, with nothing about the focus.
3. A91 held. An OutJob from `write_outjob`'s JLCPCB preset (Gerber, NC Drill, BOM, pick and
   place in one generated-files container), added to the project, the output folder emptied
   and read after each run: the Gerber's `OutputEnabled1_OutputMedium1` line removed by hand
   with `OutputEnabled1=1`: `get_outjob_settings` connected, the run wrote the Gerbers
   (`outjob_reloaded` false); `OutputEnabled1=0`: not connected (`enabled` false), no Gerbers
   (`outjob_reloaded` true); flag 1 again and `edit_outjob` `set_output` `containers
   {<container>: false}`: the file got `OutputEnabled1_OutputMedium1=0`, its summary
   `containers []`, the run wrote no Gerbers; put back with `true`: the line became `5`, the
   Gerbers written. Tool and folder agreed in all four.
4. A127 held. A `MODEL3D` line with rotations and z offset and no x|y, in a new library: no
   dialog, returned at once, `models_added` 1, the body at 0, 0 (`model_x`, `model_y`, and the
   saved file's `MODEL.2D.X/Y=0mil`). With x|y given, 100 and -50 as given. Only met with a
   board open in Altium, so the other path of the fix (no PCB server yet before the
   library's `FPLIB` line) was not reached.
5. A128 held. One footprint with a good and a bad line of every kind (pad, track, arc, fill,
   via, region, text, body), bad names "Top", "TopOverlay", "Mechanical 15", "M13", a via's
   "Mid 1", "Mech 15", "Top Silk", "Mechanical 13": the eight named in `problems` ("line n:
   KIND: unknown layer name ... - nothing made for this line"), `models_added` 1. By script:
   the footprint holds exactly the ten good lines, a lower-case "top overlay" among them, the
   via Top/Bottom; after the save the tool's dump the same, one body.
6. A64 (c) and A63 (c) held. The bodies above saved by `SaveDoc` and read by
   `get_footprint_primitives`: `placement` "saved library file", rotations 90/0/270 and z
   offset 10, and 0/0/45 and 5, as given and as the saved file's records hold them (read from
   the file's bytes: bare `MODEL.NAME`, `ROTX/Y/Z`, `DZ`); `model_file` the full path. A text
   given as `'.Designator'` at 360 read back as `.Designator` at 0.
7. A48 held. A script removing a No-ERC marker with `RemoveSchObject` and no
   `SCHM_PrimitiveRegistration` got `warnings` naming the line; the same with the notice
   sent, none; a script with the name only in a comment, still warned (comments not read).
8. Minor, A128: the batch takes a `VIA|x|y|size|hole|low|high` record (checked for both
   layers, and given back by `get_footprint_primitives` as `type` "via"), but
   `create_footprints_batch`'s description does not list it.
9. Wasteful, A39 met again: `get_outjob_settings` on the preset's OutJob returns 8.8k
   characters, most of them the Gerber's 55 plotted layers (30 mid layers and 16 planes on a
   2-layer board); two reads to check one output's `connected_containers` cost 17.5k.
   Session: 42 calls, 0 errors, 60.5k characters, 15 `run_altium_script` (open, focus,
   window, save, check, A48, close).

Sorted into A129 (2), new; A130 (8), new; A39 (9), met again. Held: A90 (1); A91 (3); A127 (4); A128 (5); A64 (6), (c) only; A63 (6), (c) only; A48 (7).

**2026-12-06: scenario test of a release linking a symbol library part's footprint to the footprint library beside it (A116), placing from an integrated library on a sheet in a minimized editor window (A120), putting the focus back after a view_type refusal (A129), and saying what an empty schematic read looked at (A67 (g)), on a small 2-layer project and a downloaded vendor library pair**
Release: `bin\0.8.0-20261206-083001` (build `0.8.0-ad25-20261206-083001 3b17a5f`).

1. A116 held. A downloaded vendor pair (one symbol, one footprint of the same name; the
   symbol's footprint link names no library at all, `DatafileLink.Location` empty), copied
   to six folders, with a copy of the same `.PcbLib` in another folder added to the
   project. One `edit_schematic` call, six `place_component`, `save=true`, `applied` 6. Read
   by script from the placed parts, and again after `reload_document`: the pair's part
   linked to the `.PcbLib` beside it, not to the project's copy; a symbol whose link named
   the other folder's copy by full path (made by `create_symbols_batch`, saved) relinked
   beside; a `.PcbLib` of another name, the only one beside holding the footprint, used;
   a `.PcbLib` beside that does not hold it, two beside that both hold it, and none beside:
   link left as the symbol had it. Each current. `footprint_libraries` gave the three
   relinked parts' paths, as read.
2. A116: the three parts left as the symbol had them are missing from
   `footprint_libraries` (the item's decision: given for every part placed from a
   `.SchLib`, read back). Their link names no library, so the result says nothing for
   exactly the case where Altium will pick a library by name itself (here the project held
   a copy of the same name). Expected an entry for each, empty or with a note that no
   library is named. Reported success.
3. Minor, near A42/A61: the four `.SchLib` files the call opened itself were left open in
   Altium and marked modified (`list_open_documents`), nothing in them changed (file hashes
   the same). One the session had opened by script before the call was not marked. Closing
   them would ask to save a library the call never changed.
4. A120 held. A sheet in a second editor window (`Client:NewDocumentForm`), that window
   minimized (`IsIconic` true), another project's sheet in front in the main window (read by
   script): `place_component` from a copied vendor `.IntLib` placed the part on that sheet,
   `applied` 1, no error; by script at the position given, its source library the
   `.IntLib`, Design Item ID set, footprint current; the window restored and its sheet
   focused, as the item decided. Again with a board in front of the sheet in that window,
   minimized: two parts from two `.IntLib`s, one rotated, both placed as asked. The error
   path (naming the document in front) was not reached.
5. A129 held. The second window's sheet focused, the main window showing another sheet:
   `get_screenshot(view_type="sch")` refused as A90's fix makes it, twice; the focus read by
   script after each, still the second window's sheet. A following
   `target="document:<main window's sheet>"` captured it, `switched_document` false, and
   the focus stayed where it was.
6. `get_screenshot(target="document:<sheet>")` returned a picture with another program's
   window in it: a taskbar hover preview of a browser, over the lower middle of the editing
   area. No warning, `success` true. The description says Altium's own windows over a
   capture are checked; a window of another program over the area is not, and its content
   (here a page of the user's) goes into the image and to the caller. Near A90.
7. A67 (g) held. With a `.SchLib` in front: "No schematic data found: the focused project is
   Free Documents, with 0 schematic sheets: a library or a document outside a project in
   front is such a project. ... focus the project, or open one of its sheets, and call
   again." Following it (the project's sheet in front) the same call gave both parts, and an
   unknown designator under `missing_designators`; an unknown one alone gives `components`
   [] and `missing_designators`, no error. A new project with two empty sheets, one closed,
   the other in front: "... with 2 schematic sheets, 1 of them open, and none gave a
   component ...".
8. Minor, A67 (g): in that last case the message's advice, "focus the project, or open one of
   its sheets, and call again", does not apply: the project was focused and its sheets were
   read; they hold no component. The advice could be given only when the focused project has
   no sheet (the library case).
9. A modal "Unsaved Changes" box of Altium's (class `HwndWrapper[DefaultDomain;;...]`, WPF;
   Save / Don't Save / Cancel), put up when the second editor window was closed with a
   modified sheet in it: `get_altium_windows` listed it as a modal dialog,
   `list_open_documents` failed "Altium did not start the command", but
   `answer_altium_message` answered "No Altium message is open". So the tool meant for
   answering such a question cannot see it, and the button the user would need ("Don't
   Save") cannot be pressed through the server. Workaround: `dismiss_dialog` (its close box,
   Cancel), then the sheet's flag cleared by script and the window closed again. Near A29/A34.
10. Lesson for the fork's sessions: 26 folders `*_live_*` (`intlib_live_`, and others) from
   live tests between 2026-11-12 and today remain in `%TEMP%`, though the tests' cleanup
   removes them with `ignore_errors`; Altium probably still held a file when it ran.
   Session: 52 calls, 0 errors, 34.5k characters, 23 `run_altium_script` (open, second
   window, read links and parts, focus, close).

Sorted into A116 (1, 2), back to Open; A131 (3), new; A133 (6), new; A132 (8), new; A34 (9), met again; A134 (10), new. Held: A120 (4); A129 (5); A67 (7), (g) only.

**2026-12-06: scenario test of a release naming every symbol library part's footprint library (A116 again (2)) and of the empty schematic read's advice (A132)**

Release `bin\0.8.0-20261206-090508` (`0.8.0-ad25-20261206-090508 c50d85b`).

1. A116 again (2) held. One `edit_schematic` call, six `place_component` of the same vendor
   symbol (its footprint link names no library) from six `.SchLib` files, `save=true`:
   `applied` 6, and `footprint_libraries` names all six: the `.PcbLib` path for the three
   relinked (a same-name `.PcbLib` beside, also where the symbol's link named a same-name
   `.PcbLib` in another folder the project holds; a differently named `.PcbLib` beside, the
   only one holding the footprint), `null` for the three kept (a `.PcbLib` beside without
   the footprint, two beside both holding it, none beside). A script read of each part's
   `PCBLIB` implementation gave the same, all current; the same after `reload_document`.
2. A131 met again, with a detail against its text. This time the call itself opened all six
   `.SchLib` files (none was open before), and two of them were left not modified: the two
   with a `.PcbLib` of the `.SchLib`'s own name beside. The four marked modified, unchanged
   on disk, were the one relinked to a differently named `.PcbLib` and the three kept. So
   having been opened before the call is not what spared one last time; the same-name pair
   is. The result says nothing of them.
3. A132 held. A `.SchLib` in front (Free Documents): `get_schematic_data` still advises
   "focus the project, or open one of its sheets, and call again". The project's sheet in
   front: both parts, an unknown designator under `missing_designators`; the unknown one
   alone gives `components` [] and `missing_designators`, no error. A new project of two
   empty sheets, one closed, the other in front: "... with 2 schematic sheets, 1 of them
   open, and none gave a component. The sheets read are the focused project's (opened by
   the call when closed), and they hold no component." No advice.
4. Minor, near A61: in that last case the sheet that was closed was left open in Altium after
   the read (closed by script at the end). The message says the call opens a closed sheet;
   that it stays open is not said. A read leaving a document open behind the user's back.
5. Lesson: the case "the focused project has sheets, none of them open" (advice kept) could
   not be reached live: closing the last open sheet of a project moves Altium's focus to
   another open project. Only the offline test covers it.
   Session: 25 calls, 0 errors, 20.7k characters, 8 `run_altium_script` (open, read links,
   focus, close); largest `list_open_documents` 2.5k.

Sorted into A131 (2), met again; A61 (4), met again; A132 (5), in its Held line. Held: A116 (1); A132 (3).

**2026-12-06: scenario test of a release removing one object per `delete_at` op (A68), closing the symbol libraries `edit_schematic` opened (A131), keeping the flag of a sheet nothing was applied to (A42), finding a board open under its 8.3 path (A36) and naming the pads of a net's or the whole board's connections (A23)**

Release `bin\0.8.0-20261206-115024` (`0.8.0-ad25-20261206-115024 17d6ae5`).

1. A68 held. Two no-ERC markers and two junctions at one point of a small sheet, two
   overlapping wires through another (`edit_schematic` `add_*`, counted by script): one
   `delete_at no_erc` left one, `applied` 1, warning "operation 1: 1 more no_erc at that
   point remain; repeat the op to remove them"; the next removed the last with no warning;
   a third was an error "nothing of kind no_erc at that point". Junctions the same within one
   call (warning on the first op only). `delete_at wire` removed one of the two wires (the
   one listed first by the iterator), warning "1 more wire".
2. A131 held. A copy of a vendor `.SchLib` opened by script first (not modified), then one
   `edit_schematic` of four `place_component` from four copies of it (a same-name `.PcbLib`
   beside, a differently named one, none, and the one held open): `applied` 4; afterwards
   (`list_open_documents`) the three libraries the call opened were closed, the one open
   before still open and not modified; the four files unchanged on disk.
   `footprint_libraries` as before (A116).
3. A42 held. A clean sheet, one `place_component` of a symbol not in the library: `applied` 0,
   the sheet not modified, and the library the op opened not left open. An applied call left
   the sheet modified (no `save`); an `applied` 0 call on that modified sheet left it
   modified (script read).
4. A36 held. A board closed and opened by script under its 8.3 path: `get_unrouted_connections`
   with the short, the long and a forward-slash path each answered the same board (a track
   deleted through the short path showed as an open connection read through the long one);
   Altium's open documents, counted by script, held one copy. The sandbox's `SaveDoc` with
   the forward-slash path saved it (file time and hash changed), and with the long
   backslash path too (flag false after). As the item's "Not covered" says, the result's
   `board` and `list_open_documents` give the board's 8.3 name.
5. A23 held. With five tracks of a two-pad net deleted on a small 2-layer board:
   `get_unrouted_connections` by `nets`, with no filter, and by `designators` each named
   `from_pad`/`to_pad`; `route_connections(layers=["Bottom Layer"], dry_run=true)`'s failed
   entry named both pads too ("an end is on Top Layer, not on a routing layer"). Minor: the
   connection's end Altium gives lies 0.08 mil from the pad's centre (script read) and is
   named, while the `designators` description says "An end on a pad's centre is named":
   the server names the pad under an end, which is the better behaviour; the description is
   narrower than it.
6. Minor wording: the `delete_at` warning says "1 more no_erc at that point remain" (and
   "remove them") for one object.
   Session: 38 calls, 0 errors, 23.6k characters, 15 `run_altium_script` (open, reopen by
   the short path, pad centres, open documents, counts at the point, `SaveDoc`, close);
   largest `get_board_summary` 1.8k.

Sorted into A135 (5, 6), new. Held: A68 (1); A131 (2); A42 (3); A36 (4); A23 (5).

**2026-12-06: scenario test of a release closing a dialog that holds a sandbox script (A112), naming a query compiler box (A32 (f)), and of the iterator and PreProcess/PostProcess lint (A99, A53), the stack-up dry run (A37) and the recipes marked "not run yet", on a small 2-layer board, a copy of an example board and a new footprint library**

Release `bin\0.8.0-20261206-133918` (`8c8255f`).

1. A112 held. A script `ResetParameters; RunProcess('PCB:Zoom')` (timeout 60) on a board:
   "no result after 60 s", `recovery` {recovered true, attempts 4, `dialog_closed`
   {TStringEditDialog, "Zoom Value (0.001x..4x)", closed true}}, the diagnosis naming the
   dialog; after it `get_altium_windows` listed only the resident form and a probe script
   ran. About two minutes in all. The box opened on the second screen, not over the main
   window, and was found there. A stuck run (`Sleep(90000)`, timeout 20) gave "Altium is not
   responding", `executor_wedged` true and `altium_windows` {`front` {TDocumentForm, the main
   window's title}, `dialogs` []}; Altium came free by itself after the sleep. A command
   that waits for a click in the view was not reachable as a stuck case:
   `RunProcess('PCB:PlaceVia')` returned at once and the next script ran.
2. A32 (f) held, on a copy of an example board given a hole-size rule whose saved scope was
   made `(HoleSize > <n>mm)` in the file: a script that only opened it gave `error` "query
   compiler error", `altium_message` ") expected at Line:2, Char:56. Continue execution?",
   `location.where` "Altium's query compiler, on a rule scope of the board, not this
   script", recovered at the first attempt. Minor: `dialogs_dismissed` 0 while the box was
   answered (`dialog_snapshots` lists its picture). On two copies of a small 2-layer board
   given the same kind of scope (fresh numbers) the open raised no box at all: Altium did not
   compile that scope at load there (a script read the bad scope on the board).
3. New, near A32 (f): `run_drc` on that 2-layer board met the same query compiler box at
   the check and failed with "Altium is showing a message during 'run_drc' that waits for an
   answer: 'X2' (#32770, buttons: OK, Cancel): ) expected at Line:2, Char:56. Continue
   execution?", with nothing saying it is the query compiler on a rule scope (the wording
   `run_altium_script` now has). `answer_altium_message("OK")` twice brought the same box
   back each time ("another_message"); `Cancel` let the check finish.
4. New: the `run_drc` reply that `answer_altium_message` returned once the box was answered
   is the bridge's raw result, not the tool's: called with `rules=["Hole Size"]`, it listed
   4 solder mask sliver violations (the filter not applied), with no `ran`, no `report`, the
   report's `.drc` and `.html` left beside the board, and the `.html` left open in Altium as
   a document (`list_open_documents` kind `PICKATASK`). Reported as success. A plain
   `run_drc` on the main board in the same session deleted its report as A5/A96 have it.
5. A99 held. A script calling `BeginModify`, a property and `EndModify` inside a `while`
   loop driven by `NextPCBObject` ran with `warnings` "line 17: BeginModify inside the loop
   over an iterator (line 15, NextPCBObject): ... Collect the targets first (e.g. in a
   TInterfaceList), destroy the iterator, then change them" (lines right); the same job done
   collect-first gave no warning.
6. A53 held. A script starting with a `{ }` comment and its `var` block after it ran with no
   warning; one `PreProcess` and a `PostProcess` in each branch of an `if/else` ran with the
   warning "1 PreProcess but 2 PostProcess call(s) in the text: fine if the groups balance at
   run time ..."; a `PreProcess` with no `PostProcess` was still refused.
7. A37 held. `set_pcb_layer_stackup(preset="4_layer_1.6mm_7628", dry_run=true)` on a 2-layer
   stack: `would_change` the two outer coppers (1.4 to 1.378 mil) and the existing
   dielectric's four values (type to PrePreg, material to FR-4 7628, 60 to 7.874 mil, 4.8 to
   4.4); `would_add` two layers, each with its copper thickness (0.689) and a `dielectric`
   (Core FR-4 43.1102 4.6; PrePreg FR-4 7628 7.874 4.4). The real call: `changed` 15,
   `differences` [], the stack read back as asked. Minor: the dry run lists 16 values and the
   call counts 15 (which one was not written is not said; perhaps a new layer's value
   already at Altium's default). Both `would_add` entries say `above` "Bottom Layer"; their
   order is only the list's.
8. The recipes marked "Proved by: not run yet" in `docs/recipes.md`: six found, each run once
   as written on a copy:
   (a) A100 (a), (b): ran; the coordinate right (`46200000`), but the text is `4620`, not the
   `4620.00` the section's "Result" line gives (`FmtNum` drops trailing zeros).
   (b) A100 (e): ran (a track count). Its premise did not appear on this build: right after
   `run_drc` the board stayed `GetCurrentPCBBoard` (no report opened, A96).
   (c) A100 (g): ran; the full-circle arc was added (count 1 to 2, radius 2.5, width 5, 0 to
   360, read back), but at Altium's absolute (1000, 1000) mil, off a board whose origin lies
   elsewhere: the recipe does not say its coordinates are absolute (`Brd.XOrigin` /
   `YOrigin` added would put it on the board).
   (d) A64 (d) held: a new footprint with two regions on Mechanical 15, saved; the recipe
   gave `removed`, and after `reload_document` `get_footprint_primitives` read one region
   from the saved file.
   (e) A114 (a): ran; a clearance rule's net scope read 0 before (an untouched copy) and 2
   after. On a rule already Any Net, the modify with no value changed moved that rule from
   priority 4 to 1 of its kind, as the recipe warns. The recipe names
   `eNetScope_DifferentNets` as another value: "Undeclared identifier" on AD25; Altium's
   names are `eNetScope_DifferentNetsOnly` (0), `eNetScope_SameNetOnly` (1) and
   `eNetScope_AnyNet` (2) (`eNetScope_SameNet` not tried).
   (f) A114 (b): ran; a rule removed, the kind's other four at priorities 1 to 4.
   Session: 57 calls, 0 errors, 58.2k characters, 34 `run_altium_script` (open, rules for
   the scope boards, lint cases, recipes, reads back, probes, close); largest
   `get_pcb_rules` 8.5k, `set_pcb_layer_stackup` 5.0k, `answer_altium_message` 4.2k (the
   raw DRC reply).

Sorted into A137 (2), new, into the run's group 8; A138 (3), new; A139 (4), new; A140 (7), new; A136 (8), new, into the run's group 8. Held: A112 (1); A32 (2), (f) only; A99 (5); A53 (6); A37 (7); A64 (8), (d) only; A114 (8), closed.

**2026-12-06: a footprint copied between two project libraries, a part swapped for a wider sibling, net labels added, a project compiled by script**

Release `0.8.0-20261206-133918`.

1. **`run_altium_script` froze Altium on `GetWorkspace.DM_OpenProject(<path>, True)` followed by `DM_Compile`**,
   for a project not yet open in the workspace, a few seconds after `edit_schematic` had saved two of its
   sheets and a library of it had been saved by `SaveDoc`. The tool returned after 120 s "no result after
   120 s: the script is still running and Altium is not responding", last step `sandbox start` (so the hang
   came before the first `SandboxLog`, in the open), `executor_wedged: true`. X2.EXE stayed Not Responding with
   CPU flat (0.14 s in 5 s) for over 5 minutes; `get_altium_windows` listed only the resident script form, no
   modal dialog; `get_screenshot` (`current` and `dialog`) "Screenshot operation timed out". Only ending X2.EXE
   freed it (the owner's word). After the restart `get_erc_violations` with `project_path` opened and
   compiled the same project at once, and a script reading `DM_DocumentFlattened` of the workspace's project
   (no open, no compile) ran in seconds. The usage note in `open_items.md` on a script that opens a project
   names exactly `DM_OpenProject(<path>, True)`. Proposed: the usage line says to open and compile a project with
   `get_erc_violations(project_path=...)` first and let a script only read the flattened document; whether
   the freeze was the open or the compile is not known. New.
2. **A63, met again**: a footprint copied from one project library to another took `get_footprint_primitives`,
   a spec written off its dump and `create_footprints_batch`; the embedded STEP had no file on disk and no tool
   extracts it, so it came out of the source `.PcbLib` offline: olefile, the footprint's `Data` stream's
   `MODELID` matched to the `|ID=` order in `Library/Models/Data`, the `Library/Models/<n>` stream
   zlib-decompressed (the STEP's own header names the part). Read back after the save the same way: model,
   offset and rotations equal to the source's. Worked first time; the matching step is a recipe candidate for A63 (c).
3. **A69, met again** (a part swapped in place): `delete_component` then `place_component` at the old origin in one
   `edit_schematic` call; the library part carried only `MPN` and the footprint, so the seven BOM parameters
   were set again by `set_parameter`, read first from the old part by script. The pins landed on their old
   points, the netlist equal. A swap op that keeps the old part's parameters would save the read and seven ops.
4. A lesson: `GetState_CurrentFootprintModelName` does not exist on a placed `ISch_Component` ("Undeclared
   identifier"); the footprint is read by iterating `eImplementation` children (`ModelType`, `ModelName`,
   `IsCurrent`).

Sorted into A141 (1), new; A63 (2), met again; A69 (3), met again. Held: A56 (4), closed.

**2026-12-06: a second project's sheets edited, its BOM parameters set, while another project stayed focused**

Release `0.8.0-20261206-133918`.

1. `get_schematic_data` answered with another project's parts, reported as success (A67 (g), met again in another
   form). Two projects open, the first one's board in front; `get_erc_violations(project_path=<second>)` compiled the
   second, then `get_schematic_data(["R1", "R5", "U1"])`, called twice, returned the first project's R1, R5 and U1
   with their sheets' paths, designators both projects use. The (g) fix's note says "the compiled project is the
   focused one": here it was not, the first project's board staying in front. Nothing in the result says which
   project was read but the sheet paths. Worked around: the second project's components read by script through
   `OpenSchDoc` on its sheet paths. A `project_path` argument, or the project read named at the result's top, would
   have caught it.
2. `get_screenshot(target="document:<full path of a closed sheet>", open_if_closed=true)` failed with "No Altium
   window found", `restored_document` and `closed_again: true` in the same result, while Altium was running and
   answering every other call (`get_server_status` resident bridge alive, `edit_schematic` and `run_altium_script`
   working the same minute). No open item names it. Worked around by `render_sheet`, which reads the file and
   served the whole job (S5's picture) at about 600 x 330 px a call.

Sorted into A142 (1), new; A143 (2), new.

**2026-12-06: net class directives by blanket, rules before routing**

Release `0.8.0-20261206-133918`.

1. New: a schematic blanket made by `run_altium_script` (`SchObjectFactory(eBlanket)`, four
   vertices, `RegisterSchObjectInContainer`, `SCHM_PrimitiveRegistration`) with a `ClassName`
   parameter set on its edge gave no net class at compile (`preview_eco` and
   `DM_DocumentFlattened.DM_NetClasses` alike) while it crossed the wires only partway, both
   wire ends outside it. Drawn to enclose the wires wholly, the class came, every wire's net
   in it. Reported success both times. The new blanket also drew solid black over the labels
   (`IsSolid` default true), then grey-hatched with `IsSolid := False`, `Transparent := True`;
   readable with `AreaColor := $FFFFFF`, `LineStyle := eLineStyleDashed`. A103, met again
   (no tool places a directive); `edit_schematic` could take an `add_blanket` op with these
   defaults.
2. New: `render_sheet` draws neither parameter sets nor blankets, so a directive's glyph over
   a pin is not seen there; seen only by `get_screenshot` of the document, after
   `Sch:Zoom Action=Document` by script (the document view was panned to an empty area and
   the first capture blank grey).
3. New: `run_altium_script`'s automatic snapshot copied nothing for a script that builds
   every path from one prefix string (`P := 'C:\...\'; OpenSchDoc(P + 'x.SchDoc')`): "the
   script names no document by its full path". Two sheets changed with no rollback. Passing
   `snapshot=[...]` works; the note could say that a path built from parts is not seen.
4. A11, met again: Update PCB of 20 net renames done by script on the board's `IPCB_Net.Name`;
   `preview_eco` clean after. The lint warned "BeginModify inside the loop over an iterator"
   for nets; 20 renamed, no loop. A118, met again: JP pads' paste read by script
   (`PasteMaskExpansionMode` 1, rule).

Sorted into A69 (1), met again; A143 (2), new; A144 (2), new; A145 (3), new; A11 (4), met again; A118 (4), met again; A146 (4), new.

**2026-12-06: audit follow-up on a four-sheet schematic: values, test pads, a note**

Release `0.8.0-20261206-133918`.

1. New: `get_screenshot` with `target` `"document:<sheet>.SchDoc"` on a minimized Altium
   failed with "No Altium window found", which reads as Altium not running; the same call
   with `view_type` `sch` said "Altium window is too small to capture (199x34); is it
   minimized?". The document target could give the second message. Worked around by
   `render_sheet`, which reads the file and served every check of the job.
2. A69 (a), met again: a free text note's wording changed by `run_altium_script` (eLabel
   iterator, `Text` set inside BeginModify/EndModify), no `edit_schematic` op for it. (b)
   held: `set_parameter` with name `Comment` set a placed part's Comment, read back by
   `get_project_components`.

Sorted into A143 (1), new; A69 (2), (a) met again, a line in (b).

**2026-12-06: audit follow-up on a seven-sheet schematic: a connector swapped for a wider one, parts and test pads added, descriptions fixed**

Release `0.8.0-20261206-133918`.

1. A65, met again, with a detail: `create_symbols_batch` with `GRAPHIC|rectangle|1|1|1|...`
   drew the body's line in blue (`Color` 16711680) where every symbol of the same library
   made earlier has Altium's dark red (128) on the light yellow fill (11599871). Reported
   success; seen only by a script reading `ISch_Rectangle.Color`. Fixed by script
   (`Color := 128`, the library saved). A colour field on the rectangle record would do it.
2. A63, met again: a footprint with an embedded STEP copied from one project's PcbLib to
   another's. `get_footprint_primitives` gave the pads, tracks and the body's placement,
   `create_footprints_batch` rebuilt it, but the STEP itself had to be taken out of the
   source library offline (olefile: the footprint's `MODELID` matched to
   `Library/Models/Data`'s record index, the stream zlib-inflated). Read back after the
   save: pads, tracks and the body's offset and rotations equal to the source's.
3. A69 (a), met again: two free-text notes added and two rewritten by
   `run_altium_script` (`SchObjectFactory(eLabel)`, `RegisterSchObjectInContainer`, the
   font and colour copied from a note already on the sheet), and three placed parts'
   `ComponentDescription` set the same way; no `edit_schematic` op for either.
4. Lesson, held: a component's footprint links read by the recipe A56 (b)
   (`eImplementation` iterator, `ExportToParameters`); `GetState_SchImplementationFirst`
   on an `IDispatch` component is "Undeclared identifier", and so is
   `DM_IsModified` on a project's logical document. The files' times on disk served for
   the save check.

Sorted into A65 (1), met again; A63 (2), met again; A69 (3), met again. Held: A56 (4), closed.

**2026-12-25: scenario test of the release that merges upstream 0.8.1, with the arc recipe on the board's origin (A136) and the count of answered boxes (A137)**

Release `0.8.1-20261225-115647`. Small 2-layer board, one sheet, everything on copies.

1. Held, each used once: `replace_component` from a `.SchLib` (dry run: sheet and library
   files and modified flags unchanged, `save` true ignored; three real replacements: unique
   ID, designator and hidden comment kept, two wire ends moved with their pin, library
   closed again, `compare_netlist` the same; refused with a clear reason: other pin numbers,
   a pin pointing another way, unknown symbol, unknown designator). First part placed from a
   symbol: a unique ID of its own, kept over save and reload. `add_no_erc`: `SuppressAll`
   on, two markers took three violations of two kinds out of `total`, `suppressed` 23 to
   26. `add_junction`: default dark red, two `#RRGGBB` read back right, a bad colour refused
   with nothing done. Text outside ASCII in a script, its result, its log and on the sheet;
   outside a string refused. File, program, COM and script-process calls refused before
   Altium, all named with their lines, also with `skip_lint`; the same words in a comment or
   a string, `List.Append` and `FileExists` not refused. `preview_eco`: none on a clean
   project; replaced parts matched by unique ID; a pin map swapped to `(1:2),(2:1)` gave the
   two pads' net changes. `get_erc_violations` still grouped, with `full_list`.
2. A137, held: a board whose rule scope the query compiler cannot compile, opened by script:
   "query compiler error", `dialogs_dismissed` 1, title "X2", one picture, recovered at the
   first attempt.
3. A136 (c), held: recipe A100 (g) as written now puts the arc at (1000, 1000) mil from the
   board's origin, on the board, radius 2.5, width 5, 0 to 360. Its Proved by line can say
   the form with the origin ran.
4. **Recipe A100 (g) marks every open PCB document and PcbLib modified, not only its own
   board**, reported as success. Four unrelated documents open and unmodified before the
   session read modified after it. Isolated on three copies (a board worked on, another board
   and a `.PcbLib` as witnesses), flags read after each statement: an empty
   `PreProcess`/`PostProcess` marks none; `Brd.AddPCBObject` marks its own board only;
   `PCBServer.SendMessageToRobots(Brd.I_ObjectAddress, c_Broadcast,
   PCBM_BoardRegisteration, A.I_ObjectAddress)` marks all three. The arc itself was only on
   its own board. The danger is the next step: a "save all", or a save question answered Yes,
   rewrites files nobody edited. With `Brd.DispatchMessage(Brd.I_ObjectAddress, c_Broadcast,
   PCBM_BoardRegisteration, A.I_ObjectAddress)` in its place only the own board was marked
   (whether it does all the first form does, undo for one, not checked). Another recipe in
   `docs/recipes.md` has the same line for a region (not run). `place_vias`, one via, did not
   mark the witnesses, though the server's own scripts hold the same call; why it differs,
   and the other tools that hold it, not checked.
5. `replace_component`, a false warning and a leftover: the new pin landed exactly on the far
   end of a short wire from the old pin (wire 100 mil, pin moved 100 mil along it).
   Reported: `wires_not_moved`, "the wire is too short for the move", and the warning "the
   nets there are open until they are reconnected". The net was not open: the pin sits on the
   junction the wire led to, and `compare_netlist` said the same netlist. The old stub stays
   on the sheet, under the new pin; `check_schematic` then lists it as a dangling wire and
   the pin as a pin tap. Expected: that case told apart, and the stub removed or named as
   left over. Workaround: `delete_at` the stub.
6. `replace_component` with `library`: `details` carries `workspace` with the old part's
   library name, though no workspace was used and the new part came from the file given.
   Small, but it reads as the new item's source.
7. `render_sheet` draws a CJK character in a parameter as an empty box; Greek, the micro sign
   and plus-minus are right. The text on the sheet itself read back right. Small.
8. A145, met again: a run that saved a library under a path joined from two strings took no
   snapshot ("names no document by its full path").

Not covered: `replace_component` from a workspace, on a mirrored or multi-part component; a
part from an Access DbLib; whether a relinked footprint is reported for a replaced part.

Sorted into A147 (4), new; A148 (5), new; A149 (6), new; A150 (7), new; A145 (8), met again. Held: A137 (2); A136 (3). Nothing to file (1): held.

**2026-12-25: scenario test of the release that fixes the stub under a replaced part's pin (A148), the `workspace` in its details (A149) and the recipes that marked other PCB documents modified (A147)**

Release `0.8.1-20261225-223905`. Small 2-layer board, one sheet, everything on copies.

1. A148, held. The case it came from (pin moved 100 mil along a 100 mil wire): `wires_removed`
   names the stub in the dry run and in the real one, no warning, the netlist the same,
   no dangling wire left in the saved file. Then twelve parts replaced in one call, the
   netlist compared before and after: the only change was the one part whose pin went past
   its wire's end, and it alone got the open-net warning. The reasons not run live before,
   each right: a port, a power port, a junction, a No ERC marker, another pin on the stub,
   nothing at the far end (`wires_kept`). Also right: a mirrored part (stub removed), a net
   label exactly on the far end (stub removed, the net keeps its name), two parts facing each
   other on one 200 mil wire (the first shortens it, the second removes the rest, pin on pin).
2. A149, held: no `workspace` in `details`, dry run or real, for parts from a `.SchLib`.
3. A147, held, with another board, a `.PcbLib` and four unrelated PCB documents open as
   witnesses. A schematic in front: recipe A100 (g) as written (one arc, right place, one
   Undo takes it back, Redo brings it again) and A114 (b) as written (one rule fewer, the
   kind's others at priorities 1 to 4). The library in front: a track added to a footprint as
   A64 (d) says (there after a save and a reload). Each marked its own document only.
   `place_vias` with `board_path` marked no witness either.
4. A148, small, a leftover: a stub whose far end has only a power port (pin, 100 mil wire,
   ground symbol) is kept, "no other wire or pin is at its far end". The net is right and
   nothing is warned, but the wire stays under the new pin and `check_schematic` lists it as
   dangling, as in the first report. Expected: removed as for a wire or a pin at the far end,
   if a power port right on the pin holds the net (not tried). Workaround: `delete_at` the
   wire (not run here).
5. A148, small: the dry run of a mirrored part gives `wires_moved`, `wires_not_moved`,
   `wires_removed` and `wires_kept` all empty, where the real run removed a wire. The `note`
   says only `pin_spacing` is exact, but an empty list reads as "no wire touched"; null, as
   the pins' new positions are, would not.
6. Size: twelve `replace_component` in one call returned 29,000 characters, about 2,400 a
   part, much of it pins that did not move, text boxes and empty lists. Fine for one part,
   costly for a batch.

Not covered: `place_label_block` and `place_copper` by `layout` (A147, the old notice); a
replacement from a workspace, which should still name it (A149); a directive on the stub.

Sorted into A151 (4), new; A152 (5), new; A153 (6), new. Held: A148 (1); A149 (2); A147 (3).

**2026-12-26: scenario test of the release that names the project read (A142), answers the query compiler's box in `run_drc` (A138, A139), refuses a via with no ring (A122) and settles stubs and the reply of `replace_component` (A151 to A153)**

Release `0.8.1-20261226-004526`. A small 2-layer board with one sheet, a second project copied
from it, and copies of a larger example board; unrelated projects open, none marked modified.

1. A142, held. Two projects with the same designators, the second compiled with
   `project_path`, the first one's board in front: `get_schematic_data` gave the first as
   `project_path`, matching each part's sheet, also with no designator found. With the
   second one's board in front it named the second.
2. A138, held. A board not yet open, its saved hole-size scope not compiling,
   `rules=["Hole Size"]`: no box left, `ran` true, `scope_warning`, the filter applied, the
   report gone from the folder. A second run on the open board was silent, as the warning
   says. Small: `run_drc` on a board with 22 such rules also finished, but its warning speaks
   of one rule ("a rule's scope", "that rule"); a script opening that board met one box for
   all 22. A reader who corrects one takes the rest as checked; "at least one rule" would not
   mislead.
3. A139, not tested live: no other box could be raised during `run_drc` from the caller's side.
   Tried: the 22 bad scopes (no box left over), read-only report files, a pour's `Poured` set
   false by script (it stayed true), a new track and via over a pour (no repour message). Met
   on the way, small (near A5): an earlier `.drc` made a few seconds before the call, read-only
   so that Altium could not write its own, was given as this check's `report` (`violations`
   null, `rules` []), with `deleted` and `restored` true; the file was intact. From the code:
   `find_report` allows 2 s before the start, and `written_since` is asked only for a resumed
   call.
4. A122, held. Hole equal to and larger than the diameter from the arguments (one a dry run),
   both from the rule, and one of each: all refused, each value with its source; tracks, arcs,
   vias and the sum of their coordinates the same before and after.
5. **`route_path` with `undo_on_violation` leaves the net's other tracks split** (the question
   A122 left open), reported as "taken off again" and described as "nothing of it is left". On
   the larger board (8519 tracks, arcs and vias), a ground route in an empty place, refused for
   its width: tracks 8229 before, 8313 after, all 84 new ones on that net (279 to 363); arcs
   and vias the same. Two `PCB:Undo` did not take them back. Not on the small board: a route
   begun in the middle of a track and refused for a short left that net's six tracks and the
   board's counts as they were. Likely `AnalyzeNet`, as in A122 (not checked).
6. A122, small: the refusal can name a wrong value. `via_hole` 22 with the rule's diameter 15
   says "its diameter 22 mil (routing via style rule ...)"; `via_size` 10 with the rule's hole
   23.622 says "its diameter 23.622 mil (via_size argument)". Altium seems to raise the via's
   size to its hole, and the message reads the via. The refusal is right. A refusal of values
   from the rule also leaves the board marked modified, though nothing was left on it.
7. A151, held. Only a power port, a net label, a port by its left end, a port by its right end
   (mirrored part) and a power port (mirrored part) at the stub's far end, each net joined to a
   second part by name: the stub removed in all five, no warning, the netlist the same, no
   dangling wire there in the saved file. The stubs with something on them were kept, each with
   its reason.
8. A152, held: two mirrored parts in a dry run, the four wire lists null, the `note` says why;
   the real run then removed the stub of each.
9. A153, held: the same twelve parts in one call, 29,000 characters before, 22,400 now, about
   1,870 a part. Nothing a reader needs was missing (moved pins, wires, reasons, the one
   warning). For two-pin parts little could go: about 10,000 of it is indentation, and 5,400
   the overlapping texts with their boxes, which every part here had.

Not covered: A139's late reply in Altium; A153 on a part with many pins; a replacement from a
workspace.

Sorted into A151 (7), checked; A152 (8), checked; A139 (3), checked, not covered; A154 (5), new; A155 (6), new; A156 (2), new; A157 (3), new; A105 (9), part (i). Held: A142 (1); A138 (2); A122 (4); A153 (9).

**2026-12-26: scenario test of the release that lists only pairs under the clearance (A97), leaves non-copper regions out of the picture (A121), says which rule was not reached (A95) and refuses an argument a tool does not have (A86)**

Release `0.8.1-20261226-124120`. A small 2-layer board, a larger example board of 115 parts,
an example board with a differential pair, two small projects; unrelated projects open, none
marked modified.

1. A97, held for objects on one layer. Whole board, nothing named or selected: 9 violations and
   24 `box_overlaps`. Distances computed apart from Altium, from the primitives' own geometry:
   the same 9 pairs under 6 mil, none missed, and the 18 overlaps checked equal within 0.01.
   `checked` was right for whole board, selection and designators.
   **A distance between two layers is not measured, and nothing says so**:
   `Board.PrimPrimDistance` gives 99999 mil for a silkscreen track against a copper object, so
   only same-layer pairs (and a through-hole pad with copper) count. One part's silkscreen
   crossing another part's copper (0 mil by geometry) was in `box_overlaps` at 25.39, another
   at 4.75 mil at 31.66. The description says "true minimum distances between any primitives
   (pads, silk, etc.)". As before this release: the distances did not change. Reported success.
2. A121, held. The board that came out flat grey is drawn, and the region the size of the
   outline is `region_kind` "board_cutout"; the pours' regions carry none.
3. A125, held: "differential pair", "class", "3D body" in `by_kind`. Small: the pair is listed
   without a `name`; the expression `All` still counts "object 0" (5 on the small board, 1460
   on the larger one), which no `Is...` kind asked for gave back (what they are, not found).
4. A95 (the rules not reached), held. An unrouted board stopped at 500 Un-Routed Net, one real
   clearance violation on it: `rules=["Clearance"]` gave `matching_count` null and
   `rules_not_reached`. Small: without `rules`, 24 rules have a null count, but the clearance
   and silk rules have no line at all and are not named.
5. **`run_drc` does not say that a name in `rules` matches no rule** (near A95 and A86). A
   misspelt kind beside a right one, on a check that finished: `matching_count` 0, the name
   nowhere in the reply, so it reads as clean. On the check stopped at the limit, a name that
   does not exist is in `rules_not_reached`, as if it were a rule. Reported success.
6. A105 (e), held: placed and hidden add up to the parts on two boards (27 and 1; 3 and 13),
   and with `auto_hide` too (2 and 14, `auto_hidden_count` 1).
7. A107 (the property values), held. Small: the name is matched by case: "Footprint" answers
   "none has this property" beside a list holding "footprint".
8. A79, held in the saved library, for `create_schematic_symbol` and the batch. With the
   library named in the entry the name stays as typed, as A79 says.
9. A80, held: no `detached_from` into the focused project; into another one it names the
   focused one. The sheet was in the target's saved file only.
10. A133, held. Refused with the test's own window over the area, and with a taskbar preview
    raised by the mouse (not tried in A133), naming explorer.exe, twice, the preview on screen
    by its window's region throughout; no picture file was written. A region beside the window
    went through. For a repeat: the preview comes only when the pointer enters the button and
    then rests.
11. A143 (a), held: `document:` (an open board and a closed sheet), `current`,
    `get_altium_windows` and `dismiss_dialog` say "Altium is minimized"; a read of the board
    still answers. `view_type` keeps its own sentence ("too small to capture ...").
12. A86, held: seven misspelt or foreign arguments on six tools refused, with the near match,
    nothing run. Raw calls with lists, numbers and booleans as text, and one with `_meta`,
    ran as before.

Not covered: A143 (b); a preview on a second monitor.

Sorted into A159 (1), new; A161 (3), new; A160 (4, 5), new; A107 (7), a new part. Held: A97 (1); A121 (2); A125 (3); A95 (4), in part; A105 (6), in part; A107 (7), in part; A79 (8); A80 (9); A133 (10); A143 (11), in part; A86 (12).

**2026-12-26: scenario test of the release with smaller replies (A105, A39, A43) and named unknown rules (A160)**

Release `0.8.1-20261226-185127`. A small 2-layer board, an example board of 115 parts (one of
210 pads), an example board with one differential pair, a memory module board with 18, a
database library over text files; unrelated projects open, none marked modified. Sizes in
characters, the release before (`0.8.1-20261226-124120`) and this one. "Computed" is the old
form made again from the same data; "measured" is the same call on both releases.

1. A105 (i), held. Every JSON reply was valid and without indentation, the text part of a
   picture reply too. Same call, same board, in the session of the release before and in this
   one: `get_project_info` 1,069 and 901, `get_board_summary` 1,757 and 1,193, one property of 16
   parts 795 and 506, equal in content; `list_open_documents` 5,552 and 4,532, equal but for the
   server's own script project.
2. A105 (a), held. 44 placements, one designator not on the board: 7,413 (computed) and 116;
   positions, rotations and side read back by script, all as asked, and the one locked part
   named in `locked`. A part asked for beyond Altium's coordinate range came back in
   `not_as_asked` with `differs` ["x"] and where it is.
   **A designator given twice in one call is not mentioned**: the part ends at the second
   position, `placed_count` counts it twice, `not_as_asked` is [], since each entry is read back
   before the next one moves the part. Reported success.
3. **A105 (b), held only in part: two pads of another size keep the fields on all the pins.** A
   quad flat pack of 208 pins with two fiducial pads in its footprint: 60,709 (computed) and
   30,455, nearly all of that gain from the indentation. `every_pin` holds `layer` alone: width,
   height and shape are the same on 208 of 210 pads. With the value of most pads in `every_pin`
   and the two others keeping theirs, the same data is 19,431 (computed). A two-pin and a six-pin
   part: 2,544 (computed) and 1,072.
4. A105 (c), held. 209 violations of five rules: unfiltered 12,437, 14 listed, `found_by_rule`
   72, 63, 51, 21 and 2, the same as the lines of Altium's own report file. With `rules`: all 23
   of two rules, 15,751. With `max_violations` 5: 6,966. For the size before, A105's record:
   42,884 and 2,560 for 99 violations of one rule. Small: with `max_violations` given there is
   neither `found_by_rule` nor a note, and the five were of two rules; the other three are seen
   only in the report's counts.
5. A105 (f), held: 575 connections of 125 nets with `max_connections` 5: 1,372, ten nets in
   `by_net`, `net_count` 125 and the note. Before: 3,316 for 893 connections (A105's record).
6. A39, held. `write_outjob` with the preset, measured: 10,857 and 3,827, an edit 9,957 and
   3,118; `get_outjob_settings` 8,805 and 2,787. The ranges written out give the same 54 layers,
   and the file written is the same byte for byte; a range is taken back in `layers`.
   `set_pcb_layer_stackup` with the board's own stack 3,303 (an earlier session's) and 1,094, a
   4-layer preset 4,967 (the same) and 1,575, both "as requested"; with a value Altium changed,
   success false, `differences` naming the entry and `stack` the whole read, 2,121. The value was
   a material name with characters outside the Windows code page, which Altium keeps as other
   characters: said in the reply, but the board is changed by then.
7. A43, held, measured: 20 matches of 20 without a note, 8,021 and 5,826; 2 of 20 with it, 1,385
   and 898; 3 of 3 without; a part number 661 and 306. `tables` only when neither is given.
8. A160, held. A misspelt kind beside a right one: `rules_unknown` with its note, on a finished
   check (`matching_count` the other names') and on one stopped at 500 (null, the real ones in
   `rules_not_reached`). A stopped check without `rules`: `rules_not_in_report` named the three
   enabled clearance rules, the ones without a line; the enabled silkscreen and mask sliver rules
   were not named, and a finished check of the board has no line for them either. On another
   stopped check every rule had a line, and the field was absent.
9. A163, held. "(0.25mm (9.8425mil) < 0.2504mm (9.86mil))": `actual_mils` 9.843, `limit_mils`
   9.858. Small: the limit is worked out from the rounded millimetres, though the exact mils
   stand beside them.
10. A161, held: the one pair (checked by script) and three of 18 on the other board listed with
    their names; `All` counts "no object kind" (5 and 1,460).
11. A107 (the property's case), held: "Footprint", "footprint", "ROTATION" and "Rotation" give
    the values; a misspelt name still answers what was read and which properties there are.
12. A162, held: -90, -180, -270, -360, -45, -450 and -0.5 read back modulo 360 by script; -1 and
    none keep the rotation. `set_component_position` with -90 answers 270.
13. A159, the description's part, held: it says what is measured. Same 9 violations and 24
    `box_overlaps` as before; a silkscreen line over another part's copper is still at 25.39 in
    `box_overlaps`, as the text now says it would be.
14. For the next session: `run_drc` with `keep_report` left Altium's HTML report open as a tab,
    under a `file:///` name; it was closed by looking for its file name among the documents of
    each server module.

Not covered: a check finished through `answer_altium_message`; the old release's `run_drc` and
`get_unrouted_connections` on these boards, whose sizes before are A105's record.

Sorted into A165 (2), new; A166 (3), new; A167 (4, 9), new; A164 (8), a line; usage in open_items.md's intro (14). Held: A105 (1, 2, 3, 4, 5), in part; A39 (6); A43 (7); A160 (8); A163 (9); A161 (10); A107 (11), in part; A162 (12); A159 (13), in part. Not filed (6): a material name outside the code page, already said in the reply.

**2026-12-26: scenario test of the release that names unchecked rules (A164) and leaves a script's message open (A32), with the front document kept (A61)**

Release `0.8.1-20261226-220559`. An example board with 86 vias and an enabled hole size rule its
batch DRC does not check, a small 2-layer board with its sheet, a second small project, and a new
project of two sheets; unrelated projects open, none marked modified before or after.

1. A164, held. A hole size rule every via fails (max 5 mil, read by script: 86 of 86 vias
   larger) was added. `rules` ["Hole Size"]: `matching_count` null, `rules_not_checked` with its
   note. The rule's own name beside "Short-Circuit": 0 for the checked one, the other named as not
   checked. "Short-Circuit" alone: 0, nothing named, its line in the report. Without `rules`: as
   before, six lines, nothing said of the others. The kept report has no hole size line.
   **A kind whose rules are all disabled still reads as clean**: with both hole size rules
   disabled, `rules` ["Hole Size"] gave `matching_count` 0, no `rules_not_checked`, no note, and
   `report.rules` []. Decided so while A164 was built (it speaks of enabled rules only), but the
   caller asked for that kind by name and gets the answer of a pass. Reported success.
2. A33, held. An OK-only message left open by a script (`timeout_seconds` 4), then
   `get_board_summary`: not run, about 1 s, the message named with its picture as closed with its
   only button, "Call it again"; the box gone (read by Win32), the second call answered. Two OK
   messages one after the other: both closed and named in the one refusal, and the script's own
   result was still read by `answer_altium_message`.
3. A32 (a) to (d), held. A Yes/No message: the call ended after about 3 s of its 60, the message
   left open and named, `success` false, `last_step_reached` right. While it was open a bridge
   command and a second script were refused at once, naming it. Answered Yes: `outcome` "replied",
   the script's result with 6. With `timeout_seconds` 2 the same, nothing stopped; a caption it
   does not have was refused naming its buttons; answered No, the script's second message came
   back as "another_message", and after that one the script's own error (a call on nil) as the
   reply, not wedged. A lone `ShowMessage` was closed and counted as before.
4. A32 (e), held. A script killed by an access violation (a mask expansion set on a pad not yet
   added): 21 s of its 90, "script stopped", the last step named, recovered at the first attempt,
   the next script ran.
5. **A waiting script's result is lost to a command that never ran** (A32 (d)). The message was
   answered in Altium, not by the tool, and the script then held Altium for 30 s.
   `list_open_documents`, sent in the first second of the hold, came back after 22 s with "Altium
   did not start the command (not executed)"; when the script had ended,
   `answer_altium_message` said only "No Altium message is open", without the script's result or a
   word that there had been one. By the code the waiting run is dropped when a request is written,
   before it is known whether Altium takes it. That the next command drops it is by design; here
   nothing ran in its place.
6. A106, held. `altium_responding` true when free, still true in the first second of the hold,
   false 23 s into it, true again after. `run_altium_script` during the hold was refused at once,
   the start-up named first. The limit already noted (Windows calls a window hung after 5 s) is
   what let point 5's command through and cost its 22 s.
7. A81, held as far as met: `list_open_documents` marked the one edited board modified and in
   front. The memory limit was not reached (about 1.3 GB) and not forced; the refusal's text was
   read in the code only.
8. A61, held. With another project's board in front, read by script before and after: the front
   document and the focused project were the same after `edit_schematic` placing from a `.SchLib`
   already open, from one that was closed (closed again after), and a call that failed; after
   `build_schematic` into a project and as a free sheet, and one failing with a library in front.
   `move_component` on one of two selected parts: only the moved one lost its selection.
   `get_schematic_data` with one of two sheets closed gave both sheets' parts and closed it again;
   a sheet open with unsaved changes stayed open, modified.
9. **`build_schematic` leaves a `.SchLib` it opened itself open and marked modified, unsaid**:
   A131's fault, fixed in `edit_schematic` only. The library was closed before the call and was a
   copy of one already open (A131's cause); after a build that placed from it, and after one that
   found no such symbol, it was open and modified, its file unchanged. The result does not mention
   it. That it stays open was decided with A61; the modified flag was not part of that. A user who
   closes Altium would be asked to save a library nobody edited.
10. For the next session: a script that closed eleven documents and then showed the home page
    read it as in front, but the next call found another open document there; showing it again
    in a script of its own held. Read the front document in a call after the one that closes.

Not covered: the busy box lying over a message (A33); a real start-up and
`altium_responding` null (A106); the memory refusal itself (A81).

Sorted into A168 (1), new; A169 (5), new; A170 (9), new; usage in open_items.md's intro (10). Held: A164 (1); A33 (2); A32 (3, 4); A106 (6); A81 (7); A61 (8).

**2026-12-27: scenario test of the release that reads `DRCEnabled` (A171), joined script paths (A145), the stack-up's counts (A140), a sheet fitted by name (A143 (b)), the foreground poll (A31) and the project-open usage (A141)**

Release `bin\0.8.1-20261227-030900` (build line `0.8.1-ad25-20261227-030900 0951a28`). A small
2-layer board, a second small project and an example project, all copies.

1. A171, held, in three states of the same board, each compared with `run_drc`. A clearance, a
   width and a silk-to-silk rule were put at priority 1 over the board's own, and three tracks
   placed. All on: the object check, `check_silkscreen` and the DRC named the upper rules. Upper
   ones off by `DRCEnabled` (`Enabled` still read True): `get_pcb_rules` gave them `enabled`
   false, `which_rule` the lower rule at priority 2, and the object check and the DRC the same two
   violations of the lower rules (5 mil under 10, a width of 8 under 10); the search margin went
   from 131 to 31 mil; `route_path` with `undo_on_violation` took its track off again by the lower
   rule; `check_silkscreen` found the one silk violation of the lower rule that the DRC found.
   Every rule of the three kinds off: `which_rule` "No enabled clearance rule applies to this
   pair", `kinds_not_checked` in the object check and `route_path`, `drc_not_checked` in
   `check_silkscreen`, and `run_drc` `rules_not_checked` with a null count.
2. **`run_drc` with `rules` naming a silk-to-silk rule leaves that rule's report rows out**
   (small). With one violation of it listed, `report.rules` was [] and `rules_omitted` 18 of 18;
   without a filter its three rows are there. By the code a row is kept by its descriptor's lead
   ("Silk to Silk"), compared with the kind ("Silk To Silk Clearance Constraint"), which never
   match; silk to solder mask reads the same way ("Silk To Solder Mask"), not tried. The
   violations and `matching_count` were right.
3. `check_silkscreen` gives another distance than the DRC for the same violation (small): 24.6 mil
   against 29.596, limit 30; with a 100 mil rule three different tracks all read 24.6. The
   verdict is Altium's own check and was right. The figure is `PrimPrimDistance` on the text,
   perhaps to its box. Somebody moving the text by that figure moves it too far.
4. Altium's own, not the server's: the first DRC after the upper width rule was switched off
   listed the one track's violation twice, and its report counted 2; by the totals the next DRC
   counted it once.
5. A145, held. A sheet reached by a prefix variable plus a file name and one by two joined
   literals were both copied, though closed before the run; a third, its prefix variable set
   twice, was named in `not_snapshotted` beside the two copies. The script changed and saved all
   three; the rollback gave the first two back byte for byte. A name joined to a function's result
   was named too, though the script only showed it.
6. A140, held. The 4-layer preset on 2 layers: 16 values listed (6 in `would_change`, 5 for each
   new layer), then `changed` 15 and `already_set` 1; `above` "new layer 2", then the bottom
   layer; the stack read by script as asked. The same preset again: `changed` 0, no `already_set`.
7. A143 (b), held. A sheet zoomed into an empty part came whole by its name, `fitted_sheet` true;
   a closed one with `open_if_closed` came whole, was closed again and the board brought back; the
   board, zoomed to a part, had the same view after both, with no `fitted_sheet`.
8. **Two `get_screenshot` calls sent in one message run over each other.** Each switches the
   document, waits and copies the screen, and nothing keeps the other out. Met three ways:
   "No visible editing area for '<A>'. Visible documents: <B>" while A was open (also when
   repeated on purpose, one of two failing); `document`, meant for the sheet in front, reported
   success with the other call's board (`captured_document` did say so); a sheet's zoomed view
   already fitted by the other call. The document each brings back may then be the other's. The
   description does not say to send them one at a time, and a client sends independent calls
   together. Worked around by one call per message.
9. A capture was refused with "a window of explorer.exe lies over the area", rightly (A133): a
   taskbar preview was left open over Altium with the pointer on the other monitor. It cost
   several calls to see what it was, as the message names the program only and says to move the
   window away. Moving the pointer onto that taskbar button and off again closed it.
10. A31, held. A window of another process in front, `GetForegroundWindow` read about every 5 ms
    in a thread of its own: Altium was never seen in front in three reads by the resident (a DRC
    among them, its dialog giving two events), in a plain script, in two scripts that closed one
    project and opened another (about 3 s before), and in one whose `ShowMessage` the server
    closed (four events), and the window was in front after each. The same poll saw a capture's
    550 ms. Not covered: a call that starts with no window in front, and the resident's start.
11. A141, the usage held. For two projects not open, one of them with a sheet saved seconds
    before, `get_erc_violations(project_path=...)` opened and compiled it, and a script reading
    only `DM_DocumentFlattened` gave its parts and nets at once; the document in front and the
    focused project stayed. No freeze.
12. For the next session: `SCH:Jump` to a location did not move a sheet's view here, whatever the
    coordinates, and `SCH:Zoom` with `Action=ZoomIn` zooms about the mouse pointer. To show an
    empty part, put the pointer over one and zoom in. The live test's "panned off" view may
    be the zoom alone. Showing the home page in a script after the one that closes did not hold
    this time; doing it once more did.

Sorted into A173 (2), new; A174 (3), new; A175 (8), new; A176 (9), new; usage in open_items.md's intro (12). Held: A171 (1); A145 (5); A140 (6); A143 (7); A31 (10); A141 (11). Not filed (4): Altium's own, one violation listed twice by the first DRC after a rule was switched off.

**2026-12-27: scenario test of the release with the wider silk reach (A177), the query rule asked once first (A172), a placements file (A111), a part's box (A98) and the free pad recipes (A101)**

Release `bin\0.8.1-20261227-101910` (build line `0.8.1-ad25-20261227-101910 882ff35`). Copies of a
small 2-layer board, of an example board of 115 parts and of one of 28.

1. A177, held. Silk-to-silk at 100 mil: `check_silkscreen` and `run_drc` both 6, the same pairs and
   distances (29.6 to 54.2 mil); at 29.8 mil both 1; at 20 mil both 0. Then every designator shown,
   a 100 mil silk rule and a 60 mil silk-to-mask rule on the designators: 62 silk pairs in both, the
   farthest 96 mil (the DRC lists the 8 text to text ones twice), and the same 40 pads and vias.
   Not tried: a label block's line.
2. **`check_silkscreen` does not ask silk to solder mask about copper tracks and pours, which the
   DRC reports.** In the last state of 1, the mask rule's second scope `All`, the DRC had 71
   silk-to-mask violations and the check 40: the other 31 were 16 tracks and 15 poured regions on
   the copper layer under the text, 5 of them collisions and 15 within 30 mil, so the reach is not
   the cause. By the code only pads, vias and objects on the mask layer are asked. Nothing in the
   result says so (`drc_not_checked` names only the board edge). A board whose mask rule is scoped
   to pads does not show it. Not looked into: why Altium counts copper with no mask opening.
3. A172, held. `IsTrack And InNet('<net>')` for nets of 13, 52 and 1 tracks and one that is not
   there, first with all 41 rules off by `DRCEnabled`, then with all on: 13, 52, 1 and 0 both times,
   the same objects, only tracks of that net, each box equal to the one a script read.
4. A111, held. 80 placements from a JSON file whose name has a space: `placed_count` 80, x, y and
   the rotations and sides asked for right by `get_layout`, the other 35 parts unchanged. A UTF-16
   file was taken. Refused, the layout the same after: a missing file, an object, a string, broken
   JSON, a relative path, `visible` not a boolean, `visible` with `height` alone. `{"visible":
   false}` alone on five parts (designators manual, top left and bottom right) and `{"visible":
   true}` alone on two comments (bottom left) changed `visible` only; on ten parts moved in the
   same call, one in three turned, the text went with its part.
5. **`place_components` splits the tracks of every net it touches, and does not say so (A154's fault
   by another call).** After the 80 placements `get_layout` gave 1571 free tracks for 1459; two
   parts "placed" where they already were took an area's 918 tracks to 973. Cause, by script on the
   board just loaded, nothing moved: `Board.CleanNet` on one net took its tracks from 279 to 363,
   the total length the same (42209.1 mil); a second call added none. It is the call `CleanMovedNets`
   (`pcb_utils.pas`) makes for A94, whose comment says it changes no copper. The other tools that
   call it were not tried. No copper is lost, but a routed board comes back with its tracks cut.
6. **`place_components` with `layer` and no `rotation` turns a part at 0 or 180 by 180 degrees**,
   where its description says to omit `rotation` to keep it. Two parts, 180 to 0 and 0 to 180, in
   the batch and again alone on the reloaded board; parts at 90 and 270 kept theirs. `not_as_asked`
   was empty. Worked around by giving `rotation` with `layer`.
7. A98, held. `box` for 12 parts, at 0, 30, 45, 90, 180 and 270 degrees, five on the bottom side
   and some far off-centre: equal to `BoundingRectangleNoNameComment` read by script, within
   0.001 mil of rounding.
8. A101, held. Place and list and move run as written, another board in front before the first: a
   plated pad with a net, an unplated one without; one moved alone by a small box, then both by a
   large one; read back right, no component's pad listed; the same after a save and reopen, and in
   `get_layout(include_pads)`. A net that is not there gave NOT FOUND (that branch only, the
   placing part left out of the script).
9. For the next session: the DRC of neither example board checks the silk kinds, so a comparison of
   `check_silkscreen` with the DRC needs a board whose DRC does. `run_drc` with `rules` said so
   (`rules_not_checked`); without `rules` it gave 0 violations and no note.

Sorted into A179 (2), new; A180 (5), new; A181 (6), new; usage in open_items.md's intro (9). Held: A177 (1); A172 (3); A111 (4); A98 (7); A101 (8).

**2026-12-27 (third): scenario test of the release with fields for a failed build (A85), a placed part's identity (A107), like parts in one entry (A83) and pin name and port overlaps (A72)**

Release `bin\0.8.1-20261227-171738` (build line `0.8.1-ad25-20261227-171738 c3da062`).

1. A85, held. `build_schematic` with one part not in its library: `success` false with `error`,
   `sheet`, `missing_parts`, `warnings` (the part of a two-part symbol not placed) and the counts
   each a field of its own, no pin map, no file at `sheet_path`, the project unchanged. One
   designator twice (once as `R1` and `r1`, once as a two-part symbol's part A by default and by
   number): refused, both named, no new sheet open and no file. Two `R?` and parts A and B of one
   designator in one build: built, and `get_schematic_pins` gave the pin map's points. An ordinary
   build and edit read back right, non-ASCII parameters too. No per-call spec or pin map file was
   left in the exchange folder. Not tried: two sessions calling at once, (b) and (e).
2. A107, held. Seven parts of an example design and five placed by `build_schematic` and
   `edit_schematic` (from a `.SchLib` and an `.IntLib`), against a script or the saved file's
   records: description, symbol, library, every footprint with its `current` and library, and
   every parameter the same, two parameters just set and not saved among them. The parameters of
   a part's simulation model are left out. A183 beside it, held: `Value` set on a part whose
   simulation model has a `VALUE` became the part's own.
3. **`get_schematic_data` gives only the first placed part of a designator, and does not say so.**
   A symbol of three parts, all placed on one sheet, came back as one entry with the place and size
   of part A; a two-part one the same; two parts both named `R?` as one. By the code the script
   returns them all and the server takes the first match for each designator asked. The entry has
   no `part` field, so a caller cannot tell. `get_schematic_pins` does list the parts.
4. Minor, the same call: `schematic_height` is negative for every part (bottom minus top), and a
   mirrored part is given its rotation with nothing to say it is mirrored.
5. A83, held. 117 parts: 56 entries, 8,049 characters; the same in three pages by `limit` 20 and
   `offset`. 1,041 parts: 360 entries, 57,871 characters, one page; with two `parameter_names`, 360
   entries in two pages (60,066 and 27,472). Against a script's list: `component_count` parts, none
   missing, none twice, no two entries alike; comment, footprint, library reference, sheet and the
   two parameters right for each of the 1,041 parts. Wildcards in either case matched the right
   number of parts, `offset` and `limit` with them too.
6. Minor, `get_project_components`: `parameter_names` that no matched part has gives
   `"parameters": []` on every entry and nothing says that the name is not there, so a wrong name
   reads as parts without a value (as A107's property case did).
7. A72, held, no wrong report. A test sheet: two symbols with colliding names, one of them placed
   twice and one of those turned (one issue a symbol, the right pairs), a ground port over a rail
   port 300 mil below and one at its very point, one over a part's body, two long names side by
   side: all reported and seen in Altium's own capture; a roomy symbol, ports 500 mil apart and
   names with room: not reported and clear there. The 84 example sheets: none of either kind. 29
   sheets of other real designs: 8 reports, 3 of a ground port over a rail port and 5 of three
   symbols' pin names; every one is a real overlap, the three symbols and the port pattern looked
   at in Altium. The two nearest port patterns of the examples, met only with the boxes grown by
   20 mil, are clear in Altium.
8. For A72, by its design: two ports alike in net, style, turn and place, one on the other, are
   not reported. The picture shows one, so nothing says a port is there twice.
9. A67 (a), (b), (d), held. `place_component` with `rotation` 90 and `mirror` put every pin where
   "rotated first, then mirrored in x" says, for a three-pin `.SchLib` symbol and for a part from
   an `.IntLib`, which the build's own probe had left out; the same by `build_schematic`, and by
   `move_component` with 270. A ground port built with `show_net_name` false showed no name. (a)
   was read in the description only.
10. For the next session, A60 met again: `SCH:Zoom` `Action=Selected` still leaves the view. To
    see a detail in Altium's own drawing, put the case on a sheet of its own made small by script
    (`UseCustomSheet`, `CustomX`, `CustomY`, `UpdateDocumentProperties`) and take the fitted
    `document:<name>` capture.

Sorted into A186 (3, 4), new; A187 (6), new; A60 (10), met again. Held: A85 (1); A107 (2); A183 (2), closed; A83 (5); A72 (7); A67 (9), in part. Not filed (8): by A72's design, two ports alike at one point are drawn as one and are one net.

**2026-12-28: scenario test of the release that reports unlocked part bodies (A82), draws parameter sets and blankets (A144) and has the recipes for a compiled netlist (A54), a sheet's settings (A47), a project option (A62) and a sheet cleared or taken out (A52)**

Release `bin\0.8.1-20261228-031400` (build line `0.8.1-ad25-20261228-031400 0203306`).

1. A82, held. Two copies of example sheets with the flag taken off in the file (once `=F`, once
   the field gone): every part reported, one issue a library symbol, a three-part symbol as one;
   the untouched copy and the five sheets of an example project: none. Seven sheets of real designs
   lacked it on their own, on 1 to 6 graphics of one or two parts: all reported, no other part.
   Recipe A82 as written on four sheets, then saved: no graphic without the flag and no report; a
   sheet only opened and saved kept its fault. So a multi-part symbol is covered now. The recipe
   also locks the pins that were not (0x20 of `PINCONGLOMERATE`, 22 pins on two sheets); its
   section does not say so. A part saved with `PinsMoveable` true and its body locked is not
   reported.
2. Minor, `check_schematic`: `body_not_locked` comes last in a sheet's list, so with
   `max_issues_per_sheet` 25 a sheet of 37 issues showed 3 of its 15, and one of 147 showed none.
   The counts are complete; there is no way to ask for one type.
3. A144, held. Parameter sets at the four turns, large, tiny and pair, their names, a visible
   parameter with and without its name, one upright, a six-cornered blanket and a dotted one, and
   the pairs of an example sheet: place, turn and text as in Altium's own capture.
4. **`render_sheet` puts a collapsed blanket in the wrong place when it is low.** Nine collapsed
   rectangles: the four 150 mil high have their box at the bottom right in Altium, about 60 x 60
   mil and 20 mil in from the edges, whatever the width (300 to 800) and the first corner; the five
   200 or 300 mil high have it at the top left, 100 x 100. `render_sheet` draws 100 x 100 at the
   top left for all. The triangle of an open blanket moves the same way (150 against 200 mil
   high). It may be the rule A144 did not find for a cut corner (not tried).
5. Minor, `render_sheet`: a parameter `DifferentialPair` that is not hidden is drawn
   ("DifferentialPair: True", "... False"); Altium does not show it. A visible `ClassName` on a
   pair is shown by both.
6. A54, held, on a project of five sheets with a three-part symbol of 208 pins: `NOT OPEN` before
   the compile, then 600 pins and 209 nets, every pin's net equal to `compare_netlist`'s snapshot,
   and the 356 pin names of two sheets equal to `get_schematic_pins`'.
7. **A pin with no net is given the net `?`, by `compare_netlist` and by recipe A54, as if it were
   a net.** A hidden pin with no net name reads `?`; so do the pins of a multi-part component's
   parts that are not placed. With one part of three placed, `compare_netlist` listed `?` as a net
   of 197 pins that "gained" 196, and it counts in `nets`. Neither says that `?` is no net, so
   those pins read as joined.
8. A62, held in part. `<before>|<after>` right, the option's line in the file, a sheet with unsaved
   changes left unsaved, `PROJECT NOT SAVED` with nothing changed, and the option and its net names
   still there after the project was closed and opened again.
9. **A62: the next compile does not always use the option, and the tools report success.** Two nets
   named by nothing but their port. (a) With no sheet of the project open in Altium,
   `get_erc_violations(project_path=...)` after the change, the recipe's own step, left the old
   names; with one sheet open (unmodified, not one of the two nets') the same call gave the new
   ones. (b) `compare_netlist` right after the change said "The netlist is the same", twice in a
   row, with sheets open; after one `get_erc_violations` it listed the renames. By the code,
   `get_erc_violations` re-announces the open sheets before `DM_Compile` (`RefreshOpenSheets`) and
   the function `compare_netlist` appears to read from does not; with no sheet open there is
   nothing to announce, and `DM_Compile` seems to keep its last result. Workaround: open one sheet
   of the project, then `get_erc_violations`, then read.
10. A62 and A52, to be said in their sections: the first save of a `.PrjPcb` last saved by an older
    Altium rewrites much more than the option's line ("the one line changed" held from the second
    save on). On one example 21 levels of `[Electrical Rules Check]` went from 1 or 2 to 0; the
    ERC's result stayed the same there. A plain `SaveDoc` of the same file does the same, so it is
    Altium's, not the recipe's; a newer example lost no level.
11. A47, held, on a sheet in a project, size B to A3 with the title block on: three parameters
    changed and one added, quotes and non-ASCII too, no object moved, the netlist and the ERC
    counts the same; and on a sheet of custom size to A4. To add to the section: a sheet with a
    template keeps the template's drawing at the old size, so its frame and its own title block
    stay inside the new sheet, over Altium's title block, and still say the old size.
12. A52, held. A sheet with a three-part symbol, buses, ports, no-ERC markers and wires cleared
    (615 objects), and one with sheet symbols (257): only parameters, texts, note and template
    left; the compile without its 208 pins; a part placed on it after. A sheet taken out of the
    middle of the list, open and unsaved: its file unchanged, the last section doubled as the
    recipe says and deleted by its step; then the last one listed, its own section left over and
    deleted. After the project was closed and opened again both were gone and the rest listed once.
    Both sat under a sheet symbol of the top sheet, which the section calls not shown: the symbol
    stays, and the ERC then gives "Missing child sheet for sheet symbol" and an error for each of
    its entries.

Sorted into A188 (9), new; A189 (7), new; A190 (4, 5), new; A191 (2), new; A192 (1, 10, 11, 12), new; A62 (9), failed. Held: A82 (1); A144 (3); A54 (6); A47 (11); A52 (12); A62 (8), in part.

**2026-12-28 (second): scenario test of the release that compiles with a project option just changed (A62, A188), reads a net of `?` as none (A189), draws collapsed blankets where Altium has them (A190), shares a cut list among the issue types (A191) and has fuller recipe sections (A192)**

Release `bin\0.8.1-20261228-051320` (build line `0.8.1-ad25-20261228-051320 f8c0395`).

1. A62 and A188, held. Recipe A62 as written on a copy of a five-sheet example with two nets named
   by nothing but their port, the option switched before each call, and `get_erc_violations`,
   `get_project_components`, `compare_netlist` and `preview_eco` each the first call after it:
   with no sheet open, with one (not one of the two nets'), with all (there
   `get_erc_violations` only in the next state), and with all and one edited and unsaved. The new
   names every time, equal to those of the project closed and opened again; the unsaved edit
   compiled too. The documents open, the one in front, the focused project and the modified marks
   unchanged. The same count in 11 calls (2 violations), and in 5 on a 15-sheet example (64).
2. A188, the part said to be untested: a power port's text changed by a script with no notice, the
   sheet open and not marked modified, was in the next `compare_netlist`. Held.
3. **A sheet closed without saving is still compiled with the dropped edits, and the tools report
   success.** A sheet of an open project: a part deleted (`edit_schematic`, not saved), compiled,
   then closed by script (`SetModified(False)`, `CloseDocument`, as `run_altium_script`'s
   description says). `get_project_components`, `compare_netlist` and `get_erc_violations` after
   it still lacked the part, which the file has, with `unsaved_in_altium` empty;
   `get_erc_violations`' description says that a sheet not open is read from disk. It is the copy
   Altium keeps in memory (A88): one plain `DM_Compile` before the close is enough, without a
   compile the edit goes, so this release did not bring it. Worked around: the file's time moved
   while the sheet is closed; the next compile then read the file. A close by hand with "don't
   save" was not tried.
4. **`reload_document(discard_changes=true)` answers success and keeps the dropped edits, when the
   document is not marked modified** (A88, met again in another form). The sheet of point 3 opened
   again: the edits are there, the mark is off. The reload, twice, gave `success` and the file's
   size and unchanged time, and the part was still gone; a save would write the loss to the file.
   By its description the time is moved when there are changes to drop, and by the mark there are
   none. Cost here: two wrong conclusions and about ten calls. Worked around as in point 3.
5. A189, held. One placed part of a multi-part component deleted: its 144 pins go to `null` in
   `compare_netlist`, and in `preview_eco` to `""`; no net `?`, none in `nets`; a snapshot of the release
   before, which holds `?`, compares as the same.
6. Minor, `preview_eco`: with the part deleted whose unique id the board's component carries, the
   other two parts still placed, the component is listed in `remove_components` with the reason
   "not in the schematic" and in `add_components` as well, and the changes of its pins are not
   listed. The match by unique id is as documented; the reason is not true, and nothing ties the
   two entries together. What Altium's own Update PCB does then was not checked.
7. A190, held. Fourteen collapsed blankets (rectangles 100 to 300 mil high, cut corners, a notch, a
   triangle, a rhombus): every box within 2 mil of Altium's capture, two of them compared by eye. A shown
   `DifferentialPair` and a shown parameter of the sheet are drawn by neither, a `ClassName` by both.
8. A191, held. At caps 25 and 8 on sheets of 37 and 147 issues every type has its turn, the order stays,
   and `cut` plus what is listed is the count. A folder with cap 2 too. Under the number of types
   `body_not_locked` is the first to go, as decided.
9. A192, held, each section against a run of its recipe: the pins A82 locks as well (20), the template's
   frame and old size inside the new sheet (A47, title block off), the first save's 21 ERC levels
   on an older example and none on a newer one (A62), the ERC of a sheet symbol left behind (A52).
   Its step that was not run holds: with the symbol deleted (by script) and the sheet saved, those errors
   are gone. To add there: sheet entries of other symbols that were wired to it then give "Unconnected
   Sheet Entry" warnings.

Sorted into A196 (3, 4), new; A197 (6), new; A198 (9), new. Held: A62 (1); A188 (1, 2); A189 (5), closed; A190 (7), closed; A191 (8), closed; A192 (9), closed.

**2026-12-30: a probe of Altium and the server run on a Windows desktop of their own, so that Altium cannot take the foreground or the keyboard**

Release: `0.8.1-20261228-051320`, unchanged. Altium and the server's process were started on a second
desktop of the same session (`CreateDesktopW`, `STARTUPINFO.lpDesktop`; children inherit it), on a copy
of an example project. The foreground of the user's desktop was read about every 4 ms meanwhile.

1. **Altium was never in front on the user's desktop**, in two runs of 101 s and 20 s (about 27,000
   looks): its own start, the resident's start, script launches, a project and a board opened, a DRC with its
   dialog, a `ShowMessage` the server closed, and Altium's exit. A test window that took the foreground
   and the keyboard 99 times there did not reach the user's desktop either. Bears on A34 (b) and (d) and
   on A30's milliseconds: here there is nothing to give back.
2. The resident, `run_altium_script`, `get_project_info`, `get_board_summary`, `run_drc`,
   `get_altium_windows`, `list_open_documents` and the closing of a message worked there with no change to the server.
3. `get_screenshot` does not: it fails with "the desktop is locked or a secure desktop ... is showing",
   which is not the reason there. `PrintWindow` (flags 0 and 2) gives the frame, panels, tabs and a report
   page, but **the canvas of a board and of a sheet comes out black**. Not tried: Altium's display
   settings, or another way to its picture.
4. Not tried: a server on the user's desktop while Altium is on the other (the server finds
   Altium's windows with `EnumWindows`, which lists its own desktop only), a second Altium opened by
   the user meanwhile, and showing the hidden desktop (`SwitchDesktop`).
5. Apart from the above, `run_drc` on a board whose name holds a dot before its extension
   (`<name> 1.02.PcbDoc`): `success` true, with `report_note` "Altium wrote no report of this check" and no
   per-rule counts. Altium did write it, `.drc` and `.html`, in the project's output folder, its name
   cut at that dot (`Design Rule Check - <name> 1.drc`). `find_report` (`drc.py`) looks for the full
   stem, and the report files stay behind.

Sorted into A199 (1, 2, 3, 4), new; A200 (5), new.

**2026-12-31: scenario test of the release that runs on a hidden desktop (A199), closes a pour's outline (upstream #137), compiles the file of a sheet closed unsaved (A196), keeps a board's modified mark (A194), relinks a component whose part was deleted (A197) and draws texts and harnesses as Altium does (A193)**

Release `bin\0.8.1-20261231-083626` (build line `0.8.1-ad25-20261231-083626 8108039`), the server and its
Altium on the hidden desktop throughout.

1. Upstream #137, held. An L-shaped pour and one with an arc edge by `place_copper`, a triangle by
   `place_polygon_pour`, the board saved and not opened again: in Altium and in the file the last vertex is the
   first, none at absolute (0,0), and the areas are right (750,000 and 400,000 sq mil exactly, the arc one within 14
   of 302,832). `get_pcb_layer_stackup` lists the same three dielectrics before and after.
2. A199, `get_screenshot`, held. The window, a panel, a dialog, a region, a board and a sheet, the sheet also opened
   for the capture: the area drawn is the one `GetViewState` gives, after `zoom_to` on a part and on the board, and on
   a flipped board, which is mirrored; `note` says what is left out. Libraries are refused with the reason, a document
   under a modal dialog too. A board that Altium really showed in 3D (it was saved so) was drawn flat and
   said so, which the item had offline only.
3. A199, minor, new: on a flipped board shown in 3D, `zoom_to="board"` turns the view back to the top side
   (`BoardFlipped` True before, False after). The picture is what Altium then shows, but the reply does not say
   that the user's view was turned. In 2D the flip stays, for a part and for the board. Not tried: `zoom_to` on a
   part in 3D, the user's desktop, and whether Altium's own zoom command does it.
4. A199, small: on a dense board (about 120 parts, all layers shown) a drawn capture with `zoom_to` took some 13 s
   for one part's area and 20 s for the whole board, by the time between the call before and the picture's name; about
   2 s on a small board. Nothing in the description says so.
5. A196, held, on a project of five sheets. Each of the four compile tools as the first call after a sheet was closed
   by script with its edit dropped: the project's first sheet, others, and two sheets in one run; every reply as before
   the edit. A sheet closed by a run with `snapshot=[]` and opened again had the dropped edit and no mark;
   `reload_document(discard_changes=true)` gave the file's content. An unsaved edit on a sheet still open was
   compiled all the while. The files were not changed. For the next test: a deleted resistor does not change the
   ERC here, so for `get_erc_violations` a sheet entry was renamed as well (6 violations, then 2 again).
6. A194, held. `query_objects`, `which_rule` and a rule refused for its second scope left the mark as it was, on a board
   not modified and on one that was; a rule made leaves it set.
7. A197, held. The part deleted whose unique id the board has: the component in `relink_components` alone, and the
   52 pins that leave their nets are the 52 of that part in the file. With the comment changed as well, and then
   with the footprint instead: in both lists, each entry naming the other, the reason true.
8. A195, held: a new sheet and a new board added to one project while another had focus. `detached_from` names the
   other; its file is the same byte for byte and not marked modified.
9. A198, held, the sentence matches the ERC: with the symbol left behind deleted and the sheet saved, "Missing child
   sheet" (1) and the entries' errors (8) are gone, and 4 "Unconnected Sheet Entry" warnings came. Small, for the same
   paragraph: "Nets containing floating input pins" (9 here) come with the sheet's removal too, for inputs elsewhere that
   it drove, and they stay after the symbol is deleted; the recipe does not name them.
10. A193, held, against the 21 stored captures of Altium's screen, not against `get_screenshot`. After one shift for each
    picture, the pieces of ink are 0 to 1.8 mil off at the median in both directions, and the ink of labels, bold ones
    included, is 0.97 to 1.00 of Altium's. Texts at 180, brackets on four sides, entries, types and signal harnesses of
    four widths agree by eye. Over 5 mil: a harness type's name along its line (6 to 8, kerning, as the item
    says), and ports and text frames (A204).

Sorted into A206 (3), new; A207 (4), new; A208 (9), new. Held: A199 (2); A196 (5); A194 (6); A197 (7); A195 (8), closed; A198 (9); A193 (10). Nothing to file (1): held.
