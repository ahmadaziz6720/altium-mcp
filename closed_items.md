# Closed Items

The A-items closed, each with its record: run and held, merged upstream, or decided
against. A newly closed item goes at the end of `## Closed`; the runs done follow. The
items still open or waiting are in [`open_items.md`](open_items.md). Split from that file
on 2026-11-15, when it took the `backlog` plugin's format.

## Closed

### A4 - `get_unrouted_connections` leaves the board modified - CLOSED 2026-11-12

On a freshly opened board
`get_project_info` read "open" before the call and "modified" after, with no primitive count
changed. A read then makes Altium ask to save on close and fails the "nothing unsaved"
check. Likely the `AnalyzeNet` pass, which can join collinear track segments (the script's
own comment). Local: no `AnalyzeNet` on an unchanged board, or restore the document's
modified flag after the read when nothing was changed. (2026-11-12, 4.)
Fixed in `6ad21e8`: a board whose document has no unsaved change is not analyzed (its
ratsnest is the one built when it was opened); one with unsaved changes still is; the
result says which, as `analyzed`. Live test `tests/test_live_unrouted.py` on a copy of the
WiFi board of Altium's Mini PC example (on the old script the read left it modified, its
track count unchanged, as in the finding; on a copy of the Mini PC motherboard the old
script also joined 11 tracks): 1/1 pass in AD25, fails on the old script. Released in
`build-20261112-120520`. Closed: the scenario test of that build held (2026-11-12, third
entry, 3): on a freshly opened board `analyzed` false and the board still "open" after
the call; on a board with unsaved changes `analyzed` true.

### A6 - `get_layout(include_touching=true)` returns whole pours - CLOSED 2026-11-12

For two small chip parts it
returned 8.6k characters, most of it the full outlines of two board-wide ground pours that
only reach into the area. Local: a polygon or region larger than the area is given clipped
to it, or by its net, layer and bounding box with its full outline left out unless asked.
(2026-11-12, 6.)
Fixed in `6ae1092`: with `include_touching`, a pour, region or cutout whose outline (arc
edges included) reaches beyond the area goes into `beyond_area` (type, name, net, layer,
bbox, vertex count) and out of the lists `place_copper` reads; `full_outlines=true` gives
them whole, which the router's two calls ask for (regions are its obstacles). Offline
tests in `test_pcb_layout.py`; live test `tests/test_live_layout.py` (a new board, a
2000 mil pour and a small one): 2/2 pass in AD25, both fail on the old code. Released in
`build-20261112-120520`. Closed: the scenario test of that build held (2026-11-12, third
entry, 4): 5.0k characters for the same call, was 8.6k, the two board-wide ground pours
as `beyond_area` entries.

### A17 - `run_drc` leaves the board modified - CLOSED 2026-11-14

On a freshly reopened board, after
`get_board_summary`, `get_pcb_layer_stackup` and `get_all_nets` the state was still "open";
after one `run_drc` it was "modified", also on a call that reported `ran` false (A18), so
it is something the tool does before Altium's check runs. Same effect as A4: a read makes
Altium ask to save on close and fails the "nothing unsaved" check. Whether Altium's own
DRC from the menu marks the board too was not checked. Local: find the step that marks it
and leave an unchanged board unmodified, as A4 did. Usage until then: close the board with
its modified flag cleared. (2026-11-12, third entry, 5.)
Fixed in `338bfdb`: the check itself marks the board, whenever it finds violations, as it
replaces the board's violation markers (a board with none stays unmodified). The script
reads the flag before `PCB:DesignRuleCheck` and clears it after when the board had no
unsaved change; the result gives `board_modified`. A board with unsaved changes stays
marked. Live test `tests/test_live_drc.py` (`ALTIUM_LIVE=1`, a copy of the WiFi example
board given a via-to-via clearance rule it fails, 8 violations, saved and reopened): passes
in AD25, fails on the old script. Released in `build-20261114-145312`. Closed: the
scenario test of that build held (2026-11-14, second entry, 1): a freshly opened board
with no unsaved change gave `board_modified` false after one full `run_drc` with 4
violations, still "open" in `get_project_info`, the violation objects still on the board;
with unsaved changes `board_modified` true. The project file is marked instead (A19).

### A18 - `run_drc` returns a stale report when the check did not run - CLOSED 2026-11-14

On the first DRC
after a board was closed unsaved and reopened by script it returned `success` false, `ran`
false, "the Design Rule Checker dialog never appeared", as it should, but the reply still
carried `report` with per-rule counts and `violation_count` 4: the file a previous run had
left, not marked stale, and it reads as a result. The same call repeated at once ran
normally. Local: no `report` or counts when `ran` is false (or the file's time checked
against the call's), and find why the first DRC after a reopen does not start. Usage until
then: call again. (2026-11-12, third entry, 6.)
Fixed in `338bfdb`. Not a stale report: the check had run, and the report and counts were
its own. The dialog driver looks a quarter second after its press for the dialog to
close; a small board is checked and answered within that time, the driver is stopped with
the close unseen, and `ran` read false. Reproduced once in sixteen checks of the example
board after a save and reopen, with the "could not be started and was closed" message. The
driver now records the press, and a reply after a press with no close of ours counts as a
check that ran; a check that did not run gives no `report`. Offline tests in
`test_drc.py`; live test in `tests/test_live_drc.py` with the close hidden from the driver:
passes in AD25, fails on the old Python. Not explained: the entry's message was "never
appeared", which says the driver saw no dialog at all; not reproduced. A17's modified
board on that call fits the check having run. Released in `build-20261114-145312`.
Closed: the scenario test of that build held as far as met (2026-11-14, second entry, 2):
three closes unsaved and reopens by script, and the first `run_drc` after each gave `ran`
true with the report that call wrote. The `ran` false path was not met live; the offline
tests cover it.

### A19 - `run_drc` leaves the project file modified, and `get_project_info` does not say so - CLOSED 2026-11-14

The first `run_drc` after a project is opened marks the `.PrjPcb` modified while the
board stays unmodified (A17 held). Saved, the project file gains a `[GeneratedDocument1]`
section naming the DRC report's `.html` in the project's output folder, and two existing
sections move. Later checks do not mark it again (the entry is there), also after the
output folder is deleted; a fresh open of the project does, on its first `run_drc`.
`get_project_info` gives `modified_document_count` 0 and no entry for the project file, so
the "nothing unsaved" check reads clean while closing the project asks to save it. Near
A5 (files a read leaves behind). Local: leave the project as the tool found it, as A17
does the board (its flag read before the check and cleared after when it had no unsaved
change), and give the project file's own state in `get_project_info`. Usage until then:
close the project with its flag cleared (`SetModified(False)` on the `.PrjPcb`
document). (2026-11-14, second entry, 3.)
Cause: the first `PCB:DesignRuleCheck` after a project is opened adds its report to the
project's generated documents, which marks the `.PrjPcb` document modified, whether the
check finds violations or not (reproduced 2026-11-14 on a copy of the WiFi board's
project of Altium's Mini PC example: 0 violations, project file marked). `get_project_info`
walked the project's logical documents only, so the project file itself was never read.
Fixed in `7a8ff22`: `run_drc`'s script finds the project the board is
a document of (none for a board under Free Documents), reads its document's flag before
the check and clears it after when the project had no unsaved change, as A17 does the
board; the result gives `project` and `project_modified` for a board in a project. The
generated-documents entry stays in memory and is saved with the project's next save.
`get_project_info` gives `project_modified` (the `.PrjPcb` document's own flag) and counts
it in `modified_document_count`. Live test `tests/test_live_drc.py`, class
`LiveDrcProjectTest` (`ALTIUM_LIVE=1`, a copy of the WiFi project folder, its board given
a via-to-via clearance rule it fails and saved, then the project opened with
`DM_OpenProject` before its board, fresh for each test, everything under the copy closed
unsaved after): before the fix both tests failed ("True is not false : the check left the
project file modified"; with the project marked by script, `get_project_info` had no
`project_modified` and `modified_document_count` 0). After: 5/5 of `test_live_drc` pass
in AD25 (the two new, A17's two, A18's one); the old class now also closes the DRC
reports its checks opened (helper `close_all_under` in `tests/live_altium.py`, with
`open_project`). Offline: 271 tests pass.
Decided 2026-11-14 by the run, not the owner: a board under Free Documents gives no
`project` or `project_modified`, and the project file is not added to `documents` in
`get_project_info`, because Free Documents has no file to save, and `documents` lists the
project's own documents, which a caller walks by kind.
Local: on `ad25`, in `7a8ff22`. Released in `build-20261114-163431`. Upstream: not yet decided.
Closed: the scenario test of that build held (2026-11-14, third entry, 1): the first full
`run_drc` on a freshly opened project gave `project_modified` false and the `.PrjPcb`
document's flag read 0 by script; a project marked beforehand read `project_modified` true
and `modified_document_count` 1 in `get_project_info`, and stayed marked.

### A20 - `run_drc`'s report ignores the rule filter - CLOSED 2026-11-14

`run_drc(rules=[one kind])` whose
filter matched no violation still returned the per-rule report of all 14 rules, about
2.1k characters a call; nine calls were 26k of a session's 47k characters.
(2026-11-14, second entry, 4.)
Cause: `run_drc` filtered the violations with `drc.matches` and then attached the parsed
`.drc` report whole. A report entry names a rule by its kind and settings (`Clearance
Constraint (Gap=0.2mm) (All),(All)`), never by the rule's own name.
Fixed in `aeb2a9f`: with `rules` given, `drc.narrow_report` keeps the
report entries whose kind is one of `rules` (compared as `matches` compares, `rule_key`:
any case, spacing, a trailing "Constraint"), so "Clearance" keeps the Clearance entries
and not Hole To Hole Clearance. A rule's own name in `rules` keeps the kinds of the
violations that name picked (a name with no violation keeps nothing). `report` then also
gives `rules_omitted`, the number of entries left out; its `violations`, `waived` and
`stopped` stay the whole check's. Without `rules` the report is whole, as before, and
`nets` and `area` do not narrow it. Offline: two tests in `tests/test_drc.py`. Live test
`tests/test_live_drc.py`, `LiveDrcTest.test_report_lists_only_the_rules_asked_for` (a copy
of the WiFi board with its via-to-via clearance rule): `rules=["Width"]` gives a report of
the Width entries only, with `rules_omitted` and the check's totals; `rules=["Clearance"]`
the Clearance entries, the via rule's 8 violations among them; no `rules`, the whole
report. Before the fix (narrowing switched off) it failed: "Items in the first set but not
the second: 'powerplaneconnectrule' 'unroutednet' 'clearance' 'shortcircuit'" (all 7
entries listed for `rules=["Width"]`). After: 6/6 of `test_live_drc` pass in AD25;
offline: 273 tests pass.
Decided 2026-11-14 by the run, not the owner: the report is narrowed to the rules asked
for only, not also to "the rules with violations" (the other half of the item's first
wording), because the plan's decision is the filter alone, and a rule that was checked
and passed is a fact the caller may be asking for.
Local: on `ad25`, in `aeb2a9f`. Released in `build-20261114-163431`. Upstream: not yet decided.
Closed: the scenario test of that build held (2026-11-14, third entry, 2): one report
entry and `rules_omitted` 13 for one kind, the electrical clearance entry only for
"Clearance", a rule's own name keeping its kind; a filtered call 0.66 to 0.89k characters,
was 2.1k.

### A5 - Read calls leave files in the project folder - CLOSED 2026-11-14

`run_drc` writes `Design Rule Check -
<board>.drc` and `.html` beside the board or in `Project Outputs for <project>`, and
compiling (`get_erc_violations`, `get_project_components`) leaves `<project>.PrjPcbStructure`.
On a project that must stay untouched they were deleted by hand. Local: an option on
`run_drc` to delete its report once read (or write it elsewhere, if Altium allows), and the
compile calls to remove a `.PrjPcbStructure` they created where none was before.
(2026-11-12, 5.)
Cause: `run_drc` is Altium's own check, which writes its report (`Design Rule Check -
<board>.drc` and `.html`) beside the board or in the project's output folder, making that
folder when there is none; the tool read the report and left it. The compile calls write
nothing. On a copy of the WiFi project of Altium's Mini PC example with its
`.PrjPcbStructure` removed, `get_erc_violations` and `get_project_components` (the only
tools that compile, `DM_Compile`), the project opened by the call or before it, left the
folder as it was, also 5 to 15 s later; the file appeared when the project was closed, and
as well after a project was only opened and closed with no call at all. An existing one
was written back with the same content. So it is Altium's close of the project, not the
call.
Fixed in `d7e5c32`: once the Design Rule Checker dialog is up, before
the check runs, `run_drc` notes the folders where the report may go and any report already
there (`drc.snapshot_reports`), for the board the bridge script names in the exchange
folder's `last_board.txt` as it brings the board to the front (so also with no
`board_path`). Once the report is read it deletes the report and its `.html`, puts an
earlier report back as it was (bytes and times), and removes the folders the check made,
when empty (`drc.remove_report`); a report left by a check that did not run goes too. The
result's `report` gives `deleted` true and no `path`, `restored` true when an earlier
report was put back, `folder_left` when a folder the check made holds something else;
`keep_report=true` keeps it, with `deleted` false and `path` naming the `.drc`. A report
not deleted (a file error, the board's folder not known) keeps its `path`, with
`delete_error`. Deleting the `.html` the project lists among its generated documents (A19)
brought up no dialog and marked neither the project file nor the board; the entry stays in
the project's memory and is saved with its next save, as before. An output folder the
project sets outside the board's folder is not looked in, as before (no `report`, nothing
deleted). `get_erc_violations` now says when Altium writes the structure file.
Live tests in `tests/test_live_drc.py` (`ALTIUM_LIVE=1`; folder listings with each file's
size and time, helper `listing` in `tests/live_altium.py`): on the copy of the WiFi
project folder, `LiveDrcProjectTest.test_check_leaves_the_project_folder_as_found`
(listing equal, `deleted` true, no `path`, project and board unmodified),
`test_keep_report_keeps_it` and `test_an_existing_outputs_folder_and_report_stay` (an
outputs folder holding another file and an earlier report: all as they were); on the copy
of the board under Free Documents, `LiveDrcTest.test_check_of_the_focused_board_leaves_its_folder_as_found`
(no `board_path`, the report beside the board); and `LiveCompileFolderTest`, two tests (no
structure file where none was; an existing one unchanged). Before the fix the four
`run_drc` tests failed: "Lists differ: ... ('Project Outputs for WiFi_miniPCIe',) ... : the
check left files in the project folder", the earlier report overwritten (2428 bytes for
17), `keep_report` an unexpected keyword argument, the focused board's report left beside
it; the two compile tests passed. After: 12/12 of `test_live_drc` pass in AD25. Offline:
281 tests pass (8 new in `tests/test_drc.py`, for `remove_report` and the dialog driver's
`before_press`).
Usage: a project that must stay untouched gets a `.PrjPcbStructure` when Altium closes it;
delete it after the close.
Decided 2026-11-14 by the run, not the owner: the compile calls are left unchanged, their
part of the item settled by the test passing, because no call writes the
`.PrjPcbStructure`: Altium writes it when the project closes, compiled or not, after the
call has returned, so a call has nothing to remove and could reach the file only by
closing a project the caller may have open.
Decided 2026-11-14 by the run, not the owner: an earlier report in the same place is put
back as it was (bytes and times), not left overwritten by this check's, because the call
is to leave the folder as it found it, and the earlier report is someone's own.
Decided 2026-11-14 by the run, not the owner: the folder is noted when the dialog is up,
for the board named in `last_board.txt`, not by a call made before the check, because with
no `board_path` only the bridge script knows the board, and that moment comes before the
check writes anything at no extra call; when the reply names another board nothing is
deleted (`delete_error`).
Local: on `ad25`, in `d7e5c32`. Released in `build-20261114-163431`. Upstream: not yet decided.
Closed: the scenario test of that build held (2026-11-14, third entry, 3): the project
folder's listing (names, sizes, times) equal before and after a full and three filtered
checks, `keep_report` kept the report and the next check put it back (`restored`, bytes
and times unchanged). The folder's own modification time does change each check, as the
output folder is made and removed in it (third entry, 4): a caller compares the files,
not the folder's time. `.PrjPcbStructure` is written when the project closes, as found.

### A3 - `get_unrouted_connections` reports 0 for a net that is open - CLOSED 2026-11-14

After the only track
between two pads of a 3-pad net was deleted (`delete_pcb_objects`), `run_drc` gave one
Un-Routed Net violation for that net while `get_unrouted_connections(nets=[that net])`
returned `connection_count` 0, four times, also after save, close and reopen. Its pass
(`Board.AnalyzeNet` per net, then a board iterator on `eConnectionObject`) found no
connection object on the board at all; every net had `ConnectsVisible` true. The board was
in 3D view throughout, untested whether that matters; not yet seen on a board open from the
start. Local, to reproduce first: a live test that deletes a track and expects the
connection, in 2D and 3D view; if the connection objects cannot be had reliably, take the
open connections from a DRC Un-Routed Net run instead. Usage until then:
`run_drc(nets=[...])` gives the open connection with its ends. (2026-11-12, 3.)
Reproduced 2026-11-12 in a session fixing A4, on a copy of the WiFi board of Altium's Mini PC
example, freshly opened: every free track, arc and via of a 2-pad signal net removed by a
script, then `get_unrouted_connections(nets=[it])` (nets analyzed, the board being
modified) gave 0 while `run_drc(nets=[it])` gave the one Un-Routed Net between its two
pads, and a board iterator on `eConnectionObject` found none on the whole board, before
and after analyzing. On a copy of the Mini PC motherboard the same iterator found 564 after
one net was analyzed. So it is not the 3D view alone; whether a board has connection
objects at all varies.
Met again 2026-11-12 (third entry, 7) without `AnalyzeNet`: a board saved with one
connection open (DRC: 1 Un-Routed Net), closed and reopened, gave `analyzed` false and
`connection_count` 0, and no `eConnectionObject` on the whole board; before the save, on
the modified board, `analyzed` true also gave 0. So the ratsnest built at open lacks the
connection objects too. 3D view throughout, 2D not tried.
Probe 2026-11-14, on copies of the WiFi board of Altium's Mini PC example, in 2D and in 3D
view (switched with Altium's "3" key): the connection objects are there, and
`Board.AnalyzeNet` is what removes them. The track of a 2-pad net deleted with
`delete_pcb_objects` left one connection object on the net at once, in either view;
`Board.AnalyzeNet` on that net then left none, in either view, and none came back (later
scripts, `Board.ViewManager_FullUpdate`, `PCB:Zoom` redraw, `PCB:ShowConnections`,
`Net.ConnectivelyInValidate`, `PCBServer.PreProcess`/`PostProcess` around it). A copy
saved with the connection open and opened under a new name had it; the same board closed
and reopened by script did not when it had been analyzed before its save: the reopened
board is the one left in Altium's memory, not read again. So every case of this item is
`AnalyzeNet`: the first call analyzed the modified board, and the reopened board was that
same analyzed board. `Net.Rebuild` (and `Board.CleanNet`) brought the connection back, in
either view. On five nets with their copper deleted (2-pad, 3-pad and with vias), the
connection objects after `Net.Rebuild` were per net those of a DRC Un-Routed Net run, 6 in
all, while the tool gave 0. `Net.Rebuild` on every net of a freshly opened board changed no
track and left it unmodified (WiFi: 27 nets, 579 tracks, 0 connections; Mini PC
motherboard: 837 nets in about 3 s, 48,299 tracks, 564 connections before and after),
where `AnalyzeNet` had joined 11 of the motherboard's tracks (A4). `place_copper` also ran
`AnalyzeNet` on the nets of its copper: a track laid half way between the two pads left
no connection object (`Net.Rebuild` then gave the 1). Copper added by `route_track`
(which does not analyze) updated the connection at once. The DRC way would have met a
further stop: after copper under a pour is deleted, Altium answers the Run press with a
"Design Rule Check" message (Run DRC, Cancel, Repour Polygons and Run DRC) that the
dialog driver does not press, and `run_drc` waits (pressed by hand in the probe).
Not explained: the 2026-11-12 reproduction saw no connection object before analyzing,
after its own script removed the copper; `delete_pcb_objects` registers each removal with
the board, which a bare `RemovePCBObject` may not.
Cause: `get_unrouted_connections` and `place_copper` ran `Board.AnalyzeNet`, which removes
every connection object of the net it analyzes, open or not, in 2D and 3D view.
Fixed in `2f3393a`: `get_unrouted_connections` rebuilds the
connections of the nets it reads with `Net.Rebuild` on every call, the board's modified
flag put back when it had no unsaved change (A4); its result no longer has `analyzed`.
`place_copper` rebuilds the nets of its copper with `Net.Rebuild` instead of analyzing
them, so the connections its copper leaves open stay on the board.
Live test `tests/test_live_unrouted.py` (`ALTIUM_LIVE=1`, copies of the WiFi board, closed
unsaved): the tracks of a 2-pad and a 3-pad net deleted, then the read on the changed
board and again after save, close and reopen, in 2D
(`test_deleted_copper_leaves_open_connections`) and in 3D
(`test_deleted_copper_leaves_open_connections_in_3d`), each expecting
`{"NetC39_1": 2, "NetDS1_2": 1}` with the pads named, the board's tracks unchanged and the
reopened board left unmodified; and
`test_place_copper_keeps_the_connections_it_leaves_open` (a half-way track leaves the
connection object, the rest closes it). Before the fix all three failed: "AssertionError:
{} != {'NetC39_1': 2, 'NetDS1_2': 1}" (both views) and "0 != 1 : place_copper removed an
open connection"; A4's test passed. After: 4/4 of `test_live_unrouted` pass in AD25, the
3D test run in 3D; `test_live_layout` (2, `place_copper`) and `test_live_drc` (12) pass.
Offline: 281 tests pass.
Decided 2026-11-14 by the run, not the owner: no DRC fallback and no `source` field,
because the probe found a way that gives the connection objects reliably (`Net.Rebuild`,
equal per net to DRC's Un-Routed Net, in both views), and the DRC way also stops on
Altium's repour message after copper under a pour was deleted.
Decided 2026-11-14 by the run, not the owner: the nets read are rebuilt on every call, also
on a board with no unsaved change (its flag put back), not only on a modified one, because
a board closed and reopened in the same Altium keeps the connections it had in memory, and
a rebuild changes no copper and is quick.
Decided 2026-11-14 by the run, not the owner: `place_copper` rebuilds instead of analyzing
too, because its analysis took the open connections of every net it touched off the board,
for Altium's own view and any reader that does not rebuild; `Net.Rebuild` over
`Board.CleanNet`, which brought the connection back too, because only the rebuild was
checked to change no copper on whole boards.
Decided 2026-11-14 by the run, not the owner: `analyzed` is dropped from the result, because
every call now rebuilds the nets it reads, so it would always be true.
Decided 2026-11-14 by the run, not the owner: the 3D test switches the view with Altium's
"3" key, Altium brought to the front (no key is sent when it is not), and tells 2D from 3D
by the share of the top layer's red in a screenshot, skipping when either cannot be done,
because no script call switched the view (`PCB:SwitchTo2D3D` with `Mode=3D`, `Mode=Toggle`,
`ViewMode=3D` or none, by `RunProcess` and `Client.SendMessage`) and no document or view
property read differs between the two. A board may open in 3D (a copy under a name last
shown in 3D did), so the test leaves Altium in 2D.
Local: on `ad25`, in `2f3393a`. Released in `build-20261114-180059`. Upstream: not yet decided.
Closed: the scenario test of that build held (2026-11-14, fourth entry, 1): on a copy of a
fully routed board the tracks of a 3-pad net deleted gave the 1 connection DRC gave, the
same after save, close and reopen, the board left "open"; a second net's via-to-via gap
gave its 1 too, and the whole board read 0 once routed again.

### A9 - `run_altium_script`'s compile check reads one declaration per `var` line - CLOSED 2026-11-14

A
leading `var Board : IPCB_Board; Net : IPCB_Net; i : Integer;` on one line was refused
before it ran, "'Net' is not declared"; one declaration per line passed. Delphi allows
several. Local: read every declaration of the line. (2026-11-12, second entry, 2.)
Cause: `split_var_block` took a line as a declaration only when it held exactly one
(`Name1, Name2 : Type;`), and `declared_names` read only what came before the first
colon of a line. A `var` line with several declarations therefore gave one name
(`Board`), the others (`Net`, `i`) were never known to `check_script`, and a later line
of several declarations ended the block, leaving it in the script body. `lint_script`
took every name of a line as `IDispatch` when any declaration of it was.
Fix: `sandbox.py` reads every declaration of a line
(`declarations`, with `declared_names` built on it): a declaration line may hold several,
the `var` line and the lines after it, a comma list (`a, b : Integer`) included, and
comments are ignored; `lint_script` treats as untyped only the names of the `IDispatch`
declarations. Nothing that reaches Altium changed: the text put into the template is the
same lines as before.
Offline tests in `tests/test_sandbox.py` (6 new). Before the fix, 6 failed: "AssertionError:
Lists differ: ['Board'] != ['Board', 'Net', 'i']" (`declared_names` of the line),
"'Net' is not declared. Use a sandbox variable or declare it in a leading var block"
(`check_script` on `var Board : IPCB_Board; Net : IPCB_Net; i : Integer;` and a
body using all three), the block ended at a line of two declarations ("Lists differ: []
!= ['A : Integer; B, C : String;', 'D : Double;']"), a comment's `E : Integer;` read as
a declaration, and a lint check ("1 != 2") on an `IDispatch` line. After: 50 pass in
`test_sandbox` and 288 in the offline list of `.github/workflows/tests.yml`.
Not covered: a `var` section inside a nested procedure or function; the checker reads
only the script's leading `var` block, as before.
Decided 2026-11-14 by the run, not the owner: `a, b : Integer` and several declarations on
a line read by one regular expression for a declaration, used for the block's split, the
names and the lint, because one definition keeps the three from disagreeing again.
Decided 2026-11-14 by the run, not the owner: a trailing comment on a declaration line
stays `//` only, as before, because `{ }` and `(* *)` after a declaration were never read
as part of the block and the item is about several declarations.
Fixed in `7ec1ed2`. Local: on `ad25`, in `7ec1ed2`. Released in `build-20261114-180059`. Upstream: not yet decided.
Closed: the scenario test of that build held (2026-11-14, fourth entry, 2): a leading `var`
line of five declarations, `i, n : Integer` among them, ran; a name declared only in a
`//` comment of that line was still refused before Altium was called.

### A21 - `run_drc` waits on Altium's repour message - CLOSED 2026-11-14

After copper under a pour was deleted,
Altium answered the dialog's Run press with a "Design Rule Check" message (Run DRC, Cancel,
Repour Polygons and Run DRC) that `run_drc`'s dialog driver does not press, so the call
waited until it timed out; the message was pressed by hand. Met 2026-11-14 in the run's
probe for A3, on a copy of the WiFi board of Altium's Mini PC example. Local: the driver
presses Run DRC (the check of the board as it is, pours not changed, so the board and the
result stay what was asked), and the result says the message was met; a live test that
deletes copper under a pour and runs the check, failing on a timeout before the fix.
Decided 2026-11-14 by the run, not the owner: A21 joins group 2 after A9, because a check
that never returns blocks every later step that runs one, its fix is in `run_drc`'s dialog
driver alone, and group 2's scenario test runs `run_drc`.
Cause: the message is a `TMessageForm` of X2.EXE titled "Design Rule Check", its buttons
`TXPBitBtn` captioned "Run DRC", "Cancel" and "Repour Polygons and Run DRC", up about a
second after the dialog's Run press (probe 2026-11-14, a copy of the WiFi board with the
tracks of two nets under its GND pours deleted by `delete_pcb_objects`). The dialog
driver pressed only the Design Rule Checker dialog's Run button and then just kept the
bridge's progress file fresh, so the command, held by the message, counted as working and
waited up to the bridge's 30 minute limit.
Fixed in `ed18a1c`: the driver (`drc.drive_dialog`) looks for the
message while it waits for the dialog to close and, every quarter second, for the rest of
the call; it knows it by its class, title and the captions of its buttons
(`drc.is_repour_prompt`: Run DRC and Repour Polygons and Run DRC, any case, `&` ignored),
never by a button's position, and presses Run DRC, a posted click as the dialog's Run
button gets. The board is checked as it is, its pours not changed. The result gives
`repour_prompt` true and a `repour_note` (the pours were not repoured and may be out of
date: `repour_polygons`, then `run_drc` again); a call that does not meet the message
gives neither. A message that does not take Run DRC after three presses, 2 s apart, is
cancelled (its Cancel button) and the result is `ran` false, with the presses in `notes`.
The board's and the project's flags are handled as before (A17, A19), and other dialogs
as before.
Live test `tests/test_live_drc.py`, class `LiveDrcRepourTest` (`ALTIUM_LIVE=1`, a copy of
the WiFi board, closed unsaved; its cleanup presses Cancel on a message left up and
closes a Design Rule Checker dialog left open, so Altium is never left blocked):
`test_check_presses_run_drc_on_the_repour_message` deletes the tracks of `NetDS1_2` and
`NetC39_1` under the GND pours with `delete_pcb_objects`, runs `run_drc` with a 90 s
limit, and expects `ran`, `repour_prompt`, no message left up, the 3 Un-Routed Net
violations those tracks leave, the pours unchanged (each pour read by the holes and
outline points of its regions: "Repour Polygons and Run DRC" changed Top_GND from 18/481
to 18/476 and found 5 violations) and the board still modified;
`test_no_repour_message_no_field`, the board unchanged, no `repour_prompt`. Before the
fix the first failed: "AssertionError: run_drc did not return within 90 s (Altium's
repour message left up)"; the cleanup answered it and the second test then passed.
After: 14/14 of `test_live_drc` pass in AD25 (the two new, and the 12 of A17 to A20 and A5). Offline: 7 new in `tests/test_drc.py` (the message known by class,
title and buttons; Run DRC pressed when it comes before or after the dialog closes, and
nothing else posted; a message that stays cancelled after three presses, `ran` false;
no message, no flag); 295 tests pass in the offline list of `.github/workflows/tests.yml`.
Decided 2026-11-14 by the run, not the owner: the message counts as Altium taking the
dialog's Run press, so the driver stops pressing the dialog when it is up, because it is
Altium's answer to that press, and waiting for the dialog to close behind it would count
presses the message holds up as failures and close the dialog.
Decided 2026-11-14 by the run, not the owner: a message that will not take Run DRC is
cancelled after three presses and the call reports `ran` false, not left up, because a
message left up blocks Altium for every later call, and a check that was cancelled must
not read as a result.
Decided 2026-11-14 by the run, not the owner: `repour_prompt` is given only when the
message was met, because a call that does not meet it gives the result it gave before,
and its absence says the pours were current.
Decided 2026-11-14 by the run, not the owner: the test reads the pours by the holes and
outline points of their regions, because a repour of the test's board changed those and
left the region count of every pour as it was.
Fixed in `ed18a1c`. Local: on `ad25`, in `ed18a1c`. Released in `build-20261114-180059`. Upstream: not yet decided.
Closed: the scenario test of that build held (2026-11-14, fourth entry, 3): with the track
of a net under a ground pour deleted, `run_drc` returned within seconds, `ran` true,
`repour_prompt` true, the pour unchanged and no message left up; on the unchanged board a
full check gave no `repour_prompt`.

### A10 - No tool to set up a project and its board - CLOSED 2026-11-14

`build_schematic` makes its sheet
outside any project, as a free document, and no tool creates a `.PrjPcb`, adds a sheet to
one, creates a `.PcbDoc` in it, or sets the board shape. The step from schematic to board
is done by hand. Local: tools to create a project and add documents to it, and to set the
board shape from an outline (mils or mm, arcs allowed) or from a closed shape on a
mechanical layer.
Found 2026-11-14 by the run's probes in AD25: `GetWorkspace.DM_CreateNewDocument('PcbProject')`
makes an unsaved project and `DoSafeChangeFileNameAndSave(<path>, 'PrjPcb')` writes its file
(29 kB of Altium's defaults). For a new `.SchDoc` or `.PcbDoc` the same call returns True and
renames the document but writes no file; a second save (`SetModified(True)`, then
`DoFileSave('')`) writes it (`DoFileSave('PCB')` did not). A new schematic is taken into the
project that has focus (a copy of the WiFi project of Altium's Mini PC example, its board in
front), a new board is not. A board outline's segments set by script read back at once, but
its area, box and `PointInPolygon` keep the old shape until `Board.UpdateBoardOutline`. An
outline arc is drawn counter-clockwise from `Angle1` to `Angle2` whichever way the outline
runs. A primitive's layer above Mechanical 16 could not be set or read by script
(`Layer_V7`, `V7_Layer` undeclared). After an add Altium may list an `ActiveBOM.VirtualBom`
document of its own, with no file and not in the project file.
Fix: four tools. `create_project(project_path)`: Altium makes the project, saved there
(the folder made when missing); refused when a file is there. `add_project_document(
project_path, document_path, create=False)`: an existing document, or with `create` a new
`.SchDoc` or `.PcbDoc` saved there and left open; the project opened when it is not, its
file saved after the add; a document already in it left as it is (`already_in_project`);
a new document a focused project took is taken out of it again (`detached_from`), its file
flag put back. The result is the project's documents read back from Altium and
`in_project_file`, the saved `.PrjPcb` read from disk. `set_board_shape(outline, unit,
mechanical_layer, board_path)`: vertices `[x, y]` or `{x, y, arc_center, clockwise}` in
mils or mm, checked in `project_setup.py` (an arc's ends on one circle within 0.1 mil, no
crossing, an area, within Altium's design space), or the free tracks and arcs of Mechanical
1 to 16 (by number or name) chained end to end (ends within 0.1 mil meet) into closed
loops, one picked; the board's outline read back (vertices in the form given, box,
`board_modified`) and compared with what was asked, a difference a failure; the board
changed, not saved. `build_schematic(project_path, sheet_path)`: the sheet saved at
`sheet_path` and added to the project, as `add_project_document`. Bridge commands
`create_project`, `add_project_document` (`other_utils.pas`), `set_board_outline` and
`board_layer_shapes` (`pcb_layout.pas`, reusing `LayoutSegment`).
Live test `tests/test_live_project_setup.py` (`ALTIUM_LIVE=1`, a temporary folder, everything
under it closed unsaved; copies of the WiFi board and project and of a library of the
SpiritLevel-SL1 example): a project made and refused a second time, its file unchanged;
a new sheet, a new board and a copied sheet added, the saved project file and Altium's
project listing all three, a repeat add and a refused add changing nothing; a new sheet and
board added while the WiFi project copy has focus, that project not given them and left
unmodified (the sheet was taken and given back, `detached_from`); `build_schematic` with
two parts into a project, the sheet saved holding both; a copy of the WiFi board given a
rounded corner in mils (clockwise) and a 50 mm round shape, read back equal, through
`get_board_summary`, `PointInPolygon` (the corner outside, the arc's inside in) and the
saved file's Board6 record; refused outlines leaving the board unchanged and unmodified; a
new board's rounded rectangle drawn on Mechanical 1 out of order, with a hole's circle
inside and a stray line, made its shape (8 vertices, the other two listed), and with one
track missing refused, its open ends given. Before the tools all 9 errored:
"AttributeError: module 'main' has no attribute 'create_project'" (`set_board_shape` for
the board tests). After: 9/9 pass in AD25; `test_live_layout` and `test_live_pcb_rules`
(3, `pcb_layout.pas` and the focus list) pass. Offline: 28 new in
`tests/test_project_setup.py`; 323 tests pass in the offline list of
`.github/workflows/tests.yml`.
Decided 2026-11-14 by the run, not the owner: `build_schematic` takes `sheet_path` only with
`project_path`, because the item is the sheet in a project, and without both the sheet stays
the unsaved free document it was.
Decided 2026-11-14 by the run, not the owner: the project file is saved after every add,
because an add held only in memory is lost when the project is closed unsaved, and the
result is read back from the saved file.
Decided 2026-11-14 by the run, not the owner: a new document another project took is taken
out of it again and that project's file flag put back when it had no unsaved change,
because a call must not change a project it was not given (`build_schematic` already
detached its sheet so).
Decided 2026-11-14 by the run, not the owner: the shape is taken from Mechanical 1 to 16
only, and Mechanical 16 refused on a board that uses a mechanical layer above it, because
a primitive on a layer above 16 reads as Mechanical 16 and no script call gave its own
layer, so another layer's pieces could be taken into the shape.
Decided 2026-11-14 by the run, not the owner: of several closed shapes on the layer the
largest is used when it holds every other (listed, not made into cutouts), else the call is
refused, because a cutout or hole drawn on the outline's layer is common, and a guess
between shapes side by side would give a wrong board.
Decided 2026-11-14 by the run, not the owner: `set_board_shape` changes the board without
saving it, as the other PCB edit tools do; the result's `board_modified` says so.
Fixed in `97299f4`. Local: on `ad25`, released in `build-20261114-210622`. Upstream: not
yet decided.
Closed: the scenario test of that build held for what A10 asked (2026-11-14, fifth entry, 1):
`create_project`, `add_project_document` (new sheet and board, a library from another
folder saved relative, a repeat add, refused adds, a focused project given back its
sheet and left unmodified) and `set_board_shape` (an outline in mm with an arc, four
refused outlines, a shape from Mechanical 1 with a stray line listed and a gap refused),
read back right through Altium on a reopened board. Two faults it found in these tools
are items of their own: A25 (the shape's region wrong on a board just made, until it is
reopened) and A26 (`build_schematic` with `project_path` leaves the focused project
modified).
Decided 2026-11-14 by the run, not the owner: A10 is closed and its two faults go to A25
and A26, because what A10 asked for exists and held, and each fault needs its own test
and fix that the next run can take apart.

### A16 - A library symbol cannot be given its footprint - CLOSED 2026-11-14

`create_schematic_symbol` and
`create_symbols_batch` (`SYMBOL`, `EDITSYMBOL`) have no record for a footprint model; a
footprint is set only on a part `build_schematic` places (`footprint`). A symbol made from
a datasheet leaves its library without the link, and each placement must give it again.
Local: a `FOOTPRINT` record (model name, library, current or not) in the symbol batch, and
the same in `create_schematic_symbol`.
Found 2026-11-14 by the run's probes in AD25: a symbol's footprint is an `ISch_Implementation`
of type `PCBLIB` (`Comp.AddSchImplementation`, `ModelName`, `ModelType := 'PCBLIB'`,
`IsCurrent`) and its library a datafile link (`AddDataFileLink(<entity>, <path>, 'PCBLib')`,
`ClearAllDatafileLinks`; `DatafileCount` and the link's getters are not in the script API).
`Impl.ExportToParameters` gives the stored record: `MODELDATAFILE0=<library>`,
`MODELDATAFILEENTITY0`, `MODELDATAFILEKIND0=PCBLib`, `ISCURRENT=T` (absent on a model that is
not current). A link with no location stores the entity and kind only, which is what a model
linked "by name" holds; `UseComponentLibrary` gives another record (`USECOMPONENTLIBRARY=T`)
that belongs to integrated libraries. A symbol also carries 3D (`PCB3DLIB`) and simulation
(`SI`) models in the same list, each type with a current of its own; `Comp.Replicate`, which
`build_schematic` places parts with, copies all of them.
Fix: `FOOTPRINT|<model>[|<library>[|<current 1/0>]]` after `SYMBOL` or `EDITSYMBOL` in the
batch spec, and `footprints` (entries `model[|library[|current]]`) in `create_schematic_symbol`.
A symbol can carry several; a record for a name the symbol already has changes that footprint
(library, current) instead of adding one, and nothing else of the symbol's models is touched
(`ApplyFootprint` in `schematic_utils.pas`, applied in `ApplySymbolEdits`' one undo step).
`server/symbol_footprint.py` checks the records before Altium is called: a library must be a
full path to an existing `.PcbLib` (long path form), `current` 1 or 0 or empty, no name twice
for a symbol, at most one asking for `1`; a bad spec is refused whole (`nothing was made`),
and a batch's records are rewritten in full for the script. The results are read back from
the symbol in the library: the batch result gets `footprints` (per symbol with such records:
`symbol` and `models` with `model`, `library`, `current`; the key is absent when no record was
given), `create_schematic_symbol`'s a `footprints` list and `problems`; what a record stored
(current mark, library) is checked after and a difference is a `problems` entry.
Live test `tests/test_live_symbol_footprint.py` (`ALTIUM_LIVE=1`, a temporary folder, closed
unsaved; copies of a library and a footprint library of the SpiritLevel-SL1 example): a batch
symbol with two footprints (one `1`) read back in the result, in the open library and, after
the library is saved, closed and opened anew, from the saved file; first footprint current when
none says so; a footprint with no library (link by name); `EDITSYMBOL` of an example symbol that
has a footprint, a 3D and a simulation model: an added footprint not current, the same name
again with `1` taking the mark, the 3D and simulation models unchanged; refused records
(two `1`, a missing library, a `.SchLib` as library) leaving the library without the symbol;
`create_schematic_symbol` with footprints and without; a batch with `SYMPARAM`, `DESCRIPTION`
around a `FOOTPRINT` and a symbol with none (no `footprints` in its result); a part placed by
`build_schematic` with no `footprint` from such a symbol, its footprint model current on the
placed part. Before the code 7 of the 8 tests then written failed (`KeyError: 'footprints'` in
the batch results, `TypeError: create_schematic_symbol() got an unexpected keyword argument
'footprints'`, and `AssertionError: {} != {'HDR1X2': True}` : "the placed part did not take
the library's footprint"); the 8th, a symbol made without footprints, passed and is kept as a
guard. After: 9/9 pass in AD25 (the ninth, the batch with the other records, added after);
`test_live_project_setup`'s `build_schematic` test (the file the code shares) passes. Offline:
18 new in `tests/test_symbol_footprint.py`; 341 tests pass in the offline list of
`.github/workflows/tests.yml`.
Decided 2026-11-14 by the run, not the owner: the result is read from the symbol in the
library as it is in Altium, not from a saved file, because neither tool saves the library (the
user does); the live test saves, closes and reopens it and reads the file's models through
Altium as well.
Decided 2026-11-14 by the run, not the owner: `current` left out gives a new footprint the
mark only when no other footprint of the symbol has it, and an existing one keeps its own,
because adding a footprint to a symbol must not change the one a design already uses; only a
record saying `1` moves the mark.
Decided 2026-11-14 by the run, not the owner: a record for a name the symbol already has
replaces that footprint's library and mark instead of adding a second model of the same name,
because two models of one name in one symbol cannot both be placed and a repeated batch
should leave the same library.
Decided 2026-11-14 by the run, not the owner: a library is a full path to an existing
`.PcbLib` file, and a record without one links the model by name only (the stored form of
"Any"), because a path that is not a file is a broken link and a relative name resolves
against whatever Altium has open; whether the footprint name is in the library is not
checked, as nothing reads a `.PcbLib`'s footprint names without Altium here and Altium does
not check it when the link is made.
Decided 2026-11-14 by the run, not the owner: a bad `FOOTPRINT` record refuses the whole batch
spec before the first symbol is made, because the symbols made before a bad record would stay
in the library of a call that reports failure.
Fixed in `b4da4cc`. Local: on `ad25`, released in `build-20261114-210622`. Upstream: not
yet decided.
Closed: the scenario test of that build held (2026-11-14, fifth entry, 4): `FOOTPRINT`
records in the batch, `EDITSYMBOL` moving the current mark, three refused specs ("nothing
was made") and `create_schematic_symbol`, each equal to the saved library read apart from
the server; a part placed by `build_schematic` without `footprint` carried the library's
models and marks. The interplay it found with a part placed with `footprint` is A27.

### A22 - A call takes the keyboard and the front of the screen for Altium - CLOSED 2026-11-14

While the server
runs, Altium's window comes to the front at every call, over a full-screen video too, and
the keys typed in another program go to Altium, read as its commands (the owner,
2026-11-14). A stray key there can change the open board under a call, so a result, a
live test or a scenario test can be wrong without anyone seeing it; the window on top is a
nuisance only. Likely cause, unchecked: every call starts `X2.EXE -RScriptingSystem:…`,
which the running Altium takes as a new command line and answers by activating its main
window; only the screenshot tool gives the foreground back after (`_bring_to_front`, then
the previous window). Local, to reproduce first: a live test that notes the foreground
window, makes one read, and fails when Altium kept the foreground. Then either give the
foreground back to the window that had it once the response is in, as the screenshot tool
does, or reach the running Altium without activating it (another way to start the script,
or the window shown without activation), whichever holds. Usage until then: nothing is
typed on the machine while a test or a scenario test runs. Not in the run of 2026-11-14's
groups (the owner: "catat dulu aja"): for the next run.
Cause, found 2026-11-14: Altium activates itself whenever it takes a script command line
(`RunScriptFile`, even of a script that does nothing); `X2.EXE` launched with no argument
does not. Launching shown without activation (`SW_SHOWNOACTIVATE`, `SW_SHOWMINNOACTIVE`) and
`LockSetForegroundWindow` from the server (refused: not the foreground process) changed
nothing, so no way was found to reach Altium without the activation. Fix: `foreground.py`'s
`ForegroundGuard`, around every bridge command and `run_altium_script`, listens for
foreground changes (a WinEvent hook) and gives the foreground back to the window that had
it the moment an Altium window takes it; it does nothing when Altium was in front at the
start, and follows the user to another program. Altium now holds the foreground 1 to 7 ms
per call instead of the whole call and after; a key typed in those milliseconds still goes
to Altium. Decided 2026-11-14 by the session, not the owner: the give-back, as the way that
holds, because the activation could not be prevented. Live test
`tests/test_live_windows.py` (`ForegroundTest`, a window of another process in front, the
time Altium is in front measured from the events): before, "Altium had the foreground for
760 ms during the call" (a read) and 240 ms (`run_altium_script`), 2/2 fail; after, 2/2
pass. Offline tests in `test_foreground.py` (11). Offline 352 OK; the live set 43 tests, 42
pass: `test_add_documents` was refused once by the "Altium is not responding" check before
its call was launched (Altium busy just after a 7 s `add_project_document`), and its module
passed 9/9 twice alone after. Fixed in `842e6f8`. Local: on `ad25`, released in
`build-20261114-225815`. Upstream: not yet decided.
Closed: the scenario test of that build held for ordinary calls (2026-11-14, sixth
entry, 1): reads, `run_drc` with its dialog, `get_layout`, `check_silkscreen` and a
`run_altium_script` opening a project left Altium in front 5 to 31 ms per call, the
foreground back on the other window after each. Two gaps it found are A31: the guard is
off for a call that starts with no window in front (Altium kept the foreground 4
minutes), and a script that closes one project and opens another kept Altium in front
about 3.4 s with no foreground event to act on.

### A24 - A modal message no driver knows blocks the call until the bridge's limit - CLOSED 2026-11-14

When
Altium puts up a message the server does not expect, the script that raised it waits on it,
the bridge keeps waiting (up to its 30 minute limit, as A21's did), and every later call
waits behind it; nothing says a message is up, and the result, when it comes, does not name
it. Each one met so far was fixed for its own tool only: A21's repour message in `run_drc`.
Met again in the run of 2026-11-14: an "Information" message, "File Not Open", one OK
button, while A11's probe drove the ECO dialog and exported its report; and a
`TShowException` "COM object that has been separated from its underlying RCW cannot be
used" that came back after each close (A11). The owner, 2026-11-14: it has happened before
with other messages. Local, to reproduce first: a live test that has a script put up a
message Altium's way (e.g. `ShowMessage` from `run_altium_script`) and fails when the call
does not return within a short limit naming the message. Then a watch in the bridge, for
every command: while it waits, a top-level modal window of X2.EXE that the tool's own
driver does not handle (`TMessageForm`, `#32770`, `TShowException`) ends the call as a
failure that gives its title, text and buttons; which messages it may then close, and
with which button, to be decided with the test (an OK-only message is safe to close, one
with choices may not be). Usage until then: a call that does not return in a minute or two
is looked at on Altium's screen. Not in the run of 2026-11-14's groups: for the next run,
with A22 (both are how a call meets Altium's windows).
Reproduced 2026-11-14: a script launched through the bridge itself (the live test swaps
the bundle for a small `.pas` that takes the request and calls `MessageDlg`) put up its
message and the call waited out its whole limit, then blamed "a runtime error" in the
debugger; the next call waited 44 s and reported "Altium did not start the command". A
script's `MessageDlg` is a task dialog (`#32770`) whose buttons are child windows (`OK`,
`&Yes`, `&No`) and whose text, in a `DirectUIHWND`, cannot be read from outside; Altium's
`TMessageForm` text cannot be read either; so each message is kept as a picture
(`dialogs\` beside the exchange files) and the result points to it. Fix:
`altium_messages.py` and the bridge's wait loop. Every 0.25 s the bridge reads X2.EXE's
top-level `TMessageForm`, `#32770` and `TShowException` windows; one up for 1 s that the
tool does not answer itself (`execute_command(handled=…)`: `run_drc` names its repour
message) is acted on: a single OK or Close button is pressed (a posted click), the command
goes on, and the call fails naming the message, with the command's own answer after it in
`reply_after_message` and, for a command that changes the design, a word to check it; one
with choices (or another single button, `TShowException`'s "Send and Close") is left open
and the call fails at once naming it, as no answer is safe to give for it; a message that
comes back after 3 presses is left open the same way (the RCW loop, A11). A call made while
a message with choices is open is not run, and says so at once. Decided 2026-11-14 by the
session, not the owner: these answers (press only a lone OK or Close; leave choices to the
user; fail the call in both cases even when the command then succeeded), because a result
met by an unexpected message may be wrong and the caller must know; the 1 s grace, for a
tool's own driver to answer first. Not changed: the "busy" box a refused launch raises is a
`#32770` "Information" on AD25, which the not-started path (`_dismiss_altium_dialogs`,
`TMessageForm` only) leaves open. Live test `tests/test_live_windows.py` (`MessageTest`):
before, 3/3 fail ("the call waited 42 s", twice; "the next call waited 44 s"); after, 3/3
pass, the five tests of the file in 25 s. Offline tests in `test_altium_messages.py` (16).
Offline 368 OK; the live set 46/46 pass (Altium not restarted before it).
Fixed in `83623df`. Local: on `ad25`, released in `build-20261114-225815`. Upstream: not
yet decided.
Closed: the scenario test of that build held for what A24 asked of the bridge
(2026-11-14, sixth entry, 4): with a Yes/No message open, `get_board_summary` and
`run_drc` were refused within a second, the message, its buttons and its picture named.
Gaps it found are items of their own: A32 (`run_altium_script` answers a message with
choices itself, closing it as Cancel, and is launched while one is open; its diagnosis
of a script waiting on a message is wrong) and A33 (an OK-only message open before a
bridge call is neither pressed nor named). Its small point on the refusal (a new picture
per refusal, the `altium_messages` list not in the tool's reply) went into A29.

### A29 - A message with choices blocks Altium until someone answers it - CLOSED 2026-11-15

Since A24 a
message Altium puts up during a call that has choices (Yes/No, OK/Cancel) or another single
button ends the call at once, named, with a picture of it, and is left open; every later
call is refused while it is up. So the call no longer waits, but Altium does: nothing the
server has can answer it, and only the owner, at Altium's screen, can (the owner,
2026-11-14: "bikin agent nunggu gw dong"). The server should not choose an answer itself:
"No" to a save question throws work away, and "Cancel" in the middle of a command can leave
the design half changed. Local: a tool that answers an open Altium message with one of its
buttons by caption (`answer_altium_message`, e.g. `button="Cancel"`), its list of open
messages with title, buttons and picture when called with none, and the answer read back
(the window gone, what the waiting command then answered); the A24 failure and refusal
naming the tool. The agent, which sees the picture and knows what it was doing, answers,
and asks the owner only when unsure. A live test: a script's `MessageDlg` with Yes/No
(`tests/test_live_windows.py`'s `MessageTest` puts one up), answered "No" by the tool, the
script's reply read back. (The owner, 2026-11-14, after A24's commit.)
Also, from the scenario test of `build-20261114-225815` (2026-11-14, sixth entry, 4):
each refusal writes a new picture of the same window, and the `altium_messages` list
reaches the tool's reply only as the error text: one picture per window, and the list
in the reply, with the tool.
Cause: nothing in the server pressed a button other than a lone OK or Close, and nothing
kept the command left waiting, so its late reply was dropped by the next call (which
deletes any leftover reply); the refusal took a new picture of the same window at each
call. Fix: `answer_altium_message` (`main.py`, `altium_messages.py`). With no `button` it
lists Altium's open message windows (title, class, buttons, picture, and
`command_waiting` on the one a call of this server left its command waiting on),
changing nothing, and gives that command's reply once it is in. With a `button` it picks
the only open message or the one with that `title` (any case), presses the button by
caption (`button_key`: no `&`, any case), and, when it is the message the left command
waits on (or that one is gone and this may be its next), waits for that command's reply,
told apart by its `request_id`: `outcome` "replied" with `reply`, "another_message" (the
command met a further message, named with its picture, left open), "no_reply_yet" after
`wait_seconds` (60) without progress, said so, or "no_command_waiting". A caption the
message does not have, no message, several and no title, or two with the same title:
fails, naming them, nothing pressed. A24's failure ("left open") and refusal ("Not run")
now say "answer it with answer_altium_message (…) or in Altium". One picture per window:
`altium_messages.Pictures`, kept by handle, class, title and buttons, dropped once the
window is gone.
Decided 2026-11-14 by the run, not the owner: listing takes no lock; pressing takes this
server's command lock and then the exchange lock, each with a bounded 10 s wait
(`ANSWER_LOCK_WAIT`), and presses nothing when one stays held, because the script waiting
on the message holds neither lock (the call that launched it ended and let both go), so
no wait here can deadlock with it, and holding both until the reply is read keeps a new
request from deleting that reply; an exchange lock held by another session means the
message may be that session's, which is not this caller's to answer.
Decided 2026-11-14 by the run, not the owner: a button named by the caller is pressed by
a posted click, then `BM_CLICK`, never by closing the window, because a close gives the
script another answer than the one asked for (A32 (a): Cancel, 2); a further message met
while waiting for the reply is named and left, even an OK-only one, because the tool
answers only what the caller asked.
Decided 2026-11-14 by the run, not the owner: the reply is taken only with the waiting
command's `request_id` (one without it is not), because a reply of another request would
be a wrong result.
Decided 2026-11-14 by the run, not the owner: the `altium_messages` list is not added to
the reply of every tool (they pass on only the error text, which names each message's
title, buttons and picture); the list, with the pictures, is `answer_altium_message`'s
reply with no button, because that is the smaller change and the error already names the
tool.
Live test `tests/test_live_windows.py` (`AnswerTest`, the script's `MessageDlg` with Yes
and No; `MESSAGE_SCRIPT` now echoes the request's `request_id`, as the bridge does):
before, 4/4 fail: "module 'main' has no attribute 'answer_altium_message'" (3) and "a new
picture per refusal" (three files of one window); after, 4/4 pass ("No" pressed, the window
gone, the reply "answered 7" read back, the next call run; the listing with the picture,
the window still open; "Cancel" failing with "its buttons are Yes, No"; one picture), the
file 9/9 in 56 s. Offline tests in `test_altium_messages.py` (40, 24 new); offline 392 OK.
Fixed in `c348b6d`. Local: on `ad25`, released in `build-20261115-114630`. Upstream: not yet
decided.
Closed: the scenario test of that build held (2026-11-15, first entry, 5):
`answer_altium_message()` listed the open Yes/No message with its title, buttons and
picture; with it open `get_board_summary` was refused in 0.3 s naming it and the tool,
with the listing's picture (one picture per window); `button="Cancel"` failed naming Yes
and No, nothing pressed; `button="No"` closed it, and the next call ran. Its small points
went into A34 (c) (the picture cuts the buttons) and A32 (d) (the note on a message a
`run_altium_script` of this server left open).

### A30 - A script launch per call is what brings Altium to the front - CLOSED 2026-11-15

A22's guard gives
the foreground back within 1 to 7 ms, but every call still starts
`X2.EXE -RScriptingSystem:RunScriptFile(…)`, and Altium activates itself on each such
command line (a bare `X2.EXE` does not): a key typed in those milliseconds still goes to
Altium (about 2 to 3 % of calls while the owner types without pause), the window may flash
for a frame, and each launch costs about 2 s of the call (from "Running command" to
"Bridge script started" in the server log). Cleaner: a bridge that stays in Altium,
started once, reading `request.json` by itself (a script form kept open with a timer, or
another way into the running Altium), so no command line per call. Unknown, to probe
first: whether a script form shown non-modal survives the end of the script that showed
it in AD25, whether its timer fires while a script of the user's own runs or sits in the
debugger, how it is started again after Altium restarts, and the script engine's memory
per call (it leaks on every launch now). Also worth a look: whether the running Altium
takes commands another way (COM, DDE) without activating. Found: a decision with the owner
before the build, as it changes the bridge upstream's tools all rest on; A22's guard stays
either way. (The owner, 2026-11-14, after A22's commit.)

Probed 2026-11-14 (live, AD25, the server not running; the scripts are in `dev/a30_probe/`).
(1) Yes, from a script *project* only. A form shown with `Show` by
`ScriptingSystem:RunScript(ProjectName=…)` outlives the script that showed it, and its
`TTimer` (100 ms) kept firing: over 240 s with a call every 10 s, 24/24 served, no stall seen
at a 0.2 s sampling. `RunScriptFile` cannot do it: it loads no `.dfm` ("Undeclared
identifier: TProbeForm"), and DelphiScript takes no script routine as an event handler
(`OnTimer := Proc`: "Invalid procedure usage"; `@Proc`: "Expression expected"). The form
must stay visible: never shown, or shown and hidden in the same run, the script ends and
the form is freed; shown borderless at -32000,-32000 it works. With the bridge's own units
and a form unit in one project, its timer calling the bridge's `Run` whenever
`request.json` is there: 30 calls, the reply after median 110 ms (max 153 ms), against
median 1.90 s (max 2.02 s) for the same request through a launch of the bundle, 1.86 s of
it before the script takes the request.
(2) The timer fires while Altium shows a modal message (`ShowMessage`), while another
script's runtime-error dialog is up, and while that script sits stopped after it: 5/5 calls
served in each, about 110 ms. A request is then served inside a modal loop, so A24's rule
(no call while a message is open) has to be checked by the server before it writes the
request. While another script runs it fires only if that script pumps messages
(`Application.ProcessMessages`: a request is served in the middle of that script); one that
does not holds it off for its whole run (a 5.05 s gap for a 5 s loop). Scripts launched
beside it run (30 bundle launches, 34 trivial ones); `-REditScript:Stop` with nothing
stopped leaves it alive. It does not block Altium's UI: a window-message round trip median
0.99 ms, p99 2.86 ms with it, 0.98 and 2.65 ms without; Altium's CPU 11.15 % against
10.94 % of one core, idle. A runtime error inside its own handler (a command's) ends it:
Altium shows a plain "Error" box (OK only) and opens the unit's source in its editor, the
timer stops for good (a `try`/`finally` around the call did not keep it), and the next
`-REditScript:Stop` frees the form. An exception from its own file write did the same once
("Cannot create file … being used by another process": the probe was reading the heartbeat
file at that moment), so the server must read such a file by its time only, never opening
it. Once, not reproduced in three tries, a form stopped after a launch was refused behind
another script stopped in the debugger.
(3) It dies with Altium; it is started by one `RunScript` of its project, 2.3 s (Altium
takes the front once, as at every launch now, which A22's guard handles). Not tried across
a real restart: the process ends, so the form does, and the server starts it again at the
first call that finds no window of it. A second launch of the same project while it lives
is refused ("Another script executing now", an Error box, and the launch after it "There is
another instance of running, but it is busy", an Information box), so the server checks it
is alive before starting it: its window (by its caption, of X2.EXE, not hung) and a
heartbeat file's time. A command it serves holds the heartbeat still, so a still heartbeat
while a request is in flight is not a death. Each `RunScript` of a project adds that
project to Altium's Projects panel; closing it there (`Client.CloseDocument`) left the form
running.
(4) Memory: 30 launches of the bundle, +3.9 MB private bytes (0.13 MB per call), GDI and
USER objects unchanged; 30 launches of a trivial script file, +0.0 MB; 30 calls served by
the resident, +0.0 MB and handles unchanged; the resident's own start, +1.4 to 4.5 MB and
+13 GDI, +26 USER objects, once.
(5) No other way in found. The Running Object Table holds nothing of Altium;
`GetActiveObject` on `Altium.Application`, `AltiumDesigner.Application`, `DXP.Application`,
`X2.Application`, `DXP.Client` and `Altium.Client`: "Invalid class string"; the 104 HKCR keys
naming Altium are file types, the Mechatronic `SolidSDK` classes ("Operation unavailable")
and the URL protocols `DXP:` and `DXPProcess:`, whose open command is `X2.exe "%1"`, the
same command line. No DDE server answered (services DXP, Altium, X2, AltiumDesigner,
Client, ADVPCB, PROTEL; topics System, Client and the service's name). Not tried: the
message a second X2.EXE hands its command line to the first with; the activation is in the
first's handling of it.
(6) 10 calls served by the resident with a window of another process in front: Altium in
front 0 ms, 0 times, the window kept the foreground; 3 unguarded launches of a script file:
Altium in front 3 times. Two traps met on the way: a script file with LF line ends does not
compile ("Error in declaration block at Line:3, Char:53"), and a `FileName` holding a space,
unquoted, starts a second X2.EXE instead of reaching the running one (the server's exchange
folder has none).
Recommended by the run, for the owner's decision: build it, as the first path, with the
launch per call kept as its fallback. A form unit (about 80 lines) in the bridge's project,
started by one guarded `RunScript` at a call that finds no window of it; the server checks
it alive and that no Altium message is open, writes `request.json` as now and, when it is
not taken within about 1 s, falls back to the launch it does now (which also covers a
resident ended by a runtime error: `-REditScript:Stop` as now, and the resident started
again at the next call). Its heartbeat carries the bundle's hash, and a resident of another
build is told to close (a stop file) and started again, so a new release never serves with
old code. Gains: about 1.8 s and 0.13 MB per call, and no activation at all for a served
call (A22's 1 to 7 ms window and A31's gaps go away for those). Costs and risks: re-entrancy
(a request served inside a modal loop or inside a user's script that pumps messages; the
server's check before writing covers the first, nothing covers the second), one script
project in the Projects panel and an off-screen form of Altium's for the session, a
runtime error still opening the bridge's source in Altium's editor, and a second path to
test (live tests: it serves, lasts minutes, takes no foreground, falls back once it is
gone, comes back after a runtime error). A22's guard stays for the launches.
Decided 2026-11-15 by the owner: build it, as the run recommended (the launch kept as
the fallback).
Fix: `server/resident.py` and `server/AltiumScript/Resident/MCPResident.pas` (`.dfm`), and
`main.py`'s `_hand_over`. The resident project, under `C:\Users\Public\altium_mcp\resident\<tag>\`,
holds the bridge as script_bundle's one unit (`MCPBridge.pas`) and the form unit, filled
with its tag and folder; the tag is a hash of their text. Each call writes `request.json`,
then a `take` file the form deletes (its claim) before it runs the bridge's `Run`; a `take`
the server can still delete after 1.5 s is a request not claimed, and the call goes by the
launch as before. The heartbeat is the form's caption, `altium-mcp resident <tag>
<yyyymmddhhnnss>`, read with `GetWindowText` (no message sent, no file opened); a `stop`
file closes the form. A call goes by the launch when Altium is not running, an Altium
message is open or the form is disabled (a modal loop: VCL disables the other forms of the
thread), this build's form is there with a caption older than 5 s, or two starts failed;
none of this build alive, it is started (`RunScript` of its project, guarded by A22), the
residents of other builds told to stop first. `"resident_bridge": false` in `config.json`
turns it off. `get_server_status` gives `resident_bridge` (tag, the forms, how the last
call went). The response is looked for every 20 ms for the first 2 s (was 250 ms).
Found on the way (2026-11-15): (a) Altium gives a script form `WS_EX_APPWINDOW`, so the form
had a taskbar button of its own; hidden by the form after its script ended, it was still
freed (every call then started it again), so the server changes its styles (off
`WS_EX_APPWINDOW`, on `WS_EX_TOOLWINDOW`) and removes its button (`ITaskbarList::DeleteTab`).
(b) With the bridge's own units in the project, `create_symbols_batch` and
`create_schematic_symbol` failed: "Undeclared identifier: SchLibIsFocused" (an Error box,
the form's timer stopped for good, freed by the timeout's `-REditScript:Stop`): a script
project compiles each unit in order, and `schematic_utils.pas` calls `SchLibIsFocused`
above its definition. The bundle orders routines, so the resident runs the bundle. The
launch's own fallback (the project, when bundling fails) has the same fault; not changed.
(c) While Altium's UI thread is busy (opening the 16-layer example board, 18 s) the
caption goes stale and one call went by the launch, the next by the resident again. (d)
`-REditScript:Stop` with nothing stopped (the sandbox's recovery) left the form alive.
Live test `tests/test_live_resident.py` (5): calls after the first served with no launch,
under 0.6 s; the form off the taskbar and Alt+Tab; a request not claimed goes by the launch
and the resident stays; a resident of another build replaced; five served calls with
Altium never in front (`_Watch`: 0 times). With `resident_bridge` off, 2 of them fail
("'launch' != 'start'", "'launch' != 'resident'"). Measured: start 2.0 to 2.5 s, then
median 0.11 s per call (was about 2.0 s). `test_live_windows`'s A24 tests run their own
script by a launch (resident off in the test). All live modules, 55 tests, through the
resident (114 calls taken by it, the A24 tests' 7 by launch): 54 passed, the one failure
the replacement test's own (a blank line did not change the bundle; it now adds a
routine), then 5/5. Offline: `tests/test_resident.py` (23); 415 OK.
Found after the release (2026-11-15): the tag hashes the files' bytes before the line ends
are made CRLF, so the release copy (`git archive`) and this checkout, at the same commit,
give two tags (`0fd9980a5570`, `a4ea8490f7f3`): a live test from the checkout and a session
on the release, on one Altium, close each other's resident and start their own (2 s and one
launch each time). Hash the text after the CRLF step. Not changed yet.
Fixed in `f1b1559`. Local: on `ad25`, released in `build-20261115-114630`. Upstream: not yet
decided.
Closed: the scenario test of that build held (2026-11-15, first entry, 1): the first
call started the resident (2.92 s), and the 26 bridge requests after it were taken by it
in 0.015 to 0.14 s with no launch, the results the same as before on every tool used
(reads, `run_drc`, the edit and silkscreen scenarios on a copy); the form stayed off the
taskbar, outlived a `run_altium_script` recovery and a message answered by hand, and the
tools reported the design project, not the resident's. What is left: A34 (a), (b) and
(d) (the tag hashed before the CRLF step; Altium briefly in front at the first board
call and after a pressed button; `run_altium_script` still a launch) and A31 (the
resident's start and that launch kept Altium in front 1.5 to 2.9 s with no foreground
event).

### A35 - A34 (a), the resident's tag differed between a release copy and a checkout - CLOSED 2026-11-15

The tag
(`Resident.prepare`) hashed the form's `.pas` and `.dfm` as read from disk, and made the
line ends CRLF only afterwards, when writing them. A release copy (`git archive`: LF) and a
checkout (`core.autocrlf`: CRLF) at one commit therefore gave two tags (`0fd9980a5570` and
`a4ea8490f7f3`), and on one Altium each closed the other's resident and started its own
(2 s and one launch each time). The bundle (`script_bundle.bundle_text`) already splits
and joins its units' lines and writes CRLF, and `project_units` reads the project file by
regex, so neither differs by line ends: only the two templates did. (Found after A30's
release, 2026-11-15.) Local.
Fix: `server/resident.py`, `prepare`: every file's text (the bundle and the two templates)
is made CRLF, as it is written, before the hash; the `%TAG%`/`%DIR%` fill comes after the
tag is known, as before.
Test before: `test_resident.PrepareTest.test_tag_is_the_same_for_lf_and_crlf_copies`
(the form's templates and the bridge's units and project file, once with LF and once with
CRLF line ends) failed on the old code: `AssertionError: 'ee2c90ff7ed6' != 'd19c84dbe662'`
("LF and CRLF copies of one commit gave two tags"). After: it passes; offline 416 OK (was
415). Live, `ALTIUM_LIVE=1` from this checkout in AD25: `test_live_resident` 5/5, and the
other live modules (`windows`, `drc`, `layer_stackup`, `layout`, `pcb_rules`,
`project_setup`, `symbol_footprint`, `unrouted`) 50/50, so 55 of 55 passed; the checkout's
resident now has the release copy's tag, `0fd9980a5570`.
Decided 2026-11-15 by the run, not the owner: this entry carries the code A35 and names
A34 (a) in its title, because a code can head one item only (`board.py --check` rejects a
second `A34` heading) and A34 stays Open for (b), (c), (d).
Decided 2026-11-15 by the run, not the owner: the test builds its LF and CRLF trees from
the shipped form templates in temporary folders, with `TEMPLATE_DIR` patched, because the
real files' line ends depend on the clone's `core.autocrlf` and the test must not.
Fixed in `a1d9606`. Local: on `ad25`, released in `build-20261115-143551`. Upstream: not yet
decided.
Closed: the scenario test of that build held (2026-11-15, second entry, 1): the
release's `get_server_status` gave the tag of the resident the checkout's live tests had
left, `this_build` true, and its first call was taken by it with no start and no launch;
`Resident.prepare` on the checkout, the release copy and an LF copy of it gave one tag. A
resident project of an earlier build still listed in Altium's Projects panel went to A34
(e).

### A13 - The layer stack can only be read - CLOSED 2026-11-15

`get_pcb_layer_stackup` reads it; nothing adds
or removes layers or sets copper weight, dielectric thickness, material or constant. Local:
a tool that sets the stack from a list top to bottom, as the read gives it, with presets
for common fabrication stacks (2-layer 1.6 mm; 4-layer 1.6 mm with 7628 prepreg).
Found 2026-11-15 by the run's probes in AD25 (`Board.LayerStack_V7`, method names read from
Altium's SDK interface assembly): `FirstAvailableSignalLayer` / `FirstAvailableInternalPlane`
give a free layer and `InsertInStackAbove(<copper layer>, <it>)` puts it in the stack directly
above that layer, with a new dielectric between them (`InsertLayer` wants the old integer
layer id and puts the layer above Bottom Layer); `RemoveFromStack(<layer>)` takes a copper
layer out with the dielectric below it. A new dielectric may come with no material and a
constant of 1e12 until set. `Name`, `CopperThickness`, `DielectricType` (0 none, 1 core,
2 prepreg, 3 surface material), `DielectricMaterial`, `DielectricHeight` and
`DielectricConstant` are set directly and are in the saved file. A layer removed while it
holds a track leaves the track on a layer that is no longer in the stack. Altium does not
mark the board modified for any of these. `UsedByPrims` stays True after a layer's last
object is deleted. `Board.MasterLayerStack` (`SubstackCount`) tells a rigid-flex board.
Fix: `set_pcb_layer_stackup(layers | preset, dry_run, board_path)`. `layers` is the stack
top to bottom in the read's form (its `layers`, passed back as they are or edited): copper
entries (`layer_name`, `layer_id`, `copper_type` Signal or Plane, `copper_thickness_mils`)
and dielectric entries (`layer_name`, `dielectric_type`, `dielectric_material`,
`dielectric_height_mils`, `dielectric_constant`); the read's `_um` keys taken when the mils
are not given, and refused when both disagree; a key left out is left as the board has it;
`layer_order` ignored; an unknown key, a value outside sane limits (a unit mistake) or a `|`
or `;` in a name refused before Altium. The shape: the surface dielectrics, copper and one
dielectric in turn, the surface dielectrics below. Top and bottom copper are Altium's Top and
Bottom Layer; an inner entry keeps the board layer its `layer_id` names, or, without one, the
board's next inner layer of its kind in order; the rest are new signal layers (planes where
`copper_type` or an `Internal Plane` id says so); the board's inner layers no entry keeps are
removed. The result: `requested`, `added` and `removed` copper layers, `changed` (values
written), `board_modified`, `stack` (the read again) and `differences` from what was asked
(`success` false when any); `dry_run` gives `would_add`, `would_remove`, `would_change` and
runs Altium's check of the layers to remove. Presets (`server/layer_stack.py`, `PRESETS`;
generic builds, approximate, not a fabricator's figures, as no fabricator's page was read):
`2_layer_1.6mm`, 1 oz (35 um, 1.378 mil) copper on a 1.53 mm (60.2362 mil) FR-4 core, Dk
4.6; `4_layer_1.6mm_7628`, 1 oz outer and 0.5 oz (17.5 um, 0.689 mil) inner signal layers,
one 7628 ply of 0.2 mm (7.874 mil, Dk 4.4) under each outer layer and a 1.095 mm (43.1102 mil)
FR-4 core (Dk 4.6), the common build of a 7628 4-layer board that fabricators such as JLCPCB
offer something close to; both 1.6 mm of copper and dielectric, plus Altium's 0.4 mil solder
masks (Solder Resist, Dk 3.5); no layer names set. Python side in `server/layer_stack.py`
(checks, presets, the plan, the bridge records, the comparison), the tool in `main.py`; bridge
command `set_layer_stack` (`SetLayerStack` in `pcb_utils.pas`): records `R|`, `A|`, then one
`C|`/`D|` per layer of the stack after them, lengths in internal units, the constant x10000
(no float text, as Altium's `FloatToStr` writes a decimal comma here). The read
(`get_pcb_layer_stackup`) gives each copper entry a `copper_type` as well.
Test before: `tests/test_live_set_layer_stackup.py` (`ALTIUM_LIVE=1`, copies of the 2-layer
SpiritLevel-SL1 board and of the 4-layer WiFi board of the Mini PC example, closed unsaved):
the 4-layer preset on the 2-layer board read back equal, after a save and reopen too, the new
inner layers routable (a track lands on one) and Altium counting 4 signal layers; the 2-layer
preset then refused while one inner layer holds that track (`layers_in_use`, 1 object, stack
and flag unchanged) and, the track deleted, both inner layers removed and the 2-layer stack
read back equal after a reopen; the read set back as it is changing nothing (`changed` 0, the
board not modified); on the WiFi copy the 2-layer preset refused, dry run too, as both inner
layers hold copper, then the read edited (a plane and a core added between the inner layers,
the first core's material, constant and height changed), a dry run first changing nothing,
read back equal and after a reopen, 5 copper layers of which 4 signal; a bad list refused
before Altium. Before the tool all 4 errored: "AttributeError: module 'main' has no attribute
'set_pcb_layer_stackup'". After: 4/4 pass in AD25; with `test_live_layer_stackup` (2, the read
it changes) and `test_live_pcb_rules` (1, `pcb_utils.pas`) 7 of 7 live tests passed. Offline:
37 new in `tests/test_layer_stack.py` (presets, checks, the plan, the records, the comparison,
the tool with the bridge faked), added to `.github/workflows/tests.yml`; 453 tests pass
(was 416). Altium was restarted once during the work (3.7 GB, the server's memory guard).
Met on the way, not fixed here: a board open under its short (8.3) path is opened a second
time by a tool given that path, as `long_path` gives the long form and `FocusBoardByPath` does
not find the open document by it; the live test opens its copies by the long path, as
`test_live_project_setup` does.
Decided 2026-11-15 by the run, not the owner: removing a copper layer that holds objects, or a
plane with a net, is refused with each such layer and its object count, nothing changed (dry
run too), because `RemoveFromStack` leaves the objects on a layer outside the stack, which no
read shows; removing them in the call would drop copper the caller did not name.
Decided 2026-11-15 by the run, not the owner: one dielectric between two copper layers, the
surface dielectrics neither added nor removed (as many as the board has, or none), existing
inner layers never reordered, a board with two dielectrics in one gap or a rigid-flex board
refused, because Altium adds and removes a copper layer with one dielectric beside it and the
values are then set by place; adding a dielectric alone was not probed, and the smaller change
covers the presets and a read set back.
Decided 2026-11-15 by the run, not the owner: an inner entry without a `layer_id` keeps the
board's next inner layer of its kind, because a preset set on a board of its own size must
keep the board's layers and what is on them instead of removing and adding them.
Decided 2026-11-15 by the run, not the owner: a value equal to the board's is not written, and
the board is marked modified only when a layer or a value changed, because the read set back
must leave the board as it was, as the item's "read back equal" asks.
Decided 2026-11-15 by the run, not the owner: a layer in use is told by counting its objects
with a board iterator, not by `UsedByPrims`, because that flag stayed True after the layer's
only object was deleted and would refuse a removal that is safe.
Decided 2026-11-15 by the run, not the owner: the read gives `copper_type` (Signal or Plane),
because the set takes the read's form and a plane must come back a plane; the `layer_id` told
it only by its wording.
Fixed in `a389c2a`. Local: on `ad25`, released in `build-20261115-143551`. Upstream: not yet
decided.
Closed: the scenario test of that build held (2026-11-15, second entry, 2): the read
set back changed nothing; the 4-layer preset read back equal, after a save and reopen too,
a track on a new inner layer kept; the 2-layer preset refused while that layer held it, then
removed both inner layers once it was deleted; bad lists refused before Altium. The dry
run's `would_change` leaving out the existing dielectric's changes (same entry, 3) is A37.

### A14 - `create_pcb_rule` covers seven rule kinds - CLOSED 2026-11-15

Clearance, width, hole size, routing
via, solder and paste mask expansion, polygon connect. Not differential pairs, length or
matched length, routing layers, plane connect, component clearance, silkscreen clearances
or hole to hole; no preset that sets a fabricator's minimums at once; priority cannot be
set (the tool's own note). Local: more kinds, differential pair and matched length first,
and a capability preset.
Cause: the tool's Pascal side (`CreatePCBRule` in `pcb_utils.pas`) made only those seven
rule interfaces, and nothing tried priority beyond `Rule.Priority`.
Found 2026-11-15 by the run's probes in AD25 (interface names read from Altium's SDK
interface assembly, each tried in a sandbox script): the kinds are made by
`PCBServer.PCBRuleFactory` with `eRule_DifferentialPairsRouting`
(`IPCB_DifferentialPairsRoutingRule`: `MinGap`/`MaxGap`/`PreferedGap` and
`MinWidth`/`MaxWidth`/`PreferedWidth` per layer, `MaxUncoupledLength`; its descriptor shows
the smallest minimum and largest maximum over all layers), `eRule_MaxMinLength`
(`MinLimit`, `MaxLimit`), `eRule_MatchedLengths` (`Tolerance`), `eRule_RoutingLayers`
(`RoutingLayers(<layer>)`, every layer allowed by default; its descriptor names no layer),
`eRule_PowerPlaneConnectStyle` (`PlaneConnectStyle`, `ReliefExpansion`,
`ReliefConductorWidth`, `ReliefAirGap`, `ReliefEntries`), `eRule_ComponentClearance` (`Gap`,
`VerticalGap`), `eRule_SilkToSolderMaskClearance` (`SilkToMaskGap`),
`eRule_SilkToSilkClearance` (`SilkToSilkClearance`), `eRule_HoleToHoleClearance` (`Gap`),
`eRule_MinimumAnnularRing` (`Minimum`) and `eRule_MinimumSolderMaskSliver`
(`MinSolderMaskSliver`); every property is set directly and is in the saved file. Altium's
board outline clearance rule has `GetState_Gap` and `GetClearance` only, no setter. Priority:
the SDK gives `IPCB_Rule.Priority` a getter only, and `Rule.Priority := 2` in a script stops
it with an exception; no board or server method orders rules. A rule removed and added again
(`Board.RemovePCBObject`, `AddPCBObject`, the same object) goes to priority 1 of its kind and
the others move down, its values kept; that sets any priority.
Fix: eleven kinds more in `create_pcb_rule`, values in mils as before (`server/pcb_rules.py`,
`RULE_KINDS`): `differential_pair` (`min_gap_mils`, `max_gap_mils`, `preferred_gap_mils`,
`min_width_mils`, `max_width_mils`, `preferred_width_mils`, set on every signal layer as
`width` is; optional `max_uncoupled_length_mils`), `length` (`min_mils`, `max_mils`),
`matched_length` (`tolerance_mils`), `routing_layers` (`layers`, the board's signal layer
names routing may use; its other signal layers are set not allowed; a name the board does not
have refused in Altium before anything changes, with the board's signal layers), `plane_connect`
(`connect_style` relief, direct or none; optional `expansion_mils`, `conductor_width_mils`,
`air_gap_mils`, `entries` 2 or 4), `component_clearance` (`gap_mils`, optional
`vertical_gap_mils`), `silk_to_solder_mask`, `silk_to_silk`, `hole_to_hole` and
`solder_mask_sliver` (`gap_mils`), `annular_ring` (`min_mils`). Checks before Altium: min not
above max and preferred between them for each trio, no negative value but a mask expansion's,
no value past 100000 mils (a unit mistake), a number that is a number (not a bool, NaN or
infinity), a layer name without `,`, `;`, `=` or `|`, none named twice. `priority` (1 the
highest of its kind; 0 or none leaves the rule at 1, as before): refused past one more than
the kind's other rules, in Altium before any change, with the range; the rule is added at 1
and the rule at the asked priority is removed and added again, priority minus 1 times, in
the same undo step, so the rules above it keep their order. Each call now reads the rule's
values back from Altium (`read_back`, in the keys given, the layer names for
`routing_layers`) and holds them against what was sent: a value stored otherwise, a per-layer
value that differs between layers, or a priority not reached is listed in `differences`
with `success` false. The warning of a rule scoped to everything now needs it at priority 1,
and a one-scope kind's `scope2` no longer hides it. The result gives the rule's comment too.
Fabricator preset: `create_pcb_rules_preset(preset, board_path, dry_run, replace,
width_preferred_mils, width_max_mils)`, from `server/data/fab_presets/jlcpcb.json`: JLCPCB's
PCB capabilities page (https://jlcpcb.com/capabilities/pcb-capabilities), read 2026-11-15 by
a plain GET (the page shows no date of its own); each rule quotes its row and the page's text,
its figures in mm as the page gives them. `jlcpcb_2layer_1oz`: clearance 0.10 mm and width
minimum 0.10 mm ("0.10 / 0.10 mm (4 / 4 mil)"), hole size 0.15 to 6.3 mm, hole to hole 0.2 mm
between vias (IsVia, IsVia) and 0.45 mm otherwise ("Pad Hole-to-Hole Spacing"), annular ring
0.18 mm on pads ("absolute minimum") and 0.05 mm on vias (derived: half of the 0.1 mm by which
the page says a via's diameter must exceed its hole), silk to solder mask 0.15 mm (IsPad, All;
"Pad to Silkscreen"), solder mask sliver 0.10 mm (1 oz, green, red, yellow, blue, purple).
`jlcpcb_multilayer_1oz`: the same with clearance and width 0.09 mm and the pad ring 0.15 mm.
What the page gives and no rule sets is listed in the file and the result (`not_set`, with
why): hole-to-track clearances, board edge clearance, the non-plated hole and ring minimums,
silkscreen line width and text height, the 1:1 mask opening, the black and white mask bridge,
and no silk-to-silk figure on the page. Rules are named `JLCPCB_2L_1oz_…` / `JLCPCB_ML_1oz_…`,
their comment the page, the date and the row. The page gives a width minimum only: the width
rule is made when `width_preferred_mils` and `width_max_mils` are given, else listed in
`skipped`. A preset rule name already on the board refuses the whole call (unless `replace`);
`dry_run` reads the board's rules only and gives the plan. The preset's data file is kept by
git through a `!server/data/fab_presets/*.json` line in `.gitignore` (upstream ignores
`*.json`).
Test before: `tests/test_live_create_pcb_rule.py` (`ALTIUM_LIVE=1`, copies of the 2-layer
SpiritLevel-SL1 example board, closed unsaved): each of the eleven kinds made, its properties
read through a board iterator by the test's own script, its descriptor through
`get_pcb_rules`, and the properties again after a save and reopen; a routing layer the board
does not have refused, nothing added, the board unmodified; two clearance rules put at the
lowest priority and at 2, the kind's order read back and after a reopen, a priority out of
range refused with the order unchanged; the 2-layer JLCPCB preset by a dry run (nothing
changed, width skipped) and then with a width, each rule's properties, comment and priority
read back (above the board's catch-all or same-scope rule of its kind, below its narrower
ones) and after a reopen, and a second call refused by name. Before the change all 3 failed:
"unknown rule_type 'differential_pair'; one of: clearance, width, hole_size, routing_via,
solder_mask_expansion, paste_mask_expansion, polygon_connect", "TypeError:
create_pcb_rule() got an unexpected keyword argument 'priority'" and "AttributeError: module
'main' has no attribute 'create_pcb_rules_preset'". After: 3/3 pass in AD25; with
`test_live_pcb_rules` (1), `test_live_set_layer_stackup` (4, `pcb_utils.pas`) and
`test_live_drc` (14, a user of `create_pcb_rule`) 22 of 22 live tests passed. Offline: 9 new in
`tests/test_pcb_rules.py` (each kind's encoding and checks, the read-back and its
comparison) and 22 in the new `tests/test_fab_presets.py` (the preset file: its page and
date, each figure in its quoted text or its working given, every rule encoding; the
priorities planned; the tool's priority and read-back and the preset tool with the bridge
faked), added to `.github/workflows/tests.yml`; 484 tests pass (was 453).
Decided 2026-11-15 by the run, not the owner: priority is set by removing and adding again
the rules that stay above the new one, because the API gives no setter and that move keeps
each rule's object and values; the result's read priority, checked against the one asked,
says whether it held.
Decided 2026-11-15 by the run, not the owner: a preset rule goes directly above the highest
rule of its kind that it takes over (scoped to everything, or of its own scope), the lowest of
its kind when there is none, because at priority 1 a rule scoped to everything would override
every narrower rule the designer set, and below the board's catch-all it would never apply.
Decided 2026-11-15 by the run, not the owner: the preset holds only rules whose every figure
is the page's (or worked out from its text, the working written), so the width rule waits for
the caller's preferred and largest width and no routing via style rule is made (the via hole
and diameter minimums are held by the hole size and annular ring rules), because the page
gives no preferred or largest value and a figure from memory is what the decision rules out.
Decided 2026-11-15 by the run, not the owner: `annular_ring` and `solder_mask_sliver` were
added beside the kinds the decision named, because the page's annular ring and mask bridge
minimums are part of a fabricator's minimums and Altium checks them by those two rules.
Decided 2026-11-15 by the run, not the owner: every call reads the values back and reports
`success` false on a difference, because the descriptor of a routing layers rule names no
layer and a differential pair's shows only the extremes over all layers, so it cannot show
what was stored.
Fixed in `4c8b5c0`. Local: on `ad25`, released in `build-20261115-143551`. Upstream: not yet
decided.
Closed for the kinds, the read-back and the preset: the scenario test of that build
held (2026-11-15, second entry, 4): the eleven kinds made and read back equal, after a
reopen too; refusals named; `create_pcb_rules_preset("jlcpcb_2layer_1oz")` made 9 rules at
the priorities planned, a second call refused. Not held for `priority` (same entry, 5): the
property reads right, but `run_drc` in the same session checks by the order the rules were
added until the board is reopened; that is A38, Open.
Decided 2026-11-15 by the run, not the owner: A14 Closed for what held and the priority's
fault made A38, because the kinds and the preset are used as they are, and A38 names the
one thing that does not hold with its workaround.

### A12 - Output jobs can be run and read, not made - CLOSED 2026-11-15

`run_output_jobs` runs containers of
an OutJob that exists and `get_outjob_settings` reads one from disk; nothing creates an
OutJob or sets its outputs (Gerber layers and format, NC Drill, BOM, pick and place, output
folder). Nor are outputs given in the form an assembly service asks for, e.g. JLCPCB's: a
BOM of Comment, Designator, Footprint and the supplier part number; a placement list of
Designator, Mid X, Mid Y, Layer, Rotation, with the per-footprint rotation corrections it
needs; the Gerbers and drill files zipped. Local: a tool that writes an OutJob from a
preset or edits the outputs of one, and a step that turns Altium's BOM and pick and place
into a named service's columns.
Cause: no tool wrote an OutJob (`get_outjob_settings` only parses one, `run_output_jobs` only
runs one), and nothing turned Altium's BOM and pick and place into a service's form.
Found 2026-11-15 by the run's probes in AD25 (OutJobs written by hand after Altium's own
examples, Bluetooth Sentinel and Mini PC, run by `run_output_jobs` on a copy of the
SpiritLevel-SL1 example): an OutJob written as plain INI text, added to the project, runs with
the settings it holds. `GerberUnit` Metric/Imperial with `NumberOfDecimals` 4 gave
`%FSLAX44Y44*%` `%MOMM*%`, Imperial 5 gave `%FSLAX25Y25*%` `%MOIN*%`; NC Drill `ZeroesMode`
`KeepLeadingAndTrailingZeroes` gave `INCH` (2:5, both zeroes kept), `SuppressLeadingZeroes`
gave `INCH,TZ`; `GenerateSeparatePlatedNonPlatedFiles` gave `-Plated` and `-NonPlated` files;
`PlotBoardProfile=True` gave the board's shape as `.GM`; Mid Layer 1 and 2 and Internal Plane 1
in `Plot.Set` gave no file on the 2-layer board (Altium plots only the layers in the stack);
a BOM column named after a parameter no part has comes out empty; BOM `BatchMode` 0 to 6 wrote
.csv, .txt, .xlsx, .html, .xml (+ .xsl), .xlsx and .pdf, and 7 put up "EOleException Unknown
report mode: 7" and stopped the run until its OK was pressed (149 s); a GeneratedFiles
container with `ReleaseManaged`=0 writes into `OutputBasePath`, relative to the project's
folder or absolute, with `OutputPathOutputer` `[Output Type]` one subfolder per output type,
empty none. Altium reloads an open OutJob it has not changed when the file changes on disk,
a moment later: a run started before that used the old settings once (the first run of the
test below: "the second run wrote to the new folder" false).
Fix: `write_outjob(outjob_path, preset, gerber, nc_drill, bom, pick_place, output_folder,
container, board_document, overwrite)` (`server/outjob_writer.py`, the tool in `main.py`; no
Altium). A new file needs a preset; an existing one is edited line by line, every line not
asked for kept as it was (and its encoding: ANSI, or UTF-8 with or without its mark); a preset
over an existing file is refused unless `overwrite`. Each group goes into the first output of
its kind (Gerber RS-274X, NC Drill, BOM_PartType, Pick Place), added from Altium's own record
when there is none, and is connected to the container (named, or the file's first
GeneratedFiles one, added when there is none; a Publish or Printer container refused).
Settings: gerber `units` (mm, inch), `format` (mm 4:2 to 4:4, inch 2:3 to 2:5; a change of
units needs its format), `zeroes`, `origin`, `layers` (names as the read gives them, `copper`
for every copper layer), `board_profile`; nc_drill `units`, `format`, `zeroes`, `origin`,
`separate_plated`; bom `format` (csv, txt, html, xml, xlsx, pdf), `columns`, `group_by` (the
exported BOM not opened, no export dialog); pick_place `units` (mm, mil), `formats` (csv, txt);
`output_folder` (not release managed, no subfolder per type, so the zip can be flat). Every
check runs on a copy before the file is touched. The file is then read back by
`outjob_parser.parse_outjob` and held against what was asked (`differences`, `success` false
when any); the result gives the read (`settings`). `get_outjob_settings` gives a BOM's `bom`
(file format, columns, grouping, sort, whether it opens the export). `run_output_jobs` closes
and opens again an OutJob Altium has open with no unsaved change, so the run uses the file as
saved (`outjob_reloaded`); one with unsaved changes is run as Altium has it, not closed, and
the result says so (`outjob_unsaved_changes`, `note`); the flag is read through `BoolToStr`,
as `DocumentModified` says (read directly it is always False in the bridge, which would have
closed an OutJob with unsaved changes and dropped them).
Preset `fab_jlcpcb` (`server/data/output_presets/jlcpcb.json`, kept by git through
`!server/data/output_presets/*.json` in `.gitignore`), from JLCPCB's pages read 2026-11-15 by
a plain GET each, each setting quoting its page: "How to Generate Gerber Files in Altium
Designer 26" (https://jlcpcb.com/help/article/how-to-export-altium-pcb-to-gerber-files, "Last
updated on Nov 10, 2026", made with AD 26.1.1, its dialogs unchanged in 24 and 25 by the page):
Gerber "Units: Millimeters", "Decimal: 0.0001 mm (a 4:4 coordinate format ...)", "Suppress
leading zeroes", the layers Board Outline (.GM), Top/Bottom Layer, Overlay, Solder and Paste,
one outline only; NC Drill "Units: Inches", "Format: 2:5", "Keep leading and trailing
zeroes", "Reference to absolute origin", plated and non-plated holes in separate files; the
zip .zip and flat. "How to Generate BOM and Pick and Place Files in Altium Designer"
(https://jlcpcb.com/help/article/how-to-generate-bill-of-materials-and-centroid-file-from-altium,
"Last updated on Sep 09, 2026"): the BOM in CSV, Comment, Designator, Footprint, the LCSC part
number last, from "a new parameter named LCSC Part #". "Bill of Materials for PCB Assembly"
(https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly, Sep 09, 2026): Comment,
Designator, Footprint. "Pick & Place File for PCB Assembly"
(https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly, Sep 09, 2026): Designator,
Mid X/Mid Y "Required units: Metric(mm)", Layer "Top / Bottom", Rotation "Positive values are
counter clockwise". Container "JLCPCB Outputs", folder "JLCPCB". The first URL the brief named
(`how-to-generate-gerber-and-drill-files-in-altium-designer`) gave 404; the pages above were
found by a search of jlcpcb.com.
Offline step: `make_assembly_files(service, bom_path, pick_place_path, gerber_dir, out_dir,
part_number_parameter, rotations_path, name)` (`server/assembly_files.py`; no Altium), service
`jlcpcb` from the same file: `<name>_JLCPCB_BOM.csv` (Comment, Designator, Footprint, LCSC Part
#, one row per row of Altium's BOM; the part number from the column named by
`part_number_parameter`, default "LCSC Part #"; a missing column refused, naming the columns
the file has), `<name>_JLCPCB_CPL.csv` (Designator, Mid X, Mid Y in mm with 4 decimals, from
Altium's Center-X/Y in mm or mil, Layer Top or Bottom, Rotation corrected), and
`<name>_JLCPCB_Gerber.zip`, flat, of gerber_dir's own files whose content is a Gerber (a `%FS`
statement) or an Excellon file (starts with `M48`); Altium's reports beside them are listed in
`not_zipped`. The result names the parts with no part number, the rotations applied (the table
row each), and the designators in only one of the two files. The rotation table
`server/data/output_presets/jlcpcb_rotations.csv` (footprint name or `*`/`?` pattern, degrees
added, Top/Bottom or both, note; `#` lines are comments; the first row that matches is used) is
empty, for the owner to fill.
Test before: `tests/test_live_outjob_writer.py` (`ALTIUM_LIVE=1`, a copy of the SpiritLevel-SL1
example project, closed unsaved): the preset written, read back by `get_outjob_settings`
(Gerber Metric 4 Absolute, suppressed leading zeroes, board profile, every copper layer, no
mechanical or keep-out layer; NC Drill Imperial 2:5, zeroes kept, absolute, plated apart; BOM
csv with the four columns; pick and place mm CSV; the container's folder, not release managed,
not added to the project), a preset over it refused and the file unchanged, added to the
project and run: the .GTL `%FSLAX44Y44*%` `%MOMM*%`, the nine layers' files and no .GM1 or .GKO,
the plated and non-plated drill files `;FILE_FORMAT=2:5` and `INCH`, the BOM's header, the pick
and place in mm; then, the OutJob open in Altium, edited (Gerber inch 2:5, pick and place mil,
folder "JLCPCB inch"), read back, run again: the new folder, `%FSLAX25Y25*%` `%MOIN*%`, Center-X
in mil, `outjob_reloaded` true; marked modified in Altium and run: `outjob_unsaved_changes`
true, not reopened; last the offline step on Altium's files with a one-row rotation table: the
BOM and CPL columns and row counts, R10 (CR2012-0805) turned by 90, Mid X equal to Altium's
Center-X, the zip flat with the nine Gerbers and the drill files and without the reports, the
designators in one file only as the files give them, and the mil file giving the same mm within
0.001. Before the tools it errored: "AttributeError: module 'main' has no attribute
'write_outjob'". On the old `run_output_jobs` script it fails at "None is not False" (no
`outjob_reloaded`).
After: 1/1 passes in AD25 (run twice in its final form); with `test_live_project_setup` (9, the other
functions of `other_utils.pas`) and `test_live_resident` (5, the bridge's bundle changed) 15 of
15 live tests passed, on an Altium restarted by the run (the server's memory guard stopped the
first try at 3.7 GB). Offline: 20 new in `tests/test_outjob_writer.py` (layer IDs both ways,
each setting's keys and checks, the preset and its pages, an Altium file edited with one line
changed, an output and a container added and connected, a refused request changing nothing,
the read-back comparison, the tool's refusals and encoding), 14 in `tests/test_assembly_files.py`
(Altium's real BOM and pick and place in mm and mil from this test's run, as fixtures in
`tests/fixtures/`, their path line made neutral; the rotation table; the files, the zip, the
refusals) and 1 in `tests/test_outjob_parser.py` (the BOM summary), the two new modules added to
`.github/workflows/tests.yml`; 519 tests pass (was 484).
Decided 2026-11-15 by the run, not the owner: the Gerber origin is absolute, because the page
gives none for the Gerbers and gives "Reference to absolute origin" for the drill files, and the
two must line up.
Decided 2026-11-15 by the run, not the owner: the preset plots every copper layer Altium has
(Top, Mid Layer 1 to 30, Internal Plane 1 to 16, Bottom), because Altium writes a file only for
those in the board's stack (probed), so a 4- or 6-layer board gets its inner layers without the
preset knowing the board, where a fixed 2-layer list would drop them silently; the read lists
all 48 as the file holds them.
Decided 2026-11-15 by the run, not the owner: the board profile (`PlotBoardProfile`, written as
.GM) is the preset's one outline, no mechanical layer, because the page names Board Outline
(.GM) the standard and asks for one outline layer, and which mechanical layer holds a board's
outline differs from board to board.
Decided 2026-11-15 by the run, not the owner: the BOM's part number column and its default
parameter are "LCSC Part #", because that is the parameter the Altium page tells to add and its
last column; another name is given by `part_number_parameter` (and the BOM's `columns`).
Decided 2026-11-15 by the run, not the owner: the BOM's grouping is Comment, Footprint and LCSC
Part #, one row per part with its designators together, because the pages give no grouping and
show rows of several designators; Mid X and Mid Y are plain numbers in mm, because the page names
the unit, not a suffix; the aperture tolerance stays Altium's 50 (0.000127 mm), which Altium
shows as the page's 0.00013 mm.
Decided 2026-11-15 by the run, not the owner: BOM `BatchMode` 2 (also .xlsx) is not offered and 7
and up are refused, because 2 and 5 wrote the same kind of file with no way told apart and 7 put
up an error that stopped the run.
Decided 2026-11-15 by the run, not the owner: `run_output_jobs` closes and opens again an open
OutJob with no unsaved change, because Altium's own reload of a changed file comes a moment later
and a run before it used the old settings once; it costs a close and an open, and an OutJob with
unsaved changes is left as it is and named in the result. The test shows the reload and the
unsaved case; it does not fail reliably on the old script by its effect (after a 3 s pause Altium
had reloaded the file itself, three runs of three), only by the missing flag.
Decided 2026-11-15 by the run, not the owner: a rotation row adds its degrees as given on the
side it names (both when none), because the pages read give no correction and no rule for the
bottom side, and the owner fills the table from what JLCPCB's review shows.
Decided 2026-11-15 by the run, not the owner: `write_outjob` does not add the file to the
project; the caller does it with `add_project_document`, because that tool already does it and
checks it, and `write_outjob` then needs no Altium.
Fixed in `cc1015d`. Local: on `ad25`, released in `build-20261115-143551`. Upstream: not yet
decided.
Closed: the scenario test of that build held (2026-11-15, second entry, 6):
`write_outjob(preset="fab_jlcpcb")` added to the project and run gave nine Gerbers (mm,
`.GM` outline), the drill file (2:5 inch), the BOM with the LCSC column and the pick and
place in mm; the OutJob edited (Gerber inch, pick and place mil) while open was reloaded
(`outjob_reloaded` true); `make_assembly_files` gave the same Mid X/Y from the mil file as
from the mm file, applied a two-row rotation table and zipped flat; refusals named. The size
of its result (same entry, 7) is A39.

### A40 - A15 (a), parts from an `.IntLib` and the DbLib search as a tool - CLOSED 2026-11-15

`build_schematic`
and `edit_schematic`'s `place_component` refused any library but a `.SchLib`, in Python,
before Altium was called: the bridge placed a part by opening its library as a document and
copying the symbol, and a symbol inside an `.IntLib` cannot be opened that way. A `.DbLib`'s
database could be searched only with `dev/db_search.py`, a command line, not a tool. (The
review of 2026-11-12, A15; split from it by the run.) Local.
Fix: `server/AltiumScript/schematic_utils.pas`, `PlaceIntLibComponent`: a part from an
`.IntLib` is placed by Altium's own `IntegratedLibraryManager.PlaceLibraryComponent` (library
reference, path, `Designator|Orientation|Location.X|Location.Y`), which places it on the
schematic in front, so the sheet is brought to the front first; it returns no object, so the
part is placed under a designator no part has, found by it, and then given its designator,
mirror, exact place and comment as a `.SchLib` part is. `BuildCircuitFromSpec` (a `PART`
record) and `PlaceSchComponent` (edit's `PLACE`) take that way for an `.IntLib` path; a part
not in the library (`PlaceLibraryComponent` returns False) is reported as a missing part or
an operation's error, as from a `.SchLib`. The Design Item ID, which links the part to its
entry in the library, is kept unless `design_item_id` is given. `server/main.py` and
`server/sch_edit.py` accept `.SchLib` or `.IntLib`. New `server/dblib.py`, the search from
`dev/db_search.py` made a module: the DbLib's tables and part-number field (`Key=` or
`UserWhereText`), its connection string (a relative Data Source resolved against the
DbLib's folder), one SELECT at a time through OLE DB (anything else refused, names and
terms quoted, LIKE wildcards in a term taken literally), a failed query reported with the
database's message; a match names its symbol and footprint by the DbLib's own field
mappings (`[Library Ref]`, `[Footprint Ref]`, ...) or by column name. New tools
`search_dblib` (term, or a part number giving all its fields; read-only, needs no Altium)
and `get_installed_libraries` (bridge command `get_installed_libraries`, from
`IntegratedLibraryManager.InstalledLibraryPath`; `search_dblib` with no path takes the one
DbLib installed). `dev/db_search.py` is now a command line over `server/dblib.py`. README's
tool list updated.
Test before: `tests/test_live_libraries.py` (`ALTIUM_LIVE=1`, AD25; an `.IntLib` compiled by
Altium in a temporary folder from copies of the SpiritLevel-SL1 example's libraries, and a
copy of the Atmel QTouch `.IntLib` Altium ships) failed 4 of 4 on the old code:
`build_schematic` gave `symbol_library must be the full path of an existing .SchLib file
(integrated libraries such as .IntLib are not supported)`, `edit_schematic` gave
`operation 1: library must be the full path of a .SchLib file`, and
`main.get_installed_libraries` did not exist.
After: `test_live_libraries` 5/5 (a sheet built from two `.IntLib`s and a `.SchLib`, each
part read back through Altium with its library reference, library name, Design Item ID,
place, rotation, mirror and comment, and the `.IntLib` part's footprints equal to the
symbol's in the library it was compiled from; a part missing from an `.IntLib` reported;
`place_component` from both `.IntLib`s with a missing one reported, saved and read back
from the reopened file; one undo takes back an edit that placed an `.IntLib` part and a
wire; `get_installed_libraries` equal to Altium's list, a library installed by the test
listed as `IntLib` and gone once uninstalled). The live tests of the tools touched:
`test_live_project_setup.LiveProjectTest` 4/4 and `test_live_symbol_footprint` 9/9. Offline
533 OK (was 519): new `tests/test_dblib.py` 14 (its 4 database tests search CSV files
through the Access database engine's text driver, skipped where it is not installed, as on
CI), `test_sch_edit` with an `.IntLib` placed and a `.PcbLib` refused; `tests.test_dblib`
added to `.github/workflows/tests.yml`.
Decided 2026-11-15 by the run, not the owner: the done part carries the code A40 and names
A15 (a) in its title, A15 staying Open for (b), because a code can head one item only
(`board.py --check`), as A34 (a) became A35.
Decided 2026-11-15 by the run, not the owner: an `.IntLib` part is placed by
`PlaceLibraryComponent`, not by extracting the library's symbols to a `.SchLib` and copying
from there, because Altium then links the part as it links one it places itself (Design
Item ID, library name, the library's models) and no extracted copy is left on disk. Altium
sets the placed part's library path to `*` and its library name to the file's name; the
tool keeps both.
Decided 2026-11-15 by the run, not the owner: `get_installed_libraries` added, not named in
the item, because `dev/db_search.py` found the DbLib among Altium's installed libraries
when none was given, and a caller has no other way to learn the path of an installed
`.IntLib` to place from; one read-only call.
Decided 2026-11-15 by the run, not the owner: a database query that fails is an error with
the database's message, where `dev/db_search.py` printed it and returned no rows, because
no rows from a failed query read as "no such part".
Decided 2026-11-15 by the run, not the owner: the live test compiles its `.IntLib` from the
example's libraries and uninstalls it again (Altium installs a library it compiles),
because the `.IntLib`s AD25 installs carry no footprints to read back.
Fixed in `5c25999`.
Local: on `ad25`, released in `build-20261115-172812`. Upstream: not yet
decided.
Closed: the scenario test of that build held (2026-11-15, third entry, 1 and 2):
`search_dblib` on a test DbLib over CSV files (tables enabled and disabled, by `Key=` and by
`UserWhereText`; a quote, `%` and `_` taken literally; a part number in an enabled and in a
disabled table; refusals and the engine's error named); `get_installed_libraries` listed the
seven installed libraries; `build_schematic` and `place_component` from two `.IntLib`s and a
`.SchLib`, read back through Altium and from the saved file with library reference, library
name, Design Item ID, place, rotation, mirror, comment and the library's models, every pin
equal to `pin_map`; a missing symbol reported, a wrong library refused. What it left: A42
(same entry, 6) and A43 (7).

### A8 - No tool to make a PcbLib from a board - CLOSED 2026-11-15

`RunProcess('PCB:MakeLibrary')` and
`Client.SendMessage('PCB:MakeLibrary', ...)` from `run_altium_script` returned success and
did nothing (no document, no dialog); it was done by hand through the menu. Local: find a
way that works from a script (the process with its parameters, or building the library from
the board's footprints through the PcbLib API), then a tool. (2026-11-12, 7.)
Probe 2026-11-15 by the run, live in AD25, on a copy of the SpiritLevel-SL1 example project
(its board: 115 components, 29 patterns). Cause: `PCB:MakeLibrary` is the menu item's
process launcher id (`PLPCB:MakeLibrary` in `AdvPcb.rcs`), not a command; its command is
`PCB:BuildPCBLibrary` with `AddLibraryToProject=True`, which hands over to
`MakeLib:BuildPCBLibrary` (`Makelib.ins`, "Builds a PCB library from the current board").
`Makelib.dll` reads three parameters: `RunHidden`, `AddLibraryToProject` and `FileName`.
`RunProcess('PCB:BuildPCBLibrary')` with `RunHidden=True` and `AddLibraryToProject=False`,
the board in front, made the library in about 20 s with no dialog: a new, unsaved PCB
library document named `<board name>.PcbLib` in the board's folder (nothing written there),
32 footprints (one per pattern, and `HDR1X2_2`, `CC2012-0805_2`, `CR2012-0805_2` where
components of one pattern differ, as the menu does), the board and the project file left
unmodified, the project's documents unchanged. With a file of that name already there it
named the document `<board name>1.PcbLib` and left the file alone. `FileName` (a full path,
with or without `.PcbLib`) was ignored. `DoSafeChangeFileNameAndSave` then wrote the
library at another path in one save, and the file reopened held 32 footprints;
`IPCB_Library.RemoveComponent` took footprints out before the save (the one shown
included), and the file reopened held the 2 kept. So the API way (copying each footprint's
primitives) was not needed.
Fix: `make_pcblib_from_board(board_path, library_path, footprints)` (`main.py`,
`board_library.py`, `MakePcbLibFromBoard` in `other_utils.pas`). The script notes the
document in front and whether the board is open and modified, opens the board when it is
not, reads its components (pattern and pad count), refuses a name in `footprints` that is
not a pattern of the board before anything is made, runs the process as above, takes the
PCB library that was not open before as Altium's, removes the footprints not asked for
(a pattern keeps its `_<n>` variants), saves it at `library_path` and closes it, then opens
the saved file again and reads each footprint's pads and primitives, and closes it. The
board is left as found: closed again when it was not open, its flag cleared when the call
marked a board that had no unsaved change (the process did not), the document that was in
front shown again. `board_library.summarise` compares the file read back with the board:
a pattern in scope with no footprint, a footprint whose pad count no component of its
pattern has, a component pad count no footprint of its pattern has, a footprint kept but not
in the file; any of these fails the call, the file kept and named. Refused before Altium: a
file at `library_path` (nothing overwritten), not a `.PcbLib`, a board not found or not a
`.PcbDoc`. One call on the example board: 26 s, 32 footprints from 29 patterns (PQ208 with
210 pads), 2.1k characters.
Live test `tests/test_live_pcblib_from_board.py` (copy of the SpiritLevel-SL1 project
folder, each library read back by `get_footprint_primitives` on the saved file and compared
with the tool's result and with the board's components read by a board iterator): before
the tool, 3/3 failed, "AttributeError: module 'main' has no attribute
'make_pcblib_from_board'". After, 4/4: the board open in its project with a sheet in front
(32 footprints read back equal, every pattern there with its pad counts; the open documents,
the document in front, the board's and the project file's flags, the project's documents
and the project folder's files all as before); the board not open and three patterns asked
for (4 footprints, `CR2012-0805_2` with its pattern, 28 removed, the board closed again);
a board with unsaved changes still marked after; refusals (a file there unchanged, a name
not on the board, a board not found: no file written, no document left open). With
`test_live_symbol_footprint` (the footprint tools; 9/9): 13/13 in 222 s. Offline 545 OK
(was 533): new `tests/test_board_library.py` 12, added to `.github/workflows/tests.yml`.
Decided 2026-11-15 by the run, not the owner: Altium's own Make PCB Library, not a copy of
each footprint's primitives through the API, because the process run hidden worked from a
script and copies every primitive kind and 3D body as the menu does, with less code to be
wrong.
Decided 2026-11-15 by the run, not the owner: the board goes to the bridge as
`source_board`, not `board_path`, because `board_path` makes the bridge open and remember
the board before the command runs, and the command could then not know it had to close it
again.
Decided 2026-11-15 by the run, not the owner: a name in `footprints` that is not a pattern of
the board refuses the call with nothing made, and a library that does not agree with the
board after the save fails the call with the file kept and named, because a library missing
a footprint asked for, reported as success, is a wrong result.
Decided 2026-11-15 by the run, not the owner: Altium's `<pattern>_<n>` footprints are kept,
named with their pattern, and come with a pattern asked for, because each is the footprint
of components on the board that differ from the first of that pattern.
Fixed in `de0620d`.
Local: on `ad25`, released in `build-20261115-172812`. Upstream: not yet
decided.
Closed: the scenario test of that build held for what it asked (2026-11-15, third entry,
4): 12 footprints, each equal to a library made by hand from the menu in pads, tracks, arcs,
texts and 3D bodies; the filter in lower case, a board not open (closed again), a board with
an unsaved move (still modified), the document in front restored, the folder unchanged, six
refusals. The footprints' descriptions lost with `problems` [] (same entry, 5) is A41.

### A49 - `get_erc_violations` returns every violation in full, past the result limit - CLOSED 2026-11-23

Sorted out of the entries of 2026-11-18 (second), point 7: 155k characters (capped at 1000
violations), failed the tool-result limit, read from the saved file; 2026-11-19 (first),
point 2: 273 violations, about 150 of them one sheet's "Duplicate nets"; 2026-11-19
(second), point 5: 199 violations, about 100,000 characters, over the client's limit three
times, most of it 99 warnings of one kind and 30 of another.

Proposed: local; a summary by default (counts by type and level, the first few of each),
with `type`, `level` and `limit` filters for the details. Not decided.

Met again 2026-11-22 (findings 2026-11-22, point 1), build `0.7.0-20261115-172812`, measured
from the transcripts of seventeen schematic and library sessions: up to 105k characters of
results in one session (6 calls) and 76k in another (2 calls), the largest of the server's
own share of a session's cost.

Decided 2026-11-22 in the plan (the owner's token rule): by default grouped by type and
level, each with its count and its first three violations in full, the full list in a file
whose path the result gives; no new argument.

Cause: the bridge's `GetERCViolations` (`other_utils.pas`) puts every `DM_Violations(I)` in
the reply as `{level, type, detail}`, and the tool passed the reply on whole; a few kinds
repeated by the hundred make up most of it. The tool wrote no file to point to: the
bridge's `WriteJSONToFile` only returns its text.

Fix (`server/erc_summary.py`, `get_erc_violations` in `server/main.py`): Altium's reply is
grouped in Python, `violations` replaced by `groups [{level, type, count, first}]`
(`first`: the details of the group's first three violations, in Altium's order; fatal, then
error, then warning, the largest group first) and `full_list`, the path of a JSON file
holding Altium's whole reply; `total`, `fatal`, `errors`, `warnings` and the sheet status
as before. A file that cannot be written gives `full_list: null` and `full_list_error`. An
error reply passes through unchanged. A50's `suppressed` count goes beside `total`; not
done here. The description, `manifest.json` and `README.md` say so.

Decided 2026-11-22 by the run, not the owner: the full list written into the server's own
per-user folder (`%USERPROFILE%\.altium-mcp`, beside `config.json` and the log), one file
per project, `erc_<project>_<hash of its path>.json`, overwritten by the next call, because
the tool wrote no file and the public exchange folder was cleared of design data on
purpose (`LEFTOVER_TEMP_FILES`), and one file per project keeps two sessions on two
projects from overwriting each other's list.

Decided 2026-11-22 by the run, not the owner: `first` holds the details only, the level and
type being the group's, because it keeps each violation's text whole at the smallest size.

Test before: `tests/test_live_erc.py` (a copy of the SpiritLevel-SL1 example's four child
sheets as a flat project with a second copy of each: 276 violations, six kinds), on the old
code: `AssertionError: 38833 not less than 10000 : the result is 38833 characters, over
10000`. After: 1/1 pass in AD25, 276 violations in 6 groups, 2,146 characters, the counts
summing to the total and to each level's count, the file's list matching each group's count
and first three (36,626 bytes); `test_live_drc.LiveCompileFolderTest`, which calls the tool,
2/2 pass (it now deletes the file it made). Offline: `tests/test_erc_summary.py`, 11 tests,
added to `tests.yml`; the whole list 556/556 pass. Tool listing: 80 tools, 164,529
characters before, 164,709 after (+180, 0.1 %).

Fixed in `69f2cf9`. Released in `build-20261123-001227`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-001227 (findings 2026-11-23, point 1): on a project of eight copies of one small sheet, 400 violations, 239 listed in 5 groups and 161 suppressed; 1.6k to 1.8k characters, against 45k for the same reply in the old format; the group counts summing to `total` and to `errors` (235) and `warnings` (4); `compile=false` gave the same groups; the full-list file held all 400, each marked.

### A50 - `get_erc_violations` lists violations Altium has suppressed - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-19 (fourth), point 1, which found the cause of
2026-11-19 (third), point 8. Six "Nets containing floating input pins" errors, each on a pin
with a no-ERC marker exactly on its end (`IsActive` and `SuppressAll` true), and their twelve
warnings are in the tool's result; Altium's Messages panel after a GUI compile does not show
them. A test marker on another net's pin left that net's warning in the list too.
`GetERCViolations` (other_utils.pas) reads every `Project.DM_Violations(I)` with no
suppression test; `ReportSuppressedErrorsInMessages=0` in the project file says the compile
keeps suppressed ones and the panel hides them. Reported success, with errors that are not
there: a session spent calls on markers that worked.

Proposed: local; the suppressed ones left out, or reported apart (`suppressed: n`); the
property that tells them is not known yet (the DM names tried failed). Not decided.

Decided 2026-11-22 in the plan (the owner's token rule): no new tool or argument; a probe
first; found, the suppressed ones left out of the groups and counted as `suppressed: n`.

Cause: the bridge's `GetERCViolations` (`other_utils.pas`) put every `DM_Violations(I)` in
the reply and counted it in `total` and its level, with no suppression test. Probe (a
sandbox script on the test's sheet below): `IViolation.DM_IsSuppressed` exists on AD25 and
reads True for exactly the two violations of the pin under the marker (the floating input
pin's error and its net's no-driving-source warning), False for the others;
`DM_Suppressed`, `DM_IsHidden`, `DM_IsIgnored` and `DM_IsVisible` do not exist, and
`DM_CompilationStage`, `DM_GeneralField`, `DM_ImageIndex` and the descriptor strings do not
tell. The violation's related pin gives no location (`DM_LocationX` -9999), so a match
against the markers would have had to find each pin on its sheet.

Fix: the bridge marks each violation `suppressed` (true or false) and counts the suppressed
ones in `suppressed`, outside `total`, `fatal`, `errors` and `warnings`;
`erc_summary.summarize` groups only those not suppressed; the full-list file keeps every
violation, marked. The description, `manifest.json` and `README.md` say so.

Decided 2026-11-22 by the run, not the owner: the suppressed ones counted out of `total` and
their level's count as well as out of the groups, because the result then counts what
Altium's Messages panel shows and the groups still sum to `total`.

Decided 2026-11-22 by the run, not the owner: Altium's own `DM_IsSuppressed`, not a match of
pin locations against the active no-ERC markers, because it is Altium's decision, markers
that suppress chosen types only included, with nothing re-implemented.

Test before: `tests/test_live_erc.py`, `LiveErcSuppressedTest` (a one-sheet project, a copy
of the SpiritLevel-SL1 example's power sheet, a test point moved so its input pin floats,
then a no-ERC marker on that pin's end), on the old code: `AssertionError: Lists differ:
[{...}] != [] ... : a violation Altium suppresses is still listed: [{'level': 'error',
'type': 'Nets containing floating input pins', 'count': 1, 'first': ['Net NetTP1_1 contains
floating input pins (Pin TP1-1)']}]`. After: 1/1 pass in AD25, 4 violations before the
marker, after it 2 listed and 2 suppressed, the two marked in the file. A49's test on the
same example's doubled project: 207 violations listed and 69 suppressed by the example's own
markers (276 in all), 6 groups, 2,164 characters. `test_live_erc` and `test_live_drc`
together 16/16 pass. Offline: `tests/test_erc_summary.py` 12 tests (one added); the whole
list of `tests.yml` 557/557 pass. Tool listing: 80 tools, 164,709 characters before,
164,841 after (+132, 0.08 %).

Fixed in `49ecf2f`. Released in `build-20261123-001227`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-001227 (findings 2026-11-23, point 3): a sheet with 23 active no-ERC markers (`SuppressAll`) on unused connector pins, listed by earlier releases as 23 "Nets with only one pin" errors, now `total` 4 and `suppressed` 23, Altium counting exactly 23 active markers; with the markers removed from four of the eight copies of point 1's sheet (the project reopened, see A48), 92 of those errors moved from `suppressed` to the list; a project with no markers, 5 warnings and 0 suppressed, as before.

### A74 - `get_erc_violations`' `first` repeats one text - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-23, point 2, the scenario test of build `0.7.0-20261123-001227`: a
violation's detail does not name its sheet, so on a project of repeated sheets a group's
first three often read the same ("Net X has only one pin (Pin J1-4)" three times,
"Duplicate Net Names Wire X" three times), two of the three lines telling nothing. Reported
success, rightly: the counts are right, the lines wasted.

Local: `first` holds the group's first three *distinct* details (A49's grouping,
`server/erc_summary.py`). The entry also proposed the sheet with each detail.

Decided 2026-11-23 by the run, not the owner: taken into group 1 again, by the run's rule
for a new point small and in the group's files (*The scenario test of a group*, 7), because
it is A49's grouping; the first three distinct details, not the sheet with each, because
the token rule asks for the smaller change.

Cause: `erc_summary.group` kept the first three details as they came, and a detail that
Altium gives for each of several copies of a sheet is the same text each time. Fixed in
the commit that moves it here: a detail already in the group's `first` is not added again,
so `first` is the first three distinct ones in Altium's order, fewer when the group has
fewer; `count` still counts the repeats. The description and the README say "first 3
distinct details" (the tool listing 157,971 to 157,962 characters, 80 tools).
Tests first: two offline in `tests/test_erc_summary.py` (failed, `['A', 'A', 'A'] !=
['A', 'B', 'C']` and the same of a group with one distinct detail) and a live one in
`tests/test_live_erc.py` on four copies of the SpiritLevel-SL1 example's power sheet
(failed, "Lists differ", the group Duplicate nets starting with one text twice). After,
2026-11-23: `test_erc_summary` 14/14; live in AD25 `test_live_erc` 3/3 (that project 1,066
characters before and 1,067 after, the third line now a new one; A49's 207 violations
2,163 both times, the counts summing to the total), `test_live_compile_refresh` and
`test_live_drc`'s `LiveCompileFolderTest` 9 run, OK with A48 (b)'s two expected failures;
the offline list 559, OK.

Fixed in `12ce1ca`. Released in `build-20261123-031122`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-031122 (findings 2026-11-23, second entry, point 1): on eight copies of one small sheet, groups of 35 (5 distinct texts), 127 (28) and 92 (23) each gave three different lines where their first three violations were one text; a group of 4 with one distinct text gave one line and `count` 4; no `first` repeated a text in any of the 13 replies, the group counts summed to `total` in each, and `compile=false` gave the same groups.

### A46 - `build_schematic`'s `pin_map` is keyed by pin name and always returned whole - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-18 (second), points 2 and 9. Pins sharing a name
(several `GND`, two shield pins, five `VDD`) collapse to one entry, the last; pin numbers
would keep them apart. And the whole map comes back on every call (a 71-part sheet: about
20k characters) when the caller has already computed every pin.

Proposed: local; keyed by pin number, the name as a field, and an option to leave the map
out. Not decided.

Met again 2026-11-22 (findings 2026-11-22, point 1), build `0.7.0-20261115-172812`, measured
from seventeen sessions' transcripts: `build_schematic` 142k characters of results over 14
calls in one session, the whole pin map coming back each time (with A58: 171k of input).

Decided 2026-11-22 in the plan, not the owner: `pin_map` keyed by pin number, the name a
field; returned in full only on a call with no wires (the pin read the description advises);
with wires, a count per part, the map written to a JSON file in the server's own folder and
that file's path given; no new argument, because it is the smaller change.

Cause: the bridge's `pin_map.txt` had each pin's name and not its number, so
`build_schematic` could key only by name, a later pin of one name replacing the earlier; and
it put the map into every result, indented, four lines a pin.

Fixed in the commit that moves it here: the script writes `PIN|designator|number|x|y|name`
(the name last, as it may hold a pipe), and the new `server/pin_map.py` makes
`{designator: {number: {name, x, y}}}` of it. With no wires that is `pin_map`; with wires
the result has `pin_counts` and `pin_map_file` instead, and if the file cannot be written
the map itself with `pin_map_file_error`. The description, the README and the manifest's
line say so (the tool listing 157,962 to 158,036 characters, 80 tools).

Decided 2026-11-23 by the run, not the owner:
- a number a part has twice (two shield pins `SH`, two parts of one designator) gets `#2`,
  `#3`, because keyed by number alone such pins would be lost as the names' were;
- "the server's own folder" is the per-user data folder, `%USERPROFILE%\.altium-mcp\pin_maps`,
  because A49's full list goes to that data folder and the exchange folder is readable by
  every account on the machine;
- one file per build, the newest 20 kept, not one per sheet, because Altium named two builds
  in a row `Sheet1.SchDoc` (the first closed), so a path given earlier would have come to
  hold another sheet's pins;
- the tool's result is JSON without indents, because indented, the map with a name in each
  pin would take nearly twice the characters.

Tests first. Live, `tests/test_live_pin_map.py`, on 24 parts of a 16-pin symbol made in a
copy of the SpiritLevel-SL1 example's library (four GND, three VDD, two pins numbered SH),
2 failed: "pins of the map were lost" (10 of each part's 16) and "14022 not less than or
equal to 2000 : the result with wires is too large". Offline, `tests/test_pin_map.py`, 8
failed on the code before (5 failures, 3 errors: `'pin_map' unexpectedly found`,
`KeyError: 'pin_map_file'`, and the new line format read as `{}`).

After, 2026-11-23, live in AD25: `test_live_pin_map` 2/2 (with wires 447 characters, was
14,022; without 16,568 with all 384 pins, was 14,022 with 240; each pin's number, name and
point equal to what Altium gives on the sheet), `test_live_libraries` 5/5,
`test_live_project_setup` 9/9, and of `test_live_symbol_footprint` the one test that builds a
sheet, 1/1; the offline list, the new module added, 567, OK. The other live tests not run.

Seen and left: a build with a missing part comes back as the error text, with no pin map;
`pin_map.txt` in the exchange folder is read after the bridge's lock is released, so two
sessions building at once could read each other's map (both by reading the code, not
tested). A part on a multi-part symbol is A45's.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `a441051`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 1): on a build with no wires of five parts, `pin_map` keyed by number, 162 pins with the 32 sharing one name all kept, each point the saved file's pin end; with wires, `pin_counts` and `pin_map_file` only (1.3k characters), the file's points the sheet's.

### A58 - `build_schematic` and `edit_schematic` take no spec file - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-18 (first), point 3, seen before drawing: a sheet of some
60 parts and 150 wires goes in as inline JSON, about 20k characters a sheet;
`create_symbols_batch` takes a spec file, the sheet tools none.

Proposed: local; a `spec_file` on both. Not decided.

Met again 2026-11-22 (findings 2026-11-22, point 1), build `0.7.0-20261115-172812`, measured
from seventeen sessions' transcripts: 171k characters of `build_schematic` input over 14
calls in one session, the inline sheet sent each time (with A46: 142k of results).

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): taken, a `spec_file` argument on `build_schematic` and `edit_schematic`, the one new argument of that run.

Cause: both tools took the sheet only as call arguments, `parts`, or `sheet_path` and
`operations`, required there.

Fixed in the commit that moves it here: both take `spec_file`, the full path of a JSON file
of their other arguments, read by the new `server/spec_args.py` and checked as the same
types. An argument in both places is refused, and nothing is sent to Altium. The
descriptions, the README and the manifest's two lines say so. The tool listing 158,036 to
158,565 characters (0.3%), 80 tools.

Decided 2026-11-23 by the run, not the owner:
- arguments that are not in the file may be given inline beside it, because the decision
  refuses the argument given twice, and two different ones need no merge rule;
- the other arguments of both tools default to none, `parts`, `sheet_path` and `operations`
  asked for by the tool and no longer by the schema, because the file may hold them, and
  because a default value given inline (`unit` mil, `save` false) is otherwise not told from
  one not given and would lose to the file's unnoticed;
- a name the tool does not have, in the file, is refused, because a misspelled `wires` would
  build a sheet without wires and report success;
- a relative path is refused, because it would be read from the server's folder.

Tests first. Offline, `tests/test_spec_args.py`, called through the server as a client
calls it, all failing on the code before (40 failures in 10 tests): "'spec_file' not found
in ['parts', 'wires', ...]", "1 validation error for build_schematicArguments parts Field
required", and with `parts` inline beside a file "True is not false": the unknown argument
was dropped and success reported. Live, `tests/test_live_spec_file.py`, 1 failed with the
same "parts Field required".

After, 2026-11-23: offline 10/10, and the list with the new module 577, OK. Live in AD25,
`test_live_spec_file` 1/1: a build from a file into a project (two parts, a parameter that
is not ASCII, two wires, a junction, a label, a power port, a note) read back from the
saved .SchDoc, then an edit from a file in mm read back the same way, and one with `unit`
in both places refused, the sheet's bytes unchanged. The callers' live tests:
`test_live_pin_map` 2/2, `test_live_libraries` 5/5, `test_live_project_setup` 9/9,
`test_live_compile_refresh` 7 (2 of them expected failures), `test_live_erc` 3/3, and the
one test of `test_live_symbol_footprint` that builds a sheet. The other live tests not run.

Seen and left: on every tool the server drops an inline argument it does not know, without
a word (the mcp package's argument model; how the test before got its false success).

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `cc27c73`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 2): `build_schematic` built a sheet from a spec file and `edit_schematic` edited one from a file in mm, each read back from the saved file; a relative path, a name the tool does not have and an argument given twice refused before Altium.

### A45 - `build_schematic` places only part A of a multi-part symbol - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-18 (second), point 1, build `0.7.0-20261115-172812`. A
symbol of six parts was placed with part A only; `pin_map` listed the pins of all six parts,
all at part A's origin, and `success` was true. Nothing said the other parts were not
placed, and `edit_schematic`'s `place_component` takes no `part` either. Workaround: the
symbol made single-part. Reported success with a wrong result.

Proposed: local; every part placed (or the parts asked, a `part` key on both tools), and
`pin_map` per placed part; a live test with a multi-part symbol. Not decided.

Decided 2026-11-22 in the plan, not the owner: a `part` key (letter or number) in a part
entry of both tools, part A when there is none, the parts not placed under `warnings`, and
`pin_map` with the placed parts' pins only; a key inside an existing list, not an argument.

Cause: both tools replicated the symbol and never set its current part, so the part placed
was the one the library was saved showing: A mostly, but part C for a symbol last shown at
C (one of the SpiritLevel-SL1 example's symbols is saved so). The pin map took every pin
the component's iterator gives, which is every part's. Nothing read the part count.

Fixed in the commit that moves it here: `part` in `build_schematic`'s parts and in
`place_component`, set on each placed part, from a `.SchLib` and from an `.IntLib`; the pin
map and `pins` count what each placed part shows (its part's pins and those of all parts,
in its display mode); `warnings` has a line per component with parts not on the sheet
(`U1 (<symbol>): parts B, C not placed on this sheet`), absent when there is none. The
descriptions and the README say so (the tool listing 158,565 to 158,879 characters, 80
tools, no new argument).

Decided 2026-11-23 by the run, not the owner:
- `place_component` gets the key as `build_schematic` does, with nothing left for the token
  rule, because it is an operation inside `edit_schematic`'s `operations` list: its values
  are keys there, not arguments of the tool;
- the other operations' `part` takes a letter too, because one key with two forms in one
  tool would need explaining, and they read it in the same line of code;
- a part the symbol does not have is not placed and is reported as a missing part or a
  failed operation, because placing another in its place would be a wrong result again; from
  an `.IntLib` it is placed and taken off again, as the count is known only then;
- `warnings` goes by what the sheet holds after the call and says "on this sheet", given a
  `part` or not, because a part may sit on another sheet, which the tools do not read, and
  a part placed by an earlier edit is placed.

Tests first. Live, `tests/test_live_multipart.py`, a six-part symbol with a pin all parts
share, made in a copy of the example's library and compiled into an `.IntLib`, 7 of 7
failed: "silent on parts B, C, D, E, F of U1, which are not placed" (success, 13 pins for
part A's 3), "not the parts asked" (six entries, six times part A), a symbol shown at part
C placed as part 3, and a part G placed with success. Offline, `test_sch_edit` and
`test_pin_map`, 3 failed ("place_component does not take part", no part in the bridge's
line).

After, 2026-11-23, live in AD25: `test_live_multipart` 8/8 (an undo test added; places,
parts and pins read from the saved file; six entries compile to one component),
`test_live_pin_map` 2/2, `test_live_spec_file` 1/1, `test_live_libraries` 5/5,
`test_live_project_setup` 9/9, `test_live_compile_refresh` 7 (two expected failures,
A48 (b)), `test_live_erc`'s test that edits a sheet 1/1, `test_live_symbol_footprint`'s
test that builds one 1/1. A one-off build of all 39 symbols of the example's library: the
map's 467 pins equal to the saved file's, each symbol at part A. The offline list 579, OK.
The other live tests not run.

Seen and left, by reading the code, not tested: the same part given twice under one
designator is placed twice, unreported; text placement by `param_placement.txt` measures
the body over all of a symbol's parts; a warning of a failed build is inside its error text,
as the rest of that result is.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `007672a`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 3): a symbol saved showing part C placed as part A with no `part`, `warnings` naming parts B and C; `part="B"` in the build and `part="C"` in `place_component` placed those parts only; `part="G"` refused in both tools.

### A26 - `build_schematic` leaves the focused project modified, and puts its sheet in it - CLOSED 2026-11-23

With another project in focus, `build_schematic(project_path, sheet_path)` took its sheet
back from that project (`project.detached_from` names it) but left that project's file flag
set: unmodified before, modified after, twice in a row (its file not written).
`add_project_document(create=True)` in the same state puts the flag back. In the same result
the top-level `detached_from` is `""` while the nested one names the project, and `sheet`
gives the unsaved name (`Sheet1.SchDoc`) where `sheet_path` gives the file saved.
(2026-11-14, fifth entry, 3 and 6.)
Met again 2026-11-15 (second entry, 8; third entry, 3), widened: without `project_path` the
new sheet went into the focused project and set its flag, `success` true, `detached_from`
`""`; with `project_path` and a part missing, the unsaved sheet stayed in the focused project
with its flag set, not mentioned. Met again 2026-11-18 (second entry, point 3; A52),
2026-11-19 (second entry, point 4, in kind; fourteenth entry, point 1) and 2026-11-23 (point
7, build `0.7.0-20261123-001227`): a `Sheet1.SchDoc` with no path in the focused project,
left modified.

Decided (the run's plan): the focused project's modified flag left as found; without
`project_path` the sheet stays a free document; after a failure the unsaved sheet is taken
out again; one `detached_from`, and `sheet` the saved name.
Decided 2026-11-23 by the run, not the owner:
- after a failure the sheet is taken out of the project and stays open as a free document,
  named in the error, not closed, because a close leaves its entry in the list and the
  partial sheet is what shows what was placed;
- `detached_from` is the project's full path, because that is what `add_project_document`
  gives and two projects can share a file name;
- the live test's check that Free Documents is unchanged leaves out the test's own library,
  because the build opens it as a free document of its own and it is not the sheet the
  check is for.

Cause, from a probe in AD25: `DM_CreateNewDocument('SCH')` puts the sheet into the focused
project and sets its flag, and from then on `DM_FocusedProject` is Free Documents.
`build_schematic` read the focused project only after that, so it found nothing to take out
(`detached_from` `""`); with `project_path` the add took the sheet out later, when the flag
was already set, and so left it set. Closing a sheet never saved takes it out of neither
list, a project's or Free Documents'.

Fixed in the commit that moves it here: the focused project and its flag read before the
sheet is made, the sheet taken out and the flag put back in the same script; one
`detached_from`, at the top (the build's, else the add's); `sheet` the path saved; a build
with parts missing says in its error that the sheet is open as an unsaved free document.
`build_schematic`'s description and the README say so. No new argument.

Test first, `tests/test_live_build_focus.py` (4 tests, live in AD25, on temporary projects
and a copy of an example library): before, on the code without the fix, 4 failures of 4,
each `AssertionError: Tuples differ: (True, [...other.schdoc, 'sheet1.schdoc']) != (False,
[...other.schdoc]) : the focused project is not as it was found (modified, its documents)`
(the one into a project: the sheet gone, the flag still set). Offline, `test_project_setup`'s
`test_build_schematic_names_the_saved_sheet_and_one_detached_from` failed before:
"'Sheet1.SchDoc' != ... sheet is not the name the sheet was saved as".
After: `test_live_build_focus` 4/4; the live tests that build (`test_live_project_setup`,
`test_live_multipart`, `test_live_pin_map`, `test_live_spec_file`, `test_live_libraries`,
`test_live_symbol_footprint`) 34/34, none skipped; the offline list 585/585, none skipped.
The tool listing 80 tools, 159,149 to 159,305 characters (+0.1%). The clean-up met no
dialog: sheets closed before their projects, no project opened twice.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `153c546`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 5): with another project focused, four builds (into a new project twice, with no `project_path`, with a missing part) each left its flag, its documents and its files' md5 as they were; `detached_from` the full path, `sheet` the path saved.

### A27 - `build_schematic` with `footprint` on a symbol that has a current one gives two - CLOSED 2026-11-23

A part whose library symbol already has a current footprint, placed with `footprint`, gets
the named model added (by name, no library) as current while the library's current one keeps
its mark: two current PCB footprints (`IsCurrent` 1 on both through the API, `ISCURRENT=T`
twice in the saved sheet). Rare before A16, now the common case. Reported success. Local:
the footprint given becomes the only current one, its mark moved when the symbol already has
a model of that name. (2026-11-14, fifth entry, 5.)

Cause: the build's FOOTPRINT record (`schematic_utils.pas`) always added a new
implementation with `IsCurrent` true and never looked at the models the placed part came
with from its library symbol, so the library's current footprint kept its mark; a name the
symbol already held was added a second time.

Fixed in the commit that moves it here: `SetPlacedFootprint` in `schematic_utils.pas`,
called by the build for each FOOTPRINT record, makes the symbol's own model of that name
(any case) current, or adds it (by name, no library) when there is none, and takes the mark
from every other footprint of the part; 3D and simulation models are left alone. The
`footprint` line of `build_schematic`'s description says so. `place_component` takes no
footprint and is not affected.

Decided 2026-11-23 by the run, not the owner: a name the symbol already has is made current,
not added again, because a second model of one name would be a duplicate; the fix stays in
the build, not in `ApplyFootprint`, because that one links a library file and would clear an
existing model's link; the description gets one sentence (124 characters), because the
behaviour is part of the argument's contract.

Test before: `tests/test_live_build_footprint.py`, 3 of 5 failed: "Lists differ: [('HDR1X2',
True), ('NT', True)] != [('HDR1X2', False), ('NT', True)] : the part has two current
footprints, or the wrong one"; the saved sheet gave `['HDR1X2', 'NT'] != ['NT']`; asking for
a model the symbol had gave a second one, "[('HDR1X2', False), ('NT', True), ('hdr1x2',
True)] ... a second model was added, or both are current". After:
`test_live_build_footprint` 5/5; with `test_live_symbol_footprint` (its `read_models` now on
a `read_model_list` that shows a duplicate), `test_live_project_setup`, `test_live_pin_map`
and `test_live_build_focus` 29 OK; the offline list 585 OK. The tool listing 159,305 to
159,429 characters. Not tested live: a part from an `.IntLib`, the same code path.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `71f8054`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 7): a footprint given for a symbol whose library footprint is current became the only current one, the library's mark gone; a name the symbol held, given in another case, made current, not added again.

### A71 - Parts placed by the tools sometimes lack the flag that locks their body - CLOSED 2026-11-23

2026-11-19 (eleventh), point 1: a click on a placed part's body selected its rectangle. In
the saved sheet a placed part's child primitives carry `IsNotAccesible=T`; on 24 parts
placed by script or by the server's tools the body did not, while parts placed in Altium's
own UI all had it. Not reproduced that day. 2026-11-20, points 1 and 6: reproduced; of six
parts placed by `edit_schematic` `place_component` that day three came in without it (an
8-pin symbol's rectangle and line, a 2-pin symbol's four arcs), and 19 more were found on
sheets drawn earlier by `build_schematic` and `edit_schematic`. Reported success. Not
readable from DelphiScript ("Undeclared identifier: IsNotAccesible"); found only in the
saved file. Workaround held: `Comp.PinsMoveable := True`, then `False`, inside
`PreProcess`/`PostProcess` and `SCHM_BeginModify`/`EndModify`, saved.

Proposed: local; the toggle after placing in `place_component` and `build_schematic`, and
`check_schematic` reporting a part with a child lacking the flag; a live test with the
symbols that lost it. Decided by the run's plan: the toggle; the `check_schematic` part not
in this run, left for an item of its own at the run's end.

Cause (2026-11-23, backlog run): a part lacks the flag exactly when its symbol is the one
shown in the library editor while it is placed. Altium then hands that symbol's body to the
library document, `Replicate` leaves it out, and `ReplicateLibSymbol`'s second pass (issue
#22) adds copies of the graphics without the flag. A symbol not shown is copied whole and
keeps the flag. Which symbol the editor showed is what made the fault look intermittent.
Pins, designators and parameters do not carry the flag, even on parts placed in Altium's UI.

Fixed in the commit that moves it here: `LockPartBody` in `schematic_utils.pas`. Once a part
copied from a `.SchLib` is on the sheet, inside the modify, it flips `PinsMoveable` to the
opposite value and sets it back to the symbol's own; Altium then sets the flag on every body
graphic. It runs in `build_schematic` and in `edit_schematic`'s `place_component`. `.IntLib`
parts, placed by Altium's `PlaceLibraryComponent`, are left as they were. The tool listing
unchanged (159,429 characters).

Decided 2026-11-23 by the run, not the owner: the value set back rather than forced to
False, because a symbol saved with movable pins keeps that setting (only the False case,
every placed part, tested); the `.IntLib` path not touched, because the fault is in the copy
path (the `.IntLib` path untested); each symbol placed five times while shown and five while
not, because the item named no cause and the split shows which condition fails.

Test: `tests/test_live_body_lock.py` makes an 8-pin symbol drawn with a rectangle and a line
and a 2-pin one drawn with four arcs in a copy of an example library; each tool places each
symbol ten times, five while it is the shown symbol, and the test reads `IsNotAccesible` on
every body graphic from the saved sheet. Before: "10 of 20 placed parts have a body graphic
without IsNotAccesible=T" for each tool, the 10 every placement made while its own symbol
was shown. After: 0 of 40, 2/2. The live tests of the tools touched 46 OK (2 expected
failures, already marked); the offline list 585 OK.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `9ae6937`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 8): a symbol shown in the library editor while placed, by `build_schematic` and by `place_component`, had `IsNotAccesible=T` on every body graphic of both parts in the saved file.

### A56 - No tool sets a placed part's footprint or says which library it links to - CLOSED 2026-11-23

A footprint given to a library symbol (A16, closed, the library side) does not reach the
parts already placed from it, and no tool sets or changes a placed part's footprint. Done by
`run_altium_script` (`AddSchImplementation`, `ModelType 'PCBLIB'`, `AddDataFileLink`,
`IsCurrent`, inside `SCHM_BeginModify`/`EndModify`, then `SaveDoc`; to repoint,
`RemoveSchImplementation` and a new implementation, no setter for a link's location found)
in five sessions: 2026-11-19 (first), point 6; (third), point 3, the compile then stale (A48
(b)); (fifth), point 5, 11 parts; (seventh), points 1 and 5; (eighth), point 3. Also missing
(2026-11-19 (seventh), point 2): which library each placed part's footprint links to. A
script showed parts linked to a file that does not hold their footprint (an older copy of a
vendor library at another path), which neither `get_project_components` (the footprint's
name only) nor a compile reports.

Proposed: local; an `edit_schematic` op setting a placed part's footprint (name and
library), or one updating placed parts from their library symbol; a `footprint_library`
field in `get_project_components`, flagged when the linked file lacks the footprint. Not
decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): (a) taken, an
`edit_schematic` op setting a placed part's footprint. (b), which library a part links to: a
recipe in `docs/recipes.md` if a session's script is in the record, no field in
`get_project_components` (the plan, not the owner).

(b) written 2026-11-23 in `docs/recipes.md`: `test_live_symbol_footprint`'s `read_models`,
the script that test ran on a placed part, one designator per call, read from
`ExportToParameters` (`ISCURRENT`, `MODELDATAFILE0`). Not covered: every part in one call,
and whether the linked file holds the footprint. Its "Proved by" line now says that
`MODELDATAFILE0` on a placed part is asserted by `test_live_set_footprint` (the same script,
`read_model_list`).

(a) fixed in the commit that moves it here: an `edit_schematic` op `set_footprint`
(`designator`, `footprint`, `library`), one more entry in its operations list, no new tool
or argument. Every part of that designator on the sheet gets the footprint as its only
current one, linked to the `.PcbLib` given: `SetPartFootprint` in `schematic_utils.pas`
calls the library side's `ApplyFootprint` (A16's `FOOTPRINT` record, current `1`) inside the
part's `SCHM_BeginModify`/`EndModify`. A footprint of that name the part has already is
linked anew (`ClearAllDatafileLinks`, `AddDataFileLink`), not added twice; the other
footprints lose their current mark and stay; 3D and simulation models are left alone (A27's
rule). After the edit each part is read back: one current footprint, the one asked, linked
to that library, or the op fails saying how many are current. Before Altium is called,
`sch_edit` refuses a library that is not a `.PcbLib`, does not exist, cannot be read, or
whose saved file does not hold the footprint (`pcblib_file.holds_footprint`, by the
`PATTERN` name). `pcblib_file` now reads an empty stream as no bytes, where it used to
raise. The README's `edit_schematic` entry names the op.

Decided 2026-11-23 by the run, not the owner:
- the footprint replaced stays on the part as a non-current alternative, not removed with `RemoveSchImplementation` as the sessions' scripts did, because `ApplyFootprint` (A16, A27) does it so: one current footprint, nothing the part held lost, and reuse the smaller change;
- the library required and checked to hold the footprint in its saved file (a footprint not saved yet refused until its library is saved), because the item's own failure was parts linked to a file that does not hold their footprint;
- no `part` key: every part of the designator gets the footprint, because a footprint belongs to the component, not to one of its parts (a multi-part component not tested live);
- the offline tests in the modules already in `tests.yml` (`test_sch_edit`, `test_pcblib_file`), because the op is encoded in `sch_edit` and the check is in `pcblib_file`.

Tests before, on the code without the fix: `test_live_set_footprint` 3 of 3 failed, its
setUp reading the part's own HDR1X2 as the only current footprint and every call returning
`"operation 1: 'op' must be one of move_component, ..., place_component"`; offline
`test_sch_edit.SetFootprintTest` 2 of 2 failed with the same message, and
`test_pcblib_file.test_holds_footprint` with `AttributeError: module 'pcblib_file' has no
attribute 'holds_footprint'`. After: `test_live_set_footprint` 3/3 (through Altium and from
the saved sheet's `MODELDATAFILE0`, `ISCURRENT`: the footprint given the only current one,
linked to the library given; one the part has linked anew, not added; the other models
unchanged); the live tests of the tools touched (set_footprint, build_footprint,
symbol_footprint, body_lock, compile_refresh, erc, libraries, multipart, spec_file) 43 OK, 2
expected failures already marked; offline 588/588. The tool listing 159,429 to 159,660
characters (+0.14%).

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `8f57314`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, points 9 and 10): (a) `set_footprint` made the footprint given the only current one, linked to the `.PcbLib` given, the part's other three kept not current, one it had linked anew, a wrong library or footprint refused before Altium (point 9); (b), its recipe, held with the recipes file (point 10).

### A75 - `run_altium_script`'s `List1..3` keep strings, not objects - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-23, point 6, the scenario test of build `0.7.0-20261123-001227`: an
object stored by `List1.AddObject` and read back as `List1.Objects[j]` is not the
interface. `Doc.RemoveSchObject(List1.Objects[j])` ran with no error and removed nothing
(the script reported 23 removed per sheet, and the sheets were saved with all 23), and
`List1.Objects[j].I_ObjectAddress` failed "Undeclared identifier: I_ObjectAddress", the
sandbox's diagnosis reading it as a call on nil. Iterating again for the first object each
time worked. Reported success with nothing done.

Local: a line in `run_altium_script`'s description beside the recipes: `List1..3` keep
strings, not objects; a loop that removes objects takes the first one again each time.

Decided 2026-11-23 by the run, not the owner: taken into group 3, a step before its tests,
by the run's rule for a new point small and in the group's files (*The scenario test of a
group*, 7), because `run_altium_script`'s description and the recipes are group 3's.

Cause: the sandbox's `List1..3` are `TStringList`s, and in Altium's DelphiScript an
object kept by `AddObject` does not come back as the interface it was; the description
called them `TStringList` and said nothing more.

Fixed in the commit that moves it here, as usage, the sandbox unchanged: two lines of
`run_altium_script`'s description, after the recipes line: `List1..3` keep strings, not
objects; `Objects[j]` is no interface, so a removal through it does nothing; take the first
object again each time. Not run in Altium: the step was offline, Altium blocked (A26's
line in the run).

Test first, `tests/test_recipes.py`'s
`test_the_description_says_the_lists_keep_strings_not_objects` (offline), before: 1
failure of 5, `AssertionError: Regex didn't match: 'List1\.\.3 keep strings, not objects'
not found in 'Run a DelphiScript snippet ...'`. After: 5/5. The offline list: 573 of 584
run, OK; 11 not run, as they start or stop processes or look for Altium's windows
(`test_start_server`'s `InUseTest` 2, `ExchangeLockTest` 4, `test_dblib`'s
`SearchDatabaseTest` 4, `ServerStatusTest` 1). The tool listing: 80 tools, 159,000 to
159,149 characters (+0.09%), from this checkout.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `b764b10`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 10): `run_altium_script`'s description names the recipes file by a path that exists and says `List1..3` keep strings.

### A55 - `get_project_info` takes no `project_path` - CLOSED 2026-11-23, usage

Sorted out of the entry of 2026-11-19 (first), point 4: with no project focused it returned
`"project_path": "Free Documents"` and nothing else, unlike `get_erc_violations` and
`get_project_components`, which take a path.

Proposed: local; a `project_path` argument. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Cause: `GetProjectInfo` (`other_utils.pas`) reads `DM_FocusedProject` alone.

Fixed in the commit that moves it here, as usage, the tool unchanged: `docs/recipes.md`
(new) has a script reading a project by path, focused or not, and `run_altium_script`'s
description names the file by its absolute path, computed from `main.py`'s folder at
import. The script is `project_state` of `test_live_pcblib_from_board`, run in that test's
pass of 2026-11-15 (A8); the same read by path with another project focused ran in
`test_live_project_setup`. It gives the project file's unsaved flag and the documents, not
the parameters, the variants or each document's state. Not run in Altium today: the step
was offline.

Decided 2026-11-23 by the run, not the owner, for the whole recipes file:
- a proved script is one whose text exists and was run: here, a live test's script in this
  repo that passed in Altium, kept word for word but its placeholders. The items' records
  and their `findings.md` entries hold calls and no script text, and no session's transcript
  was read for one, because the plan names those two as the source;
- no script composed from a record's calls is in the file, labelled or not: those items
  stay Open with what is missing, because the owner's decision says so and a script in that
  file would be run as proved;
- where the proved way was a tool call or a file step, the section says *No script* and
  the item stays Open (A34 (f), A51, A67 (a) and (b), A69 (d)), because the decision asks
  for a script;
- A55 moves here though its script returns less than the tool would, because what was met
  (a project not in focus not readable at all) is covered, and the recipe says what it
  leaves out;
- README's manual packaging command takes `docs` too, because the description's path
  would name no file in a package made with it.

Test first, `tests/test_recipes.py` (new, offline, in the workflow's list), before: 1
failure and 3 errors of 4: `AssertionError: unexpectedly None : run_altium_script's
description names no recipes file`; `FileNotFoundError` on `docs/recipes.md`. After: 4/4,
also from a copy laid out as a release in a folder with a space in its name: the path
exists, each script passes the sandbox's checks and equals the one its live test sends, a
removal has its notice. The offline list: 574 of 583 run, OK; 9 not run, as they start or
stop processes or look for Altium's windows, which this step did not do (`InUseTest` 2,
`ExchangeLockTest` 2, `test_dblib`'s database tests 4, `ServerStatusTest` 1). The tool
listing: 80 tools, 158,879 to 159,000 characters (0.08%) from this checkout; a release's
longer path adds to it.

Met by the first two runs of that list today, before they were isolated: `test_build_info`'s
`ServerStatusTest` calls the real `get_server_status`, so an offline run looks for Altium's
windows and may write and prune the resident's folder. The window call was refused by the
run's guard and that folder's time was unchanged; `test_symbol_footprint` made and removed
a temporary file in the exchange folder, and the server's log grew. The runs after used a
scratch exchange and data folder, the real ones unchanged.

For the scenario test, the three to run: this script (A55, its proof), the step of A34 (f)
(met in five entries) and A52's removal (two entries, and A48 b's notice). Next, when there
is room: A56 (b), whose library field on a placed part no test asserted.

Built in build `0.7.0-20261123-103915` (tag `build-20261123-103915`), commit `ba17162`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 10): the description's line read, the recipes file opened and three recipes run as written, A55's on a project not focused giving its flag and three documents as the build had them, A34 (f)'s and A52's as well.

### A57 - Library reads return too much, or one symbol per call - CLOSED 2026-11-23

2026-11-18 (first), point 1: `get_symbol_primitives` in inventory mode on a 418-symbol
`.SchLib` returned 91k characters, over the result limit, where name and description were
all that was needed. 2026-11-19 (seventh), its closing line: `get_footprint_primitives`
without a name on a whole footprint library overflowed at about 60 KB. 2026-11-18 (first),
point 2: a layout needs several symbols' pins (designator, name, location, orientation,
length), one call per symbol with all its graphics; one `run_altium_script` did 27 symbols.
2026-11-19 (first), point 6: a footprint's pad names only through the full dump.

Proposed: local; a `name` or `term` filter and a names-and-descriptions inventory on both
tools, a list of symbol names with a pins-only mode, and a pads-only mode for footprints.
Not decided.

Met again 2026-11-22 (findings 2026-11-22, point 1), build `0.7.0-20261115-172812`, measured
from seventeen sessions' transcripts: `get_symbol_primitives` and `get_footprint_primitives`
20k to 44k characters of results in a session each. The same point names
`get_project_components`, 63k in one session (7 calls), filed here as the entry did: it is a
project read, not a library one, and no item yet covers its size.

Cause: the inventory mode of both tools gave every primitive type's count on each entry
(and `part_count` on a symbol's), and the server printed the result indented, a line per
key: the keys and indentation of some hundreds of entries outweighed their names and
descriptions. A name was compared whole, so one call read one symbol or footprint, or all
of them with `"*"`.

Fixed: the inventory gives each symbol's `name`, `description` and `pins`, each
footprint's `name`, `description` and `pads` (the scripts count only pins or pads), and the
server prints it one entry a line, compact (`library_inventory_json` in `server/main.py`);
a dump is printed as before. The name argument takes several names, comma-separated
(`SplitNameList`, `LibNameWanted`, `NotFoundJSON` in `other_utils.pas`): each one found is
dumped into `symbols` (or `footprints`), as `"*"` does, with `symbol_count` (or
`footprint_count`) and `not_found` for those missing; none found is the error one name
gives. One name is as before. No new argument; the tool listing 159,660 to 159,602
characters.
Decided 2026-11-23 by the run, not the owner: a string with a comma that is itself a name
in the library is read as that one name, split only when no symbol or footprint is named
so, because Altium's own example library holds `Jumper, 2-Pin`, and splitting it would
report two names missing where the library has the symbol.
Decided 2026-11-23 by the run, not the owner: several names give a list as `"*"` does,
with `not_found`, and an error only when none is found, because a call for several should
still give the ones it found, and say which it did not.
Decided 2026-11-23 by the run, not the owner: the inventory printed compact, one entry a
line, because the indentation and the spaces of a few hundred entries were a large part of
the result and the plan left the form open; the dumps are printed as before, being out of
the item's decision.
Test before (`tests/test_live_library_reads.py`, a copy of an example `.SchLib` with 450
symbols added, 489 in all, and a copy of an example `.PcbLib` with 300 footprints added, 333
in all): 4 failed, 1 error of 6: "93587 not less than 60000 : the inventory of 489 symbols
is 93587 characters"; the footprint inventory gave `tracks` beside `pads`; "Symbol not
found in library: INV_001, inv_002,INV_007" and "Footprint not found in library:
INVFP_004,invfp_005, NONE_SUCH"; the call with a missing name gave no `symbols`.
Test after: 7/7 live (a name with a comma read whole added), the symbol inventory 53,793
characters for 489 symbols, the footprint inventory 36,270 for 333 footprints; the live
tests of the tools touched, `test_live_symbol_footprint` and `test_live_pcblib_from_board`,
13/13 together; offline 8 new (`tests/test_library_reads.py`, added to `tests.yml`),
596/596 offline in all. `get_project_components`' size (the line of 2026-11-22) is not in
this fix: it is left for an item of its own, filed with the run's other leftovers at its
end.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `c7aac0a`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 1): inventory mode gave `name`, `description` and `pins` (or `pads`) per entry, one a line, 39 symbols in 2.9k characters and 12 footprints in 1.2k; several comma-separated names, in any case and with spaces after the comma, dumped each with its count and `not_found` for the missing one, and a symbol whose own name holds a comma was dumped whole. The libraries were small, so the size of an inventory of hundreds stays the fork's live test's measure.

### A66 - `create_schematic_symbol` reports a footprint linked by name that no library of the project holds - CLOSED 2026-11-23

Sorted out of the entry of 2026-11-20, point 5: `footprints: ["<name>"]` reported the
footprint linked, `problems` empty, but the parts placed from the symbol had no footprint in
Altium: it was in an installed vendor `.PcbLib`, not in the project's libraries, and the link
held no location. Found by the owner. Fixed by setting `DatafileLink(0).Location` on the
symbol and the placed parts by script. Reported success with a wrong result (the caller
should also have given the library).

Proposed: local; a name-only footprint resolved at creation: the location filled from the
library that holds it, else a line in `problems`. Not decided.

Cause: a footprint given by name only went to Altium with an empty library, and the
script stored the link as it was asked (`ApplyFootprint`, `AddDataFileLink(Model, '',
'PCBLib')`) and read back the same empty library, so the read-back matched the request and
`problems` stayed empty; nothing looked for the library that holds the name. The same holds
for a `FOOTPRINT|<name>` record of `create_symbols_batch`, which goes through the same code.

Fixed: before Altium is asked to make the symbol, a name with no library is looked up in
the saved `.PcbLib` files of the projects that hold the symbol library (the focused one for
`create_schematic_symbol`, the spec's `LIBRARY|` for `create_symbols_batch`), then of the
installed libraries in Altium's order, and the first that holds it is written into the
record; none does, the link is by name as before and `problems` gets a line naming the
symbol and the footprint ("... is in no saved .PcbLib of the project or installed in
Altium; linked by name only (give its library)"). The bridge command behind
`get_installed_libraries` also gives `project_libraries` for a `library_path`
(`GetInstalledLibraries` in `other_utils.pas`; the tool's own result is as before); the
lookup is `search_order`, `fill_records` and `fill_spec` in `server/symbol_footprint.py`, a
file read by `held_footprints` in `server/pcblib_file.py`. One more call to Altium only when
a name has no library. No new tool or argument; the two `footprints` descriptions say where
a name is looked for; the tool listing 159,606 to 159,605 characters.
Decided 2026-11-23 by the run, not the owner: only saved `.PcbLib` files are looked in, an
installed `.IntLib` not, because a footprint's library is a `.PcbLib` path (the tool refuses
any other) and the file on disk is what the link points Altium to; a footprint made in an
open library and not saved yet is reported, not guessed.
Decided 2026-11-23 by the run, not the owner: `create_symbols_batch`'s `FOOTPRINT` records
are fixed with it, because they share the code and its live test asserted the same fault
(a name-only link, `problems` empty).
Decided 2026-11-23 by the run, not the owner: "the project" is every open project whose
documents include the symbol library, `Free Documents` among them, in workspace order,
because a library can be in several projects and a free one has no other.
Test before (`tests/test_live_symbol_footprint.py`, copies of an example's `.SchLib` and
`.PcbLib`, the `.PcbLib` installed for the test and the installed list put back as found):
3 failed of 3: a name held only by the installed copy, "Lists differ: [('HDR1X2', '',
True)] != [('HDR1X2', '<the installed copy>', True)]"; a name held by the project's
`.PcbLib` (and a second copy installed), "{'HDR1X2': ('', True), 'NT': ('', False)} !=
..."; a name no library holds, "0 != 1" problems.
Test after: 11/11 of `tests/test_live_symbol_footprint.py` live (the three above among them;
the test of a name-only link now asserts its problem line), and with the live tests of the
tools touched (`test_live_libraries`, `test_live_build_footprint`, `test_live_body_lock`,
`test_live_library_reads`, `test_live_multipart`, `test_live_pin_map`) 40/40; offline 7 new
(`tests/test_symbol_footprint.py`, `tests/test_pcblib_file.py`), 603/603 in all.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `3ab04ad`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 3): a `FOOTPRINT|<name>` of `create_symbols_batch` with no library was linked to the saved `.PcbLib` of the symbol library's project that holds it, current, `problems` []; `create_schematic_symbol` linked a name that `.PcbLib` holds (given in lower case) to it, and a name held only by an installed `.IntLib` and one held nowhere by name, each with its line in `problems`; the saved library the same. The name stored as typed, not in the library's case, is A79.

### A41 - `make_pcblib_from_board` loses the footprints' descriptions - CLOSED 2026-11-23

Six of the twelve
components of a 2-layer board carry a footprint description
(`IPCB_Component.FootprintDescription`), and the library Altium's menu makes from that board
keeps them; in every library the tool made, read back with `get_footprint_primitives`, every
description is empty, and `problems` stays [] because the comparison checks patterns and pads
only. Reported success with less than the board has. Local: find where they are lost (the
hidden run, the filter or the save), give each footprint the board's description before the
save, and compare descriptions too; a live test that fails today. (2026-11-15, third entry,
5.) For the next run.

Cause, found by a probe: Altium's own `PCB:BuildPCBLibrary`, run hidden as the bridge runs
it, makes every footprint with an empty description; read in memory straight after the run,
before the filter and the save, all twelve footprints of a board whose components carry
eleven descriptions had none. The save and the filter lose nothing; the comparison checked
patterns and pads only, so nothing saw it.

Fixed: the bridge (`MakePcbLibFromBoard` in `other_utils.pas`) reads each component's
`FootprintDescription` with its pattern, and gives each footprint it keeps, Altium's
`_<n>` variants too, its pattern's description before the save, where Altium left it
empty (`FootprintPatternIndex`, shared with the filter's `FootprintWanted`). It returns the
board's descriptions per pattern and the saved file's per footprint, and
`server/board_library.py` puts a line in `problems` for a footprint whose description read
back is not one its pattern's components carry (success false). No new tool or argument;
the result is as before but for that line; the tool's description names the check, the
tool listing 159,605 to 159,622 characters.
Decided 2026-11-23 by the run, not the owner: the description given is the first one met on
the board for the pattern, to every footprint of it, and the check accepts any its
components carry, because Altium's library records no component a `_<n>` variant comes
from, and the components of one pattern carry one description on the boards seen.
Decided 2026-11-23 by the run, not the owner: the descriptions are not added to each
footprint of the result, only a problem line when one differs, because the token rule
asks that a result not grow.
Test before (`tests/test_live_pcblib_from_board.py`, `LivePcbLibDescriptionsTest`, a copy
of an Altium example board whose components carry footprint descriptions, read back with
`get_footprint_primitives`): failed, "AssertionError: {'STM-LQFP64_L': ('', ['Thin QFP,
64-Leads[1039 chars]n'])} != {} : footprints whose description is not the board's", every
footprint of the twelve empty.
Test after: 5/5 of `tests/test_live_pcblib_from_board.py` live (the one above among them);
offline 1 new (`tests/test_board_library.py`), 604/604 in all.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `e4a6669`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 2): a library made from a 2-layer board of 16 components (12 patterns) kept the descriptions of the six footprints whose components carry one, each equal to the one in a library made by Altium's menu from the same board, the six without empty in both; with `footprints` (three names in mixed case) the same for those three; `problems` [] both times.

### A70 - `run_altium_script`'s `OpenSchDoc` opens a `.SchLib` as a sheet - CLOSED 2026-11-23

Sorted out of the entries of 2026-11-19 (fifth), point 1, and (twelfth), point 1. Given a
`.SchLib`, the helper opens it as a schematic (kind `SCH`, `ObjectId` 32; opened as a
library it reads 33). Until it is closed every call that needs the library fails:
`SchLibIterator_Create` and `AddSchComponent` "Undeclared identifier", `create_symbols_batch`
"Could not open and focus ... - nothing was created or edited", a script's
`Client.OpenDocument('SCHLIB', ...)` returning the same sheet, one run hanging 120 s. Seven
calls to find the cause in one session; saved, the library would have been overwritten as a
sheet. Workaround: close it unsaved and open it as `SchLib`.

Proposed: local; `OpenSchDoc` opens by the file's extension or refuses a `.SchLib`, and the
batch tool's "could not open and focus" names the kind it found. Not decided.

Cause: the helper (`Sandbox.pas`) called `Client.OpenDocument('SCH', Path)` for every path, and
Altium opens the file as the kind it is told: a `.SchLib` told `SCH` is a sheet (kind SCH,
ObjectId 32) until closed. `create_symbols_batch` then found the file open (it only
focuses an open library), `SchLibIsFocused` was false (not ObjectId 33), and its error gave
no reason.

Fixed: `OpenSchDoc` opens by the file's extension, `SCHLIB` for `.SchLib` (any case), `SCH`
otherwise; when the file is already open as a sheet it returns that sheet and logs
"is open as a schematic sheet, not a library; close it unsaved and call again", in the
script's steps. `create_symbols_batch`'s "Could not open and focus <path>" gains
`OpenKindNote`: " - it is open as kind SCH (a schematic sheet, not a library; close it unsaved
and call again)", or " - it is open as kind <K>" for another kind, nothing when the file is
not open. No new tool or argument; `run_altium_script`'s description gains "(a .SchLib as a
library; ...)" in the helpers line, the tool listing 159,622 to 159,646 characters.
Decided 2026-11-23 by the run, not the owner: a `.SchLib` already open as a sheet is
returned as that sheet with a logged line, not closed or reopened by the helper, because
closing a document the caller may have changed is not the helper's call, and the log keeps
the result true.
Test before (`tests/test_live_open_schlib.py`, a copy of an Altium example library):
failed twice, "AssertionError: Tuples differ: ('32', 'SCH|32') != ('33', 'SCHLIB|33') :
OpenSchDoc did not open the .SchLib as a library (ObjectId 33, kind SCHLIB)", and the batch
tool's error "Failed batch creation: Could not open and focus <path> - nothing was created or
edited" without the kind ("'open as kind SCH (a schematic sheet' not found").
Test after: 4/4 of `tests/test_live_open_schlib.py` live (a new module: the library opened
as a library, a sheet still as a sheet, the logged line for a library open as a sheet, the
batch error naming the kind); the live tests of the tools touched, `test_live_symbol_footprint`,
`test_live_multipart`, `test_live_body_lock`, `test_live_compile_refresh`, 32 in one run with
the new ones, 31 passing; `test_live_multipart`'s `test_parts_from_an_intlib` failed once in
that run (the message was not kept, Altium had about 600 MB free) and passed alone and in two
reruns (`test_live_multipart` 8/8, the first three modules in sequence 23/23): not
reproduced, not from this change; offline 3 new (`tests/test_sandbox.py`), 607/607 in all.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `f4ae3d3`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 4): `OpenSchDoc` on a closed `.SchLib` gave kind `SCHLIB`, unmodified; with the file open as a sheet, it returned the sheet and logged that it is open as a sheet, `create_symbols_batch` refused with nothing created or edited, and once the sheet was closed unsaved as the message says, the same batch created the symbol; the file on disk unchanged (md5).

### A28 - No tool makes an empty library - CLOSED 2026-11-23

`create_symbols_batch`'s `LIBRARY` needs an
existing `.SchLib` and `add_project_document`'s `create` makes sheets and boards only, so
a new `.SchLib` or `.PcbLib` is made by script (`CreateNewDocumentFromDocumentKind`,
`DoSafeChangeFileNameAndSave`, then `SetModified(True)` and `DoFileSave('')`), and it went
into the project in focus, as A10's probe found for a sheet. Local: `create` for `.SchLib`
and `.PcbLib` in `add_project_document`, or a library made by the symbol and footprint
tools when missing. (2026-11-14, fifth entry, 7.) For the next run.
Met again 2026-11-18 (findings 2026-11-18, second entry, point 4), build
`0.7.0-20261115-172812`: the project's `.SchLib` made by script
(`Client.OpenNewDocument('SCHLIB', ...)`, `SetFileName`, `DoFileSave`).
Met again 2026-11-19 (findings 2026-11-19, third entry, point 1), same build: a new `.PcbLib`
made by script with no project in focus joined none, and `add_project_document(create=False)`
then added it cleanly; it holds Altium's empty default footprint `PCBComponent_1` beside the
one made, and no tool deletes a footprint (A63), so a `create` should make it empty.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): taken, `add_project_document(create=True)` makes an empty `.SchLib` or `.PcbLib` too, no new argument.

Cause: `add_project_document`'s `create` knew two kinds only (`NEW_KINDS` in
`server/project_setup.py`, `.schdoc` and `.pcbdoc`), so a `.SchLib` or `.PcbLib` path was
refused before Altium was called. And a library Altium makes by script is not empty: a new
`.SchLib` holds `Component_1`, a new `.PcbLib` `PCBComponent_1` (probed live, one each).

Fixed: `NEW_KINDS` gains `.schlib` (`SCHLIB`) and `.pcblib` (`PCBLIB`), so `create=True` makes
either through the same path as a sheet or a board: saved at `document_path`, added to the
project named, taken out again of a project that had focus (`detached_from`), the project
file saved. In `AddProjectDocument` (`other_utils.pas`) a new library is emptied before its
first save by `LibraryItemCount` (`RemoveSchComponent` or `RemoveComponent` on each item,
then counted again); one left, the call fails, the library open unsaved and not added. No
new tool or argument; the description names the four kinds and that Altium shows a
`Component_1` in a `.SchLib` that has none when it opens it again (probed: the saved file
holds no symbol, the reopened library one, unmodified). The tool listing 159,646 to 159,770
characters.
Decided 2026-11-23 by the run, not the owner: the `.SchLib` emptied too, not only the
`.PcbLib`, because the decision asks for an empty library of either kind and the file on
disk is then empty, while the `Component_1` Altium shows on reopening is said in the
description rather than hidden, so the result stays true.
Test before (`tests/test_live_project_setup.py`, `test_create_libraries`, new): "AssertionError:
False is not true : {'success': False, 'error': '...\\Parts.SchLib must end in .schdoc or
.pcbdoc (create makes a .SchDoc or a .PcbDoc)'}", and the same for `New.SchLib` in
`test_new_document_stays_out_of_the_focused_project`, extended to the two library kinds.
Test after: `test_create_libraries` live (each library on disk, in the project as Altium
and the saved `.PrjPcb` list it, kind `SCHLIB` or `PCBLIB`, no symbol or footprint in the
saved file nor in the open library, unmodified; then one symbol by `create_symbols_batch` and
one footprint by `create_footprints_batch`, and after a save each file holds only that one;
a second `create` refused, the file unchanged); `test_live_project_setup` and
`test_live_build_focus` 14/14 live; offline 1 new (`tests/test_project_setup.py`, the kind
sent for each of the four extensions), 608/608 in all.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `ad9e9da`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 5): with another project focused, `add_project_document(create=True)` made an empty `.SchLib` and an empty `.PcbLib` in the project named, both in its saved `.PrjPcb` and read back with 0 symbols and 0 footprints, the focused project's files unchanged (md5); a second `create` refused; one footprint and one symbol added by the batch tools, saved and read again, each library held only that one (no `Component_1`, no `PCBComponent_1`).

### A77 - The parts of one component placed by `build_schematic` and by `place_component` do not compile as one - CLOSED 2026-11-23

Sorted out of the group 2 entry of 2026-11-23, point 4, the scenario test of build
`0.7.0-20261123-103915`. Part B of a multi-part symbol placed by `build_schematic` and part
C, same designator and library, by `edit_schematic` `place_component` on the same sheet:
ERC "Duplicate Component Designators" for it and "unused sub-part(s) (1) and (2)" and "(1)
and (3)", and `get_project_components` lists the designator twice. Parts B and C both
placed by `place_component` compile as one. In the saved file the build's part has
`DESIGNITEMID` set, `SOURCELIBRARYNAME` `*` and no `LIBRARYPATH`; `place_component`'s has
`LIBRARYPATH` and `SOURCELIBRARYNAME` the library's file name and no `DESIGNITEMID`: the two
tools fill a placed part's library fields differently. `edit_schematic`'s `warnings`
treated them as one component ("part A not placed on this sheet"). Reported success. The
entry filed it under A45 as failed.

Local: one way of filling the library fields in both tools.

Decided 2026-11-23 by the run, not the owner: a new item in group 3, not A45 fixed again
with group 2 checked again, because A45's own promise held (point 3) and the fault is in how
the two tools fill a part's library fields, older than A45.

Taken into `## Run 2026-11-22`, group 3 (a step of its own).

Cause: the two tools set different library fields on a part from a `.SchLib`.
`build_schematic` set only `DesignItemID` (empty when no `design_item_id` is given, saved as
the library reference), so `SOURCELIBRARYNAME` and `LIBRARYPATH` were saved as `*`.
`place_component` set `LibraryPath` and `SourceLibraryName` and never set `DesignItemID`, so
it was saved with none. Altium compiled the two parts as two components. A part from an
`.IntLib` is placed by Altium itself (`PlaceIntLibComponent`) in both tools, and was not
affected.

Fixed: one procedure, `SetPartLibrary` in `schematic_utils.pas`, used by both tools for a
part from a `.SchLib`. It sets `LibraryPath` to the library's path, `SourceLibraryName` to its
file name, and `DesignItemID` to the given one or else the library reference. No tool,
argument or description changed.
Decided 2026-11-23 by the run, not the owner: `place_component`'s fields kept, plus a Design
Item ID in both, rather than the build's `*`, because they name the library a part came from,
as Altium's own sheets do (`SOURCELIBRARYNAME` is the library's file name in the examples'
sheets), so the result stays true. A sheet built before this fix still holds `*` on its
parts, so a part added to it now by `place_component` is likely still compiled apart (not
tested); the fix reaches parts placed from this build on.

Test before (`tests/test_live_multipart.py`,
`test_parts_by_the_build_and_by_place_component_compile_as_one`, new: part B by the build,
part C by `place_component`, one designator, the project compiled): "AssertionError: Lists
differ: ['U1', 'U1'] != ['U1'] : the parts are not one component; their library fields
(part, DESIGNITEMID, SOURCELIBRARYNAME, LIBRARYPATH, LIBREFERENCE): [('2', 'MULTIPART_TEST',
'*', '*', 'MULTIPART_TEST'), ('3', None, 'Multi.SchLib', '<tmp>\Multi.SchLib',
'MULTIPART_TEST')]".
Test after, 2026-11-23, live in AD25: `test_live_multipart` 9/9 (that test included, the
saved fields of both parts equal), `test_live_pin_map` 2/2, `test_live_body_lock` 2/2,
`test_live_spec_file` 1/1, `test_live_build_focus` 4/4, `test_live_build_footprint` 5/5,
`test_live_libraries` 5/5, `test_live_set_footprint` 3/3. `test_live_symbol_footprint` and
`test_live_project_setup` did not run to the end: Claude Code stopped the run for low memory
(about 0.8 GB free), so they are left to the group's run of every `test_live_*`. Offline:
the whole list of `tests.yml`, 608/608.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `afc0fad`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 7): part B of a multi-part symbol by `build_schematic` and part C, same designator and `.SchLib`, by `edit_schematic` `place_component` compiled as one component: one in `get_project_components`, no "Duplicate Component Designators", only "unused sub-part(s) (1)" for the part not placed; the saved file gives both parts the same `DESIGNITEMID`, `SOURCELIBRARYNAME` (the library's file name) and `LIBRARYPATH`.

### A78 - A52's recipe says its script does not mark the sheet modified, but it does - CLOSED 2026-11-23

Sorted out of the group 2 entry of 2026-11-23, point 10, the scenario test of build
`0.7.0-20261123-103915`, small: A52's section of `docs/recipes.md` says its removal script
"does not mark the sheet modified", but after it the sheet was modified (its flag set,
listed in `unsaved_in_altium`), as the notice it sends does.

Local: that sentence corrected, offline.

Taken into `## Run 2026-11-22`, group 3 (a step of its own).

Cause: the recipe's sentence was written from the script's lines, which save nothing, and
was never checked on a sheet. The script removes the object through the schematic server
(`RemoveSchObject` between `PreProcess` and `PostProcess`) and sends the registration
notice, and a removal made so is an edit of the document: the sheet is left modified.
Which of the calls sets the flag was not isolated.

Fixed: the sentence in A52's section of `docs/recipes.md`, from "It saves nothing and does
not mark the sheet modified" to "It saves nothing, but it marks the sheet modified (its
flag is set, and `unsaved_in_altium` lists it): save it, or leave it unsaved on purpose."
No script, tool or description changed. Offline: `tests.test_recipes` 5/5 and the whole list
of `tests.yml`, 608/608.
Fixed in the commit that moves it here.

Built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `049670b`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 8): A52's section now says the script marks the sheet modified; run on a saved sheet with one no-ERC marker, the flag went 0 to -1, the sheet was listed in `unsaved_in_altium`, `suppressed` 1 to 0.

### A119 - Sessions registered on an old release keep meeting closed items, and `get_server_status` does not say a newer one exists - CLOSED 2026-12-05

Sorted out of the entry of 2026-12-02 ("a board's nets named", point 1). A design project's
own `altium-mcp` registration still pointed at `0.7.0-20261115-172812` while four later
releases stood in the release folder, A50's fix among them: `get_erc_violations` gave 6 errors
and 12 warnings on pins under active no-ERC markers, which a script read as 18 suppressed and
0 errors; an earlier audit had asked for markers already there, and this session removed and
placed one again before finding the cause. All eighteen entries of 2026-12-01 and 2026-12-02
ran that release. Moving the registration is the owner's; the server could say it.

Proposed by the entry: `get_server_status` says when a newer release than its own exists. Not
decided.

Cause, found 2026-12-05: `CLAUDE.md`'s *Release and run* step 4 re-registered `altium-mcp`
in the owner's test project only. Each release since 2026-11-15 moved that one, and the
design project's own local registration, made once on `0.7.0-20261115-172812`, was never
moved. Done 2026-12-05 on the owner's word ("benerin"): that registration moved to the
latest release, `0.7.0-20261123-140004` (`claude mcp get` reads it back, connected), and step
4 now lists every project registering `altium-mcp` from `~/.claude.json` and moves each, the
listing run again to show none left behind. The server's part, a word in
`get_server_status`, stays not decided: with the step fixed it may be taken as not needed,
by the owner's token rule.

Closed 2026-12-05 by the owner at the re-plan of Run 2026-12-01 ("Tutup A119"): the cause is fixed in `CLAUDE.md`'s step 4, which held (the design project's registration moved and read back connected); the server's part, a word in `get_server_status`, is not taken, by the token rule.

### A84 - `ad25` is behind `upstream/main` - CLOSED 2026-12-05

From Run 2026-11-22 (its *For the owner, prepared*): `ad25` was 116 commits behind
`upstream/main` on 2026-11-22. Upstream has its own foreground guard (#100) beside A22's,
and new tools such as `dismiss_dialog` and `list_open_documents`, which grow the tool
listing (A73).

Local: the update as `CLAUDE.md` says (rebase, the offline tests, a release). The owner's
call, in a session of its own, not a run's step.

Decided 2026-12-01 by the owner (the opening answer of the run of 2026-12-01): taken into that run as its group 1, by `git merge upstream/main` into `ad25`, not a rebase; `CLAUDE.md`'s line on the update changed to merge. Where both sides fixed one fault, upstream's code kept where `ad25`'s live tests of it pass: decided 2026-12-01 in the plan, not the owner, because it keeps the fork nearest upstream and the tests decide.

BUILT 2026-12-01 by the run: `git merge --no-ff upstream/main` (`7754716`, 0.8.0, 123
commits past the base `ce74f33`, not 92). 12 files conflicted; both sides' code was kept in
each, and a comparison by script of every function, tool, parameter and test of `ad25`, of
upstream and of the merge finds none of either side lost, but these, each on purpose:
upstream's `StackupDielectricTypeName` and `StackupSurfaceJSON` (the stackup, below) and
two tests that checked their source text, rewritten for the code kept; `ad25`'s
`declarations` and one test of upstream's older lint (the lint, below), and the
`collect_altium_windows` inside the old `get_screenshot`, replaced by upstream's.
- `server/main.py`: `execute_command` takes `ad25`'s `handled` with upstream's `watcher` and
  `leave_altium_in_front`; `_is_mutating` used throughout; upstream's `get_screenshot` and
  OutJob tools beside `ad25`'s `write_outjob` and `make_assembly_files`.
- `server/dblib.py` (both sides added one): upstream's keeps the name; `ad25`'s `search_dblib`
  is in `server/dblib_search.py`, its test in `tests/test_dblib_search.py`.
- `server/sch_edit.py`, `schematic_utils.pas`: a placed part's record carries `ad25`'s part
  in field 9, upstream's DbLib link from field 10.
- `server/sandbox.py`: upstream's lint kept (`ad25`'s tests of it pass), but for one change:
  a declaration is no longer read from a comment after it, which `ad25`'s test found.
- `pcb_utils.pas` (A2): `ad25`'s stackup read kept, upstream's `substack_count` and
  `thickness_without_soldermask_mils` added. Upstream's code failed `ad25`'s live test
  `test_new_board` ("['Top Layer', 'Bottom Layer'] != ['Top Solder', 'Top Layer',
  'Dielectric 1', 'Bottom Layer', 'Bottom Solder']"), so `ad25`'s kept.
- The foreground guard (A22, upstream's #100): `ad25`'s kept, around the whole call, skipped
  when `leave_altium_in_front` is set, upstream's `_guard_foreground` returning at once:
  with upstream's alone `ad25`'s live test failed 5 of 5 (191 to 316 ms, limit 50 ms).
  `ForegroundTest`'s sandbox test fails with this guard too on 2026-12-01 (69 to 500 ms),
  and on an untouched `ad25` (172 to 305 ms): not the merge's, not settled.
- `tests.yml` both sides' modules (54, and `test_dblib_search`); `README.md` both sides'
  tools; `manifest.json` gained `ad25`'s 9 tools that upstream's `test_tool_docs` asks for.
- Repaired in the check: the `get_screenshot` description had lost `ad25`'s "a sheet fitted
  whole first" (A60 (a)); two live tests (`test_live_screenshot_fit`,
  `test_live_unrouted`) passed the old first argument of `get_screenshot` by place
  (`view_type` is now the second, `target` the first), now by name.
No tool of `ad25` was renamed or folded by upstream. The results of `ad25`'s tools keep
their shapes.

Tests: offline, every module of `tests.yml` (`ad25`'s and upstream's): 888/888. Live, every
`test_live_*` (125 tests): 121 pass, A48 (b)'s 2 fail as expected, `ForegroundTest`'s sandbox
test fails (above), and one is not settled, the 16-layer example of
`test_live_layer_stackup`: opening the board took Altium to 4.2 GB and the machine to 91 MB
free, the server's own limit refused the read, and the live tests stopped there. It runs
after Altium is restarted. `test_new_board`, the other one, passes on the merged code.
`tests/test_altium_script.py` (upstream's, not touched by either side since the base) was not
run: its 7 tests wait for a person's Enter and act on the focused document.
`test_live_multipart`'s 8 of 9 refused to run while another project was focused (one of
the 8, run on an untouched `ad25`, refused the same way); with a free document in front 9 of 9 pass. `test_live_symbol_footprint`
(11) and the project tests of `test_live_project_setup` (5) were run that way too, the rest
with no change; six modules that overlapped in the first pass were run again alone.

Group 1's pass, 2026-12-05, on `50dff30` after a restart of Altium: offline 888/888; the
16-layer example passes alone (Altium 1.3 to 2.1 GB); live, 24 of 26 modules pass (A48
(b)'s 2 expected failures aside); `test_live_screenshot_fit` fails 2 of 2 (the capture shows
no closed sheet border) and `test_live_windows`' sandbox foreground test 1 of 9 (296 to 320
ms, limit 50), each failing the same way on the commit before the merge: not the merge's,
not settled. Listing: 100 tools, 211,618 characters (+32% on 159,813). Released in
`build-20261205-114339` (`0.8.0-20261205-114339`, commit `50dff30`), registered in both
projects that register `altium-mcp`.

The tool listing, by the measure of Run 2026-11-22: 80 tools, 159,813 characters before;
100 tools, 211,618 after (+51,805, +32%), against about 200k in the plan. Upstream alone is
89 tools, 174,109.

Fixed in the commit that moves it here.

Held 2026-12-05: the scenario test of build 0.8.0-20261205-114339 (findings 2026-12-05, point 1): every closed item's scenario gave its baseline and each of the twenty new upstream tools ran once as described, but for points 2 to 4.

### A92 - `run_drc` checks designators where they were before `set_designator_positions` until the board is reopened - CLOSED 2026-12-05, not reproduced

Sorted out of the entries of 2026-11-30 ("silkscreen of a dense four-layer board", point 4;
"silkscreen and design rules of a four-layer board", point 1), build
`0.7.0-20261115-172812`. Two `run_drc` calls on an unchanged board: first 286 violations,
185 of them Silk To Solder Mask on designators hidden a few calls before by
`set_designator_positions` with `visible: false`; then, with a `rules` filter, 101 and none
on hidden designators. In the other session three designators moved earlier by
`set_designator_positions` were measured from their old place (a text at (1948, 20) mil
reported 8.2 mil from a pad at (2060, 415)), while `check_silkscreen` in the same minute
gave 0 on all 86. After a save, close and reopen the DRC matched. Reported success. Near A38
(state reaching `run_drc` only after a reopen), but no rule changed here: the text
rectangles are stale.

Usage: save, close and reopen before a DRC after designator moves.

Proposed: local; find what refreshes a text's rectangle after the move (as A38 for rules).
Not decided.

Met again 2026-12-01 for free texts (findings 2026-12-01, "free silkscreen labels", point 1), build `0.7.0-20261115-172812`: a free
overlay text made by script, then changed by script (rotation, size, position, inside
`PCBM_BeginModify`/`PCBM_EndModify`), kept its old `BoundingRectangle`, about 100 mil off the
text as drawn, and `Board.PrimPrimDistance` measured from it: 0 mil to a footprint's silk the
text is 13 mil from. The screenshot drew it right. So the stale rectangle is not only
`set_designator_positions`'.

Probed 2026-12-05 (Run 2026-12-01, group 2), on `ad25` after the update: not reproduced
through the tool. On a copy of Altium's WiFi example board, its batch rule set given the two
silk kinds (54, 55; the set is `RULESETTOCHECK` in the file's `Design Rule Checker
Options6/Data` stream, written there by structured storage before the copy is opened;
`ONLINERULESETTOCHECK` beside it for the online check), `run_drc` with the silk rules after
each `set_designator_positions` call, against a save, close and reopen: designators moved
onto another part's pad (5 violations before, 12 after, each text at its new place), with
rotation 90 and a new height, on the bottom side, relative (`side`), with a new stroke,
three in one call, with the name autoposition non-manual first, with a TrueType font, with
the silk rules also in the online set, with and without a DRC before the move; then hidden
(`visible: false`), which took their violations away (back to 5, or 10 with one designator
left moved). Every count matched the one after the reopen; no designator was measured at its
old place. What does stale the batch DRC, found on the way: a script that sets a text's
`Size`, `Rotation`, `XLocation` and `YLocation` between `PCBM_BeginModify` and
`PCBM_EndModify` leaves its `BoundingRectangle` at the old place (about 4 mm off) and
`run_drc` gives 5 violations where the reopened board gives 14; `Txt.BeginModify;
Txt.SetState_XSizeYSize; Txt.EndModify` on it after gives the 14, and so does
`set_designator_positions` on that designator (its own rebuild of every text it touches, in
the code since 2026-10-03, so also in the build the entries used). A move by `MoveByXY`
between the notices, without that rebuild, stayed right. So the likely source of both
entries is a script's edit of the texts before or between the tool's calls, not the tool;
not proven, as the entries do not say whether a script touched those designators.
Decided 2026-12-05 by the run, not the owner: closed as not reproduced, by the run's rule
for an item whose test does not fail; the script lesson goes to group 8 (A100's recipes).

Usage: after a script changes a text, rebuild it as above, or save, close and reopen before
`run_drc`.

### A88 - No tool saves a board or a library, a scripted save once wrote nothing, and `reload_document` keeps a project sheet's edits - CLOSED 2026-12-05

Sorted out of the entries of 2026-11-25 (sixth), point 3; (seventh), point 1; (ninth), point
2; 2026-11-30 ("a four-layer board routed", point 2; "silkscreen of a dense four-layer
board", point 9; "BOM comments", point 4; "two fabrication panels", point 2), build
`0.7.0-20261115-172812`. A38's and A48's usage asks for a save, close and reopen, and no
tool does any of the three: every session did it by `run_altium_script`.

Work lost once: a script `Client.GetDocumentByPath(<board>)`, `DoFileSave('PCB')`,
`Client.CloseDocument`, `Client.OpenDocument` returned "saved, closed, reopened;
modified=False" with no error, but the file's time on disk was unchanged: nothing was
written, and the close dropped every edit of the session (about 400 tracks, 250 vias, 8
pours, 9 rules, 3 net classes). Rebuilt in about 15 `place_copper` calls. The sandbox's
`SaveDoc(<path>)` did write (the file's time changed at once), in that session and four
others, boards and libraries alike (`create_footprints_batch` leaves its library modified).

A board that cannot be saved: after two scripts died between `PCBServer.PreProcess` and
`PostProcess` (A100 (i)), `SaveDoc` and `IServerDocument.DoFileSave` raised Altium's "A
command is currently active and save cannot be completed at this time. Do you want to save
copy of current document?", answered by the tool; the board stayed modified while
`run_altium_script` returned success with "modified=True" in its own text. Another board,
opened fresh, saved. Workaround: `Modified` set False, closed, opened again, drawn again.

Lesson: read the file's time after a save and before any close.

Proposed by the entries: a `save_document` (or an op on an existing tool) that saves, checks
the file was written, and optionally closes and reopens; it reports a document it could not
save. Not decided.

Decided 2026-12-01 by the owner (the opening answer of the run of 2026-12-01): a `save` argument on upstream's `reload_document`, after the update: saved, the file's time and size checked, then closed and opened again; not written, the call fails naming the document and leaves it open and modified.

Met again 2026-12-01 (findings 2026-12-01, "a library footprint's 3D body checked", point 3; "a mistaken
ECO undone", point 1), build `0.7.0-20261115-172812`: an Update run by mistake left documents of other projects changed
in memory. In one session, closed unsaved by script (`SetModified(False)`,
`Client.CloseDocument`) and opened again, ten documents came back clean, the files' times
unchanged. In the other, neither `Client.CloseDocument` nor `DoFileLoad` (it returned True)
reloaded a sheet of an open project: the changed values read back, and the next Update PCB
compiled them, until the project was closed and opened again. `get_project_info` called every
sheet "open", not "modified", throughout, and it reads the focused project only. Asked: a list
of the open documents with unsaved changes across projects, and a reload that works on a
project's documents. Upstream's `list_open_documents` and `reload_document` are merged in
`ad25`, not released: whether that reload re-reads a sheet of an open project is for R1 and
this item's test.

Checked 2026-12-05 after the update (R1), on a copy of Altium's SpiritLevel-SL1 example, its
project open: `list_open_documents` meets the list asked for, every document open in Altium
across projects (16 then) with `kind`, `modified` (true for a sheet edited by script) and
`active`. `reload_document` does not meet the reload, and reports success with a wrong
result: a part's Comment on a sheet of that project changed by script from `120R` to a test
value, `reload_document(discard_changes=true)` answered `success` true with the file's size
and time (the file unchanged), and a script then read the test value back; `preview_eco`
compiled it as a comment change and a screenshot of the sheet showed it. The tool does
`SetModified(False)`, `Client.CloseDocument`, `Client.OpenDocument`, the way the entry of
2026-12-01 found failing for a sheet of an open project. Not met either: a save (group 2's
`save`). For group 2: the save's test reads the edit back after the reload, on a board and
on a sheet of an open project; there the reload needs another way (the project closed and
opened again served in that entry) or fails naming the document.

Met again 2026-12-05 (findings 2026-12-05, point 5), the scenario test of build
`0.8.0-20261205-114339`: after `edit_schematic` `delete_component` on a sheet of an open
project (left unsaved), `reload_document(discard_changes=true)` answered success with the
file's unchanged size and time, and the part stayed gone (`get_schematic_pins` gave it no
pin, `compare_netlist` still listed its two pins removed, the sheet's flag read 0); closing
and opening the sheet by script did not bring it back either; closing and opening the
project did. A lead for the reload: `rollback_altium_script(discard_unsaved=true)` on a sheet
of the same open project, after a script had changed a part's Comment, did restore it (read
back by script and by `get_project_components`); whatever it does to reopen may serve here.
And the scripted save again: a script's `DoFileSave('PCB')` on the board wrote nothing (file
time unchanged), and the close after it dropped the board's edits.

Done 2026-12-05 in Run 2026-12-01 (group 2). Cause, the save: no tool saved, a script's
`DoFileSave('PCB')` wrote nothing, and Altium clears a document's modified flag even after a
save that wrote nothing (a read-only file, found by this item's test), so a close after it
asks nothing. Cause, the discard: Altium keeps a closed sheet of an open project in memory
and opens that copy again, edits and all, unless the file's time changed. Measured live on
the example's sheet: closed and opened in one script run, or in two, the edit stayed; with
the file's time moved between two runs, the sheet came back from disk. That is what
`rollback_altium_script(discard_unsaved=true)` did, by writing its snapshot back.

Fix: `reload_document(save=true)`, one new argument, default false, refused with
`discard_changes`. The document is saved through the sandbox by its `SaveDoc` (marked
modified, `DoFileSave('')`), so a dialog the save raises is answered and listed
(`dialogs_closed`); the file's time and size are read before and after; written and no
longer modified, it is reloaded as before; else the call fails naming the document, which
is marked modified again and left open, nothing closed. `reload_document(discard_changes=true)`
now closes in one run (the `.pas` gained a `step`: `close`, reporting `dropped_changes`, and
`open`), moves the file's time when changes were dropped (its content untouched) and opens
it in a second; a time it cannot move fails the call instead of success. The description
grew 201 characters; README's line says both.

Decided 2026-12-05 by the run, not the owner: the discard reload made true by moving the
file's time between a close and an open in two runs, at the cost of one more call into
Altium and the file's time set to now on a discard that dropped changes, because it restores
the sheet (the rollback's way, measured) where the other choice only made the call report
that it did not.
Decided 2026-12-05 by the run, not the owner: the save made through the sandbox's quick
helper, as `rollback_altium_script` closes documents, not through the bridge, because the
sandbox answers a dialog the save raises (Altium's "A command is currently active ...")
where a bridge command would wait on it until its timeout.
Decided 2026-12-05 by the run, not the owner: after a save that wrote nothing the document
is marked modified again, because Altium had cleared the flag and a document shown saved
closes without a prompt, the loss this item started from.

Test before (`server/tests/test_live_reload_document.py`, copies of SpiritLevel-SL1's board
and `.PcbLib`, and its power sheet in a one-sheet project): 6 tests, 1 failure, 5 errors.
The five calls with `save`: `TypeError: reload_document() got an unexpected keyword argument
'save'`; the discard: `AssertionError: 'R13=A88TEST' != 'R13=120R' : the discarded edit is
still there`. After: 6/6 pass in AD25 (a board, a library and a project's sheet saved, the
file's time moved and the edit read back by script after the reload; a read-only sheet
refused, left open and modified with its edit; the discard restoring the sheet, the file's
content unchanged; save with discard refused). Offline 894/894, six of them new
(`test_sandbox.py`, `ReloadDocumentToolTest`).

Fixed in `7bb6578`, released in `build-20261205-162656` (Run 2026-12-01, group 2).

Held 2026-12-05: the scenario test of build 0.8.0-20261205-162656 (findings 2026-12-05, second entry, point 1): `reload_document(save=true)` wrote a board edited by tools (its shape and four vias), a footprint library with a footprint just added and a sheet of the open project with a new parameter, each file's size and time changed and the edits read back after the reload and again after the project was closed and opened; a read-only library refused, left open and modified with its footprint; `discard_changes=true` after `delete_component` on the open project's sheet brought the part back, `compare_netlist` against a snapshot taken before "The netlist is the same"; no argument on a modified document, and `save` with `discard_changes`, refused.

The same point's small part, the refusal's wording and a save's result that does not say it saved, is A124.

### A115 - `modify_pcb_objects`' `new_net` on vias with no net does not survive a save and reopen - CLOSED 2026-12-05

Sorted out of the entry of 2026-12-01 ("a rule's scope tested", point 5), build `0.7.0-20261115-172812`.
`modify_pcb_objects` with `new_net` on two vias with no net reported `changed` 2, and a script
read them on the new net at once; after a save, close and reopen, `run_drc` and
`delete_pcb_objects` both gave them no net. Whether the change was not registered for the
save, or Altium drops the net of a via touching nothing when it opens a board, was not looked
at. Reported success.

Proposed: local; a live test first (vias touching nothing and vias on copper, saved and
reopened), then a fix or a usage line.

Decided 2026-12-05 in the plan, not the owner (Run 2026-12-01, group 2), because the cause
was left open and either way keeps the result true: a probe first; the change not
registered for the save, fixed in the tool; Altium dropping the net of a via touching
nothing at a load, one line in the description and the item closed as usage.

Cause: the change was not registered for the save, and touching copper has nothing to do
with it. The tool set the object's `Net` alone; for an object on no net Altium then reads
it on the new net until the board is saved, closed and opened again, and after that it is
on no net. Checked 2026-12-05 in AD25 on a copy of an example board, five vias on no net
touching nothing, each set by script and the board saved (`SaveDoc`), its project closed and
opened again (`DM_OpenProject`): `Net` set alone lost the net; `IPCB_Net.AddPCBObject` alone,
both, and a via made on the net kept it. On the old code a via made on a net and moved to
another net by the tool, or taken off it, kept that after the reopen; so did a polygon given
another net, checked with the fix.

Fix: `EditPCBObjects` (`pcb_utils.pas`) also adds the object to the new net
(`NewNet.AddPCBObject`) after setting its `Net`, between `PCBM_BeginModify` and
`PCBM_EndModify`. No tool description changed.

Decided 2026-12-05 by the run, not the owner: the test's vias touching nothing stand above
the board, because the example board is poured on both sides and has no spot inside its
outline 2 mm clear of copper, and off the board they touch nothing at all.

Test before (`server/tests/test_live_via_net.py`, new: six vias placed by script, read by
script from Altium after the save and reopen): failed, `AssertionError: nets not kept after
the reopen`: the two vias touching nothing and the two on a track of the net, each given
that net by the tool (`changed` 1 each), on no net; the via moved to another net and the one
taken off kept theirs. After: it passes (1/1); `test_live_unrouted` 4/4, which deletes through
the same command; `test_live_drc` 4 of 14 passed, the other ten and a second run of the new
test refused by the server's memory limit (Altium at 3.77 GB), left to group 2's live pass
after a restart; offline 900/900.

Fixed in `68219d7`, released in `build-20261205-162656` (Run 2026-12-01, group 2).

Held 2026-12-05: the scenario test of build 0.8.0-20261205-162656 (findings 2026-12-05, second entry, point 2): two vias touching nothing and two on a track of a net, placed with no net and given a net by `modify_pcb_objects` (`changed` 2 each), kept their nets after `reload_document(save=true)` and after the project was closed and opened by script; `delete_pcb_objects` (dry run, by net) and `run_drc` saw them on those nets.

### A25 - `set_board_shape` on a board just made: Altium's region of the outline is wrong - CLOSED 2026-12-05

On a board made by `add_project_document(create=True)` (origin at absolute 0, 0) the call
returned the outline and box asked, `get_board_summary` agreed and the board was drawn
right, but `AreaSize` read 1486.6 mm² for a 50 × 40 mm shape with one 5 mm rounded corner
(expected 1994.6), and `PointInPolygon` was false at two points inside and true at one
outside; a plain rectangle next gave 2200 mm² for 2000. `Board.UpdateBoardOutline` again
from a script changed nothing; after save, close and reopen the region was right, and
later calls on that board too. A10's live test checked `PointInPolygon` on a copied board,
not a new one. Reported success with a wrong result: anything reading the board's region
in that session (a pour, a DRC check against the outline, a placement test) may see a wrong
shape. Local: reproduce in a live test on a new board, then a fix (the region rebuilt, or
the board saved and reopened by the tool), or the call refused or flagged on a board never
saved. Usage until then: save, close and reopen a new board before setting its shape is
relied on. (2026-11-14, fifth entry, 2.) For the next run.

Met again 2026-11-23 to 2026-11-30, build `0.7.0-20261115-172812`, in seven entries, and wider
than the title: not only on a board just made (findings 2026-11-23, "setting up an existing
empty board", point 1; 2026-11-25 (fourth), point 1; (fifth), point 1; (eleventh), point 2;
2026-11-30, "a board made smaller", point 3; "two panel boards of embedded boards redrawn",
points 1 and 3; "two panel boards emptied", point 3). On saved boards never reshaped, and on
a board made by `add_project_document(create=True)` then saved, closed, reopened and Altium
restarted, `set_board_shape` reported the outline and box asked while the board's own region
(Multi Layer, kind board cutout, the "Default Layer Stack Region") kept Altium's default
152.4 x 101.6 mm at (25.4, 25.4) mm, drawn as a dashed box over the board. The usage above
(save, close and reopen first) did not help. The worst effect: the Gerber profile (`.GM`)
drew the outline's four sides and then a diagonal to the stale region's first point in place
of the closing side, so the outline sent to a fabricator was open. Workaround, held each
time: the region found by a `BoardIterator` on `eRegionObject`, its contour set to the
outline with `SetOutlineContour` (or its vertices) between `PCBM_BeginModify` and
`PCBM_EndModify`, then `UpdateBoardOutline`; `Board.BoardOutline` is another object and has
no `MainContour`. That region is also the fifth free Multi Layer object `get_board_summary`
counted beside four pads with no read naming it, and a script emptying a board of its
regions removes it with the rest (keep the region whose box equals `Board.BoardOutline`'s).
Also asked: an option to carry the corner mounting holes along.

Proposed by the entries: the tool sets that region's contour to the new shape, or checks it
against the outline and reports it.

Met again 2026-12-01 in four entries (findings 2026-12-01, "a new board's stack", point 1; "a second board
of a project group placed", point 3; "a board's outline cut", point 1; "an existing four-layer
board of about 260 parts", point 5), build `0.7.0-20261115-172812`: each `set_board_shape` on a saved board, never
reshaped or reshaped before and reopened, read the outline back right and left the region on
the old outline (Altium's default, or the previous shape). The workaround above held each
time, one script.

Cause: Altium does not move the board's own region (Multi Layer, kind board cutout, the
"Default Layer Stack Region") with `Board.BoardOutline`; it stays on the default or on the
old outline, and the Gerber profile, a pour or a DRC check read it. Checked 2026-12-05 in
AD25: a copy of an example board gave a region of 784.77 mm² after a 50 x 40 mm shape with
one 5 mm corner (expected 1994.63); a board just made by `add_project_document(create=True)`
and saved did not reproduce the stale region on that first reshape (the region followed the
outline: 1994.63 mm², the points right), so the title's case is not what fails today.
Fix: `set_board_outline` takes `region`, the outline as a polygon (arcs every 2 degrees); the
Delphi script finds the region (Multi Layer, kind board cutout, not in a component or pour,
whose box is the old outline's or Altium's default 152.4 x 101.6 mm at 25.4, 25.4 mm), sets
it with `SetOutlineContour` between `PCBM_BeginModify` and `PCBM_EndModify`, then
`UpdateBoardOutline`, and reads back its contour and `Region.Area`. `set_board_shape` fails
when either area is not the outline's within 0.05 %, and reports `region` (`area`,
`outline_area`; `{"found": false}` for a board with none, not a failure). Not done: carrying
mounting holes along (a feature). The tool description grew by about 210 characters.
`render_pcb`'s A121: the board-size region it paints is the one this reshapes.

Decided 2026-12-05 by the run, not the owner: the region's arcs are 2-degree pieces, because a
contour has straight edges (0.02 % short of a full circle at most, inside the 0.05 %
tolerance). The default region's position is accepted from the board origin or absolute.
A board with no such region is reported, not failed, because there is nothing to mismatch.

Test before (`LiveBoardRegionTest` in `server/tests/test_live_project_setup.py`, read by
script from Altium): `test_a_saved_board` failed, `AssertionError: 784.77 != 1994.63 within
0.997 : the region's area by Altium`; `test_a_board_just_made_then_saved` passed its first
reshape on the old code (not reproduced; it then stopped on the tool's missing `region`).
After: both pass in AD25 (a 50 x 40 mm shape with a 5 mm corner, then a 30 x 20 mm rectangle
away from the origin; area, and containment at two points inside and two outside, from the
region's contour read by script); `test_live_project_setup.py` 12/12; offline 900/900, six
of them new (`test_project_setup.py`).

Fixed in `98638f1`, released in `build-20261205-162656` (Run 2026-12-01, group 2).

Failed 2026-12-05: the scenario test of build 0.8.0-20261205-162656 (findings 2026-12-05,
second entry, point 3) held for the region and not for the title's symptom. The board's own
region now follows every `set_board_shape`, read by script (area and points inside and
outside): a saved board, 1994.63 mm² for the 50 x 40 mm shape with one 5 mm corner, then the
same shape moved 10 mm from the origin; a board just made by `add_project_document(create=True)`,
1994.66; a 30 x 20 mm shape from a mechanical layer, 600; kept after save and reopen. But
`Board.BoardOutline`'s own polygon, what the entry of 2026-11-14 measured, is still wrong in
the session after the call, reported success: on the board just made `AreaSize` 1486.63 mm²
for 1994.63, (25, 20) mm outside and (60, 20) mm inside, that entry's very numbers; the
second reshape of the saved board, and the first reshape of the new board after a save and
reload, 2194.63 for 1994.63, with points left of and below the shape inside; the
mechanical-layer shape 300 for 600. `UpdateBoardOutline` from a script changed nothing; a
save and reload (`reload_document(save=true)`) healed it every time; Altium draws the shape
right. The result's `outline_area` (1994.635 while `AreaSize` read 2194.63) is the asked
outline's area, not Altium's, so the call cannot see it, and the live test reads the
region's contour only. It matters for the server itself: `auto_place_silkscreen` keeps a
label on the board by `BoardOutline.PointInPolygon`, so after a reshape in the same session
it may take an off-board place for on-board or the reverse (not tried), and so may a script
or a check reading the outline.

Decided 2026-12-05 by the run, not the owner: the fix again (2), a probe first for what
refreshes `Board.BoardOutline` in the session (the outline's own rebuild or invalidate
calls, its contour set again, the board shape process Altium's own redefine runs, a board
registration message); found, made inside `set_board_shape`; not found, the tool reads
`BoardOutline.AreaSize` back and, when it differs from the shape, its result says so
(`outline_area` Altium's, a warning that `reload_document(save=true)` heals it), never a
save the caller did not ask; the live test reads `BoardOutline.AreaSize` and
`PointInPolygon` too; because the result must be true and a silent save writes the user's
file.

Cause (2026-12-05, again): `SetBoardOutline` set the outline's `PointCount` before its new
segments; setting the count rebuilds the polygon that `AreaSize` and `PointInPolygon` read,
from the segments there then, and the segments set after it do not, so it stayed a mix of
the old and the new shape until a save and reload. It hangs on the shape before: on a board
just made (Altium's default outline) a 50 x 40 mm shape with its 5 mm arc mid-way round
(the upper right corner) read 1486.63 mm²; that shape moved 10 mm, 2194.63; moved back,
1794.63; the same shape twice, right; the old live test's shapes (the arc the last vertex,
then a rectangle) passed the first reshape and read 650 for 600 on the second. Probed in
AD25 on that stale outline: `BoardOutline.Invalidate`, `Rebuild`, `Validate`,
`GraphicallyInvalidate`, a `PCBM_BoardRegisteration` message, a `PCBM_BeginModify` and
`PCBM_EndModify` pair with `UpdateBoardOutline`, and each segment set again to itself
changed nothing; `PointCount` set again to its own value between `PCBM_BeginModify` and
`PCBM_EndModify` healed it. Altium's board shape processes (`PCB:RedefineBoardShape`,
`PCB:PlaceBoardOutline`) are interactive and were not tried.

Fix: `SetBoardOutline` sets `PointCount` again after the segments, in the same modify, and
reads `AreaSize` back. `set_board_shape` gives it as `region.outline_area` (Altium's; it
was the asked shape's), and an area unlike the shape's (0.05 %) fails the call, naming
`reload_document(save=true)` as what heals it; it never saves. The tool description grew
by 68 characters.

Decided 2026-12-05 by the run, not the owner: with the refresh found, the tool still reads
`AreaSize` back and fails the call on a mismatch, because the scenario's mechanical-layer
case (300 mm² for 600) was not reproduced (a shape from a mechanical layer after two
reshapes read 599.76 on the old code too: Altium's figure wins over the plan's) and a case
not met must not report success; `outline_area` becomes Altium's, because a field of that
name echoing the asked area hid the fault.

Test before (`LiveBoardRegionTest`, `server/tests/test_live_project_setup.py`,
`BoardOutline.AreaSize` and `PointInPolygon` read by script after each call, not
invalidated first): `test_a_board_just_made` failed, `AssertionError: 1486.6303633418688 !=
1994.6349540849362 within 0.9973174770424681 delta (508.0045907430674 difference) :
Altium's BoardOutline.AreaSize in the session after set_board_shape`; `test_a_saved_board`
and `test_a_board_just_made_then_saved` failed, `649.999990799999 != 600 within 0.3 delta`;
`test_a_shape_from_a_mechanical_layer_after_a_reshape` passed (not reproduced, kept as a
guard). After: `test_live_project_setup.py` 14/14 in AD25, two of them new (a board just
made and never saved, three shapes in turn; a shape from a mechanical layer after two
reshapes), each region check now with the outline's area and points; the old script fails
`test_a_board_just_made` again. Offline 902/902, two new (`test_project_setup.py`).

Fixed in `bb636d5`, released in `build-20261205-170140` (Run 2026-12-01, group 2 again (2)).

Held 2026-12-05: build 0.8.0-20261205-170140, the scenario test's entry of 2026-12-05
(third), point 1: `Board.BoardOutline`'s `AreaSize` and `PointInPolygon` by script matched
the shape asked after every `set_board_shape` in the same session, on a saved board (five
reshapes, no save between) and a board just made (with a reshape after
`reload_document(save=true)`); the board's region followed, and `outline_area` equals
`AreaSize`. Point 2: `auto_place_silkscreen` after a reshape placed its labels inside the new
shape; the off-board place feared above did not happen.

### A114 - The rule tools set no net scope, and none deletes a rule or changes an existing rule's scope or priority - CLOSED 2026-12-05

Sorted out of the entries of 2026-12-01 ("a rule's scope tested", point 4) and 2026-12-02 ("a
board's nets named", point 6), build `0.7.0-20261115-172812`.
(a) `create_pcb_rule` takes no net scope: a clearance keepout around unplated mounting holes
(on no net) needs Any Net, and with Altium's default Different Nets Only it caught nothing.
Set by script (`Rule.NetScope := eNetScope_AnyNet`), saved, read back after a reopen.
(b) No tool deletes a rule or changes an existing one's scope or priority (`create_pcb_rule`
with `replace` remakes it): three rules removed and three scopes changed by script
(`RemovePCBObject`, `Scope1Expression`). `IPCB_Rule.Priority` set by script raised an exception
with an empty message; a later `Scope1Expression` change on another rule of the kind moved
that rule to priority 1 and the one `create_pcb_rule` had put at 1 to 2. Near A38.

Decided 2026-12-05 by the owner (Run 2026-12-01, group 8): a recipe in `docs/recipes.md`,
no tool and no argument (the token rule): the net scope, a rule deleted, a scope changed,
and the priority's exception and moves named. Closed as usage once written. R1 reads first
whether upstream's tools meet any of it.

Checked 2026-12-05 after the update (R1), code: not met. Upstream's `which_rule` reads which
rule Altium picks for an object or a pair, with its priority and scopes, so a scope or
priority change can be checked after it; no upstream tool deletes a rule, changes an existing
rule's scope or priority, or sets a net scope (`create_pcb_rule` takes none). The recipe
stands.

Closed 2026-12-05 as usage (Run 2026-12-01, group 8): the recipes are in `docs/recipes.md`,
under "A114 (a) - a rule's net scope, or its scope, changed" and "A114 (b) - a rule
deleted". They give the net scope (`Rule.NetScope := eNetScope_AnyNet`), a scope changed
(`Scope1Expression`) and a rule deleted (`RemovePCBObject`), and say that
`IPCB_Rule.Priority` set by script raises an exception with an empty message and that a
scope change can move a kind's priorities. No tool, no argument. Each script is marked
"Proved by: not run yet": BUILT in the commit that writes them, the scenario test runs
them (A100's paragraph of 2026-12-05 keeps that proof).

Decided 2026-12-05 by the run, not the owner: each A114 script ends with A38's step, each
rule of the kind given `SetState_Priority` of its own `Priority`, and prints the kind's
`name=priority;` list; the text says a new rule is better made by `create_pcb_rule`, which
does that step itself, because the batch DRC orders a kind's rules by that value and not by
`Priority`, so a script that adds, deletes or changes rules would leave the DRC's order as it
was, and the step changes no `Priority` read back (A38).

Checked 2026-12-06 by the run's check: point 8 (e), (f): build 0.8.0-20261206-133918,
findings 2026-12-06 (the entry of that build), each recipe run once as written on a copy.
(e) "A114 (a)" ran: a clearance rule's net scope read 0 before (an untouched copy) and 2
after; on a rule already Any Net, the modify with no value changed moved that rule from
priority 4 to 1 of its kind, as the recipe warns. Its text names `eNetScope_DifferentNets`
as another value: "Undeclared identifier" on AD25; Altium's names are
`eNetScope_DifferentNetsOnly` (0), `eNetScope_SameNetOnly` (1) and `eNetScope_AnyNet` (2):
the recipe's fix is A136 (e). (f) "A114 (b)" ran: a rule removed, the kind's other four at
priorities 1 to 4.

### A38 - A rule priority set by the tools is not what `run_drc` uses until the board is reopened - CLOSED 2026-12-05

`create_pcb_rule`'s `priority` and `create_pcb_rules_preset` order the rules by
adding at 1 and removing and adding again (A14); `get_pcb_rules`, the iterator's `Priority`
and `FindDominantRuleForObject` all give the order asked, but the batch DRC in the same
session checks by the order the rules were added, the last added winning: a via ring rule
put at 2 by the preset gave 14 violations where the rule at 1 dominates every via, 0 after a
save, close and reopen; a rule then made at the lowest priority gave 17 violations of it.
Reported success with a wrong result for any check run before a reopen. Local: find the
Altium call that refreshes the rule order (or what the rules editor does on OK), else the
tool saves, closes and reopens the board, or refuses `priority` other than 1 and says so;
a live test with a DRC after the move that fails today. Usage until then: save, close and
reopen the board after setting a priority or a preset, before `run_drc`. (2026-11-15,
second entry, 5.) For the next run.

Met again 2026-11-30 (findings 2026-11-30, "a four-layer board routed", point 3), build
`0.7.0-20261115-172812`, and the usage held: three class width rules made at priority 1, the
`All` width rule fallen to 4; `run_drc` gave 156 width violations of the `All` rule on 30
and 100 mil tracks, 0 after a save, close and reopen. Its stale designators are A92.

Cause (2026-12-05, probed on AD25 with sandbox scripts and the batch DRC): the batch DRC
orders a kind's rules by a value of its own: the lowest first, ties in the order added. It
does not use the `Priority` that the iterator, `get_pcb_rules` and
`FindDominantRuleForObject` read. `AddPCBObject` puts the rule it adds at priority 1 but
gives every rule it adds, or adds again, the same such value. So in the session the first
rule added wins, not the last as the entry had it. The preset's via rule at 1 lost to an
earlier rule at 2, and a re-added rule moves to the end. No re-add order can fix it:
removing a kind's rules and adding them back lowest first left the DRC on the rule at 2.
Adding them highest first made the DRC right but reversed every `Priority`.

`Rule.Priority := n` raises an exception. `IPCB_Rule.SetState_Priority(N)` exists: it sets
the DRC's value to N literally and changes no `Priority` read back. With two rules A then B
(B at 1): touching A alone gives B the win; touching both gives A the win, whatever the
order.

These do not refresh the DRC's order: a save without a close; `SendMessageToRobots` with
`PCBM_SystemInvalid` (13) and `PCBM_SystemValid` (14). These are undeclared on AD25:
Board.RebuildRules, SortRules, InvalidateRules, RulesChanged, UpdateRules, RefreshRules,
ClearRuleCache, InvalidateRuleCache, MoveRule, ResetRulePriorities, NormalizeRulePriorities,
SetState_RulePriority, InvalidateDRC, and PCBServer.RefreshRules.

On the Altium tested, the DRC dialog's violation limit is 30, so the run's "30" counts are
that limit.

Fix: after it adds or moves rules, `CreatePCBRule` gives every rule of the kind
`SetState_Priority(its own Priority)` (`RefreshRuleOrder` in `pcb_utils.pas`). That covers
`create_pcb_rule` and each rule of `create_pcb_rules_preset`. The kind's priorities are read
before and after. If one changed, the call fails and names both lists; the rule stays on the
board. No new tool, no new argument, no description change.

Decided 2026-12-05 by the run, not the owner: the plan's remove-and-add-again in priority
order was replaced by setting each rule of the kind to its own Priority, because the probe
showed that re-adding cannot make the DRC's order and Priority agree, while this makes both
agree with no reopen.

Decided 2026-12-05 by the run, not the owner: if that step changes a Priority, the call
fails and names both lists, the rule kept, because the result must not report success with
priorities that changed.

Test before:
`tests.test_live_create_pcb_rule.LiveRulePriorityDrcTest.test_drc_follows_the_priority_set`,
on a copy of one of Altium's example boards. It makes a 9 mil `IsVia` ring rule, then runs
`create_pcb_rules_preset("jlcpcb_2layer_1oz")`, which puts the 0.05 mm via rule at 1. Before
the fix it failed with `AssertionError: 30 != 0 : the via rule at priority 1 dominates every
via, A38_Strict at 2 none`.

Test after: it passes, with the via rule at 2 at 0, then a rule at the lowest priority at 0,
then a new rule at 1 taking every failing via. `test_live_create_pcb_rule` and
`test_live_pcb_rules` 5/5, `test_live_drc` 14/14, offline 905/905.

Fixed in `fde31b4`, released in `build-20261205-194401`.

Held 2026-12-05: build 0.8.0-20261205-194401, findings 2026-12-05 (fourth entry, the
scenario test of group 3's build), point 1: on a 2-layer board with 17 vias, a 5 mil `IsVia`
ring rule made at 1, then `create_pcb_rules_preset("jlcpcb_2layer_1oz")` put its via ring rule
at 1 and the 5 mil rule at 2: `run_drc` of the ring rules in the same session gave 0 (14 on
build `143551`). A 6 mil rule at the lowest priority: 0; a new 6 mil rule at 1: all 17 vias,
of that rule; moved to 3 with `replace`: 0. The ring rules' `Priority` read 1 to 5 in the
order asked, `FindDominantRuleForObject` the preset's rule for every via; 0 again after
`reload_document(save=true)`.

### A124 - `reload_document`'s refusal of a modified document does not name `save=true`, and a save's result does not say it saved - CLOSED 2026-12-05

Sorted out of the entry of 2026-12-05 (second), point 1, the scenario test of build
`0.8.0-20261205-162656`, small, beside A88's fix that held. `reload_document` with no
argument on a modified document is refused, rightly, but its message still says "Save it
first, or pass discard_changes=true", not naming the `save=true` the same tool now has; and
a successful `save=true` returns only the file's size and time, nothing saying the document
was saved.

Proposed: local; the refusal names `save=true` beside `discard_changes=true`, and a save's
result says it saved (one short field).

Decided 2026-12-05 by the run, not the owner: taken into group 3 of the run, test first
(offline where it can), because it is small and in the files of A88's fix.

Cause: the refusal is written in the bridge script (`ExecuteReloadDocument` in
`Altium_API.pas`) and was left as it was when A88 gave the tool `save`; and a save's result
was the reload's own, which carries nothing of the save before it.

Fix: the refusal reads "... has unsaved changes. Pass save=true to save it first, or
discard_changes=true to drop them."; after a save that wrote the file the result carries
`"saved": true`, on success and on a reload that failed after it; a reload without `save`
carries no such field. The tool description grew by 34 characters (its Returns: "saved
true after a save").

Decided 2026-12-05 by the run, not the owner: the refusal is changed in the bridge script,
where it is written, and tested offline by reading that script's text, because Altium was
in use by another session and rewording the bridge's message in Python would tie the
server to that script's text; a live test of it is added (`test_modified_refused_naming_save` in
`server/tests/test_live_reload_document.py`, and `saved` checked in `test_save_board`),
not run here: the scenario test is its proof.

Decided 2026-12-05 by the run, not the owner: `"saved": true` also on a reload that failed
after the save, because the file was written and a result without it would say less than
what happened.

Test before (`ReloadDocumentToolTest`, `server/tests/test_sandbox.py`, Altium faked):
`test_save_written_then_reloaded` failed, `AssertionError: None is not True : {'success':
True, 'path': ..., 'kind': 'PCB', 'file_size': 5, 'file_mtime': ...}`;
`test_saved_then_reload_failed_still_says_saved` failed, `None is not True : {'success':
False, 'error': 'ERROR: Closed it but could not open it again'}`;
`test_refusal_of_a_modified_document_names_save` failed, `'save=true' not found in "has
unsaved changes. Save it first, ' + 'or pass discard_changes=true to drop them.'"`;
`test_reload_without_save_does_not_say_saved` passed (a guard). After: the class 9/9, four
of them new; offline 905/905. The live tests were not run (Altium in use by another
session).

Fixed in `944ceb7`, released in `build-20261205-194401`.

Held 2026-12-05: build 0.8.0-20261205-194401, findings 2026-12-05 (fourth entry, the
scenario test of group 3's build), point 2: a modified board with no argument was refused
with "has unsaved changes. Pass save=true to save it first, or discard_changes=true to drop
them."; both arguments together still refused; `save=true` gave `"saved": true` with a new
size and time; a reload of the clean board and one with `discard_changes=true` carry no
`saved`.

### A113 - `create_pcb_rule` accepts a scope Altium cannot compile or that matches everything, and its differential-pair example matches no pair - CLOSED 2026-12-05

Sorted out of the entries of 2026-12-01 ("a mistaken ECO undone", point 3; "a rule's scope
tested", point 1) and 2026-12-02 ("a board's nets named", points 3 and 4), build `0.7.0-20261115-172812`.
(a) A rule made with a scope holding a keyword AD25 does not have (`InPad(...)`) was accepted
and saved; Altium said so a day later, at an ECO ("Undeclared identifier: InPad at Line:10,
Char:53. Continue execution?"). A scope holding `(HoleSize > 2mm)` raised the query compiler's
dialog each time the board loaded (A32 (f)).
(b) An unknown keyword sometimes raises nothing and matches every object: `InPad('X')`,
`PadName Like ...`, `Designator Like ...` and `IsFreePrimitive` each matched all 944 pads of a
board in one run (`Scope1Includes`), so such a rule applies to everything.
(c) The description gives `InDifferentialPairClass('All')` as the `differential_pair` scope;
on AD25 a rule made so matched no pair (`Scope1Includes` false on both pair objects and their
four nets), so its width and gap never apply. `InDifferentialPairClass('All Differential
Pairs')` matched them (the entry's wording leaves open whether a plain `All` did too).
Reported success each time.

Proposed by the entries: the description's example corrected, and the tool reading back how
many objects the scope matches, refusing or flagging a scope that matches everything or
nothing. Bears on A103 (d).

Decided 2026-12-05 by the owner (Run 2026-12-01, group 3): a warning, the rule kept. The
result gives how many objects the scope matches; a scope other than `All` that matches none
or every object gives a warning; a scope Altium cannot compile is refused and the rule
removed; the description's differential-pair example corrected to the form that matches on
AD25. A probe first, whether `Scope1Includes` compiles (A103 (d)).

Seen 2026-12-05 by R1 (A103 (d)), for group 3: upstream's `query_objects` asks the query
engine through a temporary disabled rule carrying the expression as its scope; on a copy of
an example board `InPad('X')` and `IsFreePrimitive` were refused with Altium's message, not
matched to every pad. Its way may serve the count and the refusal here.

Cause (2026-12-05, probed on AD25 with sandbox scripts and the tools on a copy of one of
Altium's example boards, one with a differential pair): `CreatePCBRule` sets the scope as
text and adds the rule, and that add raises nothing for a scope Altium cannot compile
(today's tool: `InPad('X')`, `IsFreePrimitive` and `InDifferentialPairClass('All')` each
success, no dialog, no word), so nothing compiled or counted the scope. The query compiler's
error comes when the engine is asked about the scope, as `query_objects`' temporary disabled
rule asks it, and then as Altium's script error dialog ("Undeclared identifier: InPad at
Line:2, Char:49. Continue execution?"; `(HoleSize > 2mm)`: ") expected"), not as an
exception a script can catch: `query_objects` reads it from the dialog in Python
(`pcb_query.watch_errors`), presses Continue on the first, stops the script on a second,
and `query_restore` takes the temporary rule off. `IPCB_Rule.Scope1Includes` compiles and
runs in a script on AD25 (on a rule of the example board). (c) holds: on the example board
`InDifferentialPairClass('All')` matches no object, `InDifferentialPairClass('All
Differential Pairs')` matches the pair, its nets and their pads and tracks (32 objects).

Fix: `create_pcb_rule` first sends `count_rule_scopes` (`CountRuleScopes` in
`pcb_utils.pas`, a bridge command, not a tool) through `_run_query`, as `query_objects` is
sent. Each scope (the second only for a two-scope kind) goes on a temporary disabled rule,
and the engine is asked about every object `query_objects` asks about, less rules and
violations (`All` counts as every one); the board's modified flag is put back. A scope
Altium cannot compile or evaluate fails the call before the rule is added: "No rule was
made: " and Altium's message; nothing is left on the board. The result carries
`scope_matches`, "n of total" (`{"scope1": ..., "scope2": ...}` for a two-scope kind); a
scope other than `All` that matches no object or every one gives `warning`, the rule kept.
The description's pair example is now `InDifferentialPairClass('All Differential Pairs')`,
and it says a scope Altium cannot compile is refused and what `scope_matches` holds: 147
characters more. `CreatePCBRule` and its `RefreshRuleOrder` (A38) are unchanged.

Decided 2026-12-05 by the run, not the owner: the scopes are compiled and counted before the
rule is added, in a call of their own, not after it in the same call, because Altium's
compile error is a dialog the server answers from Python: a syntax error's dialog, answered
so that the script ends cleanly, leaves the script nothing to read, so a check in the call
that adds the rule could not stop the add. Checked first, a refused rule never reaches the
board, and a rule that `replace` would have removed stays.

Decided 2026-12-05 by the run, not the owner: the count is over every object `query_objects`
asks the engine about, less rules and violations, not only the objects a rule of the type
applies to, because which objects each of the 19 kinds applies to is not in the API and a
wrong set would give false warnings. A scope that matches only objects its rule never
applies to is not warned of.

Decided 2026-12-05 by the run, not the owner: `create_pcb_rules_preset` does not count its
rules' scopes, because they are fixed in its data file and its result carries no
`scope_matches`: the count would cost a call per rule for nothing shown.

Test before: `tests.test_live_create_pcb_rule.LiveRuleScopeTest`, on a copy of the example
board: FAILED (failures=2, errors=1). `test_scope_altium_cannot_compile_is_refused`:
`AssertionError: True is not false : InPad('X'): {'success': True, ... 'descriptor': "Width
Constraint (Min=0.127mm) (Max=1.27mm) (Preferred=0.254mm) (InPad('X'))" ...}`;
`test_description_pair_example_matches_the_pair` and `test_scope_matches_counted` found no
`scope_matches` ("not in the form 'n of total': None", `KeyError: 'scope_matches'`).

Test after: the class 3/3. `InPad('X')` and `IsFreePrimitive` refused with Altium's
"Undeclared identifier: ..." and the board's rules unchanged; the description's example
matches the pair (Altium's `Scope1Includes` true on it), `InDifferentialPairClass('All')`
gives "0 of 1056" and the warning, `Scope1Includes` false, the rule kept; a clearance
`IsVia` to `All` gives scope1 "86 of 1056", every via of the board by a script's count, and
scope2 1056 of 1056 with no warning; `IsTrack Or (Not IsTrack)` gives 1056 of 1056 and the
warning. `test_live_create_pcb_rule` 8/8 (in parts) and `test_live_pcb_rules` 1/1: the A14
`test_priority`'s "no warning" for a rule on `InNet('VCC')` now checks the override warning
only, as the board has no VCC net and the new warning on it is true. Offline 908/908, three
of them new (`CreateRuleToolTest` in `test_fab_presets`, whose fake bridge now takes the
query watcher).

Fixed in `680da75`, released in `build-20261205-194401`.

Failed 2026-12-05: the scenario test of build 0.8.0-20261205-194401 (findings 2026-12-05,
fourth entry, points 3 and 4). Held the first time a scope was given in a session:
`InPad('X')`, `IsFreePrimitive` and `(HoleSize > 2mm)` refused with "No rule was made: " and
Altium's message, the board left unmodified; one net's scope "11 of 485" (= `query_objects`),
a misspelt net "0 of 485" with a warning, `(IsVia) Or (Not IsVia)` "485 of 485" with a
warning, a two-scope clearance counted per scope with the warning naming scope2; the
description's pair example matched 23 of 486 (= `query_objects`), `InDifferentialPairClass('All')`
0 with a warning. Failed on a second try: the same scope Altium cannot compile, given again
in the session, passes the count and the rule is made, `success` true. `InPad('Z')` twice on
a clean board: the first refused, the second "484 of 486", no warning; `InPad('X')` (also
through `replace=true`, which so replaced a good rule with the bad scope) and
`IsFreePrimitive` "483 of 485"; a second `(HoleSize > 2mm)` "0 of 485" with the "matches no
object" warning. `query_objects` with the same expression was refused each time, so it is
the count's path, not the expression. And once the `(HoleSize > 2mm)` rule (a syntax error)
was on the board, every later `create_pcb_rule` and `query_objects`, good scopes included,
failed with that rule's message (") expected at Line:4, Char:54") until the changes were
thrown away (`reload_document(discard_changes=true)`); a rule with an undeclared identifier
on the board did not do that. So (a) and (b) come back on a retry, the likely move of a user
or agent who sees the refusal. Taken again into the run as A113 again (2), before group 4.

Met 2026-12-05 (findings 2026-12-05, fourth entry, point 6): a `priority` out of range is
refused only after the scope count has run, one query call for nothing; the range is known
before.

Decided 2026-12-05 by the run, not the owner: taken with A113's second fix, because it is
the same call's order of checks and costs one query call for nothing.

Round 2 (2026-12-05, after the scenario test of `build-20261205-194401`, points 3, 4 and 6):
the fix held for a scope met the first time only. Cause, probed on a copy of an Altium
example board: Altium keeps each expression it compiles, per board, and raises its
compile-error dialog only the first time. The same text again (spaces added around it
included) raised nothing, and the engine then matched almost every object for an unknown
name (`InPad('Q')` "1054 of 1056") or none for a syntax error (`(HoleSize > 2mm)` "0 of
1056"). `(InPad('Q'))`, a new text, was refused again once. `query_objects` has the same
fault, which disagrees with the entry: on a fresh copy its first call was refused and its
second matched 1091 objects. A fresh copy of the board compiled afresh. The bad rule thereby
made then failed every later call (point 4). Fix: `QueryAddRule` (`pcb_utils.pas`), which
the count, `query_objects` and `which_rule` share, gives the temporary rule the expression
as `(<expr>) And ('mcpyymmddhhnnsszzz' = 'mcpyymmddhhnnsszzz')`, a text made from the time,
so Altium compiles it afresh each call. A good scope counts as before (`IsVia` 86). Point
6: `count_rule_scopes` now takes the rule's kind, name, replace and priority, and refuses a
priority out of range or a name already taken (without `replace`) before any scope is
counted, with `CreatePCBRule`'s own words (`RulePriorityError` and `RulesOfKindBesides`,
now shared with it). No tool description changed. Not handled: a board that already holds
a rule with a scope Altium cannot compile (made before this fix, or by hand) still fails
every count and query with that rule's message (A32 (f)).

Decided 2026-12-05 by the run, not the owner: the fresh text goes into `QueryAddRule`, not
only the count, because `query_objects` and `which_rule` pass a bad expression on its second
call the same way, and one place is the smaller change.

Decided 2026-12-05 by the run, not the owner: a name already taken is refused before the
count too, with the priority, because it is the same call's order of checks and needs no
extra call.

Test before: `tests.test_live_create_pcb_rule.LiveRuleScopeTest.test_scope_altium_cannot_compile_is_refused_every_time`
FAILED: `AssertionError: True is not false : InPad('Z'), attempt 2: {'success': True, ...
'scope_matches': '1054 of 1056'}`.

Test after: that test passes. `InPad('Z')`, `IsFreePrimitive` and `(HoleSize > 2mm)` each
refused twice in a row, and `InPad('Z')` a third time through `replace=true` over a good
rule; the board's rules, read by script, unchanged each time and the good rule kept.
`query_objects("InPad('Z')")` refused twice, and a good-scope rule then made.
`test_priority_and_name_refused_before_the_scope`: priority 99 with a bad scope gives
"priority 99 is out of range", not Altium's message, and a taken name gives "already
exists", the rules unchanged. `test_live_create_pcb_rule` 9/9, in three parts;
`test_live_pcb_rules` 1/1; offline 947/947, one new (`test_priority_out_of_range_refused_by_the_count_call`
in `test_fab_presets`).

Fixed in `1c1def6`, released in `build-20261205-201347`.

Held 2026-12-05: build 0.8.0-20261205-201347, findings 2026-12-05 (fifth entry, the
scenario test of group 3's build again (2)), points 1 and 2: on a clean board
`InPad('X')` three times in a row, `(HoleSize > 2mm)` and `IsFreePrimitive` twice each,
refused every time with "No rule was made: " and Altium's message, the board left
unmodified; `replace=true` over a good rule with a bad scope refused, the good rule kept; a
scope first met by `query_objects`, a bad scope2 and `InPad('Z')` later in the session
refused; `query_objects` and `which_rule` refused each time; no temporary rule left, and
good scopes counted as in build `194401`. A priority out of range and a name already taken
refused before the scope is looked at, the range counting the other rules less the one
replaced.

### A94 - The ratsnest stays at parts' old places after a move by script - CLOSED 2026-12-06

Sorted out of the entries of 2026-11-30 ("a board made smaller", point 2; "the owner's
reading of the stale ratsnest", point 1), build `0.7.0-20261115-172812`. 73 parts moved by
`run_altium_script` (`MoveToXY` between `PCBM_BeginModify` and `PCBM_EndModify`): the
ratsnest lines on screen stayed at many parts' old places, also after
`get_unrouted_connections`, `Net.Rebuild`, `ConnectivelyInValidate` on every net with
`ConnectivelyValidateNets`, and a full redraw. The owner: the lines stay broken until a part
is nudged by hand in the PCB editor, which brings that part's lines up to date.
`set_component_position` and `move_components` move the same way (`pcb_utils.pas`), so
likely the same; not checked through them. Closing and reopening not tried.

Proposed: local; find what an interactive move does that the script does not. A test: move a
part by the tool, then read the connection lines' end points against its pads. Not decided.

The cause, found 2026-12-05 by a probe on a copy of an example board (one net's track
deleted, its part moved by `move_components`, the connection object's ends read by script):
the move leaves the net's connection objects at the pads' old centres, and none of these
brought them to the pads: `Net.Rebuild` (it made them again at the old place, after
`Board.AnalyzeNet` had removed them too), `Board.ConnectivelyValidateNets`,
`Net.ConnectivelyInValidate` with it, `PCB:UpdateConnectivity` (`RebuildConnectivity`), a
`MoveByXY(0, 0)` nudge between modify notices. `Board.AnalyzeNet` removed the connection
(A3). `Board.CleanNet(Net)` moved it to the pads' new centres; run on every net of the
board, it changed no track, arc or via (counts and positions the same) and kept the three
open connections of a board with copper deleted. (`Board.ConnectivelyInValidate` does not
exist: "Undeclared identifier".) Close and reopen not needed, not tried. Asked before the
commit, as the GUI's "Clean Net" takes the net off copper that touches none of its pads:
checked live, `Board.CleanNet` does not. A via given the net by `modify_pcb_objects`
`new_net` and a track of the net, both touching nothing, kept the net after the part was
moved by `move_components`, and the ratsnest joined them.

Fixed 2026-12-05: `set_component_position`, `move_components` and `place_components` collect
the nets of each moved part's pads and run `Board.CleanNet` on each after `PostProcess`
(`AddComponentNets`, `CleanMovedNets` in `pcb_utils.pas`). No tool description changed (0
characters). A script that moves parts itself does the same: `Board.CleanNet(Net)` on each
net of the moved parts' pads, after its `PostProcess`.

Decided 2026-12-05 by the run, not the owner: `place_components` is fixed too, because it
moves parts by the same `MoveToXY` between modify notices and its result would otherwise
leave the same stale lines; the layout duplicator and the script recipe are left as they
are, as not named by the plan.

Test before: `tests.test_live_move_ratsnest` (new), 3 tests, FAILED (failures=3), e.g.
`test_move_components`: "the connection's ends are not at the pads' centres after the move
(pads now {'R14-1': (797, 594), 'DS1-2': (797, 943)}, before {'DS1-2': (797, 943), 'R14-1':
(797, 894)})", the connection still at (797, 894).

A fourth test, `test_free_copper_keeps_its_net` (the via and track above), failed on the
old scripts the same way ("a connection still ends at the old place": (797, 894)).

Test after: `tests.test_live_move_ratsnest` 4/4, the offline list of `tests.yml` 947/947.
No other live test calls the three tools. Read through the connection objects, not the
screen: the scenario test moves a part by each tool and looks at its lines.

Fixed in `c6374bd`, released in `build-20261205-234756`.

Held 2026-12-06: build 0.8.0-20261205-234756, findings 2026-12-05 (the scenario test of that
build), point 1: a connection opened and a 2-pad part moved by `move_components`, then by
`set_component_position` to another place turned 90: the board's connection objects, read by
script, ended at the pads' new centres, for the opened net and for a second net whose track
the move left behind; a via given the net by `place_vias`, touching nothing, kept its net
and the ratsnest joined it. `place_components` was not tried there.

### A89 - `route_connections` routes on layers it was not given - CLOSED 2026-12-06

Sorted out of the entry of 2026-11-30 ("a four-layer board routed", point 1), build
`0.7.0-20261115-172812`. `route_connections` with `layers: ["Top Layer"]`, `width_mils: 10`,
`dry_run: true`, 18 nets of a resistor array at a 0.5 mm QFN: `success: true`, 20 routed, 6
failed ("no path keeps the clearance"), and the routed ones used `Mid Layer 2` and `Bottom
Layer` tracks with 12 vias. Two vias stood 4 mil from the centre of an 0603 pad of the same
net, inside it; the tracks carried 0.5 to 2.5 mil stubs at each pad (a grid snap), which
`check_routing` would count as right angles. Not used; the nets were planned by hand.
Reported success with a wrong result.

Proposed: local; the layer limit kept, or the call refused when it cannot be; no via inside
a pad; no stub. Decided by the plan (Run 2026-12-01, group 4): only the layers given, a net
they cannot carry failing by name; no via inside a pad; a track ends at the pad's centre
with no stub.

The cause, found 2026-12-05: `route_connections` built its routing grid on every signal
layer under the area (the pads', tracks' and arcs' layers with the ones given), so the maze
router used them all and changed layer by via, whatever `layers` said. A via site had to be
clear of other nets only: a pad of the route's own net let a via sit on it. A route runs
between grid cell centres; the pad centre lies a fraction of a cell off, and the end was
joined to the grid's run as it stood, so `_exact_segments` added a 0.2 to 2.6 mil leg at the
pad to keep every segment at 0, 45 or 90 degrees.

Fixed 2026-12-05 (`server/router.py`, one line in `server/main.py`): the grid's track layers
are the layers given, its via grids every signal layer a through via passes (a new
`via_layers` of `router.Board`, internal). A via never touches a pad of any net (a pad grid,
the via's radius around each pad). Each end of a route is pinned to the pad centre: the run
from the end (or the next one) is moved sideways onto the centre and its corner with the next
run moved to where they meet, kept when both stay at least a grid step long, the corner is
exact in Altium's units, and the moved run keeps the clearance by the copper's exact shapes;
a leg of one run to a via takes its small step back onto the line under the via. The tool
description's `layers` line says "The only layers routes use" (5 characters more); the
result's shape is unchanged.

Decided 2026-12-05 by the run, not the owner: where moving the run onto the centre would
break the clearance, the grid's short step at the pad (inside the pad's copper) is kept,
because a stub inside a pad is no fault while a clearance error is, and failing the route for
it would lose a good path. Seen at one of the 34 pad ends of the two-layer live case (the
moved run would have come 11.39 mil from a new track, 11.87 needed), none on one layer. A via on a pad of any net is refused, not only of the route's own, at no clearance
beyond the copper (the via may not touch the pad), the smaller rule of the two; `fanout_pads`
keeps its via in the middle of a large pad (it does not use the router's via search).

Test before, on a copy of an example board with a 0.5 mm pitch PQ208, the copper of 16 of its
nets deleted: a probe's dry run with `layers: ["Top Layer"]` planned 23 Bottom Layer tracks
and 10 vias among 128 tracks, 38 segments under 2.5 mil, vias on through-hole pads. The new
`tests.test_live_route_layers`, 3 tests, on the old code FAILED (failures=3):
`test_dry_run_on_top_layer_only` and `test_routed_on_top_layer_only` ("Lists differ:
['Bottom Layer'] != []", the second read from the board by script), and
`test_two_layers_no_via_on_a_pad` (a via 11.09 mil into a through-hole pad of its net). Seven
new offline tests in `tests.test_router` (the router's ends on a synthetic grid, and
`route_connections` with its Altium reads faked: layers, a via on a pad, stubs) on the old
code: 18 tests, FAILED (failures=7).

Test after: `tests.test_live_route_layers` 3/3 (364 s); the offline list of `tests.yml`
954/954. No other live test calls `route_connections` or `fanout_pads`. On the probe's case,
Top Layer only: 40 tracks, all on Top Layer, no via, 0 segments under 2.5 mil, the nets it
could not route there failed by name.

Fixed in `47be2df`, released in `build-20261205-234756`.

Held 2026-12-06: build 0.8.0-20261205-234756, findings 2026-12-05 (the scenario test of that
build), point 2: `route_connections` with `layers: ["Top Layer"]` put every track on Top and
no via; with Bottom only (SMD pads) each connection failed by net; a net walled off on Top
failed by name, and on Top and Bottom was routed with 2 vias, neither on a pad; every route
ended at a pad centre, `check_routing` clean, DRC Un-Routed 0. A minor, not a fault: two
45-degree legs of 0.10 and 0.17 mil inside pads whose centres are out of line by about 0.1
mil.

### A93 - The silkscreen tools treat tented vias as open, and `create_pcb_rule` cannot tent - CLOSED 2026-12-06

Sorted out of the entry of 2026-11-30 ("silkscreen of a dense four-layer board", points 2
and 3), build `0.7.0-20261115-172812`. Vias closed by a `create_pcb_rule`
`solder_mask_expansion` rule (scope `IsVia`, `expansion_mils: -30`, dominant on each via by
`FindDominantRuleForObject`): `check_silkscreen`, `view_silkscreen`,
`get_designator_options` and `set_designator_positions` (its verify), with `refresh: true`,
still reported "over 1 open via" and "3.0 mil from via (needs 10.1)" and steered the options
around vias, though Altium's own Silk To Solder Mask rule (scope `IsPad`) does not check
vias and its DRC gave 0. Reported as problems that are not. The rule kind takes
`expansion_mils` only, not tented top and bottom; a negative expansion stood in (the via's
own tenting setters are ignored from a script, A100 (h)).

Proposed: local; each via's mask read from its dominant rule and tented vias left out; a
`tented` value on the rule. Not decided.

Decided 2026-12-01 in the plan, not the owner: the silk tools read each via's mask from its dominant rule and its own tenting; no `tented` value on `create_pcb_rule`, one line in its description that a negative expansion of at least the via's radius tents, because of the token rule and because the negative expansion held.

The cause, found 2026-12-05 on a copy of an example board: the four tools read vias from one
board export (`ExportSilkscreenData`, `pcb_utils.pas`), which added a via's
`SolderMaskExpansion` to its size only when positive. In rule mode
(`SolderMaskExpansionMode` 1, a placed via's default) a via reports its dominant rule's
expansion there (read live: 4 mil before, -30 after an `IsVia` rule at -30), so the negative
expansion was dropped and the opening went out at the via's full size. The via's own tenting
flags were read already (an example board's tented vias were left out).

Fixed 2026-12-05: the export takes the via's size plus twice its expansion, negative too,
and leaves the via out on a side where that is 0 or less or where it is tented; a smaller
opening goes out at its smaller size. In rule mode it also reads the dominant rule's
`IsTenting_Top` and `IsTenting_Bottom`. `silkscreen.py` drops a via opening of no size.
`create_pcb_rule`'s `solder_mask_expansion` line adds "a via's radius or more tents it" (62
characters).

Decided 2026-12-05 by the run, not the owner: the dominant rule's own tenting is read too, in
rule mode, because a rule tented in Altium's editor may not show in the via's flags and the
item asks for the rule's mask; it is not proven live, as a script's `IsTenting_Top` and
`Expansion` setters on the rule were ignored (the values read back unchanged), so no test
could tent a rule; reading it gave False on an untented rule.

Test before: `tests.test_live_silk_vias` (new; a 24 mil and an 80 mil via placed at two
designators' centres, an `IsVia` rule at -30 by `create_pcb_rule`, the vias' size and
expansion read by script), 5 tests, FAILED (failures=4): `check_silkscreen` "Lists differ:
['over 1 open via'] != []", `view_silkscreen` and `get_designator_options` "['overlaps
via']" (its options `blocked_by` "via"), `set_designator_positions`' verify "['over 1 open
via']", all on the closed via. A new offline test in `tests.test_silkscreen` (a via opening
of 0 and of -36 mil) failed on the old code ("['overlaps via'] is not false").

Test after: `tests.test_live_silk_vias` 5/5 (the 80 mil via, its 20 mil opening, still
reported by `check_silkscreen` and `get_designator_options`); the offline list of
`tests.yml` 955/955. No other live test calls the four tools.

Fixed in `73854dd`, released in `build-20261205-234756`.

Held 2026-12-06: build 0.8.0-20261205-234756, findings 2026-12-05 (the scenario test of that
build), point 3: with an `IsVia` solder mask rule at -30 mil made by `create_pcb_rule`,
`check_silkscreen`, `get_designator_options` and `view_silkscreen` left out the closed 24
mil via and kept the 80 mil one (its 20 mil opening), and `set_designator_positions` onto
the closed via verified `ok`.

### A96 - `run_drc` leaves its report folder when Altium holds the `.html`, and later puts it back as the user's - CLOSED 2026-12-06

Sorted out of the entries of 2026-11-23 ("placing about 270 parts", point 2) and 2026-11-30
("a four-layer board routed", point 4; "silkscreen of a dense four-layer board", point 7),
build `0.7.0-20261115-172812`, which has A5's fix (closed, `build-20261114-163431`). The
first call made the output folder ("Project Outputs for <project>") and answered `"deleted":
false`, `delete_error` "[WinError 32] The process cannot access the file ... Design Rule
Check - <board>.html" (Altium had the report open); folder and `.html` were left. A later
call reported `"deleted": true, "restored": true`: it put back the first call's leftover as
if it were an earlier report of the user's. Reported success each time; removed by hand.

Proposed by the entries: close the report document before deleting it, or retry, and say in
the result that the folder the call made is left. Not decided.

Met again 2026-12-01 (findings 2026-12-01, "a rule's scope tested", point 6), build `0.7.0-20261115-172812`: the folder and `.html`
left once (WinError 32), a later run `"restored": true`.

Met again 2026-12-05 (findings 2026-12-05, point 6), the scenario test of build
`0.8.0-20261205-114339`, a cause seen: `run_drc` deleted its report each time (`"deleted":
true`, folder as before), but Altium kept the report's `.html` open as a document:
`list_open_documents` gave one per board checked, kind `PICKATASK`, path `file:///…\Design
Rule Check - <board>.html`, after the file was gone. `Client.CloseDocument` by script closed
it. Closing it in `run_drc` may also settle the WinError 32 above.

Met again 2026-12-05 (findings 2026-12-05, second entry, point 4), the scenario test of build
`0.8.0-20261205-162656`, nothing new: after one `run_drc` on a board its report's `.html`
stayed open in Altium (`list_open_documents`, kind `PICKATASK`) when the file was gone;
closed by script. Still for group 4.

Met 2026-12-05 in group 3's live pass on `5465a99`, the run's own: `test_live_drc`'s
`LiveDrcProjectTest.test_an_existing_outputs_folder_and_report_stay` failed in the full pass
("the check did not leave the folder as found": the report's `.html` still in the outputs
folder, an extra `.PCBDwf`, the test's own `other.txt` gone) and passed run alone, so it
depends on what ran before. For group 4's subagent to reproduce first (see the note on it below).

Met again 2026-12-05 (findings 2026-12-05, fifth entry, point 7), build
`0.8.0-20261205-201347`: the DRC report's tab left open in Altium after `run_drc`.

Decided 2026-12-05 by the run, not the owner: with `keep_report` the report's document is left
open (only a report that is deleted gets its document closed), because the caller asked for
the report and its tab is the way to read it; the file is not held by it (read live: a kept
report's `.html` renamed and appended to while its document was open).

Decided 2026-12-05 by the run, not the owner: what a call left is marked in the server's
memory, not in a marker file, because a marker file would itself be a leftover in the
project's folder; a server restart forgets it, and the next call then treats what is there as
an earlier report, as before. A marked file counts only while its size and time are as left,
and a marked folder only while it holds nothing but marked files, so what the user changed or
put there is theirs again.

The cause, read live 2026-12-05 on a copy of an example project: the check's report opens in
Altium as a document of kind `PICKATASK`, named `file:///<path>.html`, which stays open after
the report's file is deleted (listed by `list_open_documents` and by a script over the server
modules' documents after every call, one per board). `Client.GetDocumentByPath` and the
server's `FindOpenDocument` compare plain paths and never find it. The WinError 32 itself did
not come back in these runs: the file could be deleted, renamed and appended to while the
document was open, so Altium holds the `.html` only for a moment after writing it (a load
effect), and the call that met it left the folder, which the next call took for an earlier
report of the user's and put back (`"restored": true`), reproduced with a handle holding the
page.

Fixed 2026-12-05: `run_drc`, once the report is read and when it is to be deleted, sends the
bridge's new command `close_report_document` (`Altium_API.pas`, listed beside
`reload_document` in `other_utils.pas`; no new tool): it closes, unsaved, every document
named `file:///` plus the report page's path, and nothing else (never a board or a sheet).
`drc.remove_report(report, snap, wait)` then tries again for up to `DELETE_WAIT` (6 s, off
the event loop) when the delete fails, and a report that stays is marked (`_left_files` by
size and time, `_left_folders`); `snapshot_reports` leaves marked files and folders out of
what it takes for the user's, so the next call clears them. The result says it in
`delete_error`: what this call wrote is left in the folder, and the next `run_drc` on this
board removes it, not as an earlier report. No tool description changed.

Test before: `tests.test_live_drc.LiveDrcProjectTest` (3 new tests, a copy of an example
project): `test_the_reports_document_is_closed_with_the_report` FAILED ("Altium still has
the report's document open after the call", the `file:///` name of the report's `.html`);
`test_a_report_held_for_a_moment_is_deleted_all_the_same` (the page held 2 s by the test)
FAILED (`deleted` False, WinError 32); `test_a_report_left_is_not_put_back_by_the_next_call`
(the page held through the first call) FAILED on the second call: "'restored' unexpectedly
found in {...}" (the first call: `deleted` False, WinError 32, folder left).

`test_an_existing_outputs_folder_and_report_stay`, the failure of group 3's full pass, was
not reproduced: it passed alone and in the whole module (14/14 in 177 s, before the change),
and no state it could depend on was found from a previous test's cleanup; the full pass's
symptom (the report's `.html` left in the outputs folder, an extra `.PCBDwf`) fits the held
page above, which a loaded Altium shows by its timing. Not settled by a test of its own: a
full live pass on the build tells.

Test after: `tests.test_live_drc` 17/17 (229 s), `tests.test_live_create_pcb_rule` 9/9
(`run_drc` is called there), offline `tests.test_drc` 35/35 (6 new, `HeldReportTest`), the
whole list of `tests.yml` 961/961. Altium holds no report document after them.

Fixed in `a52e01c`, released in `build-20261205-234756`.

Held 2026-12-06: build 0.8.0-20261205-234756, findings 2026-12-05 (the scenario test of that
build), point 4: `run_drc` twice, `"deleted": true` each and no `restored`, the project
folder as before and no report document left open; after `keep_report=true`, the next call
put the kept report back (`"restored": true`, right) and left no report document open.

### A123 - `set_designator_positions` with only `visible` turns a bottom designator's rotation back to 0 - CLOSED 2026-12-06

Seen once in A92's probe (Run 2026-12-01, group 2), on `ad25` after the update, on a copy
of Altium's WiFi example board: a bottom-side designator placed by
`set_designator_positions` with `rotation: 90` (and x, y on another part's pad), read back
by script at rotation 90; then the same tool with only `{"designator": ..., "visible":
false}` hid it, and its rotation read 0 by script after, its box turned with it. The
description says a placement with only `visible` keeps the current centre, and the default
"keeps a readable current rotation" (0 or 270 on the bottom), which is the likely cause: 90
is not readable there, so a hide re-rotates. Reported success. A top designator at 90 kept
its rotation through the same hide.

Proposed: local; a placement with only `visible` changes nothing but the visibility.

Decided 2026-12-05 by the run, not the owner: taken into group 4 of the run (silkscreen),
test first, because it is small and in the silk tool's files.

The cause, confirmed 2026-12-05: in Python. `silkscreen.resolve_placement` applied the
default rotation to every placement without one, the current rotation when readable on the
part's side (0/90 top, 0/270 bottom), else 0; a bottom designator at 90 hidden with only
`visible` was sent to Altium at 0, and at the box centre of the snapshot. The `.pas`
(`PlaceDesignatorsFromList`) already leaves the rotation and the place alone when their
fields are empty.

Fixed 2026-12-05: `silkscreen.only_visibility(spec)` is true when a placement gives
`visible` and none of x, y, side, gap, offset, rotation, height, stroke_width.
`resolve_placement` then keeps the current rotation as it is (the dry run's box stays where
it is), and `set_designator_positions` sends Altium the entry with only the designator and
the visibility, so Altium neither turns nor moves the text. The description's sentence now
reads "A placement with only visible changes nothing else; only rotation/height keeps the
current centre." (+17 characters). No `.pas` change.

Decided 2026-12-05 by the run, not the owner: a placement with the designator alone (no
`visible` either) keeps today's readable default, because the item names only `visible` and
it is the smaller change. The `.pas` still sets the name's autoposition to manual on such a
placement, as on every placement, because the text then stays where it is (the test reads
its place unchanged) and leaving it is the smaller change.

Test before: `tests.test_live_designator_visibility` (new; a copy of the WiFi example board,
its first visible bottom designator turned to 90 by the tool, then hidden and shown by the
tool with only `visible`, its rotation, visibility and box centre read by script), 1 test,
FAILED: "0.0 != 90 : a placement with only visible turned the bottom designator from 90 to
0". A new offline test, `test_silkscreen.ResolveTests.test_only_visible_keeps_rotation_and_place`
(a bottom part at 90), failed on the old code (no `only_visibility`).

Test after: `tests.test_live_designator_visibility` 1/1 (hidden and shown again, 90 kept,
the centre within 1 mil), `tests.test_live_silk_vias` 5/5 (calls
`set_designator_positions`), offline `tests.test_silkscreen` 31/31, the whole list of
`tests.yml` 962/962. The test closes its board unsaved.

Fixed in `b33d3c7`, released in `build-20261205-234756`.

Held 2026-12-06: build 0.8.0-20261205-234756, findings 2026-12-05 (the scenario test of that
build), point 5: a bottom designator at rotation 90, hidden and shown again with only
`visible`, kept rotation 90 and its centre.

### A126 - `create_pcb_rule`'s refusals do not say which scope failed or why, and name the server's own text position - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-05 (fifth, the scenario test of build
`0.8.0-20261205-201347`), points 3 to 6. The refusals of A113's fix are right; their words
are not.
(3) A size with a unit in a scope (`(HoleSize > 2mm)`) is refused by `create_pcb_rule` with
") expected", while `query_objects` takes the same text and converts it (to `(HoleSize >
78.740157)`): the refusal is right, as the rule would store the text as given, but the two
tools read one expression two ways and the refusal does not say why.
(4) A two-scope rule's refusal does not say which scope failed: a bad scope2 gives the same
message a bad scope1 would.
(5) The message's position (`Line:2, Char:50` for `InPad('X')` at the scope's first
character; `Char:55` for `(HoleSize > 2mm)`) is in the server's own query text, not the
scope given, so of no use to the caller.
(6) `priority=-1` is refused with "priority is a whole number: ...", which -1 is, and without
the "No rule was made: " the other refusals carry.

Decided 2026-12-05 by the run, not the owner: taken into group 4 of the run: a refusal names
the scope that failed (scope1 or scope2); the server's own `Line:n, Char:m` position is
dropped from Altium's message; a scope holding a size with a unit is refused saying a scope
takes a bare number in the board's unit (mil), the scope stored as given, not converted;
`priority=-1` refused with "No rule was made: " and a message saying the range, as the other
refusals. Because each keeps the result true with the smallest change and the scope count
is the run's own code (A113).

The cause, 2026-12-05: in Python. `count_rule_scopes` counts both scopes in one call, and
Altium's compile error comes as its script error dialog, read by `pcb_query.watch_errors`,
which says nothing of which scope the script was on; `_create_rule` passed the dialog's text
on whole, its position in the temporary rule's text (`QueryFreshExpression` wraps the scope)
included. A unit in a scope reached Altium, whose compiler stops at it. The priority check
took -1 with the non-integers.

Fixed 2026-12-05, in `server/main.py` alone (no `.pas` change): `_refused_scope` turns a
scope refusal into "Altium could not evaluate (or read) scope1|scope2 <scope>: <Altium's
message>", its `at Line:n, Char:m` dropped; the scope is the one the script's own message
names, the one not All of a two-scope rule, or, both other than All, found by counting scope1
alone again (only after a refusal; a call that passes costs nothing more). A name taken or a
priority out of range passes as it was. `_unit_in_scope` refuses, before the count, a scope
holding a size with a unit (`pcb_query.with_units`, quoted text left out): "scope2
(HoleSize > 2mm) holds a size with a unit (2mm), which a rule scope cannot take: a scope takes
a bare number, which Altium reads in its query engine's unit for the board. The scope is stored
as given, not converted, so write it in mil on this board: (HoleSize > 78.740157)", the unit
read by a `query_objects` call made only then (without one, it names `engine_unit`).
`priority=-1`: "No rule was made: priority -1 is out of range: 1 (the highest) to one more than
the kind's other rules, or 0 (or none) for 1"; a value or an empty name is refused with "No
rule was made: " too. The tool's description is unchanged.

Decided 2026-12-05 by the run, not the owner: the refusal names the unit the query engine
reads on that board (`engine_unit`), not mil as the decision above wrote, because `pcb_query`
and the script's `QueryUnit` find the engine reading bare numbers in mm on some boards and in
mil on others, so a fixed "mil" could be false; the code wins over the plan's figure.

Decided 2026-12-05 by the run, not the owner: the failing scope of a two-scope rule is found
by counting scope1 alone after a refusal, not by counting each scope in a call of its own,
because Altium's dialog does not say which scope it was about, and so a rule that passes
costs no extra call and the `.pas` stays as it is.

Decided 2026-12-05 by the run, not the owner: "No rule was made: " leads every refusal made
before Altium is asked (a value, an empty name, a priority), not only the priority's, because
point 6 asks the refusals to read alike and it is one prefix.

Test before: offline `tests.test_fab_presets.RuleRefusalTest` (new, 8 tests; the bridge and
Altium's dialogs faked through the real `_run_query`): FAILED (failures=6, errors=1), e.g.
"No rule was made: Altium could not evaluate the expression: Undeclared identifier: InPad at
Line:2, Char:49." where "...evaluate scope2 InPad('X'): Undeclared identifier: InPad." was
expected, "priority is a whole number: ..." for -1, and the unit's case sent on to the count.
Live `tests.test_live_create_pcb_rule.LiveRuleScopeTest.test_refusal_names_the_scope` (new,
a copy of the WiFi example board; a clearance rule with a bad scope2, a bad scope1, a syntax
error in scope2 and `(HoleSize > 0.1mm)` in scope2, the board's rules read by script after
each; then the scope the refusal says to write made into a rule and read back): FAILED,
`"scope2 InPad('Y')" not found in 'No rule was made: Altium could not evaluate the expression:
Undeclared identifier: InPad at Line:2, Char:50.'`.

Test after: `RuleRefusalTest` 8/8, `tests.test_fab_presets` and `tests.test_pcb_query` 57/57,
the whole list of `tests.yml` 970/970; live `LiveRuleScopeTest` 6/6 (the new test, A113's
five), the board copy closed unsaved, nothing left on it by a refusal, the written scope
stored as given and matching the vias. Not run after the change: `LiveCreatePcbRuleTest` (3)
and `LiveRulePriorityDrcTest` (1), refused by the server's memory guard (Altium at 3.7 GB);
the group's pass after the restart runs them.

Fixed in `fe9d4a5`, released in `build-20261205-234756`.

Failed 2026-12-06: the scenario test of build 0.8.0-20261205-234756 (findings 2026-12-05,
sixth entry, point 6) held for one bad scope and not for two. Right: a bad scope2 named
("Altium could not evaluate scope2 InPad('X'): Undeclared identifier: InPad."), a bad scope1
likewise, a syntax error in scope2, a unit in a scope (the text to write given, and that
text then made a rule), `priority=-1` with "No rule was made: " and the range. Wrong: a
clearance with both scopes bad (`InPad('X')` and `InPad('Y')`, or a syntax error in each)
returned "No rule was made: Not run: 'count_rule_scopes' would wait behind a message Altium
is showing that waits for an answer: 'X2' (#32770, buttons: OK, Cancel): Undeclared
identifier: InPad at Line:2, Char:50. Continue execution?. Answer it with
answer_altium_message ..." (the syntax case ") expected at Line:2, Char:103"), and left that
script error box open in Altium, with an "Information" box "There is another instance of
running, but it is busy at the moment" (OK): every later call was refused until both were
answered (`answer_altium_message` Cancel, then OK). Three times, once among parallel calls
and twice alone. No rule was made and no temporary rule was left (rules read by script).
Reported `success` false, but with a message about a box the server itself left, and the
server's own text position the fix meant to drop. The entry's reading of the cause: the
recount of scope1 alone starts while the first count's second error box, cancelled by a
posted message, is still up. Taken again into the run as A126 again (2), before group 5.

Met 2026-12-06 (findings 2026-12-05, sixth entry, point 7), build `0.8.0-20261205-234756`:
`query_objects`' refusal still gives the server's own position ("Undeclared identifier:
InPad at Line:2, Char:50"), as A126 changed `create_pcb_rule` only.

Decided 2026-12-06 by the run, not the owner: taken into A126 again (2), because it is the
same slip in the same refusal path and the run's own A126 left it.

Again (2), 2026-12-06, from the scenario test of build `0.8.0-20261205-234756` (points 6
and 7): a clearance with both scopes bad (`InPad('X')`/`InPad('Y')`, or a syntax error in
both) was refused with "Not run: 'count_rule_scopes' would wait behind a message ..." and
left Altium's script error box and an "Information" box ("There is another instance of
running, but it is busy") open; every later call was refused until both were answered.
`query_objects`' refusal still gave the server's own `Line:n, Char:m`.

The cause, 2026-12-06, read from Altium's windows by a probe every 50 ms: Cancel on the
script error box ("Continue execution?") ends only the expression being evaluated, and
the script goes on. With scope1 bad, the second box was cancelled (abort set), the count
went on to compile scope2 and raised a third box 0.7 s later. `_execute_watched` had
cancelled the watcher at the abort, so nobody answered that box. The `-REditScript:Stop`
then sent met it, and the launcher's "another instance ... busy" box joined it. Both
blocked `query_restore` and the recount of scope1. With one bad scope no box comes after
the cancel, which is why those cases held. Point 7: `_run_query` passed Altium's
message on with its position in `QueryFreshExpression`'s text; only `_refused_scope`
dropped it.

Fixed 2026-12-06, in `server/main.py` alone (no `.pas` change): when the watcher gives up
on a query (`_execute_watched`), it keeps running. Each later script error box is
cancelled as before, and the script gets `ABORT_GRACE` (3 s) to end by itself. A script
that ends is not stopped; one that does not is stopped as before, with the locks held.
Either way the call is "aborted", so `query_restore` follows. `_run_query` drops
`at Line:n, Char:m` from every message it gives (`query_objects`, `which_rule`, the
scope count). The both-bad refusal names scope1, found by the recount as before. Tool
descriptions unchanged.

Test before: live
`tests.test_live_create_pcb_rule.LiveRuleScopeTest.test_both_scopes_bad_refused_leaving_no_box`
(new: on a copy of an Altium example board, both-bad `InPad('X')`/`InPad('Y')`, then
`InNet('A'`/`InNet('B'`. Altium's message boxes are read from its windows
(`altium_messages.find`) after each refusal. A good rule follows each, the board's
rules are read by script, then `query_objects("InPad('Q')")`'s refusal; any box left is
answered in cleanup): FAILED, `["'Information' (TMessageForm, buttons: OK)", "'X2'
(#32770, buttons: OK, Cancel): Undeclared identifier: InPad at Line:2, Char:50. Continue
execution?"] != []`.

Test after: the new live test passes. Both cases are refused with "No rule was made:
Altium could not evaluate scope1 InPad('X'): Undeclared identifier: InPad." (the syntax
case: "... scope1 InNet('A': ) expected."). No box is left, the next good rule is made,
and `query_objects` gives no position. Each refusal took 3.5 to 4.3 s, and no Stop was
sent. The live module `tests.test_live_create_pcb_rule` passes 11/11 (A126, A113, A38,
A14), no box left after it. Offline `tests.test_pcb_query` and `tests.test_fab_presets`
pass 59/59 (new: `WatchedCommandTest.test_watcher_answers_after_abort_until_the_script_ends`,
`RunQueryTest.test_refusal_without_the_servers_text_position`), and the whole list of
`tests.yml` 980/980. Altium differs from the plan's figures: a syntax error in both
scopes also raises two boxes per scope, so it is refused as "could not evaluate", and its
position was Char:101, not 103.

Fixed in `ac50e63`, released in `build-20261206-022148`.

Decided 2026-12-06 by the run, not the owner: the both-bad refusal names scope1 alone,
because the recount proves only scope1 bad; after the cancel, scope2's box carries the
same text, so the code cannot honestly say scope2 failed too.

Decided 2026-12-06 by the run, not the owner: the position is dropped in `_run_query`,
so for `which_rule` and the scope count too, not in `query_objects` alone, because it is
the same server-text position in every caller and one place is the smaller change.

Held 2026-12-06: build 0.8.0-20261206-022148, findings 2026-12-06 (the scenario test of that
build), point 1: both scopes bad, undeclared or a syntax error, either way round, refused
naming scope1 without the server's `Line:n, Char:m` and with no box left in Altium; one bad
scope still named right, a good rule made after, and `query_objects` refused without the
position.

### A90 - `get_screenshot` of a sheet returns another document than the one it names - CLOSED 2026-12-06

Sorted out of the entries of 2026-11-25, point 2, and 2026-11-25 (third), point 5, build
`0.7.0-20261115-172812`, older than A60 (a)'s fix (`build-20261123-140004`), which does not
bring a sheet to the front. `get_screenshot(view_type='sch')` returned the schematic library
editor (once) or another project's sheet (once), twice each, while the result said
`captured_kind` `SCH`, `captured_document` the sheet asked for, `foreground_confirmed` true.
Before each, a script had shown the sheet (`WorkspaceManager:OpenObject`, or
`Client.ShowDocument` and `Sch:Zoom` `Action=Document`), and
`Client.CurrentView.OwnerDocument.FileName` named it, yet in one case the sheet had no tab
in Altium's window. Reported success with a picture of another document; the sheets were
checked by `check_schematic` instead.

Proposed: local; the capture reads the document from the window it copied and refuses, or
shows the sheet visibly, when they differ. Not decided; whether the new build still does it
not known.

Met again 2026-12-02, with a difference (findings 2026-12-02, "parts added to two existing sheets", point
2), build `0.7.0-20261115-172812`: with the documents split over two editor windows, `get_screenshot(view_type='sch')`
captured the other window's sheet twice after a script had shown the one wanted, and
`captured_document` named the sheet it did capture: honest, and still no picture of the sheet
wanted. Its cause is A120's.

Checked 2026-12-05 after the update (R1): upstream's `get_screenshot(target="document:<name>")`
meets the ask for a named document. On a copy of Altium's SpiritLevel-SL1 example, with one
sheet shown by script in front, a capture of another sheet by name brought it to the front,
picked the editing area whose window title is that name (`window_title`,
`active_document_view`), captured it (the picture shows that sheet), and put the first sheet
back in front (`restored_document`; `Client.CurrentView` read by script after). A name with no
visible editing area in the main window is refused, naming the visible ones (code), so a sheet
in a second editor window (A120) is refused, not mistaken. Not met: the old form
`view_type='sch'`, the one the entries used, still takes `captured_document` from Altium's
focused document, not from the window copied. A90 is narrowed to that form.

Cause: the old form copies Altium's main window, the largest of its editor
windows, and took `captured_document` from `Client.CurrentView`. With a sheet
shown in a second, smaller editor window (`Client:NewDocumentForm`), Altium
focused that sheet while the copy was of the main window, which showed
another: `success` true, `captured_kind` SCH, the focused sheet named, the
picture of the other one. A library editor in front did not do it here; the
second window did (A120's split).

Fix: after the copy, the main window's visible editing areas are read (as the
`target="document:<name>"` path does, by their window titles); when none is
the focused document the capture is refused, naming the focused document and
the ones the window shows, and pointing to `target="document:<name>"`
(`screenshot_target.view_type_refusal`, called in `_view_type_screenshot`).
No new key, no description change.

Decided 2026-12-06 by the run, not the owner: the old form refuses, naming
both documents, when the main window it copies does not show the document
Altium has focused, rather than naming the copied one, because under
view_type 'sch' the copied view can be a library editor, and the refusal is
one check with no new key in the result.

Test before: `test_live_screenshot_view_document` (two copies of an Altium
example's sheets, the second in a smaller second editor window; the copied
window told by the image's size, its document by that window's title, the
focus by script) failed: "'SecondWin.SchDoc' != 'MainWin.SchDoc' : the
2400x1290 picture is of the editor window showing MainWin.SchDoc, the result
names SecondWin.SchDoc". After: 1/1, refused naming both;
`test_screenshot_target` 30/30; offline 981/981; `test_live_unrouted` 4/4;
`test_live_screenshot_fit` 0/2 as before (A84), past its `captured_document`
check. Fixed in `17c2f68`, released in `build-20261206-041220`.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 1: a sheet focused in Altium's second editor window and another shown in the
main window, `get_screenshot(view_type="sch")` refused naming both and pointing to
`target="document:<name>"`; with the main window's sheet focused, the same call captured it
and named it. The focus the refusal leaves moved (point 2) is A129.

### A91 - `run_output_jobs` runs outputs that `get_outjob_settings` reads as unconnected - CLOSED 2026-12-06

Sorted out of the entries of 2026-11-25 ("BOM export", point 2) and 2026-11-30 ("fabrication
outputs (Gerber", point 2), build `0.7.0-20261115-172812`. An OutJob edited on disk to drop
outputs: with only their `OutputEnabledN_OutputMedium1` lines removed, `get_outjob_settings`
read them with `connected_containers` `[]`, yet the next `run_output_jobs`
(`outjob_reloaded` false, the file not yet open in Altium before `add_project_document`)
wrote them anyway: the Gerbers, drill files and pick and place into the BOM's folder, and in
the other session a BOM. With the outputs removed whole, or `OutputEnabledN=0` set as well,
the run (`outjob_reloaded` true) wrote only what was asked. Which change mattered, the
enable flag or the reload, is not separated. Reported success with outputs the file did not
ask for; the result lists containers only (`output_verified: false` for GeneratedFiles).

Usage until looked at: after editing an OutJob on disk, check the output folder's files, not
the result.

Proposed: local; probe which, and make `get_outjob_settings`' "connected" the rule Altium
applies. Not decided.

Checked 2026-12-05 after the update (R1), code: upstream's `edit_outjob` disconnects an output
by setting `OutputEnabledN_OutputMediumM` to 0 (the line kept), removes one whole with
`remove_output`, and closes and reopens an OutJob open in Altium, so an edit made through it
does not meet this fault. Not met: `outjob_parser.py` and `run_output_jobs` are unchanged by
the merge, so a hand edit that removes only the medium line is still read unconnected and may
still run. Group 5's probe stands.

Probed 2026-12-06 (Run 2026-12-01, group 5), on a copy of Altium's SpiritLevel-SL1 example
with an OutJob from `write_outjob`'s JLCPCB preset (Gerber, NC Drill, BOM and pick and place
in one generated-files container), the Gerber output's lines edited by hand, the output
folder's files read after each run:
- medium line removed, `OutputEnabledN=1`: the Gerbers written, the OutJob opened fresh
  (`outjob_reloaded` false) and reloaded (open in Altium before the edit, `outjob_reloaded`
  true) alike;
- medium line removed, `OutputEnabledN=0`: not written, either way;
- medium line `1` with `OutputEnabledN=0`: written; line `0` with `OutputEnabledN=1`: not;
- the same in a second container (medium 2): line removed, flag 1 written, flag 0 not; line
  `0` not.

Cause: the enable flag, not the reload. Altium reads an output's place in a container from
`OutputEnabledN_OutputMediumM`, and from `OutputEnabledN` when the file has no such line; the
flag counts only then. `get_outjob_settings` read a missing line as 0. The reload was there
already: `run_output_jobs` closes and opens again an OutJob Altium holds with no unsaved
change, and the reloaded run followed the edited file (flag 0: no Gerbers, where Altium had
held it with the line 1). Upstream's `edit_outjob` had the same rule, so R1's line above holds
only where the line is there: its summary read such an output unconnected, and `set_output`
`containers {name: false}` on it changed nothing, Altium still running it. `write_outjob`'s
connect would have written a place for an output already in.

Fix: one rule, `outjob_parser.in_container`, read by `get_outjob_settings`
(`connected_containers`), by `edit_outjob`'s summary and its taking an output out (a line
`OutputEnabledN_OutputMediumM=0` written where there was none), and by `write_outjob`'s
connect. `get_outjob_settings`' note on "enabled" now gives the rule (+37 characters).
`run_output_jobs` unchanged. Probed on generated-files containers; the rule is read for
every container type.

Decided 2026-12-06 by the run, not the owner: the rule applied in `edit_outjob` and
`write_outjob` too, not only in `get_outjob_settings`, because both met the same fault and one
shared rule keeps their results true; an output in a container by its flag alone is left so
when asked in (no place written), the smaller change.

Test before: `test_live_outjob_connected` (new; the hand-edited OutJob closed in Altium and
run, the output folder's files against what `get_outjob_settings` reads connected) failed 2 of
4: "Items in the second set but not the first: 'Gerber' : get_outjob_settings reads connected
what the run wrote", and "'Gerber' unexpectedly found in {'Gerber', 'BOM_PartType', 'NC
Drill', 'Pick Place'} : edit_outjob took the Gerber output out of the container". After: 4/4;
`test_live_outjob_writer` 1/1; offline 985/985 (4 new). Fixed in `4eba811`, released in
build `build-20261206-041220`.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 3: an OutJob from `write_outjob`'s JLCPCB preset, the Gerber's medium line
removed by hand: with `OutputEnabled1=1` read connected and run, with `0` neither;
`edit_outjob` taking it out of its container and putting it back changed the file, the
summary and the run alike, tool and output folder agreeing in all four.

### A127 - `create_footprints_batch` stops Altium behind a dialog for two minutes on a `MODEL3D` line without x|y - CLOSED 2026-12-06

Met 2026-12-06 in group 5's live pass of Run 2026-12-01 (the run's own):
`test_live_footprint_body_placement` (written for A64 (c) and A63 (c), never run before)
errored in `setUpClass`: "the footprint was not made: create_footprints_batch: No response
from Altium after 127 s ... command started but did not finish", and before the timeout
Altium showed an Error dialog "EConvertError: '' is not a valid floating point value". It
failed alone too. The test's `MODEL3D` line gives fields 3 to 6 (rotations, z offset) and
not x|y, which the description marks optional (`[|<x>|<y>[|<embed 1/0>]]`).

Cause: `CreateFootprintsBatch` (`server/AltiumScript/pcb_utils.pas`) read fields 7 and 8
with `SafeStrToFloat` (`json_utils.pas`), a bare `StrToFloat` after the decimal separator,
and `StrToFloat('')` raises EConvertError, which Altium shows as a dialog that stops the
script although the line is inside `try`/`except`. A second fault on the same path, met
when this fix was first run on an Altium just restarted: `PCBServer` is nil until a PCB
document is opened (probed: `PCBServer = nil` true), and the batch called
`PCBServer.PreProcess` before its `FPLIB` line opened the library, so Altium showed
"Undeclared identifier: PreProcess" and the call waited out its two minutes the same way.

Fix: `OptionalStrToFloat(S, Default)` beside `SafeStrToFloat` in `json_utils.pas`, empty
giving the default; x|y read through it with 0, the body at the footprint origin, for
`FOOTPRINT` and `EDITFOOTPRINT` alike (the description calls them the offset from the
footprint origin, and a new body starts there). Before `PreProcess`, a nil `PCBServer` with
a first line `FPLIB` of a file that exists opens that library; still nil, the call ends
"ERROR: No PCB library document is open - nothing was created". The other optional fields
were checked: the embed field is compared as text, a pad's corner, mode, paste and mask
fields and a text's justification are tested for empty before use; a `MODEL3D`'s fields 3
to 6 and a non-simple pad's mid and bottom sizes are required by the description and still
reach `StrToFloat` when left empty. No new tool or argument; the description unchanged.

Decided 2026-12-06 by the run, not the owner: taken into group 5, test first, because it is
small, in the group's files, and A64 (c)'s live test needs it.
Decided 2026-12-06 by the run, not the owner: a new `OptionalStrToFloat` for the optional
fields, not `SafeStrToFloat` itself taking '' as 0, because its other callers' values are
required (a pad's, track's, arc's, fill's, via's and text's coordinates and sizes, a
region's vertex pair, the x, y, rotation and clearance a request gives in `Altium_API.pas`)
and an empty one read as 0 would make a wrong object and report success; the nil
`PCBServer` fixed here too, because it stopped the same test the same way and the `FPLIB`
line the description allows names the library to open.
Decided 2026-12-06 by the run, not the owner: the test's layer changed from "Mechanical 13"
to "Mechanical Layer 13", Altium's name (`Layer2String`, and what `get_footprint_primitives`
gives), not the server, because the test's name was wrong. Met on the way, not fixed: a
`MODEL3D` layer `String2Layer` does not know (as "Mechanical 13") puts the body on no layer
(read by script: `Layer` 0), counted in `models_added` with no problem, and the body is gone
from the footprint at the next switch and from the saved file, the call reporting success.
Taken as A128.

Test before: the live pass's run above (`setUpClass` error, 0 tests ran, 127 s). After the
field fix, on Altium just restarted: the same error after 125 s, the dialog "Undeclared
identifier: PreProc..." (answered OK by the server, its script stopped). After both fixes:
the footprint made, 1 of 3 (the text's test passed; both body tests found no body, in the
saved file and in `bodies_3d`: the layer above). After the test's layer: 3/3, the body test
also reading `model_x`, `model_y` 0, 0; `test_live_footprint_body_placement`,
`test_live_build_footprint` and `test_live_library_reads` 15/15; offline 985/985. Fixed in `ba7a91c`, released in
`build-20261206-041220`.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 4: a `MODEL3D` line with no x|y in a new library returned at once, no dialog,
the body at 0, 0 in the result and the saved file; x|y given placed as given. Only the path
with a board open was met there; the path with no PCB server yet was proved by its own live
test on a freshly started Altium (above).

### A128 - `create_footprints_batch` counts a line whose layer name Altium does not know as made, and Altium drops it - CLOSED 2026-12-06

Met 2026-12-06 by A127's fix in group 5 of Run 2026-12-01 (its "Met on the way"): a
`MODEL3D` line with the layer "Mechanical 13" (Altium's name is "Mechanical Layer 13") made
a body on no layer, counted in `models_added` with no problem, and the body was gone from
the saved file. Reported success with a wrong result.

Cause: `CreateFootprintsBatch` (`server/AltiumScript/pcb_utils.pas`) set every line's layer
with `String2Layer` unchecked, and `String2Layer` gives 0, no layer, for a name it does not
know. Every line kind with a layer shares it: `PAD`, `TRACK`, `ARC`, `FILL`, `VIA` (two
layers), `REGION`, `TEXT` and `MODEL3D`. Found by the test below: a pad, track, arc, fill,
region, text or body on layer 0 is dropped by Altium, and a via with an unknown high layer
was kept with the Bottom Layer instead, all with no problem. Probed by script, what
`String2Layer` takes: Altium's names in any case ("mechanical layer 13", "Mechanical Layer
17", "Top Overlay", "Multi Layer", "Mid Layer 1"); not "Mechanical 13", "M13", "Mech13",
"Mechanical13", "TopOverlay", "MultiLayer", "Top Assembly", "" or "No Layer". Altium has no
short form it takes.

Fix: `BatchLayerUnknown` beside `CreateFootprintsBatch`: a line whose layer name (a via's
two) `String2Layer` does not know is refused before anything is made for it, and named in
`problems`: `<footprint>: line <n>: <KIND>: unknown layer name "<name>" (Altium's names, as
get_footprint_primitives gives them, e.g. "Mechanical Layer 13") - nothing made for this
line`; not counted in `models_added`. The other lines are made as before. Under
`EDITFOOTPRINT` only `MODEL3D` is checked, the other records being ignored there as before.
`create_footprints_batch`'s description names the problem: +61 characters. No new tool or
argument.

Decided 2026-12-06 by the run, not the owner: a new item taken into group 5, test first,
because it reports success with a wrong result, is small and in the group's files.
Decided 2026-12-06 by the run, not the owner: no name guessing ("Mechanical 13" refused,
not read as "Mechanical Layer 13"), only Altium's own names as `String2Layer` takes them,
because the batch's layer fields are the names `get_footprint_primitives` gives, and the
scripts have no shared resolver for every layer kind (`ResolveBoardLayer` knows copper
layers only; `BoardShapeLayer`'s "Mechanical N" is `board_layer_shapes`' own, mechanical
layers 1 to 16 only); every line kind with a layer checked, because they share the same
unchecked call.

Test before: new `test_live_footprint_layer_names` (a footprint with good and bad lines
of each kind, saved; the footprint read by script, the bodies from the saved file): 3 of 4
failed, "AssertionError: 3 != 1" for `models_added` against the saved file's one body, no
problem for any of the 9 bad lines ("0 != 9"), and the via kept on a layer it was not
given. After: 4/4; `test_live_footprint_body_placement`, `test_live_build_footprint` and
`test_live_library_reads` 15/15; offline 985/985. Fixed in `9a2d8b6`, released in `build-20261206-041220`.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 5: one footprint with a good and a bad line of every kind: the eight bad lines
named in `problems`, nothing made for them, `models_added` 1, the footprint and the saved
file holding exactly the good lines. Its point 8 (a `VIA` record the batch takes, not in the
description) is taken into A130.

### A48 - The project compile reads stale sheets after a script's edit - CLOSED 2026-12-06

Three sessions read in the compile what the saved sheets no longer held, each reported
success, build `0.7.0-20261115-172812`:
(a) 2026-11-18 (second), point 6: sheets set to A3 by script (`SheetStyle`, `SheetSizeX/Y`
15500 x 11100, saved, drawn A3), then `get_erc_violations` gave 852 "Object not completely
within sheet boundaries", all past A4's bounds, twice. In a new Altium session on the same
saved sheets none came back (2026-11-19 (first), point 1).
(b) 2026-11-19 (third), point 3: footprints set on five placed parts by script;
`get_project_components` and a script's `DM_Compile` gave them an empty `footprint`, even
after the sheet was saved, closed and reopened; only one more script edit with
`SetModified(True)` made the compile give all five. A script that leaves `Modified` false
also lets Save All skip the sheet. With `SaveDoc` right after the script it did not recur
(2026-11-19 (seventh), point 1).
(c) 2026-11-19 (fourteenth), point 4: harness objects placed by script gave 2 fatal "Missing
Harness Type on Signal Harness", "Unconnected line", one "Multiple Harness Types on harness"
and 16 "Invalid Connection to a Harness Connector", unchanged after `LineWidth` was set and
saved; the project closed by script and reopened by `get_erc_violations(project_path)`: 0
fatal, the netlist right. Which of the two changes was needed is not separated.
Usage until fixed: after a script edits a sheet, mark it modified and save it; before
trusting a compile, close and reopen the project.

Proposed: local; a `reload` option on `get_erc_violations` and `get_project_components` (the
project's sheets closed and reopened first), and a probe for the call that refreshes the
compile. Not decided.

Decided 2026-11-22 in the plan (the owner's token rule): no new argument; a probe first for a
call that brings the compile up to date short of closing the project; found, made inside
both tools before they compile.

Cause: Altium's project compile keeps its own model of each sheet and updates it only from
the change notices the schematic editor sends inside a process. A script that changes an
object without notices on that object (a part's footprint renamed through its
implementation, with the notices sent for the implementation only; a net label's text or a
sheet's size set directly) leaves the model as it was. The modified flag plays no part, and
saving the sheet and closing it does not reset the model either: the compile still read the
old net name from a sheet saved with the new one and closed (as (b) found).

Probe (sandbox scripts on a one-sheet copy of the SpiritLevel-SL1 example's power sheet, a
diode's footprint renamed as in (b), then `get_project_components`), each call and what it
did:
- nothing (the control), `SetModified(True)`, `IDocument.DM_Compile` on the sheet,
  `IDocument.DM_UpdateDateModified`, `RunProcess('WorkspaceManager:Compile')` with
  `ObjectKind=Project` on the project made current, an empty `PreProcess`/`PostProcess`,
  `SCHM_BeginModify`/`SCHM_EndModify` on the sheet object inside them, a broadcast of
  `SCHM_SystemInvalid`/`SCHM_SystemValid`, and the notices on every part with no process
  around them: the old footprint, each.
- `DM_NeedsCompile` and `DM_ScrapCompile` (named in Altium's SDK library): not in AD25's
  script interfaces (undeclared on `IDocument` and `IProject`).
- `SaveDoc` then `IServerDocument.DoFileLoad`: the new footprint, but it saves, and a reload
  from the file drops unsaved edits; not for a read tool.
- `PreProcess`, begin and end notices on the part, `PostProcess`: the new footprint; on every
  object of the sheet, a net label renamed with no notices also came through. But it leaves
  a step in the sheet's undo history: one Undo after it no longer took back the edit before.
  The same notices between broadcasts of `SCHM_ProcessStart` and `SCHM_ProcessEnd` instead:
  also an undo step.
- End notices only (`SCHM_EndModify`) on every object, between `SCHM_ProcessStart` and
  `SCHM_ProcessEnd`: the new footprint and the new net name, and no undo step; without the
  two broadcasts, still old. A sheet size set directly came through only with the end notice
  for the sheet object as well (204 "Object not completely within sheet boundaries" on a
  2000 x 2000 mil sheet, none without it). The notices set the modified flag;
  `SetModified` puts it back. Time: 0.15 to 0.25 s for a sheet of 211 objects, 0.5 to 0.9 s
  for one of 653.
- For a sheet not open: saved and closed after the edit, still old; the file's time moved
  forward, the compile read the file again and came through.

Fix: `RefreshOpenSheets` (`other_utils.pas`), called by `GetProjectComponents` and by
`GetERCViolations` when it compiles, before `DM_Compile`: for each sheet of the project open
in Altium, an `SCHM_EndModify` for each of its first-level objects and for the sheet, between
`SCHM_ProcessStart` and `SCHM_ProcessEnd`, the sheet's modified flag put back as found. No
argument, no description changed.

Decided 2026-11-22 by the run, not the owner: every open sheet of the project refreshed on
every compile, not only the sheets marked modified, because a stale model shows no sign (the
flag was true and false in the probes alike) and the refresh costs about 1 ms an object.

Decided 2026-11-22 by the run, not the owner: end notices inside `SCHM_ProcessStart` and
`SCHM_ProcessEnd`, not `PreProcess`/`PostProcess` with begin and end notices, because both
bring the compile up to date and the latter put an empty step into each open sheet's undo
history, its redo cleared, on every call of a read tool.

Decided 2026-11-22 by the run, not the owner: a sheet not open in Altium is not refreshed,
because the only ways found write to the user's file (its time moved) or open every closed
sheet on each compile. Left, as usage: a sheet a script edited without notices on the
objects it changed, then saved and closed, still compiles stale until it is opened again
before the compile call or the project is closed and reopened.

Seen on the way, not filed: a project file holding only `[Design]` `Version=1.0` and its
document list compiled a sheet not open in Altium as empty (0 components, 0 violations,
`DM_CompileEx(True, '')` too); with the example's own project settings it compiled. The test
keeps the example's settings.

Test before: `tests/test_live_compile_refresh.py` (new; a one-sheet project with the
example's settings, its power sheet open), on the old code 2 of 3 fail:
`test_a_footprint_a_script_set_is_compiled`: `AssertionError: 'DO214' != 'A48_NEW_FP' ... :
the compile reads the footprint from before the script's edit`;
`test_a_sheet_size_a_script_set_is_compiled`: `AssertionError: 0 not greater than 100 : the
compile reads the sheet size from before the script's edit: {}`. The third,
`test_the_users_last_undo_step_stays_the_last`, passes before and after (it guards the undo
history). After: 3/3 pass in AD25, the modified flag as found (false, then true).
`test_live_erc` and `test_live_drc`'s `LiveCompileFolderTest` 4/4 pass (A49: 207 listed, 69
suppressed, 6 groups, 2,164 characters). Offline: the whole list of `tests.yml` 557/557 pass;
the new module is live only, not in it. Tool listing: 80 tools, 164,841 characters before
and after.

Fixed in `891ee59`. Released in `build-20261123-001227`.

Scenario test of build `0.7.0-20261123-001227` (findings 2026-11-23, point 4), held for edits: a
placed part's current footprint renamed through its implementation by script, no notices,
the modified flag left false: `get_project_components` gave the new name, where the control
(the same edit read through a script's own `DM_Compile`) gave the old one; a custom sheet
size of 2000 x 2000 mil set directly: `get_erc_violations` gave 100 "Object not completely
within sheet boundaries". The sheet's and the project's modified flags stayed 0 through
both tools.

Failed on the same build (findings 2026-11-23, point 5), for objects a script removed: a
no-ERC marker removed with `RemoveSchObject` inside `PreProcess`/`PostProcess`, no notice
for the removed object, the sheet open: `get_erc_violations` still compiled it in, its
violation still suppressed. At scale, 92 markers removed from four open sheets and the
sheets saved: `suppressed` stayed 345 over two calls, and read 161 with 92 more listed only
after the project was closed and reopened. Reported success with a stale result.
`RefreshOpenSheets` sends end notices for the objects the sheet still holds, so a removed
one is never named. A marker removed with `SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress,
c_BroadCast, SCHM_PrimitiveRegistration, O.I_ObjectAddress)` after the removal came through
at once.

A48 (b), what is left (the part's name, apart from the three sessions' (a) to (c) above):
the compile brought up to date after a script removed objects without a notice.

Decided 2026-11-23 by the run, not the owner: A48 (b) taken into group 1 again, by the
run's rule for a fix of the group not holding (*The scenario test of a group*, 7): a probe
first for a sheet-level re-read that also drops removed objects; not found, the fallback: a
short `stale_sheets` in `get_erc_violations`' and `get_project_components`' result (or the
equivalent check of the compile's object count against the sheet's) and one line in
`run_altium_script`'s description on sending `SCHM_PrimitiveRegistration` after a removal,
because a stale compile must not pass silently and the token rule asks for the smaller
change.

Probed 2026-11-23 for A48 (b) by the run's subagent, stopped by the owner before a test or
a fix (its report, not checked by the main session). Reproduced by a scratch probe only, on
a temporary copy of an Altium example sheet: a marker removed by script with no notice, the
sheet held 0 markers, and `get_erc_violations` still gave `total 0, suppressed 2`. The
existing `test_live_compile_refresh.py` passed 3/3 before the probes; no other live test
and no offline test was run.

Tried, each leaving `suppressed 2` (in probes 9 and 10 the calls ran one after another on
one stale sheet, so their effects add up):
- probe 4, each on a fresh copy: `SCHM_PrimitiveRegistration` with an existing object, with
  no data, with the sheet as data; `GraphicallyInvalidate`.
- probe 8: the registration from nil with the sheet as data.
- probe 9, compiles: `WorkspaceManager:Compile` (the document; Recompile on the project and
  on the focused project), `DM_CompileEx(True)` and `(False)` on the project.
- probe 9, the document model: `DM_LoadDocument`, `DM_SmartLoad`, `DM_DocumentLoaded`, the
  project's `DM_LoadAllLogicalDocuments`, `DM_ResetLastCompileTimeForAllDocuments`,
  `DM_Validate`, `DM_ClearViolations`.
- probe 10, notices: CancelModify, SystemInvalid and SystemValid, Create, Begin and
  EndModify on the sheet, a registration from the system and of a never-added object, a
  border toggled and back, `UpdateDocumentProperties`, transient NoERC, CompileMask,
  Parameter and SheetSymbol objects.
- probe 10, re-reads: the document's `DM_ScrapCompile(True)` (callable, though the probe of
  2026-11-22 above says undeclared), a load by path, the document opened again,
  `SetFileModifiedDate`, `DM_UpdateDateModified`, the file's time touched, a save alone.

Not usable or not finished:
- Undeclared to scripts: `DM_Reload`, `DM_ResetCache`, `DM_SetNeedsUpdate`,
  `DM_MainCompile`, `DM_InvalidateToolchain`, the document's `DM_CompileEx` and
  `DM_SetModified`. `DM_ScrapCompileWithOptions` failed, its message not captured.
- A script reading the message constants timed out at 180 s (Altium answered afterwards).
- The document model gives counts of components, nets, pins, ports and sheet symbols; no
  name tried gave its no-ERC markers (probes 3, 5, 7). Comparing the model's addresses
  with the sheet's objects ended in a script cast error (probe 6).

The one change seen: a save, then `DoFileLoad`, at the end of probe 10: `total 59, errors
59, suppressed 1`. Not known to be the right result: 59 is also the sheet's component
count, and 1 is still suppressed. The control, a registration notice naming the removed
object, was not run by the subagent; only the scenario test saw it work.

Inferred, not shown: the compiler keeps a list of registered objects that only a notice
naming the object, or a reload, clears. Two cautions follow. A `stale_sheets` from object
counts, the fallback decided above, would miss this very case, as the model's markers
could not be counted. A `DoFileLoad` inside a read tool could lose unsaved edits, as the
modified flag can be false after a script's edit.

Next, in this order (taken since, below):
1. The failing test, in `test_live_compile_refresh.py`.
2. On fresh copies, the true numbers two ways (the notice after the removal; save, close
   and reopen the project), against a save and `DoFileLoad` alone.
3. No safe reload shown: the fallback, its description line as decided, and what
   `stale_sheets` can honestly detect settled before it is built.

The probe scripts are not kept in the repo. Until Windows clears it they are in
`%TEMP%\claude\ffb01ff0902fa28f\d905e04e-513a-472f-9bcf-90e44f580c42\scratchpad`
(`probe_common.py`, `probe1.py` to `probe10.py`, the output of probes 9 and 10).

Taken 2026-11-23 for A48 (b), the list above in its order, in AD25, each probe on a fresh
copy of the one-sheet project: still open, the fallback built only as far as it holds.

Test before, on the code of `891ee59` (a test point off its wire under a no-ERC marker, the
marker then removed by script with no notice; a placed part removed the same way):
`test_a_marker_a_script_removed_is_not_compiled`: `AssertionError: Tuples differ: (2, 0) !=
(0, 2) : the compile still holds the marker the script removed` (suppressed, total);
`test_a_part_a_script_removed_is_not_compiled`: `AssertionError: 59 != 58 : the compile
still holds the part the script removed`. So `get_project_components` is stale too, for a
removed part. A parameter removed from a part came through (14, then 13), so the gap seen is for
objects of the sheet itself.

The true numbers, both ways the same, `total 2` (one floating input pin, one unconnected
object), `suppressed 0`:
- the notice naming the marker after its removal: right at once;
- saved, the project closed and reopened: right, also for a marker the sheet's file held
  when it was opened.
A third gave them too: saved, the sheet closed and opened again. Saved and closed alone was
still stale (`total 0, suppressed 2`).

`DoFileLoad` is no re-read (this corrects the two notes on it above, of 2026-11-22 and
2026-11-23): on a sheet edited and saved in the session, with nothing left unsaved, it
doubled the sheet's objects in the editor (59 parts, then 118), so the compile gave 59
"Duplicate part designators" and `suppressed 1`, the `total 59` seen in probe 10. After the
marker's removal and a save it gave `total 60, suppressed 0`. Closed unsaved and opened
again in the same Altium session the sheet still held 118, the file's size unchanged. A
sheet only opened, not edited, kept its 59.

No safe re-read shown: the three ways that work need the removed object, which is no longer
the sheet's, or a save and a close, which write the user's file or lose edits (the modified
flag can be false after a script's edit).

What `stale_sheets` could detect: the removed marker is in none of the sheet's iterators
(plain, all levels, by area) nor in its hit test, and the document model shows no markers,
so nothing found to read differs from a sheet that never had it. A removed part does show (59 in
the document model, 58 on the sheet).

Decided 2026-11-23 by the run, not the owner: no `stale_sheets`, in neither tool, the
part count included, because it would read clean on the case this part was opened for, a
removed marker, and a field that reads clean on a stale compile is worse than none.

Decided 2026-11-23 by the run, not the owner: the line in `run_altium_script`'s description
put into its sentence on change notices ("naming an object just added or removed, else the
compile keeps a removed one"), because that is where a script's author reads which notice
to send, and it costs less than a point of its own.

Decided 2026-11-23 by the run, not the owner: the two failing tests kept as expected
failures, not deleted or left failing, because the defect stays stated and a fix shows as
two unexpected successes, while the module's other tests still say whether A48's fix holds.

Built, partly: that description line, a comment at `RefreshOpenSheets` on what it cannot
name and against `DoFileLoad`, and four tests: the two above and two that the notice the
line names works, for a marker and for a part. Tests after, in AD25:
`test_live_compile_refresh` 5 pass and 2 fail as expected, of 7; `test_live_erc` and
`test_live_drc`'s `LiveCompileFolderTest` 4/4 pass. Offline: the whole list of `tests.yml`
557/557 pass. Tool listing (names, descriptions, `json.dumps` of the schemas): 80 tools,
157,905 characters before, 157,971 after.

Left, so this stays Open: both tools still report success with a stale result after a
script removed an object without the notice. Usage: send the notice with the removal;
after a removal made without it, save the sheet, close it and open it again, or the
project, before trusting a compile (the reopening probed for a marker, not for a part).
Not tried, for whoever takes it next: prevention where
the removal is written, `run_altium_script` warning of a `RemoveSchObject` with no
`SCHM_PrimitiveRegistration` in the same script; it is outside what the plan decided.

The part built: `71514df`, released in `build-20261123-031122`.

Checked 2026-11-23 by the run's check: the scenario test of build `0.7.0-20261123-031122`
(findings 2026-11-23, second entry, points 2 to 4): the part built held, the notice the
description names, for markers (92 removed from four open sheets, nothing saved, the next
compile following each time: `suppressed` 345, 337, 161; the same lists after a save and a
reopened project) and for a removed part (gone from `get_project_components` at once).
Without the notice still stale, as written, reported success: the marker's violation still
suppressed, the part still listed (15 components where the sheet held 14). The usage (save
the sheet, close it and open it again) cured both, so for a part too: the caveat above,
"probed for a marker, not for a part", is settled. The server's own removals show no gap:
`edit_schematic`'s `delete_at` of a marker and `delete_component`, unsaved, were both in
the next compile. The refresh for edits held again (a footprint and a sheet size set with
no notice, the modified flags still 0).

Decided 2026-12-01 in the plan, not the owner: what the last part named as not tried taken into the run of 2026-12-01: `run_altium_script`'s lint warns on a removal with no `SCHM_PrimitiveRegistration` in the same script; then Waiting, its proof the scenario test.

Fixed 2026-12-05 (the run of 2026-12-01): `run_altium_script` warns, and still runs, a
script that calls `RemoveSchObject` or `RemoveSchComponent` with no
`SCHM_PrimitiveRegistration` in the same script (`sandbox.removal_notice_warnings`, run
after the refusing lint, so `skip_lint=True` skips it as it skips the rest). One warning for
the script, at its first removal, ignoring strings and comments, as the lint does; it names
the line and the notice to send, in the words of the description's sentence. It rides in the
result of a run that started as `warnings`, a list of strings as `route_track` and others
give theirs; no new tool, no new argument. The description is unchanged (0 characters): the
sentence it has on the notice is the one the warning quotes.

Decided 2026-12-05 by the run, not the owner: the warning in a `warnings` list, not in
`undo_warning`'s shape, because that key is the undo group's and a second meaning would make
both untrue; `warnings` is the key other tools of the server already use for a result that
ran with a caveat.

Decided 2026-12-05 by the run, not the owner: one warning per script and a script-wide
look for the notice (any `SCHM_PrimitiveRegistration` outside strings and comments silences
it), not one per removal matched with a notice after it, because a script cannot be checked
for which object each notice names without parsing it, and a warning that is wrong when a
notice is there would teach sessions to ignore it.

Decided 2026-12-05 by the run, not the owner: the description left as it is, because it
already names the notice and the removal and the warning is where a session that missed it
reads it.

Test before: `tests.test_sandbox`, the new `RemovalNoticeTest` (8) and `RunScriptWarningTest`
(3; `run_altium_script` with Altium faked), 112 tests, FAILED (errors=8):
`AttributeError: module 'sandbox' has no attribute 'removal_notice_warnings'` (7) and, for
the run with a removal and no notice, `KeyError: 'warnings'`. The three that passed guard
what must not change: a removal does not make the lint refuse, and a removal with the notice
or with `skip_lint=True` gives no `warnings`.

Test after: `tests.test_sandbox` 112/112; the whole list of `tests.yml` 919/919. Offline
only, nothing run in Altium: the scenario test shows a removal without the notice warned and
one with it not.

Fixed in `f683a9a`, released in `build-20261205-194401`.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 7: a script removing a No-ERC marker with `RemoveSchObject` and no
`SCHM_PrimitiveRegistration` got `warnings` naming the line; with the notice sent, none;
with the name only in a comment, still warned.

### A120 - `edit_schematic` cannot bring a sheet in Altium's second editor window to the front - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-02 ("parts added to two existing sheets", point 1), build `0.7.0-20261115-172812`.
With the documents split over two editor windows, `place_component` from an `.IntLib` placed
its part once, right after a script's `Client.ShowDocument` of the sheet; the next call, one
`place_component` and 16 wire and port ops, answered `success` false, `applied` 17, each
`place_component` "could not bring the sheet to the front to place ... from ...IntLib", the
wires and ports placed without their parts. Two retries after `Client.ShowDocument` failed
alike; `Client.CurrentView` named another document each time (a sheet opened by `OpenSchDoc`,
a library `search_library_symbol` had opened, a board). Reported as a failure, half applied.
Workaround: 11 parts by script, `Replicate` of a part of the same symbol on the sheet,
`MoveToXY`, `RotateBy90`, designator and comment set, `RegisterSchObjectInContainer`; each copy
got a new `UniqueId`, kept the library link and compiled right. Near A61, and A90's
second-window case is this one's.

Proposed: a probe of what brings a document in a second window to the front first.

Decided 2026-12-05 by the owner (Run 2026-12-01, group 6): taken, a probe first. Not found:
stays Open with what was tried, and the op's error names the document Altium shows.

Checked 2026-12-05 after the update (R1), code: not met. Upstream's `list_open_documents`
gives each open document's path, kind, `modified` and `active` (the document of
`Client.CurrentView`, which named another document in the entry), not the editor window it is
in. `get_screenshot(target="document:<name>")` finds a document's editing area by its window
title among the main window's views and refuses one not visible there, naming those that are
(A90): for group 6, a way the op's error can name the documents Altium shows.

Probe 2026-12-06 (a second editor window made by `Client:NewDocumentForm`, as A90's test):
Altium disagrees with the plan's premise. A sheet in a second window that is not minimized
was brought to the front and placed on every time, 5 of 5: with the main window showing
another sheet, a board or a `.SchLib`, and with the sheet behind another tab of the second
window. Only a minimized editor window failed, with the item's message. Whether the entry's
window was minimized is not known; it is the one case found that fails. Tried and not needed:
`IServerDocument.Focus` (no effect on a minimized window); a document view has no `Focus` in
DelphiScript, and a script has no Windows API (`FindWindow` undeclared).

Cause: `Client.ShowDocument` leaves Altium's focus where it was when the editor window that
holds the document is minimized, and `IntegratedLibraryManager.PlaceLibraryComponent` places
only on the schematic in front, so `PlaceIntLibComponent` refused each part.

Fix: when an op places from an `.IntLib`, `edit_schematic` looks for a minimized Altium editor
window (`TDocumentForm`) holding a tab of the sheet, shown or behind another tab, by its child
windows' titles (`screenshot_target.holds_document`, no call to Altium), and restores it
(`_restore_editor_window_of`) before the script runs. Where the sheet still cannot be brought
to the front, the op's error names the document Altium has in front (`Client.CurrentView`).
No new argument or key; no description changed. `build_schematic` places on a sheet it makes
in front, and is left as it is.

Test before: `tests/test_live_sch_second_window.py` (copies of three sheets of an Altium
example and of an `.IntLib` it ships; the sheet behind another tab of a second editor window,
that window minimized, a sheet of the main window shown; the part read back by script): 1 of
1 failed: "the part is not on Second.SchDoc: ... could not bring the sheet to the front to
place QTouchButton from ...QTouch.IntLib". After: 1/1 OK. Live tests of the tools touched:
libraries and multipart 13 of 14 OK, the one failure (multipart's
`test_a_part_the_symbol_does_not_have_is_not_placed`: the resident's script project held the
focus) the same on the code before the fix; screenshot view_document 1/1 OK; screenshot_fit
0 of 2 (the A3 sheet's border measured 1.12, not 1.41), the same on the code before the fix.
Offline: 991 OK, `tests.test_screenshot_target` one test more.

Fixed in `bd8743c`, released in
`build-20261206-083001`.

Decided 2026-12-06 by the run, not the owner: the window is left restored after the edit, not
minimized again, because the sheet must be in front for Altium to place on it, and the
bring-to-front leaves it focused as it does a sheet of the main window.
Decided 2026-12-06 by the run, not the owner: the op's error names the document in front
though a way was found, because a case not met here may still fail and the old message named
nothing; the main window's other documents are not listed, the smaller change.

Held 2026-12-06: build 0.8.0-20261206-083001, findings 2026-12-06 (third entry), point 4: a
sheet in a second editor window, that window minimized and another project's sheet in front
in the main window (read by script): `place_component` from a copied vendor `.IntLib` placed
the part on that sheet, `applied` 1, no error; read by script at the position given, its
source library the `.IntLib`, Design Item ID set, footprint current; the window restored and
its sheet focused, as decided above. Again with a board in front of the sheet in that window,
minimized: two parts from two `.IntLib`s, one rotated, both placed as asked. The error path
(naming the document in front) was not reached.

### A129 - `get_screenshot`'s refusal of a `view_type` capture leaves Altium's focus moved, unsaid - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-06 (second, the scenario test of build
`0.8.0-20261206-041220`), point 2, on A90's fix. With a sheet focused in Altium's second
editor window and another shown in the main window, `get_screenshot(view_type="sch")`
refused as A90's fix makes it ("Nothing was captured"), but after the refusal the main
window's sheet was focused (read by script before and after), twice out of two. A following
`target="document:..."` capture of the main window's sheet then reported `switched_document`
false and `restored_document` null: true for the state it met, not for the state the user
left. Reported failure, with nothing about the focus.

Proposed: the refusal puts the focus back where it found it, or says it moved.

Decided 2026-12-06 by the run, not the owner: taken into group 6, test first, because it is
small and in A90's own refusal path.

Cause: the capture brings Altium's main window to the front to copy it, and Altium then
focuses the document that window shows; Altium's script had left the focus on the sheet of
the second window (its `focused_document` in the refusal). Fix: the script's answer to
`take_view_screenshot` adds the focused document's path (`focused_path`, not in the tool's
result), and after A90's refusal the server runs `focus_document` on it and gives the
foreground back. Where Altium's focus is then not on it, or the call fails, the refusal ends
"Altium's focus moved to <document> and could not be put back on <name>"
(`screenshot_target.focus_not_restored`). No new argument or key; no description changed.
Only A90's refusal puts it back: the other refusals of the old form (a window over Altium's
frame) are left as they are.

Test before: `tests/test_live_screenshot_view_document.py`, a new
`test_b_a_refusal_leaves_the_focus_where_it_was` (A90's set-up: the second editor window,
its sheet focused; the focused document read by script before and after): 1 of 1 failed:
"after the refusal Altium has ...MainWin.SchDoc focused, not SecondWin.SchDoc as before the
call". After: the module 2/2 OK, twice; screenshot_fit 0 of 2 (the A3 sheet's border measured
1.12, not 1.41), as on every build since the update (A84). Offline: 997 OK,
`tests.test_screenshot_target` one test more.

Fixed in `3b17a5f`, released in
`build-20261206-083001`.

Decided 2026-12-06 by the run, not the owner: the focus goes back on the document Altium's
script reported focused (after its own focusing for the view_type), not one read before the
call, because the script focuses a document of the asked kind by design and that is the
state the refusal names; no extra call on every capture, the smaller change.

Held 2026-12-06: build 0.8.0-20261206-083001, findings 2026-12-06 (third entry), point 5: the
second window's sheet focused and the main window showing another sheet,
`get_screenshot(view_type="sch")` refused as A90's fix makes it, twice, the focus read by
script after each still on the second window's sheet; a following
`target="document:<main window's sheet>"` captured it, `switched_document` false, and the
focus stayed where it was.

### A116 - `place_component` from a `.SchLib` links a footprint of the same name in another folder, not the `.PcbLib` beside it - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-02 ("two input channels", point 1), build `0.7.0-20261115-172812`. `edit_schematic`
`place_component` from a downloaded vendor `.SchLib` linked the part's footprint to a
`.PcbLib` of the same name in another folder, not the one beside the `.SchLib` that its
sibling parts on the sheet use. Reported success; seen only by reading the placed part's
`PCBLIB` implementation by script, fixed by `ClearAllDatafileLinks` and
`AddDataFileLink(name, path, 'PCBLib')` (A69 (d)'s way; A56's `set_footprint` op, closed, does
it on a later build). A part from an `.IntLib` came with the library's own footprint. Near A79.

Proposed by the entry: the model linked to the `.PcbLib` beside the `.SchLib` given, or the
linked path returned.

Decided 2026-12-05 in the plan, not the owner (Run 2026-12-01, group 6), because the link
was wrong and silent: both, the `.PcbLib` beside the `.SchLib` linked when it holds the
footprint, else as now, and the op's result names the path linked.

Cause: `PlaceSchComponent` replicates the library symbol and keeps its footprint links as
stored: a link by the library's file name alone (as Altium's own example symbols and vendor
pairs have it), which Altium resolves to the first library of that name the project, the
installed libraries or the search path reach, or a full path that may name another folder's
copy. Nothing looked beside the `.SchLib`, and the result did not say what was linked.

Fix: `edit_schematic` reads the symbol's footprint models from the saved `.SchLib` offline
(new `schlib_file.py`) when its folder holds a `.PcbLib`. Each footprint not already linked
into that folder goes to the `.PcbLib` there that holds it (`pcblib_file.holds_footprint`):
the one the link names by file name first, else the only one that holds it. The PLACE line
carries `FP|n|model|path…`, and the script relinks each of those models on the placed part
(`ClearAllDatafileLinks`, `AddDataFileLink(name, path, 'PCBLib')`, `UseComponentLibrary`
false, its current mark kept), reading the link back (an error when it did not take). With
nothing beside that holds it, the link is left as the symbol has it. The result gains
`footprint_libraries` {designator: the library its current footprint links to, read back}
for parts placed from a `.SchLib`. `.IntLib` and DbLib parts are left as they were.
`edit_schematic`'s description grew 261 characters.

Test before: `tests/test_live_place_footprint_link.py` (copies of an Altium example's
libraries: a vendor folder with its `.SchLib` and `.PcbLib`, the same `.PcbLib` in another
folder added to the project, a second vendor folder whose symbol `create_symbols_batch`
linked to the other folder by path, and a folder with no `.PcbLib`), read through Altium from
the placed parts: 3 of 3 failed: "the footprint is not linked to the .PcbLib beside the
.SchLib" (linked by file name only); "the footprint is still linked to the other folder's
library"; and no `footprint_libraries` in the result. After: 3/3 OK. Live tests of
place_component and set_footprint: libraries, multipart, body_lock, set_footprint and
spec_file, 19 of 20 OK. The one failure (multipart's
`test_a_part_the_symbol_does_not_have_is_not_placed`: the resident's script project held the
focus) fails the same way on the code before the fix. Offline: 990 OK, with the new
`tests.test_schlib_file` (5).

Fixed in `6b7dd54`, released in
`build-20261206-083001`.

Decided 2026-12-06 by the run, not the owner: "beside" is a `.PcbLib` in the `.SchLib`'s own
folder, the one named by the link's file name first, else the only one there that holds the
footprint; with several and none named, the link is left as it is, because a guess between
libraries would be the same silent wrong link.
Decided 2026-12-06 by the run, not the owner: `footprint_libraries` is given for every part
placed from a `.SchLib` (not only those relinked), read back from the placed part, because a
link left as the symbol had it is the case the caller needs to see.
Decided 2026-12-06 by the run, not the owner: `build_schematic`, which places from a `.SchLib`
the same way, is left as it is, because the plan names `place_component` only; it may meet
the same link.

Failed 2026-12-06: the scenario test of build 0.8.0-20261206-083001 (findings 2026-12-06,
third entry, points 1 and 2). The relinking held (point 1): a downloaded vendor pair (one
symbol, one footprint of the same name, the symbol's link naming no library) copied to six
folders, a copy of the same `.PcbLib` in another folder added to the project, six
`place_component` in one `edit_schematic` call, `save=true`, `applied` 6; read by script
from the placed parts and again after `reload_document`: the pair's part linked to the
`.PcbLib` beside it, not the project's copy; a symbol linked by full path to the other
folder's copy relinked beside; a `.PcbLib` of another name, the only one beside holding the
footprint, used; a `.PcbLib` beside that does not hold it, two beside that both hold it, and
none beside: link left as the symbol had it; each current. Failed (point 2):
`footprint_libraries` gave the three relinked parts' paths only; the three parts left as the
symbol had them are missing from it, against the decision above that it is given for every
part placed from a `.SchLib`, read back. Their link names no library, so the result says
nothing in exactly the case where Altium picks a library by name itself (here the project
held a copy of the same name). Expected an entry for each, empty or with a note that no
library is named. Reported success. Taken again into the run as A116 again (2), with A132,
before group 7.

Again (2), on the scenario test of build `0.8.0-20261206-083001` (findings 2026-12-06,
third entry, point 2): the parts whose footprint link was left as the symbol had it were
missing from `footprint_libraries` when that link names no library (`DatafileLink.Location`
empty, a bare model name): a `.PcbLib` beside that does not hold the footprint, two beside
that both hold it, and none beside. Point 1 (the relinking) held.

Cause: `EditSchematic` added an entry only when the library read back was not empty, and an
empty read was also what an `.IntLib` or DbLib part gives, so a link that names no library,
the case where Altium picks a library by name itself, was dropped from the result.

Fix: `EditSchematic` gives an entry for every part placed from a `.SchLib` (every PLACE line
that is not an `.IntLib` or a DbLib part): the library read back from the placed part, or
null when its link names none. `.IntLib` and DbLib parts are still left out.
`edit_schematic`'s description grew 33 characters.

Test before: `tests/test_live_place_footprint_link.py` gains
`test_a_link_naming_no_library_is_given_as_null`: a copy of the example's symbol relinked by
`create_symbols_batch` to a footprint with no library, placed from three folders (beside a
`.PcbLib` that does not hold the footprint, beside two copies that both hold it, and alone),
the links read through Altium from the placed parts: 3 of 3 cases failed: "'J4' not found in
{} : the part is missing from footprint_libraries" (J5 and J6 the same). After: the module
4/4 OK. Live tests of place_component and set_footprint (libraries, multipart, body_lock,
set_footprint, spec_file): 19 of 20 OK, the one failure multipart's known focus failure (the
resident's script project focused), as before the fix. Offline: 997 OK.

Fixed in `1e36837`, released in
`build-20261206-090508`.

Decided 2026-12-06 by the run, not the owner: a part placed from a `.SchLib` whose current
footprint's link names no library is given in `footprint_libraries` as null, the key present
(a part with no current footprint the same, as it names none either), because null keeps one
type per value and says "no library named" without a note the caller must parse, and it is
the smaller change.

Held 2026-12-06: build 0.8.0-20261206-090508, findings 2026-12-06 (fourth entry), point 1:
one `edit_schematic` call, six `place_component` of the same vendor symbol (its footprint
link naming no library) from six `.SchLib` files, `save=true`: `applied` 6, and
`footprint_libraries` named all six: the `.PcbLib` path for the three relinked (a same-name
`.PcbLib` beside, also where the symbol's link named a same-name `.PcbLib` in another folder
the project holds; a differently named `.PcbLib` beside, the only one holding the
footprint), null for the three kept (a `.PcbLib` beside without the footprint, two beside
both holding it, none beside). A script read of each part's `PCBLIB` implementation gave the
same, all current, and the same after `reload_document`. The relinking had held already on
build 0.8.0-20261206-083001 (findings 2026-12-06, third entry, point 1).

### A132 - `get_schematic_data`'s empty read advises focusing the project when it is focused and its sheets were read - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-06 (third, the scenario test of build
`0.8.0-20261206-083001`), point 8, on A67 (g)'s fix. A new project with two empty sheets,
one closed and the other in front: `get_schematic_data` answered "No schematic data found:
... with 2 schematic sheets, 1 of them open, and none gave a component ...", then "focus the
project, or open one of its sheets, and call again". The advice does not apply there: the
project was focused and its sheets were read; they hold no component. The empty read is
right; only its advice misleads.

Proposed: the advice given only where the focused project has no sheet or none open (the
library case).

Decided 2026-12-06 by the run, not the owner: taken into group 6 again (2), test first,
because it is small and in A67 (g)'s own message.

Cause: `no_schematic_data_message` (`main.py`) ended every empty read with "focus the
project, or open one of its sheets, and call again", whatever the script reported, so a
project that was focused and whose sheets were read (and held no component) was told to
do what it had done.

Fix: the advice is given only where the focused project has no schematic sheet (a library
or Free Documents in front) or none of its sheets was open before the call. Where the
project has sheets and some were open, the message ends "The sheets read are the focused
project's (opened by the call when closed), and they hold no component." No new argument;
the tool's description is unchanged (0 characters).

Test before: `tests/test_schematic_data_message.py`, offline, 3 sheets of which 1 open:
"AssertionError: 'focus the project' unexpectedly found in "No schematic data found: the
focused project is <path>Top.PrjPcb, with 3 schematic sheets, 1 of them open, and none
gave a component. The sheets read are the focused project's (opened by the call when
closed): focus the project, or open one of its sheets, and call again."". Live
(`tests/test_live_schematic_data_message.py`, a new project of two empty sheets, one open
and in front, and the one-sheet case): 2 of 3 failed the same way. After: offline module
6 of 6 OK (a case of 2 sheets, none open, keeps the advice), the live module 3 of 3 OK
(the library case included), offline suite 998 OK. Nothing left open in Altium.

Fixed in `c50d85b`, released in
`build-20261206-090508`.

Decided 2026-12-06 by the run, not the owner: "none of its sheets was open" is read from
the script's count taken before the call (`sheets_open` 0), not from whether the call
opened them, because that is the count the message already reports, and it needs no new
field.

Held 2026-12-06: build 0.8.0-20261206-090508, findings 2026-12-06 (fourth entry), point 3: a
`.SchLib` in front (Free Documents): `get_schematic_data` still advised "focus the project,
or open one of its sheets, and call again". The project's sheet in front: both parts, an
unknown designator under `missing_designators`; the unknown one alone gave `components` []
and `missing_designators`, no error. A new project of two empty sheets, one closed, the
other in front: "... with 2 schematic sheets, 1 of them open, and none gave a component.
The sheets read are the focused project's (opened by the call when closed), and they hold no
component." No advice. The case "the focused project has sheets, none of them open" (advice
kept) was reached offline only (point 5): closing the last open sheet of a project moves
Altium's focus to another open project.

### A68 - `edit_schematic` `delete_at` removes every object at the point - CLOSED 2026-12-06

Sorted out of the entry of 2026-11-19 (third), point 7: with `kind: no_erc` at points
holding two markers it removed both (34 to 22 for six points), while its description says
it removes "the object located there"; reported 6 applied.

Proposed: local; one object per op, or the count removed in the result. Not decided.

Decided 2026-12-01 in the plan, not the owner: one object per op, with the count removed, not every object at the point, because the description already promises one and a caller can repeat the op.

Cause: `DeleteSchObjectsAt` in `schematic_utils.pas` collected every match and removed all of
them, so one `delete_at` op took every marker, junction, label or wire of its kind at the
point, against its description ("the object located there"); `applied` counts ops, so it
said 1 for 2 objects removed.

Fix: the function removes only the first match the sheet's iterator gives and returns the
match count. The `DELETE_AT` branch adds a `warnings` entry "operation N: K more <kind> at
that point remain; repeat the op to remove them" when K > 0. `applied` stays the number of
ops, each removing one object. `edit_schematic`'s description (`delete_at` and the result's
`warnings`) grew 121 characters.

Test before: `tests/test_live_delete_at_one.py` (a copy of an Altium example sheet, two no-ERC
markers and two junctions at one point, counted by script): both subtests failed: "0 != 1 :
one delete_at no_erc did not leave one of the two" (one op removed both; the junction the
same). After: OK (1 test, 2 subtests): one op leaves one of two and warns "1 more ...
remain"; a second leaves 0 with no warning; a third is refused. Live `test_live_spec_file`
1/1, `test_live_place_footprint_link` 4/4, `test_live_multipart` 8/9 (its focus guard, the
resident's script project focused, before it reaches `delete_at`, as on earlier builds).
Offline: 998 OK.

Fixed in `5e59513`, released in `build-20261206-115024`.

Decided 2026-12-06 by the run, not the owner: `applied` keeps counting ops, each now one
object, and a `warnings` entry names how many of the kind remain at the point, because the
caller otherwise cannot tell that a point held two; a wire op removes one wire too.
Decided 2026-12-06 by the run, not the owner: the object removed is the first the sheet's
iterator gives (Altium's order), the smaller change, because the caller can repeat the op.

Held 2026-12-06: build 0.8.0-20261206-115024, findings 2026-12-06 (fifth entry), point 1:
two no-ERC markers and two junctions at one point of a small sheet, two overlapping wires
through another: one `delete_at no_erc` left one, `applied` 1, warning "operation 1: 1 more
no_erc at that point remain; repeat the op to remove them"; the next removed the last with
no warning; a third was an error "nothing of kind no_erc at that point". Junctions the same
within one call (the warning on the first op only); `delete_at wire` removed one of the two
wires (the iterator's first), warning "1 more wire". The warning's plural for one object is
A135.

### A131 - `edit_schematic` leaves the `.SchLib` files it opened open and marked modified, unchanged - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-06 (third, the scenario test of build
`0.8.0-20261206-083001`), point 3, met in A116's check. After one `edit_schematic` call of
six `place_component` from `.SchLib` files, the four `.SchLib` files the call opened itself
were left open in Altium and marked modified (`list_open_documents`), nothing in them
changed (the files' hashes the same). One the session had opened by script before the call
was not marked. Closing them would ask to save a library the call never changed. The call's
result said nothing of them. Near A42 (the same slip: a modified flag left by
`edit_schematic`) and A61.

Proposed: the libraries the call opened itself are closed, or their modified flag put back,
when nothing in them changed.

Decided 2026-12-06 by the run, not the owner: taken into group 7 beside A42, test first,
because it is small and the same slip as A42's (a modified flag left by `edit_schematic`).

Met again 2026-12-06 (findings 2026-12-06, fourth entry, point 2), the scenario test of
build `0.8.0-20261206-090508`, with a detail against the text above: one `edit_schematic`
call of six `place_component` opened all six `.SchLib` files itself (none was open before),
and two were left not modified, the two with a `.PcbLib` of the `.SchLib`'s own name
beside. The four marked modified, unchanged on disk, were the one relinked to a differently
named `.PcbLib` and the three whose link was kept. So having been opened before the call is
not what spared one; the same-name pair is. The result said nothing of them.

Cause: not the server's code. Altium marks a `.SchLib` modified as it opens it, before
`PlaceSchComponent` reads or replicates anything (probed stage by stage: the flag was True
right after `OpenLibraryDocument`), when a copy of that library saved by Altium is already
open: the copy's objects come in with new unique ids (read by script, 38 of 39 symbols'
object ids differed between two copies of one file), the file on disk unchanged. A copy of
Altium's example as shipped, opened beside another, is not marked. So the same-name pair
was not what spared a library, against the item's second paragraph: the libraries marked
were copies opening beside a copy already open. The call never edits a library, and left
the ones it opened open.

Fix: `EditSchematic` (`schematic_utils.pas`) notes, before its ops, each `.SchLib` a `PLACE`
line names that is not open (`FindOpenDocument`), and after the ops and the save closes
each of them unsaved. A library open before the call is not touched. No tool description
changed (0 characters).

Test before: `tests/test_live_place_library_state.py` (copies of the example's `.SchLib`,
the symbol's footprint link emptied, a copy held open by the test; one `place_component` a
call; the flag read by script from Altium's open documents, the file by its hash): 2 of 4
failed, "True is not false : the Other library the call opened is left marked modified,
nothing in it changed" (the same for Alone; Same and the held library passed). After: 4/4
OK, `test_live_place_footprint_link` 4/4. Offline: 998 OK. Not run: `test_live_multipart`,
`body_lock`, `set_footprint`, `spec_file`, `delete_at_one`: Altium hung first in
`test_live_libraries` (an "Error" crash message, "COM object that has been separated from
its underlying RCW cannot be used", in its `.IntLib` compile, which places from no
`.SchLib`; 4 failures, 2 errors), and then started no script; the group's live pass runs
them after the restart.

Fixed in `da2cb9f`, released in `build-20261206-115024`.

Decided 2026-12-06 by the run, not the owner: the libraries the call opened are closed
unsaved, not their flag put back, because Altium's load did change them in memory (new
unique ids), so a cleared flag would hide a difference from the file, and closing puts
Altium back as it was before the call. Decided 2026-12-06 by the run, not the owner: what
the call opened is tracked (a `.SchLib` not open when the call starts), and one open before
it keeps its state, because closing a library the user had open would lose their place or
an unsaved edit.

Held 2026-12-06: build 0.8.0-20261206-115024, findings 2026-12-06 (fifth entry), point 2:
one `edit_schematic` call of four `place_component` from four copies of a vendor `.SchLib`
(a same-name `.PcbLib` beside, a differently named one, none, and one opened by script
before the call): `applied` 4; afterwards (`list_open_documents`) the three libraries the
call opened were closed, the one open before still open and not modified; the four files
unchanged on disk.

### A42 - `edit_schematic` that applies nothing leaves the sheet modified - CLOSED 2026-12-06

With only a
`place_component` whose symbol is not in the `.IntLib` (`applied` 0, `saved` false) the sheet
was left marked modified, nothing on it changed. Also seen: a part placed from a `.SchLib` is
saved with library name, library path and target file name `*` and no Design Item ID, where
an `.IntLib` part (A40) is linked to its library, so the two ways differ. Local: the sheet's
flag put back when no operation applied; the `.SchLib` link worth a probe (what Altium's own
placement from a `.SchLib` stores). (2026-11-15, third entry, 6.) For the next run.

Decided 2026-12-01 in the plan, not the owner: the flag put back when nothing applied; the `.SchLib` link's probe left out of the run of 2026-12-01, because it is a probe, not a small fix, and nothing reported it wrong.

Cause: `EditSchematic` (`schematic_utils.pas`) ended a call without `save` by marking the
sheet modified (`MarkDocumentModified`), whatever the operations did, so a call that applied
nothing left the flag set on a sheet that had not changed.

Fix: `EditSchematic` reads the sheet's flag before its operations; without `save`, it marks
the sheet modified only when an operation applied, and when none did it puts the flag back
to False if it was False before (a sheet the user had changed stays marked). With `save` the
sheet is saved as before. No tool description changed (0 characters). The `.SchLib` link
probe stays out (the decision above).

Test before: `tests/test_live_edit_nothing_applied.py` (a copy of the example's `.SchLib`, a
sheet built from it, open and unmodified; one `place_component` of a symbol not in the
library a call; the flag read by script from Altium's open documents, the file by its hash):
1 of 4 failed, "True is not False : the sheet is left marked modified, nothing on it
changed". After: 4/4 OK (also: a sheet the user had changed stays modified; an applied
operation still marks it; `save` true leaves it unmodified). `test_live_place_library_state`
4/4, `place_footprint_link` 4/4, `delete_at_one`, `set_footprint`, `body_lock` 6/6 OK.
Offline: 998 OK.

Fixed in `2ad68c5`, released in `build-20261206-115024`.

Held 2026-12-06: build 0.8.0-20261206-115024, findings 2026-12-06 (fifth entry), point 3:
a clean sheet, one `place_component` of a symbol not in the library: `applied` 0, the sheet
not modified, and the library the op opened not left open. An applied call left the sheet
modified (no `save`), and an `applied` 0 call on that modified sheet left it modified
(script read).

### A36 - A board open under its short (8.3) path is opened a second time - CLOSED 2026-12-06

A tool given a
`board_path` in the short form (`C:\Users\ABCDEF~1\...`) while that board is open under it
opens the file again: `long_path` turns the path into its long form and `FocusBoardByPath`
then does not find the open document by it, so the call works on a second copy while the
first keeps its own state. Met by the run while building A13 (2026-11-15); A13's live test
opens its copies by the long path, as `test_live_project_setup` does. Local: compare
documents by one form of the path (both made long, or Altium's own name read back), and a
live test that opens a board by its short path and then calls a tool with that path. For
the next run.

Met again 2026-12-01 in kind (findings 2026-12-01, "a vendor's footprint copied", point 4), build `0.7.0-20261115-172812`: a library
opened by `create_footprints_batch` under a forward-slash path; the sandbox's `SaveDoc` with
the backslash form of the same path answered "not open", and `Client.GetDocumentByPath` with
`Lib.Board.FileName` saved it. Another form of the path, the same comparison.

Decided 2026-12-01 in the plan, not the owner: documents compared by one form of the path,
both made long (or Altium's own name read back); the "Met again" case is the same comparison.

Cause: the server already sent the long form of a path (`long_path`), but a board open under
its 8.3 name (a user, `run_altium_script` or an earlier call opened it so) is registered by
Altium under that name, `C:\Users\ABCDEF~1\...\SHORTP~1.PCB`, and `FocusBoardByPath` looked
it up with `Client.GetDocumentByPath(<long path>)`, which does not find it, so it opened the
file again. Read back, even once found, `FocusedBoard` refused it: it only takes the
extension `.PcbDoc`, and the short name's is `.PCB` ("Could not bring the board ... to the
front"). The sandbox's `SaveDoc` had the same lookup (the "Met again" case, a library open
under another spelling answered "not open"), though `SbxFindDoc` beside it compared
spellings.

Fix: the scripts have no way to expand a short name, but `ExtractShortPathName` gives one
canonical form of an existing file whatever the path's spelling (short, long, a mix, forward
slashes). `PathKey` (`other_utils.pas`) is that form through `NormalizedPath`, or
`NormalizedPath` of the path alone when the file does not exist; `FindOpenDocument` compares
by it, so every caller of it (libraries, sheets, boards) gains the same; `FocusBoardByPath`
uses `FindOpenDocument` and `PathKey` for its read back; `FocusedBoard` takes `.PCB` as well
as `.PcbDoc`. In `Sandbox.pas` the same `SbxPathKey` is in `SbxFindDoc`, and `SaveDoc` uses
`SbxFindDoc` (the helpers moved above their first use, and `SbxPathKey` is listed in
`TEMPLATE_GLOBALS`). No tool description changed (0 characters).

Test before: `tests/test_live_short_path_board.py` (a copy of the WiFi example board opened
by its short path, `get_unrouted_connections` called with the short, the long and the
forward-slash path; the open copies counted by script from Altium's own documents, their
names put through `long_path`; `SaveDoc` called with each spelling, the file's time read):
5 of 7 failed, "2 != 1 : the board is open 2 times: [...SHORTP~1.PCB, ...ShortPathBoard.PcbDoc]"
and "SaveDoc did not find the open board by a path with forward slashes" (and by a mixed
path). With the fix half done (found by key, `FocusedBoard` not yet) the tools failed with
"Could not bring the board ... to the front". After: 7/7 OK. The same copies by other
tests: `test_live_unrouted`, `open_schlib`, `reload_document`, `pcblib_from_board`,
`edit_nothing_applied` 24/24 OK; `build_focus`, `project_setup`, `symbol_footprint` with the
new test 36/36 OK. Offline: 1004 OK (`tests/test_path_key_scripts.py` added to the list in
`.github/workflows/tests.yml`; it checks the scripts' text, which cannot run offline).

Not covered: a board open under its short name is still listed and saved under that name by
Altium (its `FileName` is not changed); only the lookups are made equal.

Fixed in `a1efde9`, released in `build-20261206-115024`.

Held 2026-12-06: build 0.8.0-20261206-115024, findings 2026-12-06 (fifth entry), point 4:
a board closed and opened by script under its 8.3 path: `get_unrouted_connections` with the
short, the long and a forward-slash path each answered the same board (a track deleted
through the short path showed as an open connection read through the long one), Altium
holding one copy; the sandbox's `SaveDoc` saved it by the forward-slash and by the long
backslash path. As "Not covered" says, the result's `board` and `list_open_documents` give
the board's 8.3 name.

### A23 - `get_unrouted_connections` read by net names no pad - CLOSED 2026-12-06

With `nets` only, the
connections come with `from_pad` and `to_pad` null even where an end is a pad's centre;
the same connection read with `designators` names both ends. As the description says
(pads are named with `designators`), but a caller reading by net needs a second call to
know the pads. Local: name a pad whenever an end lies on one, whatever the group was given
by; or, the smaller change, a line in the description. Usage until then: read with the
net's `designators` to get the pads. (2026-11-14, fourth entry, 4.) Not in the run of
2026-11-14's later groups (not in their files): for the next run.

Met again 2026-11-30 (findings 2026-11-30, "fabrication outputs of two unrouted", point 1),
build `0.7.0-20261115-172812`: a whole-board read, with neither `designators` nor `nets`,
gave `from_pad` and `to_pad` null at both ends too.

Met again 2026-12-06 (findings 2026-12-05, sixth entry, point 8), build
`0.8.0-20261205-234756`: `get_unrouted_connections` gave `from_pad` and `to_pad` null for
ends that are pads, and so did `route_connections`' failed list, which is new.

Decided 2026-12-01 (the plan, not the owner): a connection's end is named as a pad
whenever it lies on a pad's centre, whatever the call was given (designators, nets, or
neither).

Cause: the script (`GetUnroutedConnections`, `pcb_layout.pas`) wrote `P` lines only for the
pads of the components in `designators`, and `label_connections` names an end only from the
pads it is given, so a read by nets or of the whole board had no pad to name. The group
filter of a designators read (`from_pad or to_pad or inside`) leaned on the same fact:
only the group's pads were named.

Fix: after the connections are read, the script adds `Q` lines (same fields as `P`) for the
pads of every other component on the nets that have a connection (a sorted list of those
nets, so a whole-board read stays quick; nets with no connection write no pad).
`parse_unrouted` reads both and flags a `Q` pad `other`; `get_unrouted_connections` takes
the area, the missing designators and the group filter from the `P` pads only (the group is
the set of their names), so a designators read lists the same connections as before and a
connection leaving the group now has its far end named. `route_connections` builds its
connections, and so the `from_pad`/`to_pad` of its `routed` and `failed` entries, by a call
to `get_unrouted_connections`: the same code, fixed with it. The description of
`designators` changed: 3 characters longer. A pad of no component (a free pad) has no
designator and is not named.

Test before: `tests/test_live_unrouted.py`, new class `LiveUnroutedPadNamesTest` (a copy of
the WiFi example board with two nets' copper deleted, set up once; the pads under each end
read by a script on the board's pad objects, not from the tool): 3 of the 5 tests then
failed, by `nets` and by the whole board: "None != 'R15-1' : the from end of {'net':
'NetC39_1', ... 'from_pad': None, 'to_pad': None ...}", and a read by `U1` alone: its
connection `from_pad` None, `to_pad` 'U1-3'. The read by designators and the group-filter
test passed on the old code, as they must after.
After: that class 6/6 OK (a test of `route_connections`' failed list added: a dry run on a
layer the ends are not on, `from_pad`/`to_pad` equal the script's), `test_live_unrouted`
10/10 (the 2D and 3D open-connection tests among them), `test_live_route_layers` 3/3,
`test_live_short_path_board`'s three `get_unrouted_connections` methods 3/3. Offline: 1005
OK (`test_pcb_layout.py` gains a test of the `Q` lines). The boards the tests opened were
closed unsaved; none left in Altium.

Fixed in `17d6ae5`, released in `build-20261206-115024`.

Held 2026-12-06: build 0.8.0-20261206-115024, findings 2026-12-06 (fifth entry), point 5:
on a small 2-layer board with five tracks of a two-pad net deleted, `get_unrouted_connections`
by `nets`, with no filter and by `designators` each named `from_pad`/`to_pad`, and
`route_connections(layers=["Bottom Layer"], dry_run=true)`'s failed entry named both pads.
The end Altium gives lay 0.08 mil from the pad's centre (script read) and was named, which
the `designators` description ("An end on a pad's centre is named") does not say: A135.

### A112 - `run_altium_script` leaves Altium wedged with no dialog named, and its recovery fails - CLOSED 2026-12-06

Sorted out of the entries of 2026-12-01 ("a second board's project made from the first's
library", point 1; "a vendor's footprint copied", point 3), build `0.7.0-20261115-172812`. Two scripts hung Altium: one
closing a project (A62's close, which held in an earlier session), one with
`RunProcess('PCB:ChangeViewMode')` (3D) then `RunProcess('PCB:Zoom')` with no parameters, most
likely waiting for a click. Each moved to the background after 120 s, then "no result after
120 s", `"executor_wedged": true`, `"recovery": {"recovered": false, "attempts": 3}`, no
dialog snapshot; the next `get_screenshot` refused ("A script of ours was stuck in Altium's
debugger and stopping it did not free Altium. Check the Altium window for an open dialog").
The owner freed Altium by hand (Esc, the second time); what Altium showed was not reported.
Not reported as success. `Client.SendMessage('PCB:Zoom', 'Action=All', ...)` did not hang
(2026-12-01, "a library footprint's 3D body checked", point 2). Near A32 (c).

Proposed: local; the wedge's report names what Altium shows (its foreground window, a command
waiting for a click), and a usage line that a process waiting for input (`PCB:Zoom` with no
parameters) hangs the script.

Decided 2026-12-05 in the plan, not the owner (Run 2026-12-01, group 8), as proposed: the
foreground window's title and class and any dialog named in the wedge's result, no picture;
the recovery tries upstream's `dismiss_dialog` once where R1 found it meets that window; one
line in the description.

Checked 2026-12-05 after the update (R1), code: not met. Upstream's `run_altium_script`,
merged, names no window when it gives up: with Altium not responding, `executor_wedged` true
and no recovery tried; else the debugger stopped (`recovery`). Upstream's `dismiss_dialog`
closes one of Altium's own dialogs as its close box does (`WM_CLOSE`), a window
`get_altium_windows` lists (class, title, modal), never the main window; a command waiting
for a click (`PCB:Zoom` with no parameters) shows no dialog, so there it has nothing to close.
The wedge was not run live (group 8's test). For group 8: `get_altium_windows`' list is what
the wedge's result can name, and the recovery's `dismiss_dialog` meets a dialog only, not a
command waiting for a click.

Seen 2026-12-05 in the scenario test of build `0.8.0-20261205-114339` (findings 2026-12-05,
point 3), for group 8: `get_altium_windows` lists the resident bridge's own off-screen form
(`TScriptForm`, "altium-mcp resident <tag> <time>") as `kind` "dialog", `modal` false, and
`modal` true while a message box was open. `dismiss_dialog` takes any window that list gives,
so it could close the resident form (not tried): the recovery's `dismiss_dialog` must skip
that form. Near A34. The same entry, point 7 (A32), shows the recovery working by hand:
`get_altium_windows` named the "Confirm" box (`#32770`, modal) a wedged script waited on, and
`dismiss_dialog("Confirm")` freed Altium.

Cause, found 2026-12-06 (Run 2026-12-01, group 8): `RunProcess('PCB:Zoom')` with no
parameters does not wait for a click, as the item and the plan had it: it opens Altium's
"Zoom Value (0.001x..4x)" box (`TStringEditDialog`, modal, on the second screen here, not
over the main window) and the script waits on it. The code and Altium win over the plan's
figure. The run's watch answers only message boxes (`#32770`, `TMessageForm`, the run
parameters form: `sandbox.altium_dialogs`), so the box stayed; Altium was not hung (a modal
loop), so the recovery ran, its Stop and three probe runs queued behind the box, and the
result said `recovered` false with no window named. `dismiss_dialog` on the box freed
Altium at once (the probe, by hand).

Fix: where the recovery fails, `_recover_wedged` closes the topmost modal dialog of
`get_altium_windows`' list, the resident bridge's form skipped (`blocking_dialog`), as
`dismiss_dialog` does (`WM_CLOSE`, shared `_close_dialog`), once, then one more recovery;
`recovery.dialog_closed` names it (class, title, closed) and the diagnosis says the dialog
held the script and the script went on from there. Where Altium stays stuck (not
responding, or the recovery failed) the result gains `altium_windows`: `front` (class and
title of Altium's window in front: its topmost dialog, else its main frame) and `dialogs`
(class, title, modal, and the text of a Windows message box; no picture, no rectangle), the
resident form left out (`wedge_view`); also on "Altium never started the script" when a
dialog is open. One line in the tool's description on `PCB:Zoom` and `Client.SendMessage`,
one in its Returns: +204 characters (7,319 to 7,523 in the docstring).

Test before: `tests.test_live_script_wedge` (new, live, a copy of the SpiritLevel-SL1
board) failed with "'TStringEditDialog' not found in 'null' : the window holding the script
is not named", the result `executor_wedged` true, `recovery` {recovered false, attempts 3},
98 s. After: that test OK (1, 83 s: the box closed, read by Win32, a probe run finishes,
`recovered` true after 4 attempts); 3 new offline tests in `test_screenshot_target`; the
offline set of `tests.yml` 1008 tests OK. `test_live_windows`'
`test_a_sandbox_script_leaves_the_foreground_where_it_was` fails (Altium in front about
320 ms) on this change and the same on `HEAD`'s code, run apart: not from this fix.

Decided 2026-12-06 by the run, not the owner: the window "in front" is Altium's topmost own
window, not the system's foreground window, because the server hands the foreground back to
the user's program during a run (another program's title must not be reported) and
Altium's thread named no active window then. Decided 2026-12-06 by the run, not the owner:
the recovery closes only a modal dialog, because a modeless one does not hold a script, and
only after the three plain recovery attempts fail, as the plan has it. Not met: a command
that does wait for a click in the view shows no dialog, so it is named by its main frame
only and the recovery still fails there.

Fixed in `4e9bcd2`, released in `build-20261206-133918`.

Held 2026-12-06: build 0.8.0-20261206-133918, findings 2026-12-06 (the entry of that build), point 1: a script `ResetParameters; RunProcess('PCB:Zoom')` (timeout 60) on a board
gave "no result after 60 s", `recovery` {recovered true, attempts 4, `dialog_closed`
{TStringEditDialog, "Zoom Value (0.001x..4x)", closed true}}, the diagnosis naming the
dialog; after it `get_altium_windows` listed only the resident form and a probe script ran,
about two minutes in all. The box opened on the second screen, not over the main window,
and was found there. A stuck run (`Sleep(90000)`, timeout 20) gave "Altium is not
responding", `executor_wedged` true and `altium_windows` {`front` the main window
(TDocumentForm), `dialogs` []}; Altium came free by itself after the sleep. A command truly
waiting for a click in the view was not reachable as a stuck case:
`RunProcess('PCB:PlaceVia')` returned at once and the next script ran, so the "Not met"
above stays untried.

### A99 - A script that changes objects inside the `BoardIterator` that finds them runs without end - CLOSED 2026-12-06

Sorted out of the entries of 2026-11-25 (fifth), point 4; 2026-11-30 ("silkscreen of a dense
four-layer board", point 1; "a board made smaller", point 1; "silkscreen and design rules",
point 4), build `0.7.0-20261115-172812`: four sessions. A modify (`BeginModify`, a property
or `MoveToXY`, `EndModify`) re-inserts the object and the iterator meets it again: 2000
passes over the same two pads; 275,148 iterations on 251 vias until the loop guard (110 s);
100,685 moves of 20 texts, thrown off the board, until the guard; 3000 passes, 30k
characters returned. Success reported where the script's own bound stopped it. The loop
guard worked as described. Workaround, held each time: collect the targets first (a
`TInterfaceList`), destroy the iterator, then change them.

Proposed by the entries: a line in `run_altium_script`'s description, or a lint warning on a
modify inside a `BoardIterator` loop. Not decided.

Met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`, three sessions: a loop changing a free pad's `X`
(findings 2026-12-01, "a second board of a project group placed", point 4: 11,800 log lines, a 131k-character
result the caller could not read); `MoveToXY` of pads ("a rule's scope tested", point 7, the
guard skipping the script's later loops); and on rules, `Scope1Expression` set between modify
notices inside a `BoardIterator` over `eRuleObject` (findings 2026-12-02, "a board's nets named", point 5:
about 15,000 lines, 992k characters, later rules not reached). The guard held each time;
collecting first, then changing, worked. Its lint warning is planned in the run of 2026-12-01
(group 6).

Fixed 2026-12-05: `run_altium_script` warns, and does not refuse, on a modify inside a loop
that an iterator's `NextPCBObject` drives. The modify is `.BeginModify`, `.MoveToXY`, a
`PCBM_BeginModify` notice, or `Scope1Expression` set; the loop is a `while ... do` or a
`repeat ... until` whose own statements (not a loop nested in it) call `.NextPCBObject`,
with the modify anywhere in its body, a nested loop's included. The warning names the line
of the modify and of the loop and the workaround: collect the targets first (e.g. in a
`TInterfaceList`), destroy the iterator, then change them. One warning per script, at the
first modify, in the same `warnings` list as A48's (`sandbox.iterator_modify_warnings`,
called beside `removal_notice_warnings`); `skip_lint` skips it. A script that collects in
the iterator loop and changes in a later loop over the list, as in the workaround, is
silent. The description is not changed (0 characters): the warning carries the workaround.

Decided 2026-12-05 by the run, not the owner: only a loop driven by `NextPCBObject` is
looked at, a `for` loop or a schematic iterator not, and only the four forms the item names
count as a modify (`MoveByXY` and a bare property set with no modify notice do not), because
a warning that fires on a correct script gets ignored, and these are the forms met in the
sessions; one more form is one more word in the pattern.

Decided 2026-12-05 by the run, not the owner: one warning per script, at the first modify,
because the fix is the same for every loop and A48's warning is one per script too.

Test before: `tests.test_sandbox`, the new `IteratorModifyTest` (14 tests, errors=14:
`AttributeError: module 'sandbox' has no attribute 'iterator_modify_warnings'`) and, through
`run_altium_script` with Altium faked,
`RunScriptWarningTest.test_modify_inside_an_iterator_loop_runs_and_warns` (the script ran
and reported success with no warning: `KeyError: 'warnings'`); `RunScriptWarningTest` 6
tests, FAILED (failures=1, errors=1).

Test after: `IteratorModifyTest` 14/14 and `RunScriptWarningTest` 6/6 (20 with the existing
ones of the two classes), `tests.test_sandbox` 129/129, the whole list of `tests.yml`
938/938. `IteratorModifyTest` includes the cases that must stay silent: collecting first and
changing after, a modify before or after the loop, a modify in an outer loop outside the
inner iterator loop, a loop with no `NextPCBObject`, a comment or a string. Offline only,
nothing run in Altium: the scenario test runs one script that moves pads inside the iterator
loop and checks that `warnings` names the line and the workaround, and the same job done
collect-first with none.

A known limit: a `while` whose body is one statement holding `if ... else` is read as ending
at the `else`, so a modify after it in that body is not warned.

Fixed in `333475b`, released in `build-20261205-194401`.

Held 2026-12-06: build 0.8.0-20261206-133918, findings 2026-12-06 (the entry of that build), point 5: a script calling `BeginModify`, a property and `EndModify` inside a `while`
loop driven by `NextPCBObject` ran with `warnings` "line 17: BeginModify inside the loop
over an iterator (line 15, NextPCBObject): ... Collect the targets first (e.g. in a
TInterfaceList), destroy the iterator, then change them", the lines right; the same job
done collect-first gave no warning.

### A53 - `run_altium_script`'s lint refuses scripts that run - CLOSED 2026-12-06

(a) 2026-11-18 (second), point 11, and 2026-11-19 (fifth), point 6: a nested `procedure`
with its own `var` block is refused ("'X' is not declared"), the lint reading only the
leading block (declared globally, Altium itself refuses `procedure`: "Unknown identifier").
Workaround: every variable in the leading block, the procedure inlined.
(b) 2026-11-19 (fourteenth), point 2: a script opening several sheets in turn, its groups
balanced at run time, refused with "1 PreProcess but 2 PostProcess call(s)": the lint
counts calls in the text. `skip_lint=True` ran it, no group left open.
A9 (closed) was another declaration fault of the same lint.

Proposed: local; each procedure's `var` block read; for (b), refused only when the text has
fewer `PostProcess` than `PreProcess`; offline tests for both. Not decided.

(c) 2026-11-25 (findings 2026-11-25 (third), point 1), build `0.7.0-20261115-172812`: a
script whose first line is a `{ ... }` comment, its `var` block after it, was refused with
"'Ws' is not declared" for every variable of that block; the comment moved inside `begin`
ran. The lint looks for the leading block only at the very top. Reported as a refusal,
nothing run.

Met again, same build: (b) a script writing into eight sheets in turn, one
`PreProcess`/`PostProcess` pair per sheet at run time, refused with "1 PreProcess but 2
PostProcess call(s)", run with `skip_lint=True` (findings 2026-11-23, "a second board's
project library", point 3); (a) a nested `procedure` refused ("'Tx' is not declared"), then
by Altium ("Unknown identifier: procedure") once its variables were global (2026-11-30,
"silkscreen and design rules", point 5).

Met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`: (b) a script opening one undo group per document
in a loop refused with "1 PreProcess but 2 PostProcess call(s)", run with `skip_lint` (findings 2026-12-01,
"a second board's project made from the first's library", point 2); (a) a nested `procedure`
refused for its locals, then by Altium ("Unknown identifier: procedure", the tool's location
line 2) once they were global (same entry, point 3); again in another session ("'j' is not
declared"; findings 2026-12-02, "four boards of one project group read", point 7); and a local `function`
using `Result` refused ("'Result' is not declared"; "a board's nets named", point 10). Held in
the same lint: `Pin.DM_PartDesignator` refused with "use DM_LogicalPartDesignator", which was
right. Upstream's lint, merged in `ad25` and not released, reads functions and procedures: R1
says whether (a) is left.

Checked 2026-12-05 after the update (R1): upstream's lint, merged, no longer refuses (a) or
(c). Offline, through the lint as `run_altium_script` calls it: a `procedure` after the var
block with its own `var` block passes, and so does a `function` using `Result` and a local; a
leading `{ }`, `(* *)` or `//` comment before the var block passes, the block found after it.
Live, on a copy of Altium's SpiritLevel-SL1 example, the procedure script ran (`success` true,
its result 2). (b) is still refused: one `PreProcess` and two `PostProcess` in the text,
balanced at run time, give "1 PreProcess but 2 PostProcess call(s)" (a pair inside a loop
passes). For group 8: (c)'s offline test does not fail today, and (a) is met; (b) is what is
left.

Fixed 2026-12-05 (Run 2026-12-01, group 8). (a) and (c) are met by the update: upstream's
lint, merged, reads each routine's `var` block and finds the leading block after a comment
(R1's check above). Two offline tests guard them: they passed before the fix, so they are
regression guards written after the fact, not tests of it. (b): the cause was `lint_script`
counting `.PreProcess` and `.PostProcess` in the text and refusing any difference, so a
script balanced at run time (one `PreProcess` and a `PostProcess` in each branch of an
`if/else`, or a pair per document in a loop) was refused with "1 PreProcess but 2
PostProcess call(s)". The fix is the item's proposal: refused only when the text has fewer
`PostProcess` than `PreProcess` (message unchanged). More `PostProcess` than `PreProcess`
runs, with a line in the result's `warnings` (`unmatched_postprocess_warnings`, joined with
the A48 and A99 ones; none with `skip_lint`).

Test before:
`LintAcceptsScriptsThatRunTest.test_a_balanced_pair_per_document_run_time_passes` failed
with "Lists differ: ["1 PreProcess but 2 PostProcess call(s): an edit that is never closed
breaks Altium's undo history"] != []"; the two warning tests errored (no such function).
After: 7 new tests (6 on the lint and the warning, 1 through `run_altium_script`'s result),
the new class and `RunScriptWarningTest` OK (13), the full offline set of `tests.yml` 945
tests OK (938 before).

Decided 2026-12-05 by the run, not the owner: fewer `PostProcess` than `PreProcess` stays a
refusal, because the item proposed it and a group left open is what breaks Altium's undo
(the sandbox closes it at the end and reports `undo_groups_closed`, but the lint stops it
before Altium is called). Decided 2026-12-05 by the run, not the owner: more `PostProcess`
than `PreProcess` is warned of, not passed in silence, because a `PostProcess` with no open
group is closed by nothing, and a result should say the text is unbalanced when the lint no
longer does. Decided 2026-12-05 by the run, not the owner: the tool description is not
changed (0 characters), its "a PreProcess without PostProcess are refused" still holds.

A known limit: the lint counts calls in the text, so a script balanced at run time with more
`PreProcess` than `PostProcess` in it (a `PreProcess` in each branch of an `if/else`, one
`PostProcess` after it) is still refused; `skip_lint=True` runs it and the sandbox closes
any group it leaves open. Offline only, nothing run in Altium: the scenario test runs a
script with one `PreProcess` and a `PostProcess` in each of two branches and checks that it
runs with the one warning, and that a script with a `PreProcess` and no `PostProcess` is
still refused.

Fixed in `ad34870`, released in `build-20261205-194401`.

Held 2026-12-06: build 0.8.0-20261206-133918, findings 2026-12-06 (the entry of that build), point 6: a script starting with a `{ }` comment, its `var` block after it, ran with
no warning; one `PreProcess` and a `PostProcess` in each branch of an `if/else` ran with
the warning "1 PreProcess but 2 PostProcess call(s) in the text: fine if the groups balance
at run time ..."; a `PreProcess` with no `PostProcess` was still refused.

### A37 - `set_pcb_layer_stackup`'s dry run leaves out the existing dielectric's changes - CLOSED 2026-12-06

The 4-layer preset's dry run on a 2-layer board listed in `would_change` only the outer
coppers' thickness (1.4 to 1.378 mil); the call then reported `changed` 15: the existing
core became the top prepreg (type, material, height 60 to 7.874 mil, constant 4.8 to 4.4)
and the new layers' values were set. A dry run that understates what the call does to an
existing layer. Local: `would_change` lists every value the call will write, the kept
dielectrics' included, and the new layers' values under `would_add`; an offline test on that
plan. (2026-11-15, second entry, 3.) For the next run.

Met again 2026-11-25 (findings 2026-11-25 (eleventh), point 3), build
`0.7.0-20261115-172812`: a dry run asking a 2-layer board for a 4-layer stack with explicit
layers gave `would_add` and an empty `would_change`; the real call reported `changed` 18.

2026-12-05 (the run, group 7). Cause: `layer_stack.value_changes` compared only the outer
coppers and the surface layers when the plan added or removed a layer ("which dielectric
Altium keeps is its own"), though the call writes every value of the final list, position by
position, onto the stack as it is after the layers are added and removed; and `would_add`
named a new layer's type and place but none of its values. Fixed: `value_changes` takes the
plan and compares every kept layer, the dielectrics between kept coppers included; a layer
added brings its copper and the dielectric below it, a layer removed takes the dielectric
below it, and the dielectrics that stay are taken in order. `would_add` gains, per new
layer, the copper's thickness and a `dielectric` with the values listed for the one below
it (only the keys given). The description is not changed (0 characters).

Decided 2026-12-05 by the run, not the owner: the dielectric that stays is taken in order
and the new layer's dielectric is the one below it, because that is what the 2-layer to
4-layer call did (the core became the top prepreg, the finding's four values) and the call
writes each value of the list to its position either way, so every `to` is true; only a
`from` for a removal or for a layer added between kept layers rests on the convention, and
the code says so.

Decided 2026-12-05 by the run, not the owner: the new layers' values are under `would_add`
and none of them under `would_change`, because a new layer has no value to change from, as
the item says.

Test before: `tests.test_layer_stack`, the new
`ToolTest.test_dry_run_lists_every_value_the_call_writes` (the tool's dry run of the 4-layer
preset on a 2-layer stack given as data, the bridge faked), 38 tests, FAILED (errors=1):
`KeyError: (3, 'dielectric_type')`, the core's four values absent from `would_change`.

Test after: `tests.test_layer_stack` 39/39 (the old dry-run test, which asserted the core
was left out, changed to the new rule, and one added for a layer removed); the whole list of
`tests.yml` 921/921. Offline only, nothing run in Altium: the scenario test shows a dry run
of the 4-layer preset on a 2-layer board listing the core's four values, and the call's
`changed` matching the count of values listed.

Fixed in `c1492b1`, released in `build-20261205-194401`.

Held 2026-12-06: build 0.8.0-20261206-133918, findings 2026-12-06 (the entry of that build), point 7: `set_pcb_layer_stackup(preset="4_layer_1.6mm_7628", dry_run=true)` on a
2-layer stack listed in `would_change` the two outer coppers (1.4 to 1.378 mil) and the
existing dielectric's four values (type to PrePreg, material to FR-4 7628, 60 to 7.874 mil,
4.8 to 4.4), and in `would_add` two layers, each with its copper thickness (0.689) and a
`dielectric` (Core FR-4 43.1102 4.6; PrePreg FR-4 7628 7.874 4.4); the real call gave
`changed` 15, `differences` [], the stack read back as asked. The dry run's 16 values
against the call's 15, and both `would_add` entries saying `above` "Bottom Layer", are
A140.

### A135 - Two wordings of group 7's fixes: the `designators` description narrower than the server, the `delete_at` warning plural for one - CLOSED 2026-12-06

Sorted out of the entry of 2026-12-06 (fifth, the scenario test of build
`0.8.0-20261206-115024`), points 5 and 6, on A23's and A68's fixes, a point their tests
never had. (a) `get_unrouted_connections`' `designators` description said "An end on a
pad's centre is named", while the server names the pad under an end: a connection's end as
Altium gives it lay 0.08 mil from the pad's centre (script read) and was named. The
behaviour is the better one; the description was narrower than it. (b) `edit_schematic`'s
`delete_at` warning read "operation 1: 1 more no_erc at that point remain; repeat the op to
remove them" for one object left.

Decided 2026-12-06 by the run, not the owner: the description says the pad under an end is
named; the warning says 'remains'/'remove it' for one; taken into group 8 of Run
2026-12-01, test first (offline: the description text and the warning string), its own
test its proof, because both are one-line wording fixes of this run's code.

Cause: (a) the sentence was written from A23's first case, an end exactly on the centre,
and not widened when the naming became "the pad under the end"; (b) the script's warning
was one string with the plural fixed ("remain", "them"), built whenever more than one
object was found, so the common case, one left, read wrong. Both are text only; no
behaviour changes.

Fix: (a) the sentence in `main.py` reads "The pad under an end is named (from_pad,
to_pad) however you read.": the description is 4 characters shorter, none added. (b) in
`schematic_utils.pas`, the `DELETE_AT` branch gives "1 more <kind> at that point remains;
repeat the op to remove it" when one is left (`n = 2`) and keeps the plural for more
(`n > 2`). The live test `test_live_delete_at_one` looks for "1 more" and "repeat" and
holds on the new wording; it was not run (no Altium call, as the item says).

Test before: `tests.test_tool_docs` (+1) and `tests.test_sch_edit` (+2, class
`DeleteAtWarningTest`, the warning's text read from the script's source, which cannot run
offline), offline, 30 tests, 2 failed on the old code. The description's: AssertionError:
'The pad under an end is named (from_pad, to_pad)' not found in the description, which
still read "An end on a pad's centre is named (from_pad, to_pad) however you read". The
warning's: AssertionError: "' at that point remains; repeat the op to remove it'" not
found in the `DELETE_AT` branch, which read "' at that point remain; repeat the op to
remove them'" (the plural-kept test passed, as it should). After: the same two modules, 30
OK; the offline set of `tests.yml`, 1012 tests OK.

Fixed in `8c8255f`, released in `build-20261206-133918`.

Held 2026-12-06: its own offline tests (`test_tool_docs`, `test_sch_edit`), the proof its
status named, 30/30 on `8c8255f`, and the offline set 1012/1012 in group 8's pass on build
0.8.0-20261206-133918, which carries the fix; `test_live_delete_at_one` 1/1 there too.

### A136 - Four recipes run by group 8's scenario test say other than they did, and none has its Proved by line - CLOSED 2026-12-25

Sorted out of the entry of 2026-12-06 (sixth, the scenario test of build
`0.8.0-20261206-133918`), point 8: the six recipes marked "Proved by: not run yet" in
`docs/recipes.md`, each run once as written on a copy. Lettered as point 8's parts:
(a) "A100 (a), (b)": ran, the coordinate right (`46200000`), but the text it prints is
`4620`, not the `4620.00` the section's "Result" line gives (`FmtNum` drops trailing
zeros).
(b) "A100 (e)": ran (a track count), but its premise did not show on this build: right
after `run_drc` the board stayed `GetCurrentPCBBoard` (no report opened, A96's fix). The
recipe's text gave the same premise (from 2026-11-14).
(c) "A100 (g)": ran, the full-circle arc added (count 1 to 2, radius 2.5, width 5, 0 to
360, read back), but at Altium's absolute (1000, 1000) mil, off a board whose origin lies
elsewhere: the recipe does not say its coordinates are absolute; `Brd.XOrigin` / `YOrigin`
added would put it on the board.
(e) "A114 (a)": ran (a clearance rule's net scope 0 before, 2 after), but it names
`eNetScope_DifferentNets` as another value: "Undeclared identifier" on AD25. Altium's names
are `eNetScope_DifferentNetsOnly` (0), `eNetScope_SameNetOnly` (1) and `eNetScope_AnyNet`
(2) (`eNetScope_SameNet` not tried).
Held as written: "A64 (d)" (8 (d), A64's Held line) and "A114 (b)" (8 (f), A114's Checked
line). All six then read "Proved by: not run yet".

Decided 2026-12-06 by the run, not the owner: taken into group 8 of Run 2026-12-01, its own
test (`test_recipes`) its proof, because each is a wording fix of this run's recipes.

Cause: the six recipes were written from the items' records and marked "not run yet"; the
scenario test ran them and found three wordings that were not what ran (the printed text,
the arc's absolute position, an undeclared constant), a premise that no longer shows, and
no line recording the run.

Fix, in `docs/recipes.md` only (no tool description, no server code): (a) A100 (a), (b)'s
"Result" line reads `46200000|4620`; (b) A100 (e) notes that its premise did not show on
the build; (c) A100 (g)'s text says its coordinates are absolute, and its arc's centre is
`Brd.XOrigin + MilsToCoord(1000)` and `Brd.YOrigin + MilsToCoord(1000)` (this form not run:
its Proved by line says the run was at the absolute position); (e) A114 (a) names AD25's
three values with their numbers, and that the shorter `...DifferentNets` is undeclared;
and all six sections' "Proved by" lines now name the scenario test of build
`0.8.0-20261206-133918` and what it showed.

Test: `tests.test_recipes`, offline, no Altium call (extended by 6 tests, each of which
lints the file: no `eNetScope_` name outside AD25's three; none of the six left "not run
yet"; each of the six has a Proved by line naming the build; the numbers' Result line;
the arc recipe's "absolute" and its origin terms; A100 (e)'s "did not show"). The proof
comparison of each script with the live test's now leaves the six out, and the check that
some recipe is "not run yet" went: none is.
Before, on the old file: 12 tests, 6 failed (11 failures counting the sections), e.g.
AssertionError: 'Result: `46200000|4620`' not found in "A100 (a), (b) - numbers ... Result:
`46200000|4620.00` ..."; AssertionError: {'eNetScope_AnyNet', 'eNetScope_SameNet',
'eNetScope_DifferentNets'} not less than or equal to {'eNetScope_SameNetOnly',
'eNetScope_AnyNet', 'eNetScope_DifferentNetsOnly'}; AssertionError: '0.8.0-20261206-133918'
not found in "not run yet. ...". After: the module 12 OK; the offline set of `tests.yml`,
1018 tests OK.

Decided 2026-12-06 by the run, not the owner: the six recipes the scenario test ran are
left out of `test_recipes`' match against a live test's script, and the check that some
recipe still reads "not run yet" is dropped, because the scenario test, named in each
"Proved by" line, is their proof and no live test runs them. Decided 2026-12-06 by the
run, not the owner: A100 (g)'s "Proved by" says the check ran the arc at the absolute
place and that the form with the board's origin was not run, because that is what ran.
A114 (a)'s text keeps that `eNetScope_SameNet` was not tried, as the check has it.

Fixed in `65b38f0`, released in `build-20261225-115647`.

Held 2026-12-25: its own offline test (`tests.test_recipes`), the proof its status named,
in the offline set, 1056/1056 on the merge that build 0.8.1-20261225-115647 carries; and the
scenario test of that build (findings 2026-12-25, point 3) ran A100 (g) as written now, the
form its "Proved by" line says was not run: the arc at (1000, 1000) mil from the board's
origin, on the board, radius 2.5, width 5, 0 to 360. The recipe's line still says that form
was not run (A147 changes the same recipe).

### A137 - `run_altium_script`'s `dialogs_dismissed` reads 0 when the query compiler's box was answered - CLOSED 2026-12-25

Sorted out of the entry of 2026-12-06 (sixth, the scenario test of build
`0.8.0-20261206-133918`), point 2, in A32 (f)'s own path: a script that only opened a board
whose saved rule scope Altium's query compiler could not compile gave `error` "query
compiler error", the box answered and the run recovered at the first attempt, but the
result's `dialogs_dismissed` read 0 while its `dialog_snapshots` lists the box's picture.
The error itself was reported; the count says less than what was answered.

Decided 2026-12-06 by the run, not the owner: taken into group 8 of Run 2026-12-01: the
count says what was answered, test first (offline where it can), its own test its proof;
if the count is by design (the box closed by the recovery, not by the run's watch), the
item closes as usage with one line why. Because it is small and in A32 (f)'s own path.

Cause: not by design in the item's sense. The run's watch itself answers the box (Cancel,
`sandbox.answer_dialog`) and lists its picture, then stops watching; the recovery only
stops the debugger after. But `dismissed`, behind `dialogs_dismissed` and
`dismissed_dialog_titles`, held only the other boxes the watch closed after 6 s, never the
script-error box (`... Continue execution?`, or the Error box of a syntax error), so every
query compiler, compile or run-time error read 0.

Fix, in `server/main.py` (`run_altium_script`'s watch): the error box it answers is added
to `dismissed`, so the count and the titles name it (`"X2"` for that box). No tool
description changed; the result grows by the one title.

Test: `tests.test_sandbox.RunScriptErrorBoxCountTest`, offline, Altium faked: the query
compiler's box comes up after the launch and is answered; the result must say "query
compiler error", one picture, `dialogs_dismissed` 1 and the title. Before, on the old
code: AssertionError: 0 != 1 (`dialogs_dismissed` 0, `dismissed_dialog_titles` [],
`dialog_snapshots` one picture, as the scenario test had it). After: OK; the offline set
of `tests.yml`, 1019 tests OK. No live check: the offline test reaches the count.

Fixed in `68358db`, released in `build-20261225-115647`.

Held 2026-12-25: its own offline test (`tests.test_sandbox`), the proof its status named,
in the offline set, 1056/1056 on the merge that build 0.8.1-20261225-115647 carries; and the
scenario test of that build (findings 2026-12-25, point 2), in Altium: a board whose rule
scope the query compiler cannot compile, opened by script, gave "query compiler error",
`dialogs_dismissed` 1, title "X2", one picture, recovered at the first attempt.

### A150 - `render_sheet` draws a CJK character as an empty box - DECIDED AGAINST 2026-12-25

Sorted out of the entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-115647`), point 7. A CJK character in a parameter is drawn as an empty box;
Greek, the micro sign and plus-minus are right, and the text on the sheet read back right.
Reported as success. Small.

Proposed: usage, or not taken, unless a design needs such text. Not decided.

Decided 2026-12-25 by the owner: not taken. The text on the sheet itself is right; only
`render_sheet`'s picture shows the box.

### A147 - Two recipes in `docs/recipes.md` mark every open PCB document and PcbLib modified, not only their own board - CLOSED 2026-12-25

Sorted out of the entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-115647`), point 4. Recipe A100 (g) run on one board, reported as success,
marked four unrelated open documents modified. Isolated on three copies, the flags read
after each statement: an empty `PreProcess`/`PostProcess` marks none; `Brd.AddPCBObject`
marks its own board only; `PCBServer.SendMessageToRobots(Brd.I_ObjectAddress, c_Broadcast,
PCBM_BoardRegisteration, A.I_ObjectAddress)` marks every open PCB document and library. The
object itself is only on its own board. The harm is the next step: a "save all", or a save
question answered Yes, rewrites files nobody edited.
With `Brd.DispatchMessage(Brd.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration,
A.I_ObjectAddress)` in its place only the own board was marked; whether it does all the
first form does (undo, for one) was not checked.
A second recipe there has the same line for a region (not run). The server's own scripts
hold the same call for an added object in 16 places (`pcb_utils.pas`, `pcb_layout.pas`):
`place_vias` with one via did not mark the witnesses, why is not known, and the other tools
were not checked.

Proposed: local. First a live test, two other boards or libraries open as witnesses, over
the tools that add an object (tracks, regions, polygons, rules, footprints), to know
whether it is the recipes alone; then the recipes on `DispatchMessage` once undo is
checked, and A100 (g)'s "Proved by" line saying the form with the origin ran (A136). A tool
that has the fault goes upstream too. Not decided.

Fixed in `745bc23`, the recipes only. What marks them is the document in front, found by
probes on copies with the flags read after each notice: `PCBServer.SendMessageToRobots` with
`PCBM_BoardRegisteration` marks, beside its own board, the PCB document or library in front;
with a schematic in front, every open one (a document opened and never shown too); with its
own board in front, none. That is why `place_vias` marked nothing: a PCB tool brings its
board in front before its script runs (`FocusBoardByPath`, `FocusBoardForCommand`).
`Brd.DispatchMessage` marked its own board only in every case.
Undo does not depend on the notice: an arc added while a schematic was in front was not
taken back by Undo with either form, and with its board in front it was, with both, Redo and
a save and reopen holding. So A100 (g) brings its board in front and sends `DispatchMessage`;
A114 (b) sends `DispatchMessage`, and says that Undo does not bring the rule back (neither
form, in front or not); A64 (d)'s line on adding a primitive names `DispatchMessage` too (a
track added so held after a save and a reopen). A114 (a), whose notices are
`PCBM_BeginModify` and `PCBM_EndModify`, marks its own board only and stays as it was.
A100 (g)'s "Proved by" line now names a run with the origin (A136).
Live test `tests/test_live_other_documents_unmodified.py`, a schematic in front and another
board and a library open: 12/12 pass in AD25; before the fix A100 (g) and A114 (b) fail, all
three documents marked. The tools run there and passing with no change: `place_vias`,
`place_copper` (each kind), `place_polygon_pour`, `place_cutout`, `route_track`,
`route_path`, `create_pcb_rule` (added, replaced, at priority 2), `modify_pcb_objects`,
`delete_pcb_objects`, `create_footprints_batch` (a body on the footprint shown). So nothing
goes upstream. Not run: `place_label_block`, whose script sends the same notice, and
`place_copper` by `layout`. The test is skipped while a board or library not its own is open,
as the fault would mark it. Released in
`build-20261225-223905`.

Held 2026-12-25: the scenario test of build 0.8.1-20261225-223905 (findings 2026-12-25,
second entry, point 3): with another board, a `.PcbLib` and four unrelated PCB documents
open, recipes A100 (g) and A114 (b) as written, a schematic in front, and a track added to a
footprint as A64 (d) says, the library in front, each marked its own document only; one Undo
took the arc back and Redo brought it again. `place_vias` marked no other document either.
`place_label_block` and `place_copper` by `layout` were not run there.

### A142 - `get_schematic_data` reads the focused project, not the one just compiled, and names neither - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-06 ("a second project's sheets edited", point 1), build
`0.8.0-20261206-133918`. Two projects open, the first one's board in front;
`get_erc_violations(project_path=<second>)` compiled the second, then `get_schematic_data`
for three designators both projects use, called twice, returned the first project's parts
with their sheets' paths. Reported success; nothing in the result names the project read
but those paths. Worked around by reading the second project's parts by script, through
`OpenSchDoc` on its sheet paths. A67 (g)'s fix (held) and A132 take the compiled project to
be the focused one: here it was not, the other project's board staying in front. Near A67
(e), the board tools that read the focused board and name none.

Proposed by the entry: a `project_path` argument, or the project read named at the
result's top. Not decided; the owner's word on new arguments (the intro, 2026-11-22) bears
on it.

Decided 2026-12-25 by the owner: the project read is named in the result; no
`project_path` argument. Taken into the run of 2026-12-25.

Decided 2026-12-25 by the run, not the owner: the description says that bringing another
project's document to the front in Altium changes the focused project, and does not name
`focus_document`, because that is a command of the bridge and no tool a caller has. An empty
read also gets `project_path` above its message, as the item's "components found or not".

Cause: `GetSchematicData` reads `DM_FocusedProject`, a compile with `project_path` does not
focus the project it compiles while another project's document is in front, and the reply
held the components alone. Fix: the script's reply is `{project_path, components}`, and
`get_schematic_data` puts `project_path` at the top of its result, designators found or not;
the empty read's message is as before. Its description grew by two lines on this.

Test before, `test_the_result_names_the_project_read_not_the_one_compiled` in
`tests/test_live_schematic_data_message.py`, AD25: "the result does not name the project
read: its keys are ['components', 'missing_designators']". After: the module's 4 live tests
pass, and the offline 1060. The module's empty-sheet test first failed on the same cause,
a library in front, on its own check that the compile had focused its project, before the
call under test: its project now has a board, shown before the compile. The change to
`tests/test_altium_script.py` (the reply's new shape) was not run: it asks for Enter at the
keyboard. Fixed in `cab306c`,
released in `build-20261226-004526`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26, point 1):
two projects with the same designators, the second compiled with `project_path`, the first
one's board in front: `get_schematic_data` gave the first as `project_path`, matching each
part's sheet, also with no designator found; with the second one's board in front it named
the second.

### A138 - `run_drc` names a rule scope's query compiler box only as a message waiting for an answer - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-06 (sixth, the scenario test of build
`0.8.0-20261206-133918`), point 3, near A32 (f). On a small 2-layer board given a hole-size
rule whose saved scope Altium's query compiler cannot compile (the board opened with no
box), `run_drc` met the compiler's box at the check and failed with "Altium is showing a
message during 'run_drc' that waits for an answer: 'X2' (#32770, buttons: OK, Cancel): )
expected at Line:2, Char:56. Continue execution?", nothing saying it is the query compiler
on a rule scope (the wording `run_altium_script` has since A32 (f)).
`answer_altium_message("OK")` twice brought the same box back each time
(`another_message`); `Cancel` let the check finish. Not reported as success.

Proposed: local; `run_drc`'s message names the box as A32 (f) does (Altium's query compiler
on a rule scope: fix the scope), and says that `Cancel` lets the check go on. Not decided;
for the next run.

Decided 2026-12-25 by the owner: `run_drc` presses Cancel on that box itself, and the
result warns that a rule's scope did not compile, so that rule cannot be taken as
checked. Taken into the run of 2026-12-25, with A139.

Decided 2026-12-25 by the run, not the owner:
- The box is cancelled from the moment the command's script runs, the board's opening
  included, because Altium raised it there, before the Design Rule Checker dialog, on the
  test's board. A box open before that is another's, and is left.
- At most 20 boxes a call, because a name no scope knows can fail again for every object;
  the next one is left open and named, as any other message.
- The rule is not named: neither the box nor the reply tells which, and trying each scope
  would raise more boxes.

Cause: `run_drc` knew only Altium's repour message; every other box with choices was left
open for the caller. Fix: `drc.ScopeBoxes`, the command's watcher, posts Cancel to a
`#32770` of Altium's whose text ends in "Continue execution?" (found and cancelled by
`pcb_query`'s own functions), and the result gains `scope_warning`: a rule's scope did not
compile, so that rule cannot be taken as checked, with Altium's text. The description of
`run_drc` grew by two lines on it (125 characters).

Limit, seen on AD25: Altium raises the box once each time the board is opened. A second
`run_drc` on the open board met no box and gave no warning, and warned again after the
board was closed and opened; so a board whose box another tool answered at its opening
gives none either. `scope_warning` says so.

Test before, `DrcCompilerBoxTest` in `tests/test_live_query_compiler_dialog.py` (a copy of a
small example board, a saved hole-size rule with a bad scope, `rules=["Hole Size"]`), AD25:
"the compiler's box was left up", with this item's message, `success` false. After: 1/1, the
filter applied, the report gone, the bad scope still on the board. Offline 1072/1072 (12 new
in `test_drc`, with A139). Not run after the change: `QueryCompilerDialogTest`, whose setup is
now a function both classes use (the host was under 450 MB free). Fixed in `fc963cc`,
released in `build-20261226-004526`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26, point 2):
a board not yet open, its saved hole-size scope not compiling, `rules=["Hole Size"]`: no box
left, `ran` true, `scope_warning` given, the filter applied, the report gone from the folder.
A second run on the open board was silent, as the warning says. With 22 such rules the check
finished too; that the warning speaks of one rule is A156.

### A122 - `route_path` with via size and hole 0 places a via with no ring and its check passes it - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-05, point 4, the scenario test of build
`0.8.0-20261205-114339`, small; the tool is upstream's, new in the update (A84).
`route_path` with `via_size` and `via_hole` left at 0 took the board's routing via style
rule's preferred values and placed a via 15 mil across with a 15 mil hole (no annular ring);
`check` passed it, no warning, `success` true. The rule was the board's own odd one, but a
via no fabricator can make went in silently.

Proposed: a warning, or a refusal, when a via's hole is not smaller than its diameter,
whichever way the values came. Not decided.

Decided 2026-12-25 in the plan, not the owner: a refusal, not a warning, nothing left on
the board, because no fabricator can make such a via and other tools here refuse the
same sizes already. Taken into the run of 2026-12-25.

Cause: `GeoRoute` (`pcb_utils.pas`) placed each via with the sizes given or the rule's and
never compared hole with diameter; `route_path` (`main.py`) passed two such arguments on.
Only `route_path` calls `GeoRoute`: no other tool is affected.

Fix: both given as arguments, `route_path` refuses before Altium, a dry run too.
Otherwise `GeoRoute` compares each via once it is on the board, takes the whole route off
in the same undo step and gives both sizes and where each came from (argument, the rule by
name, or the default with no rule). The description says so (99 characters longer). No new
argument.

Decided 2026-12-25 by the run, not the owner: a refused via leaves out `AnalyzeNet`,
because with it the refusal still split the net's other tracks on the test board (8519
tracks, arcs and vias before, 8603 after), and nothing was routed. A placed route and
`undo_on_violation` call it as before; whether a route taken off by `undo_on_violation`
leaves such splits was not looked at.

Before: `tests.test_bridge_json`'s new test, real call and dry run, failed ("True is not
false", the dry run's plan returned as success); live, `LiveRouteViaHoleTest`
(`test_live_route_layers`), on a copy of SL1 whose via style rules prefer a hole as large
as the via, "the board's copper changed", the reply a success with a via of size 35.4331,
hole 35.4331. After: that class 3 of 3 (every track, arc and via of the board the same
before and after both refusals; a 24/12 via still placed),
`test_live_other_documents_unmodified`'s `test_route_path` 1 of 1, offline 1073 of 1073.
A dry run with a size from the rule still says no via size. Fixed in `4a0e25e`,
released in `build-20261226-004526`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26, point 4):
a hole equal to and larger than the diameter from the arguments (one a dry run), both from
the rule, and one of each: all refused, each value with its source; tracks, arcs, vias and
the sum of their coordinates the same before and after. What it left: the refusal's message
can name a wrong value and the board stays marked modified (A155); and the question on
`undo_on_violation` is answered: such a route does leave splits (A154).

### A153 - `replace_component`'s reply is about 2,400 characters a part, costly for a batch - CLOSED 2026-12-26

Sorted out of the second entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-223905`), point 6. Twelve parts replaced in one call returned 29,000
characters, much of it pins that did not move, text boxes and empty lists. Fine for one part.

Proposed: local: empty lists and pins that did not move left out, or counted, when a call
replaces several parts; the shown texts' boxes only where two overlap. Not decided.

Decided 2026-12-25 by the owner: taken into the run of 2026-12-25, the reply made smaller.

Decided 2026-12-25 in the plan, not the owner: smaller for one part as for several,
because the token rule (the intro, 2026-11-22) wants a result small by default; what is
left out is in the run's *Items*.

Cause: the report gave every pin, every pair of pins, every shown text and every empty list.
Fix, in `sch_edit.replace_report`, for one part as for several: an empty list is left out; a
pin with the same place, direction and name is only counted (`pins_unchanged`); `pin_spacing`
gives the changed pairs, `spacing_changed` staying; `shown_texts` only the texts in
`overlapping_texts`; every warning stays. The description's lines on them follow (3,529 to
3,525 characters), as does `README.md`. A ten-pin part with one pin moved: the reply went from
10,430 to 2,516 characters (offline, `indent=2` as sent).
Before: `test_sch_edit`, 40 tests, 6 failures and 1 error, among them `test_report_in_mil`
(`Lists differ`: both pins given, not the moved one) and `test_a_pin_renamed_or_turned_is_listed`
(`KeyError: 'pins_unchanged'`). After: offline 1,075 tests OK; live
`test_live_replace_component` 4 OK, `test_live_replace_wires` 14 OK.

Decided 2026-12-25 by the run, not the owner: the empty-list rule covers every list in the
report (`new_footprints`, `pins`, `pin_spacing` and `overlapping_texts` too), and a null stays,
because null says "not known" where an absent list says "none".

Decided 2026-12-25 by the run, not the owner: `pins_unchanged` is given as 0 when every pin
changed, and left out in a mirrored part's dry run, where every pin is listed, because a count
is a true value only where the new positions are known.

Fixed in `ea314d4`,
released in `build-20261226-004526`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26, point 9):
the same twelve parts in one call, 29,000 characters before, 22,400 now, about 1,870 a part,
nothing a reader needs missing (moved pins, wires, reasons, the one warning). Not covered: a
part with many pins, in Altium. The indentation left in the reply is A105 (i).

### A154 - `route_path` with `undo_on_violation` leaves the net's other tracks split and reports the route as taken off again - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-004526`),
point 5; the question A122 left open. On a copy of a larger example board (8519 tracks, arcs
and vias), a ground route in an empty place, refused for its width: 8229 tracks before, 8313
after, all 84 new ones on that net (279 to 363), arcs and vias the same. Two `PCB:Undo` did
not take them back. Reported as "taken off again (undo_on_violation)", and the description
says nothing of it is left: a success with a wrong result. Not met on a small board: a route
begun in the middle of a track and refused for a short left that net's six tracks and the
board's counts as they were.

Likely cause, not checked: `GeoRoute` (`pcb_utils.pas`) calls `Board.AnalyzeNet` after every
route but one refused for its via, so also after one it took off again. `pcb_layout.pas`
already avoids that call for `Net.Rebuild` (its comment: analyzing removes every connection
of the net and joined straight track segments).

Proposed: local; the cause confirmed first, then no `AnalyzeNet` after a route that was taken
off, as A122's refusal has it.

Decided 2026-12-26 by the run, not the owner: taken into the run of 2026-12-25, its own
test its proof, because it is small and in the files this run changed.

Cause, confirmed: `Board.AnalyzeNet` in `GeoRoute` splits the net's other tracks. A placed
route did the same, unsaid: on a fresh copy of the example board a clean route of 3 objects
took the ground net from 375 tracks, arcs and vias to 462 instead of 378, 47 of the old ones
gone.
Fix: `GeoRoute` calls `Net.Rebuild` for a route that stays, and neither for one taken off.
A live read shows the ratsnest line a placed route connects gone after it. `GeoRoute` had the
only call of `AnalyzeNet` in `server/AltiumScript`; no other caller is left.
Before (`LiveRouteTakenOffTest`): taken off, `AssertionError: 459 != 375 : the net's copper
changed`; placed, `AssertionError: Tuples differ: (462, 47) != (378, 0)`. After: the class's
5 tests OK, `LiveRouteViaHoleTest` 3 OK, offline 1,075 OK.
`test_live_other_documents_unmodified` (its `route_path` case) was skipped: it does not run
while documents that are not its own are open. Fixed in
`3e7aa03`, released in `build-20261226-013137`.

Held 2026-12-26: its live tests in `LiveRouteTakenOffTest` with the build's code: the net's
tracks, arcs and vias the same after a route taken off, and only the route's own added after one
that stays (the class and `LiveRouteViaHoleTest` 8/8 together, `LiveRouteLayersTest` 3/3).
The scenario test was not run on this build.

### A155 - `route_path`'s refusal of a via with no ring can name a wrong diameter, and one of a rule's values leaves the board marked modified - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-004526`),
point 6, small; the refusal itself is right (A122, closed). `via_hole` 22 with the rule's
diameter 15 says "its diameter 22 mil (routing via style rule ...)"; `via_size` 10 with the
rule's hole 23.622 says "its diameter 23.622 mil (via_size argument)". Altium seems to raise
the via's size to its hole, and the message reads the via. A refusal of values from the rule
also leaves the board marked modified, though nothing was left on it.

Proposed: local; the message names the value asked for (the argument's or the rule's), not
the via's after Altium raised it; the modified flag is put back as it was found when nothing
was left on the board.

Decided 2026-12-26 by the run, not the owner: taken into the run of 2026-12-25, its own
test its proof, because it is small and in the files this run changed.

Cause: the message read the via's sizes after Altium had raised its diameter to the hole, and
adding and removing the route left the document marked modified.
Fix: the message gives the values asked for (the argument's, else the rule's preferred, else
the default); when the route was taken off, for a via with no ring or by
`undo_on_violation`, the modified flag is put back as it was found.
Before: `via_hole` alone, `AssertionError: 42.433 != 35.4331` (the diameter named);
`via_size` alone, `AssertionError: 23.622 != 21.622`. After: both OK, the board found
unmodified left unmodified after each refusal, in `LiveRouteTakenOffTest` (5 OK).
Fixed in
`3e7aa03`, released in `build-20261226-013137`.

Held 2026-12-26: its live tests in `LiveRouteTakenOffTest` with the build's code: the values
asked for named, `via_hole` alone and `via_size` alone, and the board left unmodified.
The scenario test was not run on this build.

### A156 - `run_drc`'s `scope_warning` speaks of one rule where several scopes may not compile - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-004526`),
point 2, small. On a board with 22 rules whose scope does not compile, `run_drc` finished and
warned of "a rule's scope" and "that rule"; a script opening that board met one box for all
22. A reader who corrects one takes the rest as checked.

Proposed: local; "at least one rule" in the warning, and the description's line on it the
same.

Decided 2026-12-26 by the run, not the owner: taken into the run of 2026-12-25, its own
test its proof, because it is small and in the files this run changed.

Cause: the warning was written for the one box of one bad scope. Fix: `ScopeBoxes.warning`
says that at least one rule's scope did not compile, so any rule with such a scope cannot be
taken as checked. The description's two lines say the same, at the length they had.

Test before, `test_the_compilers_box_is_in_the_result` (`tests/test_drc.py`): "At least one
rule's scope did not compile" not found in "A rule's scope did not compile, so that rule
cannot be taken as checked ...". After: offline 1079/1079, and `DrcCompilerBoxTest` 1/1 on
AD25. Fixed in
`1190ade`, released in `build-20261226-013137`.

Held 2026-12-26: `test_the_compilers_box_is_in_the_result` (offline 1079/1079) and
`DrcCompilerBoxTest` in Altium with the build's code. A board with several such scopes was not
run again.
The scenario test was not run on this build.

### A157 - `run_drc` can take a report file made up to 2 s before the call as its own check's - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-004526`),
point 3, small, near A5 (closed). An earlier `.drc` made just before the call, read-only so
that Altium could not write its own, was given as this check's `report` (`violations` null,
`rules` []), with `deleted` and `restored` true; the file itself was intact. From the code:
`drc.find_report` allows 2 s before the start, and `drc.written_since` is asked only for a
call resumed after a message (A139).

Proposed: local; only a report written since the check began counts, in every call and not
only a resumed one.

Decided 2026-12-26 by the run, not the owner: taken into the run of 2026-12-25, its own
test its proof, because it is small and in the files this run changed.

Cause: the 2 s came with `run_drc`'s first commit, with no reason recorded; they are slack
for a file's time lagging the clock (by up to 2 s on FAT), and they let a report made just
before the call through. Fix: `drc.find_report` takes the folder's state noted before the
check, and a report that was there counts only when its time or content changed
(`written_since`), in every call. A result of a check that ran with no report says so in
`report_note`. On AD25, with the earlier `.drc` read-only, Altium still wrote the `.html`
page: that page is now removed, or put back, as with a report, and `page_left` says why
when it cannot be. No description changed for this.

Decided 2026-12-26 by the run, not the owner:
- The 2 s stay, because a report the check wrote must not be missed, and the noted state is
  what tells an earlier one apart. Where no state was noted (the board's name not read when
  the dialog came), the time alone counts, as before.
- A page written without its report is cleared, because the folder is left as the call found
  it, and the old code cleared it only by taking the earlier report for its own.

Test before, `test_a_report_made_just_before_the_call_is_not_its_own` in `LiveDrcTest`
(`tests/test_live_drc.py`), AD25: "'report' unexpectedly found in {..." (`ran` true,
`violations` null, `rules` [], `deleted` and `restored` true); the offline one in
`test_drc` failed the same way. The first run after the report fix left the `.html` page
beside the board. After: `LiveDrcTest` 6/6, `LiveDrcProjectTest` 8/8, `LiveDrcRepourTest`
4/4, `DrcCompilerBoxTest` 1/1, offline 1079/1079. Fixed in
`1190ade`, released in `build-20261226-013137`.

Held 2026-12-26: `test_a_report_made_just_before_the_call_is_not_its_own` in `LiveDrcTest`
(6/6), with `LiveDrcProjectTest` 8/8 and `LiveDrcRepourTest` 4/4, on the build's code.
The scenario test was not run on this build.

### A7 - `get_pcb_rules` repeats each rule's scope - CLOSED 2026-12-26

9.3k characters for 38 rules, the scope
given in `descriptor` and again in `filter1`/`filter2`. Local: one of the two, and upstream
PR. (2026-11-12, 6.)
Fixed in `c011483`: `descriptor` is given as `constraint`, the scope cut from its end
(kept whole when it does not end in the filters), and `filter2` is left out of a unary
rule (`IPCB_Rule.IsUnary`; AD25 reports the Fanout rules binary). Offline tests in
`test_pcb_rules.py`; live test `tests/test_live_pcb_rules.py` (a new board's default
rules): 1/1 pass in AD25, fails on the old script. Released in `build-20261112-120520`.
Scenario test of that build held (2026-11-12, third entry, 2): 38 rules, the scope once,
`filter2` only on binary rules. The reply went from 9.3k to 8.5k characters only (about
9 %): what is left is mostly the key names and indentation repeated on every rule.
Waits for the upstream PR.

Checked 2026-12-26 on upstream 0.8.1, by a read of the code only: the scope is still given in
`descriptor` and in `filter1`/`filter2`. `ad25`'s fix renames `descriptor` to `constraint`,
which changes upstream's format for about 9 %, so what its PR holds is to be asked of the
owner before the branch is made. After A1.

Closed 2026-12-26: the fix ran and held (the scenario test above). Decided by the owner the
same day: not sent upstream, it stays on `ad25`. It saves about 9 % and changes the reply's
format there: `descriptor` becomes `constraint`, and upstream's `test_altium_script.py` asserts
`descriptor` in each rule. A merge of upstream keeps `ad25`'s `constraint`.

### A51 - `build_schematic`'s net labels take no justification - CLOSED 2026-12-26, usage

Sorted out of the entry of 2026-11-18 (second), point 8: every sheet's labels went in a
second call through `edit_schematic`'s `add_net_label`.

Proposed: local; a `justification` key on `net_labels`. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Written 2026-11-23 in `docs/recipes.md`, marked *No script*, still Open: the way the record
proved is a tool call (`edit_schematic`'s `add_net_label` with `justification`), and the
decision asks for a script. Missing: such a script, proved, or a decision that the tool
call is enough to close it as usage.

Met again 2026-11-23 (findings 2026-11-23, "a second board's project library", point 7),
build `0.7.0-20261115-172812`: two labels placed by `build_schematic` at a wire's right free
end hung off it; `check_schematic` flagged them (label_justification), fixed by `delete_at`
and `add_net_label` with `justification` 2.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): closed as usage: the way that
held is a tool call, `edit_schematic`'s `add_net_label` with `justification`, written in
`docs/recipes.md`; no script is asked of it.

### A76 - Component revision warnings come and go between compiles, and `total` with them - CLOSED 2026-12-26, usage

Sorted out of the second entry of 2026-11-23, point 5, the scenario test of build
`0.7.0-20261123-031122`: Altium's component revision warnings ("Can't perform revision
status validation: Failed to connect to server") come and go between compiles, so
`get_erc_violations`' `total` differs between two compiles of the same sheets. In 2 of 12
compiles all four were absent: `total` 235, then 239 for the same sheets after the project
was reopened; on another copy 1, where 5 was expected. Reported success. Cause not looked
for.

Usage: compare two compiles by `errors` and their groups, not by `total`.

Decided 2026-11-23 by the run, not the owner: not taken into this run, because its cause is
unknown and looks to be Altium's, not a small fix in group 1's files.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): closed as usage, the warnings
being Altium's own. The usage line stands in the intro of `open_items.md`.

### A130 - `create_footprints_batch` takes a `VIA` record its description does not list - DECIDED AGAINST 2026-12-26

Sorted out of the entry of 2026-12-06 (second, the scenario test of build
`0.8.0-20261206-041220`), point 8, met by A128's check. The batch takes a
`VIA|x|y|size|hole|low|high` record (its two layers checked by A128's fix, and given back by
`get_footprint_primitives` as `type` "via"), but `create_footprints_batch`'s description does
not list it, so a caller learns of it only from the server's code or a dump.

Proposed: one line in the description, or left as it is; the owner's call because of the
token rule (the description grows). Not decided; not taken into the run of 2026-12-01.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): left as it is: the line would
grow the description for a record met once.

### A97 - `check_placement` counts box overlaps over the clearance as violations, and checks no whole board - CLOSED 2026-12-26

Sorted out of the entries of 2026-11-23 ("placing about 270 parts", point 3), 2026-11-25
(fifth), point 5; (sixth), point 1; (ninth), point 1; 2026-11-30 ("a placement of about 300
parts", point 2), build `0.7.0-20261115-172812`.
(a) Pairs whose own `distance_mils` is over the clearance asked are listed as violations
(`bounding_box_overlap`): 14 of 25 at 35 to 174 mil for 6 asked; 17 at 37 to 44; 31 of 31 at
7.1 to 174 on 300 parts, `violation_count` counting them all, 30k characters over 7 calls,
the real ones found only by reading every entry. A footprint's box reaches far past its pads
for a text on a mechanical layer (a designator special string 229 mil off the origin on
Mechanical 13, a "+" text). Correct by the description, but the clearance asked does not
decide.
(b) Nothing says which object made a box's far edge or which layers the two nearest
primitives are on: the clearance counts the Mechanical 15 courtyard (two terminals at 1.35
mil whose silkscreen is 18 mil apart).
(c) No whole-board form: with no designators and nothing selected it answers "No components
to check", so a whole board takes `get_all_designators` and the names sent back.

Proposed by the entries: only pairs under the clearance as violations, box overlaps as a
count or behind an option, the layer and kind of the object at each box's edge; an empty
list or `all: true` for every part. Not decided.

Met again 2026-12-01 in three entries, build `0.7.0-20261115-172812`: (a) 12 bounding-box lines for 51 parts, each
with 9.3 mil or more of real clearance (findings 2026-12-01, "a second board of a project group placed", point
2), and 21 "violations" on 258 parts, every one an overlap with 7.1 mil or more, the two real
ones (3.2 and 4.3 mil) picked out by `distance_mils` ("an existing four-layer board of about
260 parts", point 6); (b) two courtyards (Mechanical 15) 2.6 mil apart reported as `"layer":
"Top Layer"`, `"type": "clearance"`, under the 6 mil default, so a caller reads a copper
problem; found by `PrimPrimDistance` per primitive ("free silkscreen labels", point 3).

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): a violation is a pair under
the clearance only; a box overlap with enough distance goes into a short list of its own,
uncounted; the nearest objects' layer and kind named; the whole board when nothing is named
or selected.

Cause: `CheckPlacement` (`pcb_utils.pas`) listed a pair when its boxes overlapped or its
distance was under the clearance, and `ComponentMinDistance` kept the distance only, not the
two primitives it was between. A box also holds the pads' solder mask: two pads 4 mil apart
overlap by box.
Fix: only a pair under the clearance is in `violations`, with `a_object` and `b_object` (kind
and layer of the two nearest primitives, "track on Mechanical Layer 15"); a pair whose boxes
overlap at the clearance or more is in `box_overlaps` with its distance, not counted. With
nothing named and no part selected every part is checked, and `checked` says which it was
(designators, selection, whole board).

Measured first, AD25, on a copy of the larger example board (115 parts, a PQ208 and an LCD
over other parts): the old code with every designator given took 62.2 s of the 120 s. The boxes
are now read once, and a primitive farther from the other part than the distance found so far
is not measured: 14.5 s, the 33 distances the same as the old code's. Its 33 "violations" are 9
and 24 `box_overlaps`, the reply 8,354 characters before and 4,509 now. A second example board
(73 parts) takes 3.8 s. The check reports its progress, so the limit counts from the last pair
and a larger board is not cut at 120 s: the live test checks the board with the limit set to
8 s. The 16-layer example was not opened, for the host's memory.

Decided 2026-12-26 by the run, not the owner: `type` and `layer` are gone from a violation,
because every violation is now one of distance, and the part's own "Top Layer" was read as a
copper problem. `checked` is new in the result, because a selection left from before would
otherwise pass for the whole board. A 3D body is named "3D body" by `QueryKindName`, so in
`query_objects` too, because "object 12" says nothing (A125 names the differential pair).

Test before (`tests/test_live_check_placement.py`, new; the parts made by script on a new
board, their distances measured by a script), on the old code 4 of 4 failed:
`AssertionError: None != 8 : {'success': False, 'error': 'Failed to check placement: No
components to check (no designators given and no components selected)'}`; the nearest objects
`(None, None)`; no `checked`. The first test, of the violations, stopped there on its own
expectation (4 mil apart taken as boxes not overlapping); corrected and run again on the old
code, it fails on the fault: `Lists differ: ... First extra element 3: ('OVA', 'OVB')`, the
pair 130 mil apart whose boxes overlap, `violation_count` 4 for 3.
After: 5 of 5, the example board among them; `test_live_query_compiler_dialog` 2 of 2; offline
1,079 OK. The tool's description is 24 characters shorter. Fixed in
`344d67c`, released in `build-20261226-124120`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
1): on a whole board with nothing named or selected, 9 violations and 24 `box_overlaps`;
distances computed apart from Altium, from the primitives' own geometry, gave the same 9
pairs under 6 mil, none missed, and the 18 overlaps checked agreed within 0.01. `checked` was
right for the whole board, a selection and designators. This is for objects on one layer; a
distance between two layers is not measured, before this fix as after it: A159.

### A121 - `render_pcb` paints a non-copper Multi Layer region over the whole board, and `objects_in_area` gives a region no kind - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-05, point 2, the scenario test of build
`0.8.0-20261205-114339`; both tools are upstream's, new in the update (A84). On a small
2-layer board `render_pcb` came out one flat grey, no track, pad or pour to be seen, with
`drawn` counting 67 Top Layer objects; the same with `layers=["Top Layer"]` alone, its
`drawn` still listing 35 "multi layer". The board holds one region on Multi Layer the size of
the outline that is not copper (`IPCB_Region.Kind` 3, no net, not in a polygon, not a
keepout): it is painted over everything. `objects_in_area` lists the same object as a plain
`region` on Multi Layer with no kind. Reported success with a wrong result.

Proposed: a region that is not copper left out of the picture (or drawn as an outline), and
`objects_in_area` giving a region's kind; upstream's code, so an issue or PR there as well.
Not decided.

Met again 2026-12-05 (the scenario test of build `0.8.0-20261205-162656`, named in its
session's report, not in its findings entry): `render_pcb` still painted the board one flat
grey.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): a region that is not copper
is left out of `render_pcb`'s picture, and `objects_in_area` names its kind.

Cause: the region's record (`GeoRecord`, `pcb_utils.pas`) held no kind, so `render_pcb` drew
every region as copper and `objects_in_area` could not name one. Fix: the record carries the
region's `Kind` and keepout flag, a reply gives `region_kind` only for a region that is not
copper (`cutout`, `named_region`, `board_cutout`, `cavity`, `kind N`, `keepout`), and
`render_pcb` leaves such a region out of the picture and of `drawn`. It is the same field in
the other replies that list a region (`check_objects_drc`, `clearance`). A new board has a
region of kind 3 on Multi Layer of its own, so every board's picture was open to this.

Decided 2026-12-26 by the run, not the owner: a keepout region on a copper layer or Multi
Layer is left out too and named `keepout`, because it is not copper; on Keep-Out Layer or a
drawing layer it stays, being that layer's graphic. A board cutout that is a real hole is left
out like the rest and is not drawn as an outline, as the owner's decision says.

Test before (`tests/test_live_region_kind.py`, new; regions of kinds 0 to 4 and a keepout
made by script on a new board, their kinds read back by script): `AssertionError:
{(192, 192, 192): 19000} != {(0, 0, 190): 961, (190, 0, 0): 1271, (0, 0, 0): 16768}`, the
picture with them one flat grey, and `None != 'board_cutout'`. The picture's test first
stopped on its own expectation (the board's own region was in the first picture); corrected
and run again on the old code. After: 4 of 4, the picture pixel for pixel the copper's alone;
`test_live_route_layers` 11 of 11, `LiveRuleScopeTest` 7 of 7; offline 1,081 OK.
`render_pcb`'s description is 63 characters longer. Fixed in
`104fe93`, released in `build-20261226-124120`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
2): the board that came out flat grey is drawn; the region the size of its outline has
`region_kind` "board_cutout", and the pours' regions have none.

### A125 - `query_objects` lists a differential pair object as "object 18" in `by_kind` - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-05 (fourth, the scenario test of build
`0.8.0-20261205-194401`), point 5. With a differential pair on the board, `query_objects`
counts the pair object in `by_kind` under `"object 18"`, the kind's number, not a name. The
counts are right; only the kind is unnamed. `query_objects` is upstream's tool.

Proposed: upstream or local; the kind named in `by_kind` (a differential pair). Not decided.

Met again 2026-12-05 (findings 2026-12-05, fifth entry, point 7), build
`0.8.0-20261205-201347`: a differential pair object still listed as `"object 18"` in
`query_objects`' `by_kind`.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): the kind named, on `ad25`.

Cause: `QueryKindName` had no case for a differential pair object. Fix: it answers
"differential pair", and names the other kinds a query can meet that it left as a number:
`class` (15), `connection`, `coordinate`, `from-to`, `violation`, `embedded board`,
`split plane`.

Test before (`tests/test_live_region_kind.py`, a pair object added to a new board by script):
`None != 1 : ... 'by_kind': {'region': 8, 'object 15': 17, 'rule': 35, 'object 18': 1}`, and
with the pair named, `['object 15'] != []`, the new board's 17 classes (by script, `ObjectId`
`eClassObject`, the first "All Polygons"). After: the module 4 of 4;
`test_script_bundle`, `test_tool_docs` and `test_pcb_query` 34 of 34 (offline 1,081 OK
before the added names, which are DelphiScript only). Fixed in
`104fe93`, released in `build-20261226-124120`.

Decided 2026-12-26 by the run, not the owner: the classes and the other unnamed kinds are
named in this step too, because "object 15" is the same slip as "object 18" and a number
says nothing to the reader.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
3): "differential pair", "class" and "3D body" in `by_kind`. The pair is listed without a
`name`, and `All` still counts an "object 0": A161.

### A79 - A footprint linked by name keeps the case it was typed in, not the library's - CLOSED 2026-12-26

Sorted out of the group 3 entry of 2026-11-23, point 3, the scenario test of build
`0.7.0-20261123-140004`, the point that held A66. `create_schematic_symbol` given a footprint
name in lower case that the project's saved `.PcbLib` holds in another case linked it to
that library and made it current, as A66 promises, but stored the model name as typed, not
as the library has it; the saved library holds the same, and the compile lists the part's
footprint in that case. Reported success, `problems` []. Whether a board update resolves
the footprint in the other case was not tried.

Proposed: local; the lookup that fills the library (A66's, `server/symbol_footprint.py`)
writes the name as the library holds it too. Not decided.

Decided 2026-11-23 by the run, not the owner: left out of the run, because it came from group 3's scenario test and the run ends with that group.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): as proposed.

Cause: the lookup compared names without regard to case and gave back only the library, so
both fills kept the name as typed. Fix: `pcblib_file.held_footprints` gives the names as the
saved library spells them, `symbol_footprint.locate` gives each with its library, and
`fill_records` and `fill_spec` write that name. A record that names its library is not looked
up and is written as given.

Test before (`tests.test_symbol_footprint`, a saved library holding the name in another
case): `Lists differ: ['osc_big|...Spelled.PcbLib|'] != ['Osc_Big|...Spelled.PcbLib|']`.
After: it passes for `create_schematic_symbol` and the batch; offline 1,085 OK;
`tests/test_live_symbol_footprint.py` 11 of 11. Fixed in
`2b4d8dd`, released in `build-20261226-124120`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
8): the library's spelling in the saved library, for `create_schematic_symbol` and the batch;
with the library named in the entry the name stays as typed, as the fix says.

### A80 - `build_schematic` into the focused project names that project in `detached_from` - CLOSED 2026-12-26

Sorted out of the group 3 entry of 2026-11-23, point 9, the scenario test of build
`0.7.0-20261123-140004`. `build_schematic(project_path=P, sheet_path=...)` while P itself is
the focused project returns `detached_from: P`, the project the sheet was added to, as if
the sheet had been taken out of another one. The sheet is in P and in its saved project
file; only the field is wrong. Reported success. Bears on A26 (closed, held in group 2's
scenario test), whose fix gives `detached_from`: the case of a target that is itself the
focused project.

Proposed: local; no `detached_from` when the project the sheet would be detached from is
the target. Not decided.

Decided 2026-11-23 by the run, not the owner: left out of the run, because it came from group 3's scenario test and the run ends with that group.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): as proposed.

Cause: the build script names the focused project it took the new sheet out of, and
`build_schematic` passed that on after adding the sheet to that same project. Fix: in
`main.py`, `detached_from` is left out when it is the target project and the sheet was saved
into it.

Test before (`tests/test_live_build_focus.py`, `test_into_the_focused_project_itself`):
`AssertionError: 'detached_from' unexpectedly found in {'success': True, 'detached_from':
'...Other.PrjPcb', ...`, `Other.PrjPcb` being the target, with the sheet listed in it and in
its saved file. After: the module 5 of 5; offline 1,085 OK. Fixed in
`2b4d8dd`, released in `build-20261226-124120`.

Decided 2026-12-26 by the run, not the owner: `detached_from` stays when the sheet was not
saved into the target (a part missing, the add refused), because the sheet then is out of
that project and the field is true.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
9): no `detached_from` into the focused project; into another one it names the focused one.
The sheet was in the target's saved file only.

### A133 - `get_screenshot` of a document includes another program's window over the editing area, unsaid - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-06 (third, the scenario test of build
`0.8.0-20261206-083001`), point 6. `get_screenshot(target="document:<sheet>")` returned a
picture with another program's window in it: a taskbar hover preview of a browser, over the
lower middle of the editing area. `success` true, no warning. The description says Altium's
own windows over a capture are checked; a window of another program over the area is not,
and its content (here a page of the user's) goes into the image and to the caller. Near A90
(closed) and A60.

Proposed: the capture checks the windows of other programs over the area it copies, and
refuses or warns. Not decided: whether to refuse or warn is the owner's, because the image
can carry another program's content to the caller; not taken into the run of 2026-12-01.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): refused, not warned, as the
guard does for any other program's window, after a probe of why it was not seen.

Cause: the guard's list of windows, not its timing. A taskbar preview is a window of
explorer.exe (`XamlExplorerHostIslandWindow`) in a z-order band above the desktop's, and
`GetWindow`, by which `_windows_above` walked, leaves those bands out, as `EnumWindows` does
(62 of 329 top-level windows here, Start, Search and the notification centre among them). A
screen copy holds the preview. The test's own windows (ordinary, topmost, tool, layered,
click-through) were all in the old walk. The preview can also stay drawn after another window
has the front, with the pointer elsewhere.

Fix, in `main.py`: the walk is by `FindWindowEx`, from the top down to the captured window,
and starts again when a window in it goes away. The preview's window is as large as the
monitor and its region only the preview, so a window outside the desktop's band counts by
its region's box (`screenshot_target.shell_window_rect`), whole when it has none. The
`view_type` form uses the same guard.

Test before (`tests/test_live_screenshot_covered.py`, a preview raised by Win+T, the screen
copy replaced so that nothing is copied): `True is not false : captured with a taskbar
preview over it: area and preview at the copy [((524, 94, 1713, 986), (1054, 809, 1367,
1020))]`. After: refused, "a window of explorer.exe lies over the area"; a region beside the
preview, an ordinary capture, and one under a cloaked or fully transparent window go through;
4 of 4, three times; `tests/test_live_screenshot_view_document.py` 2 of 2; offline 1,086 OK.
Not tried: a preview raised by the mouse. Fixed in
`154c5b2`, released in `build-20261226-124120`.

Decided 2026-12-26 by the run, not the owner: a window at alpha 0 no longer refuses a
capture, because it draws nothing; and when the windows over Altium cannot be listed in five
tries the capture fails saying so, because a list cut short would pass a covered one.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
10): refused with the test's own window over the area, and with a taskbar preview raised by
the mouse, which the record above says was not tried: twice, naming explorer.exe, the preview
on screen throughout; no picture file was written. A region beside the window went through.
For a repeat: the preview comes only when the pointer enters the button and then rests. Not
covered: a preview on a second monitor.

### A86 - Every tool drops an argument it does not have, without a word - CLOSED 2026-12-26

From Run 2026-11-22, what A58 (`closed_items.md`) lists as seen and left: an inline argument
a tool does not have is dropped silently (the mcp package's argument model), so a misspelt
argument reads as success; A58's test before got its false success so. Only `spec_file`
refuses a name it does not know.

Proposed: upstream, the code is upstream's; an unknown argument refused, if the package
allows it without a new argument. Not decided.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): an unknown argument refused,
on `ad25` first.

Cause: the argument model the mcp package (1.30.0) builds for a tool ignores a name it does
not have.

Fix (`server/main.py`): `_tool` puts on each tool's argument model a check of the names
given, once for every tool. A name the tool does not have fails the call before the tool
runs, the message naming it (with a near match where there is one) and the tool's own
arguments, or that it takes none. The listed schema is unchanged: 100 tools, 231,177
characters before and after. A client's `_meta` is in the request's params, beside the
arguments, and passes.

Test (`server/tests/test_unknown_argument.py`, offline, every registered tool through the
server's `call_tool`). Before: 102 failures, among them "the tool ran without the argument"
for `rotaton` on `set_component_position`, run with `rotation` -1. After: 7 tests OK;
offline 574 + 519 OK. One read through `call_tool` against the running Altium:
`get_server_status` and `get_project_info` answer as before, a misspelt name is refused.

Decided 2026-12-26 by the run, not the owner: no name is let through, a field of a client's
own inside `arguments` (or `ctx`) included, because the package keeps `_meta` outside them
and a name let through would be a silent drop again.

Fixed in
`ff708e4`, released in `build-20261226-124120`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
12): seven misspelt or foreign arguments on six tools refused, with the near match, nothing
run. Raw calls with lists, numbers and booleans as text, and one with `_meta`, ran as before.

### A39 - `write_outjob` and `set_pcb_layer_stackup` return more than a check needs - CLOSED 2026-12-26

Every
`write_outjob` returns the whole read of the file, about 10k characters, 7k of them the
Gerber's 55 plotted layers one by one (the preset plots every copper layer), an edit of two
settings the same 10k; `set_pcb_layer_stackup` returns `requested` and `stack` both, 3 to 5k
for a 2- or 4-layer board. Local: a summary (plotted layers as "every copper layer" plus the
others by name; the stack only where it differs from what was asked) with the full read
behind a flag. (2026-11-15, second entry, 7.) For the next run.

Met again 2026-11-25 to 2026-11-30, build `0.7.0-20261115-172812`: `write_outjob` changing
only the BOM columns returned about 3.4k characters a file, three files (findings 2026-11-25
(second), point 4); a new fab OutJob about 10k, most of it the Gerber's 55 plotted layer IDs
for a board of four copper layers (2026-11-30, "fabrication outputs (Gerber", point 3);
`set_pcb_layer_stackup` 9k for two calls on a 4-layer preset (2026-11-30, "two fabrication
panels", point 7).

Met again 2026-12-05 (findings 2026-12-05, point 9), the scenario test of build
`0.8.0-20261205-114339`: `write_outjob` with a preset still returns about 10.8k characters,
the plotted-layer list of every possible copper layer.

Met again 2026-12-06 (findings 2026-12-06, the scenario test of build
`0.8.0-20261206-041220`, point 9), in a tool this item did not name: `get_outjob_settings` on
the JLCPCB preset's OutJob returns 8.8k characters, most of them the Gerber's 55 plotted
layers (30 mid layers and 16 planes on a 2-layer board); two reads to check one output's
`connected_containers` cost 17.5k.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): layer runs written as ranges,
nothing lost, and `stack` only where it differs from what was asked; no flag.

Cause: each Gerber layer of the parsed file went into the reply as `{id, name}`, and the
preset plots every copper layer; `set_pcb_layer_stackup` always put the whole read back
beside `requested`.

Fix: `get_outjob_settings` and `write_outjob`'s `settings` give `plotted_layers` and
`add_to_all_plots` as names, three or more in a row as "Mid Layer 1 to 30"
(`outjob_parser.layer_ranges`; `parse_outjob` itself is unchanged), and `write_outjob`'s
`layers` takes such a range. `set_pcb_layer_stackup` gives `stack` as "as requested" where
the set succeeded and the read back shows no difference, and the read back otherwise.

Decided 2026-12-26 by the run, not the owner: the layer IDs are left out, a run of two stays
two names, and a kind's numbers stand together where its first one was, because the names
give the IDs and a plot set has no order. "As requested" is judged on the values asked for,
keeps `total_thickness_mils` beside it, and a set done only in part gives the read back,
because a value that was not asked for is the board's own and `get_pcb_layer_stackup`
reads it.

Test before (offline, old code): "'Mid Layer 1 to 30' not found in [{'id': 16777217,
'name': 'Top Layer'}, ..." and, for the stack, "{'board_name': 'b.PcbDoc', 'layers': [...]}
!= 'as requested'". After: offline 1115/1115 in two parts. Replies through `call_tool`, on
the preset: `write_outjob` 5686 to 3737 characters (an edit 4883 to 2934),
`get_outjob_settings` 4588 to 2639, a 4-layer set 2911 to 1431. The live modules
`test_live_outjob_writer` and `test_live_set_layer_stackup`, their asserts changed to
match, ran with the group's tests: 1/1 and 4/4. Fixed in the commit that moves it
here.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
6): the same calls on the release before and on this one, in characters: `write_outjob` with
the preset 10,857 and 3,827, an edit 9,957 and 3,118, `get_outjob_settings` 8,805 and 2,787.
The ranges written out give the same 54 layers, the file written is the same byte for byte,
and `layers` takes a range back. `set_pcb_layer_stackup` answers "as requested" for the
board's own stack (3,303 and 1,094) and for a 4-layer preset (4,967 and 1,575), the sizes
before from an earlier session. With a value Altium changed, success is false, `differences`
names the entry and `stack` is the whole read.

### A43 - `search_dblib` warns of `max_rows` at exactly `max_rows` matches - CLOSED 2026-12-26

With 20 matches
and the default `max_rows` 20 it says a table reached max_rows (20) though there is no 21st;
every reply repeats the `tables` list (about 0.3k characters), and a search of 20 matches is
8k. Local: fetch one row more to tell; the tables list once, or only when asked. (2026-11-15,
third entry, 7.) For the next run.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): as the item says.

Cause: the query took `TOP max_rows` and the note was given at `max_rows` rows, and `tables`
was put into every reply.

Fix: the query reads one row more, the reply holds `max_rows` rows at most and gives
`max_rows`, the note ("more than max_rows (20) matches in <table>") comes only when that
row was there, and `tables` is in the reply only with neither `term` nor `part_number`.

Test before (offline, old code): "KeyError: 'max_rows'", and at exactly 2 matches "'note'
unexpectedly found in {'success': True, ...". After: offline 1115/1115 in two parts, a
table of exactly `max_rows` matches and one with one more among them. A reply of 20 matches
of 20, on a synthetic table, 3365 to 3134 characters. It needs no Altium. Fixed in the
commit that moves it here.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
7): 20 matches of 20 without a note, 3 of 3 the same, 2 of 20 with it; `tables` only when
neither a term nor a part number is given. The same calls on the release before and on this
one, in characters: 8,021 and 5,826, 1,385 and 898, a part number 661 and 306.

### A160 - `run_drc` does not say that a name in `rules` matches no rule of the board - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-124120`),
points 5 and 4 (its small one), near A95 and A86.
(a) A misspelt kind beside a right one, on a check that finished: `matching_count` 0, the
name nowhere in the reply, so it reads as clean. On a check stopped at Altium's limit, a name
that does not exist is in `rules_not_reached`, as if it were a rule. Reported success.
(b) A stopped check without `rules`: 24 rules have a null count, but the clearance and silk
rules have no line in the report at all and are not named.

Proposed: local; `run_drc` compares the names with the board's rules and says which match
none.

Decided 2026-12-26 by the run, not the owner: taken into group 2, by the run's rule "a new
point, small and in these files, a new item", because an unknown is read as clean. (a) A name
in `rules` that matches no rule on the board, by kind or by name, is named in the reply as
such, finished check or stopped, and not listed in `rules_not_reached`; its count is not
given as a result. (b) A stopped check without `rules` names the board's enabled rules that
have no line in the report, or gives their count if that is long.

Cause: the reply compared the names with nothing: a name was only looked for among the
violations and the report's lines, and a stopped report was never held against the board's
rules.

Fix (`drc.py`, `main.py`, `pcb_utils.pas`): the check's own script gives the board's rules
(name, enabled, kind, descriptor) in the same reply, after the check and from the board it
checked, so there is no second call; they are not passed on in the result. (a) A name that is
no rule's name and no kind, as the filter compares them, is in `rules_unknown`, with
`rules_unknown_note`, and not in `rules_not_reached`; `matching_count` is null when no name
matched a rule, else it counts the others'. Rules not read: nothing is said. (b) A stopped
check without `rules` gives `rules_not_in_report`: the enabled rules, of the kinds the board's
batch DRC checks, with no line in the report; their number past twenty.
`answer_altium_message` gives the same for a late reply. A rule named in letters outside a-z
is matched by the filter too, which took it as no name.

Decided 2026-12-26 by the run, not the owner: the kinds the batch DRC checks are read from the
board's file (`RULESETTOCHECK` in its `Design Rule Checker Options6`), because naming a rule
the DRC never checks would mislead, no script property for them is proven here, and one that
does not exist stops the script. Where they cannot be read, or a rule with a line is of a kind
not among them (the options changed since the save), the reply gives the count of the rules of
every kind without a line, and says so.

Assumed, for the live test to check: a finished report has one line for each enabled rule of
those kinds, equal to the rule's Descriptor (seen equal for clearance and width rules).

Test before (offline, old code): "None != ['Clearence']" on a finished check, "(None,
['Clearence']) != (['Clearence'], None)" on a stopped one, and no `rules_not_in_report`
("None != 6"). After: offline 1124/1124 in two parts, seven new tests among them. Live,
2026-12-26, `test_live_drc.LiveDrcTest`: `test_a_name_that_matches_no_rule_is_named` 1/1
(22 s), a finished and a stopped check in it, so (a) held in Altium and the script runs.
`test_a_stopped_check_names_the_rules_without_a_line`, of (b) and of what is assumed above,
failed on its first run in its own script ("Undeclared identifier: BoardIterator_Create"): it
read the rules of the board in front, and there was none after a check that kept its report. It
reads them by the board's path now, and passed with the group's tests, 1/1. Neither was run
on the old code in Altium. Fixed in the commit that moves it here.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
8): (a) a misspelt kind beside a right one is in `rules_unknown` with its note, on a finished
check (`matching_count` the other names') and on one stopped at 500 (null, the real ones in
`rules_not_reached`). (b) A stopped check without `rules` named the three enabled clearance
rules, the ones without a line, in `rules_not_in_report`; on another stopped check every rule
had a line and the field was absent. The enabled silkscreen and mask sliver rules were not
named, and a finished check of that board has no line for them either: A164. Not covered: a
check finished through `answer_altium_message`.

### A163 - `run_drc` gives no measured value for a violation whose values are written in both units - CLOSED 2026-12-26

Seen in the run of 2026-12-26 while A105 (c) was tested. Altium writes a violation close to its
limit as "(0.3043mm (11.9808mil) < 0.3048mm (12mil))", which `drc.measurement` does not read:
no `actual_mils`, `limit_mils` or `comparison`, and since A105 (c) such a violation is ranked
as one with no numbers.

Decided 2026-12-26 by the run, not the owner: taken into group 2 with A160, by the run's rule
"a new point, small and in these files, a new item": both forms are read.

Fix (`drc.py`): both patterns, the pair in brackets and "Actual ... = ..., Target ... = ...",
take a value with the other unit after it in brackets, and read the first one; the forms read
before are read as before. The words between "Actual" or "Target" and "=" are at most 60
characters: a long text of "Actual" took the old pattern 11 s, now under half a second.

Test before (offline, old code): "(None, None, None) != (11.98, 12.0, '<')". After: offline
1124/1124 in two parts, a timed test at 100,000 characters among them. Live,
2026-12-26: `test_live_drc.LiveDrcTest`, its `test_a_violation_in_both_units_has_its_numbers`,
1/1 (12 s); not run on the old code in Altium. Fixed in the commit that moves it here.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
9): "(0.25mm (9.8425mil) < 0.2504mm (9.86mil))" gives `actual_mils` 9.843 and `limit_mils`
9.858. The limit is worked out from the rounded millimetres, not taken from the mils beside
them: A167 (b).

### A161 - `query_objects` lists a differential pair without its name, and counts an "object 0" under `All` - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-124120`),
point 3, small, left by A125 (closed).
(a) A differential pair is listed without a `name`.
(b) The expression `All` still counts "object 0" in `by_kind`: 5 on a small board, 1460 on a
larger one. No `Is...` kind asked for gave them back; what they are was not found.

Proposed: local; the pair's name given, and "object 0" named once it is known.

Decided 2026-12-26 by the run, not the owner: taken into group 2, by the run's rule "a new
point, small and in these files, a new item", with A107's new part: the pair's name given;
"object 0" probed (what those objects are) and named or left out of `by_kind`, whichever is
true.

Cause: (a) `QueryObjectJSON` names no differential pair; (b) some objects have `ObjectId` 0
(`eNoObject`), which `QueryKindName` can only number. Fix: (a) the pair's `name` is given
(`pcb_utils.pas`); (b) `query_objects` writes "object 0" as "no object kind", in `by_kind` and
in the listed objects (`main.py`).
Decided 2026-12-26 by the run, not the owner: those objects are counted under "no object
kind", not left out of `by_kind`, so that `by_kind` still adds up to `matched`. What they are
is still not probed: the step ran without Altium.
Test before (`tests.test_bridge_json`, the query faked): `AssertionError: {'track': 1,
'object 0': 2} != {'track': 1, 'no object kind': 2}`. After: it passes; offline 1,129 OK.
Live, with the group's tests: `tests.test_live_region_kind` 4/4, its
`test_query_objects_names_a_differential_pair` among them, for (a). Fixed in the
commit that moves it here.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
10): (a) the one pair of a board (checked by script) and three of 18 on another are listed
with their names. (b) `All` counts "no object kind", 5 and 1,460.

### A162 - `place_components` keeps a part's rotation when asked for a negative one - CLOSED 2026-12-26

Seen in the run of 2026-12-26 while A105 (a) was tested, on `ad25` after
`build-20261226-124120`: a part asked for `rotation` -90 kept the rotation it had. The script
turns a part only when `Rotation >= 0`, -1 being "not given", so every negative angle is
dropped. Reported success; since A105 (a) the part is listed in `not_as_asked`.

Decided 2026-12-26 by the run, not the owner: taken into group 2, by the run's rule "a new
point, small and in these files, a new item": a negative rotation the caller gives is taken
modulo 360, in `place_components` and in any other tool with the same "not given" value,
because -90 is an ordinary way to write 270.

Cause: the scripts turn a part only when `Rotation >= 0`, -1 being "not given". Fix: in
`main.py`, `place_components` and `set_component_position` send any other rotation modulo
360; -1 and no rotation still mean "keep". No script changed. `move_components` has another
"not given" value, 0, and its script already applies a negative angle: left as it was.
Test before (`tests.test_small_replies`, the bridge faked): `AssertionError: Lists differ:
[-90.0, 270.0, -450.0, 90.0, 0.0] != [270, 270, 270, 90, 0]`, and `[-90, 270, 90] !=
[270, 270, 90]` for `set_component_position`. After: both pass; offline 1,129 OK. Live,
with the group's tests: `tests.test_live_layout` 3/3, class `LivePlaceReplyTest` among them,
which asked -90 of a part and expected it unturned, and now expects 270. Fixed in the commit that moves it
here.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
12): -90, -180, -270, -360, -45, -450 and -0.5 read back modulo 360 by script; -1 and none
keep the rotation. `set_component_position` with -90 answers 270.

### A165 - `place_components` does not say that a designator was given twice - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-185127`),
point 2, left by A105 (a). With one designator in two entries of a call, the part ends at the
second position, `placed_count` counts it twice and `not_as_asked` is [], since each entry is
read back before the next one moves the part. Reported success.

Decided 2026-12-26 by the run, not the owner: taken into group 2 by the run's rule "a new
point, small and in these files, a new item", because the first entry is lost without a word:
such a designator is named in the reply, the last entry's values are the ones that hold and
are compared, and `placed_count` counts the part once. The call is not refused, and there is
no new argument.

Built 2026-12-26: cause, the script moves a part once for each entry and reads it back each
time, and `_placement_reply` compared and counted every one. Fix (`main.py`): a designator in
more than one entry, in any case, is named in `given_twice` ("the last entry holds", the
description says); its part is counted once in `placed_count` and only the last entry's values
are compared; a lock any of its entries asked for counts as asked. Before: offline
`test_small_replies`, two tests ("None != ['r1']", "2 != 1"), and live
`test_live_layout`, "None != ['Y1'] : {... 'placed_count': 2, 'missing_designators': [],
'not_as_asked': []}". After: both OK, `test_live_layout` 4 OK, offline 1137 OK (456, 406,
275). Description: 2,076 to 2,068 characters. Fixed in
`e04a1b2`, released in `build-20261226-192029`.

Held 2026-12-26: its own tests with the build's code, `test_small_replies` offline and `test_live_layout` 4/4: a designator given twice is
named in `given_twice` and counted once.
The scenario test was not run on this build.

### A166 - `get_component_pins` keeps a field on every pin when a few pads differ - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-185127`),
point 3, what is left of A105 (b). `every_pin` gives a field only when all of a part's pins
have it alike. A quad flat pack of 208 pins with two fiducial pads in its footprint:
`every_pin` holds `layer` alone, and width, height and shape, the same on 208 of 210 pads,
stay on all of them: 30,455 characters, where most pads' values in `every_pin` and the two
others keeping theirs would give 19,431 (computed).

Decided 2026-12-26 by the run, not the owner: taken into group 2 by the run's rule "a new
point, small and in these files, a new item", because a pad or two undoes the saving:
`every_pin` holds the value most pins have, and a pin that differs keeps its own field. This
replaces the run's choice in A105 (b), "only when alike on every pin". The reply or the
description makes clear that a pin's own field wins, or the result would mislead. No new
argument.

Built 2026-12-26: cause, `_pins_once` lifted a field only when every pin had it alike. Fix
(`main.py`): `every_pin` holds the value more than half of a part's pins have, a pin that
differs keeps its own field, and the description says "a pin's own field wins". A field some
pin lacks stays on the pins. Before: offline `test_small_replies`,
`test_the_value_most_pins_have_is_given_once` ("every_pin" held `rotation` and `layer` alone).
After: OK, offline 1137 OK; no live case, the reply being made from the script's answer alone.
Description: 754 to 753 characters. Fixed in
`e04a1b2`, released in `build-20261226-192029`.
Decided 2026-12-26 by the run, not the owner: "most pins" is more than half, because a value
a quarter of the pins have (a quad package's rotations) would read as the part's usual one;
and a field one pin lacks is not lifted, because that pin would seem to have it.

Held 2026-12-26: its own tests with the build's code, `test_small_replies` offline: the value most pins have is in `every_pin`, a pin that
differs keeps its own. No live case, the reply being made from the script's answer alone.
The scenario test was not run on this build.

### A167 - `run_drc` with `max_violations` does not say what its list leaves out, and works out mils from rounded millimetres - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-185127`),
points 4 and 9 (the small one of each), left by A105 (c) and A163 (closed).
(a) With `max_violations` given alone, a cut list comes with neither `found_by_rule` nor a
note: five listed of 209, of two rules, the other three rules with violations seen only in the
report's counts.
(b) For a violation written in both units, `limit_mils` and `actual_mils` are worked out from
the rounded millimetres though the exact mils stand beside them: "0.2504mm (9.86mil)" gives
9.858.

Decided 2026-12-26 by the run, not the owner: taken into group 2 by the run's rule "a new
point, small and in these files, a new item", because rules with violations go unnamed. (a)
Whenever the list leaves violations out, the reply gives each rule's count and says that the
list is cut. (b) The mils written by Altium are used when both units are there.

Built 2026-12-26: cause, (a) each rule was counted only for the list run_drc cuts itself,
and with `max_violations` the script listed no more than that, so there was nothing to count;
(b) `drc.measurement` skipped the value in brackets. Fix (`drc.py`, `main.py`): the script
lists up to 5,000 violations whatever `max_violations` is (more, if it asks for more), the
list is cut here, and whenever it leaves violations out `found_by_rule` counts each rule's
and `list_note` says the list is cut; with a filter the counts are of the matching ones. Past
the 5,000, or where Altium stopped at its limit, the note says the counts are not a rule's
total. The same in a check finished through `answer_altium_message`. The mils written are
taken, in either place. Before: offline `test_drc`, 4 tests ("None != {'Gap': 40, 'Fat': 30,
'Open': 2}", "(11.98, 12.0, '<') != (11.981, 12.0, '<')", "(9.858, ...) != (9.86, ...)"); live
`test_live_drc`, "None != {'LiveFat': 16, 'LiveViaGap': 8}" and "11.98 != 11.9808 within
0.0006". After: offline 1137 OK; live `LiveDrcTest` 12 OK (two calls). Description:
`run_drc`'s the same length, 3,937 characters. Fixed in
`e04a1b2`, released in `build-20261226-192029`.

Held 2026-12-26: its own tests with the build's code, `test_drc` offline and `LiveDrcTest` 12/12: each rule counted when `max_violations`
cuts the list, and the mils Altium wrote taken.
The scenario test was not run on this build.

### A159 - `check_placement` measures no distance between two layers, and its description says it does - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-124120`),
point 1, the half of it that A97 (closed) does not cover. `Board.PrimPrimDistance` gives
99999 mil for a silkscreen track against a copper object, so only pairs on one layer (and a
through-hole pad with copper) count. One part's silkscreen crossing another part's copper (0
mil by geometry) was in `box_overlaps` at 25.39 mil, another at 4.75 mil at 31.66, neither a
violation at the 6 mil asked. The description says "true minimum distances between any
primitives (pads, silk, etc.)". Reported success. Older than A97's fix, which did not change
the distances.

Proposed: local; the description says what is measured. Whether to measure across layers is
the owner's.

Decided 2026-12-26 by the run, not the owner: in part, taken into group 2, by the run's rule
"a new point, small and in these files, a new item": the description says what is measured
(objects on one layer, and a through-hole pad with copper) and names `check_silkscreen` for
silkscreen over another part's copper; it is no longer than now. Measuring across layers is
left for the owner, because it changes what counts as a violation. The item stays Open for
that after the text is done.

Read at the sort: `check_silkscreen` tests the designators only, not a part's own silkscreen
lines (its description; A102). So the text names it for designators, not for every silkscreen
over copper.

Built 2026-12-26, the description's part; measuring across layers stays open, so A159 does.
Fix: `check_placement`'s description says it measures only between objects on one layer, and
a through-hole pad with copper, that silkscreen over another part's copper is not found, and
names `check_silkscreen` for designators only; "true minimum distances between any
primitives" is gone (16 characters shorter, 1,351 to 1,335). Test before
(`tests.test_tool_docs`): `AssertionError: 'between any primitives' unexpectedly found in
'Verify component placement: ...`. After: it passes; offline 1,129 OK. No script changed, so
no live case; proof: the scenario test of `build-20261226-185127`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
13): the description's part only; the item stays open for measuring across layers, the
owner's. The text says what is measured. The same 9 violations and 24 `box_overlaps` as
before; a silkscreen line over another part's copper is still in `box_overlaps` at 25.39 mil,
as the text now says.

Decided 2026-12-26 by the owner: `check_placement` does not measure across layers. The
description says what is measured, which was the fault.

### A164 - `run_drc` gives 0 for a rule of a kind the board's batch DRC does not check - CLOSED 2026-12-26

Found in the run of 2026-12-26 while A160 was built, by reading, not yet in a run: one of
Altium's example boards has an enabled Hole Size rule, no kept report of it (all of stopped
checks) has a line for that kind, and its batch set (`RULESETTOCHECK` in the file) seems to lack
it. With `rules` naming the kind, a finished check would give `matching_count` 0 and no line in
the report, with nothing said. Cost: an unchecked rule is read as passed.

Proposed: local; on a finished check, a name whose rules are enabled but have no line in the
report gets a null count and is named as not checked by this DRC. First a live test: a hole
size rule the board fails.

Seen 2026-12-26 (findings 2026-12-26, the scenario test of build `0.8.1-20261226-185127`,
point 8): two more kinds: a board's enabled silkscreen and mask sliver rules have no line in a
finished check's report. The entry does not say that `rules` was given them.

Decided 2026-12-26 by the owner (the opening answer of the run of that date on messages and
focus): taken, only with `rules` given. On a finished check a name whose rules are enabled but
have no line in the report is named as not checked, with a null count; without `rules` the
result stays as it is, because many enabled rules are of kinds no DRC reports.

Reproduced 2026-12-26, live, on a copy of the Mini PC WiFi example with a hole size rule of
max 5 mil added: the finished check gave 8 violations of other rules, no hole size line, and
for that rule `matching_count` 0 with nothing said.

Cause: `run_drc` compared a name in `rules` with the report only when the check had stopped
(A95, A160); a finished one's 0 was taken as the result.

Fix: `drc.not_checked`: on a finished check, a name whose enabled rules of the board all have
no line in the report (the matching of A160's `not_in_report`, without the file's kind
numbers) is in `rules_not_checked`, with a note; `matching_count` is null when every name is
unchecked or unknown and nothing matched. A stopped check and a call without `rules` are as
before. The tool's description names the new key.

Decided 2026-12-26 by the run, not the owner: a violation found under an unchecked name is
still counted and listed, the name named all the same, because it is on the board and the
report's lines decide what was checked. A kind with at least one enabled rule that has a line
is not named, and neither is a name whose rules are all disabled, because the item speaks of
enabled rules with no line.

Test: `test_live_drc.py`,
`test_a_rule_the_batch_drc_does_not_check_is_not_given_as_clean`. Before:
`(None, 0) != (['LiveHole'], None)`. After: it passes; `LiveDrcTest` 13/13,
`LiveDrcProjectTest` 8/8, `LiveDrcRepourTest` 4/4; three new tests in `test_drc.py`; the
offline tests 1140 in 61 modules, none failed. Fixed in `69a615e`,
released in `build-20261226-220559`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-220559 (findings 2026-12-26, point
1): with a hole size rule every via of the board fails (86 of 86, read by script), `rules`
naming the kind gave `matching_count` null and the kind in `rules_not_checked` with its note;
the rule's own name beside a checked kind gave 0 for the checked one and named the other; the
checked kind alone gave 0 with nothing named; without `rules` the reply was as before. A kind
whose rules are all disabled still reads as clean, as decided above: A168.

### A33 - An OK-only message open before a bridge call is neither pressed nor named - CLOSED 2026-12-26

The
check before the launch lets a lone OK through (leaving it to the watch), Altium refuses
the launch as busy (a modal "Information" `TMessageForm` over the message), and the watch
never runs, as it starts only once the command has started: `get_board_summary` ended after
46 s with "Altium did not start the command (not executed). A script of ours was stuck in
Altium's debugger…", two boxes left open. A click posted to the message did nothing while
the busy box was over it; the busy box first, then the message, closed both. Local: before
the launch, press a lone OK (the topmost box first) and say so, or refuse naming it, as for
a message with choices; a live test with an OK message left open by a script. (2026-11-14,
sixth entry, 7.) For the next run.

Checked 2026-12-05 after the update (R1), code: not met. The merge brought no change to the
launch: the OK-only Error and Information boxes are still closed only after a refused launch,
and nothing is pressed or named before it.

Decided 2026-12-26 by the owner (the opening answer of the run on messages and focus): a lone
OK open before a call is closed, the topmost box first, the command is not run, and the error
names the box and asks for the call again. Not taken: a refusal with the box left open.

Reproduced 2026-12-26, live: a script's message with a lone OK left open, then
`get_board_summary`: after 20 s "Altium did not start the command (not executed). Altium is not
accepting script runs: ...", the message not named and still open.

Cause: the check before the launch refused only for a message with choices; a lone OK was left to
the watch, which starts once the command has.

Fix: `AltiumBridge.not_run_behind_messages`, called by `execute_command` in place of that check
(it needs no lock, so `run_altium_script` can call it too), closes by `altium_messages.close_lone`
each open message with a lone OK or Close, the topmost first (`EnumWindows`' order: the busy box
came before the message it lay over), each pictured before. The command is not run:
"Not run: '<command>' met a message already open in Altium, now closed with its only button: ...
Call it again.", with `altium_messages`. With a message with choices open the refusal is as
before.

Decided 2026-12-26 by the run, not the owner: with a message with choices open beside a lone OK
nothing is pressed, because the refusal stays as it was. One with choices that comes up after a
press is left open and named with what was closed, and a message that does not close, or comes
back after each press (three more than were open at first), is named as still open, because the
error must not ask for a call that would meet it again.

Test: `test_live_windows.py`, `MessageOpenBeforeTest`, read by Win32: the lone message, and the
busy box over it. Before (the lone message; the other was not run on the old code):
`[(<handle>, 'Warning')] != [] : left open after 20 s: Failed to get board summary: Altium did
not start the command (not executed) ...`. After: 2/2, no box left, the second call giving the
board's summary; `MessageTest` 3/3, `AnswerTest` 4/4, `ForegroundTest` 2/2, `ResidentTest` 4/4;
six new tests in `test_altium_messages.py`; the offline tests 1146 in 61 modules, none failed.
Fixed in `326ed2a`, released in `build-20261226-220559`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-220559 (findings 2026-12-26, point
2): an OK-only message left open by a script, then `get_board_summary`: not run, about 1 s, the
message named with its picture as closed, the box gone (read by Win32), the second call
answered. Two such messages: both closed and named in one refusal, and the script's result was
still read. Not covered: the busy box lying over a message, which its live test covers
(`test_the_busy_box_over_it_is_closed_first`).

### A32 - `run_altium_script` answers Altium's messages its own way - CLOSED 2026-12-26

A24's rule (a message
with choices is left open and named, a call made while one is open is not run) does not
reach `run_altium_script`: (a) a script's own `MessageDlg` with Yes and No is closed after
6 s with `WM_CLOSE`, the script gets 2 (Cancel, not one of its buttons), and the call
reports `success` true, only `dialogs_dismissed` 1 and a picture saying so; (b) a call
made while such a message is open is launched anyway and closes it the same way, the
earlier script running on with that answer, while the call itself reports "Altium never
started the script: a script of ours was stuck and has been stopped", `recovered` true.
Also (c), with a timeout shorter than a message's wait it returned after about 55 s "The
debugger has been stopped, so it is no longer running", `executor_wedged` true, the message
not named, while the script still waited on it and ran to its end once it was closed. Local:
`run_altium_script` follows A24's watch and refusal (and A29's tool), and says a script
waits on a message when it does. (2026-11-14, sixth entry, 5 and 6.) For the next run.
Met again, unchanged, in the scenario test of `build-20261115-114630` (2026-11-15, first
entry, 4): (c) as above, about 55 s, six busy boxes raised by its probes, the message left
open. Also (d) (same entry, 6): `answer_altium_message` on the message such a script left
open gave `outcome` "no_command_waiting", its note guessing a script of the user's own; it
was this server's, its call already ended with "no result", and the script's own answer
is read by no one. The note could say so when the window is a `run_altium_script`'s.

(e) 2026-11-30 (findings 2026-11-30, "two fabrication panels", point 1), build
`0.7.0-20261115-172812`: a script stopped by Altium's "Access violation ... in module
'ScriptingSystem.DLL'" dialog (A100 (i)), twice; the tool answered the dialog within seconds
but returned only at its 120 s timeout ("no result after 120 s"), the step log naming the
last `SandboxLog`. Not reported as success.

(f) A dialog of Altium's query compiler reported as the script's error: findings 2026-12-01 ("a mistaken
ECO undone", point 2; "a rule's scope tested", point 1, which corrects the first), build `0.7.0-20261115-172812`. A
script that only opened a board gave `run-time error` ") expected at Line:2, Char:86. Continue
execution?", location "sandbox template", line 2, an undo group closed: the dialog was the
query compiler on a rule scope holding `(HoleSize > 2mm)`, compiled when the board loads. The
first session took it for a doubled quote in its own script. With the scope in mil the board
opened without it. Not reported as success, but pointing at the sandbox. Proposed by the
entry: the result names a query-compiler dialog (its text holds no line of the caller's) as
such. Decided 2026-12-05 in the plan, not the owner (Run 2026-12-01, group 8), as proposed.

Checked 2026-12-05 after the update (R1), code: not met. Upstream's `run_altium_script`,
merged, still answers every Altium dialog after 6 s, (a) to (e) as above; it now saves each as
a picture first (`dialog_snapshots`), which names it to a caller who opens the picture. (f):
a query-compiler box is a `#32770` holding "Continue execution?", so it is taken as the
script's error, and a line outside the script is given as "sandbox template"
(`map_error_line`), as the entry found.

Met again 2026-12-05 (findings 2026-12-05, point 7), the scenario test of build
`0.8.0-20261205-114339`, (c): a Yes/No `MessageDlg` with `timeout_seconds=4` took about 58 s,
"The debugger has been stopped, so it is no longer running", `executor_wedged` true,
`recovered` false, the message still open. Workaround that held: `get_altium_windows` listed
"Confirm" (`#32770`, modal), `dismiss_dialog("Confirm")` closed it, the resident lived on and
the next script ran (A112's planned recovery, by hand).

(f) DONE 2026-12-06, held in the scenario test (its Held line below; BUILT 2026-12-06, Run
2026-12-01, group 8); (a) to (e) stay Open. Cause: the query compiler's error box is the same `#32770` "... Continue execution?"
a script error raises, so the watch takes it as the script's, and `map_error_line` gives its
"Line:N, Char:C", which count in the query, as a place in the run file: line 2 is the
template's `//` line, so "sandbox template", with the diagnosis that the statement there
failed. Seen on AD25, against the entry: `(HoleSize > <n>mil)` raised the same box, and a
number with no unit compiled; a rule added by script with such a scope raised the box at the
add already (A113 found the add silent for an unknown keyword, not for this syntax error).
Fix: `map_error_line` names a position at no code of the run file (a blank or comment line,
past the line's end, or past the file) `where` "Altium's query compiler, on a rule scope of
the board, not this script", with no line; `run_altium_script` then reports `error` "query
compiler error", Altium's text in `altium_message`, and a diagnosis to fix the scope, not
the script, the board perhaps open. No tool description changed. Test before
(`test_live_query_compiler_dialog`, new: a copy of an example board given a rule whose saved
scope is made `(HoleSize > <n>mm)` in the file, a fresh `<n>` each run, a script that only
opens it, Altium read by Win32, a probe and a script on the board): failed, `run-time
error`, ") expected at Line:2, Char:56. Continue execution?", `where` "sandbox template",
line 2. After: 1/1; offline 1009/1009 (`test_sandbox` one new case, the template case moved
to a code line). Decided 2026-12-06 by the run, not the owner: a position at no code of the
run file is the query compiler's and `error` says so, a position on a code line of the
template stays "sandbox template", because only a query's position can fall where no Pascal
is, and "run-time error" with the script's diagnosis sent the caller to their script. Fixed
in `3930e82`, released in `build-20261206-133918`.

Held 2026-12-06: build 0.8.0-20261206-133918, findings 2026-12-06 (the entry of that build),
point 2: (f) held, done: on a copy of an example board given a hole-size rule whose saved
scope was made `(HoleSize > <n>mm)` in the file, a script that only opened it gave `error`
"query compiler error", `altium_message` ") expected at Line:2, Char:56. Continue
execution?", `location.where` "Altium's query compiler, on a rule scope of the board, not
this script", recovered at the first attempt. On two copies of a small 2-layer board given
the same kind of scope the open raised no box at all (Altium did not compile that scope at
load there; a script read the bad scope on the board). `dialogs_dismissed` read 0 while the
box was answered: A137. `run_drc` meeting the same box: A138. (a) to (e) stay Open.

Decided 2026-12-26 by the owner (the opening answer of the run on messages and focus), for (a)
to (d): a message with choices is left open until it is answered, as for the other tools, and
the call names it; a call made meanwhile is refused; `answer_altium_message` gives the script's
result. Known cost: a script that got through because its message was closed by itself now
stops there. Not taken: closed by itself and reported as failed. (e): a probe first, whether an
Altium that answers, with no dialog and a step log that stands still for 10 s, tells a dead
script from a running one; if not, (e) stays Open.

(a) to (d) DONE 2026-12-26 (Run 2026-12-26, messages and focus). Cause: the
tool had a watch of its own, older than A24's: any dialog up 6 s after the launch got
`WM_CLOSE`, whatever its buttons; no message was looked for before the launch, nor at the
timeout, which went straight to the debugger's Stop and its probes; and the run ended with the
call, so nothing could read its result after. Fix: the part of the tool after the launch is
now a run kept apart from the call (`_ScriptRun` in `main.py`). (a) A message with choices up
for the watch's grace ends the call, left open, named with its picture and buttons, `success`
false, "The script waits on it". (b) An open message before the launch is met by
`not_run_behind_messages` (A33): choices, refused; a lone OK, closed, and the call asked for
again. (c) At the timeout an open message is named, and nothing is stopped. (d) The bridge
keeps the run as the call that waits: `answer_altium_message` gives as `reply` what
`run_altium_script` would have given (its result, its script error, or Altium's error box
answered and recovered from), names the next message, or reads the result later when the
message was answered in Altium; the next script or bridge command drops it. A lone OK, a script
error box, a compile error and the query compiler's box are answered as before, also after the
answer. Descriptions: `run_altium_script` 40 characters longer, `answer_altium_message` 37.

Seen on the way: the loop guard's time ran on while the script waited, so a loop after a
message answered late was cut short ("answer 7 loops 0" for 3). The tool now leaves a file
when it leaves a message open, on which `SandboxTick` starts its time again, once per message.

Tests before (`test_live_script_message`, new; Altium read by Win32): with Yes and No, "the
message was closed; the call took 7 s", `success` true, "answer 2"; with `timeout_seconds=4`,
closed after 59 s, "no result after 4 s", four recoveries; a run behind a message already open
launched, and after 60 s "Altium never started the script", the message closed. After: 12/12
there; `test_live_windows` 11/11, `test_live_script_wedge` 1/1, the query compiler's test and
the late reply of `run_drc` 1/1 each; offline 1158/1158 (12 new).

Decided 2026-12-26 by the run, not the owner:
- a message with a lone OK still open at the timeout is left open and named too, the run kept,
  because it is why there is no result, and closing it then would let the script go on with
  nobody reading it. Not when the script never started: the box is then Altium's refusal;
- the open messages are looked for after the leftover script error box is handled, because that
  box has choices and would be refused, not recovered from;
- the loop guard's time starts again after a message, because the wait for an answer is not a
  loop's, and a loop cut short gives a wrong result and saves nothing;
- the waiting script is not said to change the design: the server cannot tell.

(a) to (d) fixed in `7d2c9c3`.

(e) DONE 2026-12-26 (Run 2026-12-26, messages and focus), probed first. What stops the
script is not the mode (A100 (i)) but the value, `Pad.SolderMaskExpansion := ...` on a pad
not yet added. The box is a `TMessageForm` "Error" with
a lone OK, its text only in the picture; the watch closed it after 6 s, and from then to the
timeout, every second, Altium answered, showed no dialog, and the step log stood still: 43.7 s
with `timeout_seconds=40`, "no result after 40 s", recovered at the first attempt.

The same signals on scripts that lived on after a box: a `for` loop, a `Sleep`, and 16 s loops of
PCB:Zoom, of a polygon's `Rebuild` and of opening and closing a board all read as not answering
5 s after the box and until their end, so the rule does not end them. A loop with
`Application.ProcessMessages` read exactly as the dead script for 20 s and then gave its result:
the three signals alone do not tell it. No sign from outside did either: a new script starts at
once in both (nested in the live one), and a script's own `ShowError` raises the same box.

Decided 2026-12-26 by the run, not the owner: the rule is kept, and not used on a script whose
text holds `ProcessMessages` (it goes to its timeout as before), nor while a modal dialog of any
class is up (a script that waits on PCB:Zoom's own box looks dead otherwise), because those are
the cases found where a running script leaves Altium free. Not probed: a long Altium command that
answers messages itself for 10 s after a box; it would be stopped as a dead script.

Fix: `_ScriptRun.wait` ends the run as dead after 10 s of that (`DEAD_AFTER`, `_altium_is_free`),
also after `answer_altium_message`; the result is `error` "script stopped", with the last step,
Altium recovered and the undo groups left open closed, as for a script error (the undo
groups by the same code, not tried with one open). With Altium's main window minimised the call
still goes to its timeout, by the code. No description changed.

Test before (`DeadScriptTest` in `test_live_script_message`, new: the violation on a copy of an
example board, `timeout_seconds=60`): "the call took 64 s", "no result after 60 s". After: 3/3,
that call 20 s; a `for` loop and a loop with `ProcessMessages` after a box both gave their result,
and a script waiting on PCB:Zoom's own box was not taken as dead (it was, with the modal dialog
check left out). The module's other classes 12/12, `test_live_script_wedge` 1/1; offline 1161/1161
(3 new). Fixed in `7d2c9c3`, (e) in `6c2e991`, released in `build-20261226-220559`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-220559 (findings 2026-12-26, points
3 and 4): (a) a Yes/No message ended the call after about 3 s of its 60, left open and named,
`success` false. (b) A bridge command and a second script were refused at once, naming it. (c)
With `timeout_seconds` 2 the same, nothing stopped. (d) `answer_altium_message` gave the
script's result, its next message, and its own error. A lone `ShowMessage` was closed and
counted as before. (e) A script killed by an access violation ended after 21 s of its 90,
"script stopped", the last step named, recovered at the first attempt, the next script run. (f)
held on 2026-12-06, above, so every part has. Not covered: a script with `ProcessMessages` after
a box, which its live test covers (`DeadScriptTest`). Seen beside (d): a message answered in
Altium, its script's result lost to a command that never ran: A169.

### A106 - While Altium starts, calls answer "not responding" and `get_server_status` cannot tell - CLOSED 2026-12-26

Sorted out of the entries of 2026-11-25, point 5, and 2026-11-25 (eleventh), point 1, build
`0.7.0-20261115-172812`. Altium started from `X2.EXE` stays "not responding" for 40 s to two
minutes while it loads its projects; `run_altium_script` and `get_layout` answer "Not run:
Altium is not responding. A script or a long command is still running in it ...". Meanwhile
`get_server_status` says `"server": "Running"`, `altium_found` true, `last_call` "alive", so
a session cannot tell whether Altium would answer. Waiting for the process to respond with
its main window titled was enough.

Proposed by the entries: the message names a start-up as one cause, and `get_server_status`
gives a `responding` field from a probe. Not decided.

Decided 2026-12-26 by the owner (the opening answer of the run on messages and focus): as
proposed, the field named `altium_responding`, null when Altium is not running.

(Both halves) DONE 2026-12-26 (Run 2026-12-26, messages and focus). Cause:
`ALTIUM_HUNG_ERROR` named only a script or a long command, and `get_server_status` read
nothing of Altium's state. Fix: the message names a start-up first (it can take two
minutes: call again), and `get_server_status` gives `altium_responding`: `false` while
`sandbox.altium_hung`, the reading the calls are refused on, says so, `true` otherwise,
`null` when no `X2.EXE` runs. It only reads window state, so it never waits on Altium.
No description changed.

Test before (`StatusWhileHeldTest` in `test_live_altium_busy`, new: a script's `Sleep(20000)`
holds Altium): "KeyError: 'altium_responding'". After: 1/1, `false` in under 3 s while held,
`true` after; offline 1167/1167 (6 new, `test_altium_busy`). Not tried live: a real start-up
and `null`. Windows calls a window hung only after 5 s without its messages, so in the first
seconds of a hold `altium_responding` is still `true`, as the calls read it too. Fixed
in `64b8386`, released in `build-20261226-220559`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-220559 (findings 2026-12-26, point
6): `altium_responding` true when Altium was free, still true in the first second of a script's
hold (the limit noted above), false 23 s into it, true again after; a script sent during the
hold was refused at once, a start-up named first. Not covered: a real start-up, and null with
Altium not running; no live test tried either.

### A81 - The memory guard refuses a read of the unsaved flags, so a restart cannot be checked first - CLOSED 2026-12-26

Sorted out of the group 3 entry of 2026-11-23, point 10, the scenario test of build
`0.7.0-20261123-140004`, given there as a lesson. At the session's start Altium held 3.7 GB
(running since the release's live tests), and the server's memory guard
(`altium_limit_problem` in `server/main.py`, half the machine's RAM) refused every bridge
call ("Altium is using 3.7 GB of memory ... restart it"), and `run_altium_script` with a
script that only lists each open document's unsaved flag as well. The refusal asks the user
to save their work and restart, but what was unsaved could not be read before the restart.
Done instead: `get_project_info` on the focused project (clean), the files of the open
projects hashed, Altium's main window closed (no save prompt, 6 s), Altium started from its
exe, the hashes equal after.

Usage: a session that starts on an Altium of a long live run restarts it first.

Proposed: local; the guard lets a small read of the open documents' modified flags through,
or its refusal says how to check what is unsaved without Altium. Not decided.

Decided 2026-11-23 by the run, not the owner: left out of the run, because it came from group 3's scenario test and the run ends with that group.

Met again 2026-11-25 and 2026-11-30, build `0.7.0-20261115-172812`: (findings 2026-11-25
(tenth), point 1) `get_layout` answered while `get_board_summary`, `get_pcb_layer_stackup`,
`get_project_info` and `run_altium_script` (a script that only sets a string) were refused,
so the guard does not cover every tool and its refusal is no sure sign of which calls reach
Altium; the session's attempt to close Altium's main window was refused by the permission
check and its job did not start. (2026-11-30, "BOM comments", point 1) the refusal came at a
session's third call on an Altium that had only run a working day of the owner's, not a live
run, so the usage line above does not cover it; the owner saved, closed and restarted it.

Decided 2026-12-26 by the owner (the opening answer of the run on messages and focus):
`list_open_documents` runs over the memory limit, and the refusal names it as the way to see
what is unsaved. The window handle limit still refuses every call.

DONE 2026-12-26 (Run 2026-12-26, messages and focus). Cause: `altium_limit_problem` refused
every bridge command over either limit. Fix: it takes the command's name and lets
`list_open_documents` run over the memory limit; the refusal of every other call says that
the list still runs and says which documents are unsaved. The handle limit refuses every
call as before. No description changed.

Test before (`UnsavedReadOverMemoryLimitTest` in `test_live_altium_busy`, new, the memory
share lowered to 0): "Not running 'list_open_documents': Altium is using 1.5 GB of memory
..." and the refusals not naming it. After: 3/3, a copied example's board and project each
listed with the unsaved flag a script had set, both ways round; offline 1167/1167.

Seen on the way: the flag is Altium's `IServerDocument.Modified`, the one `get_project_info`
reads. A parameter added to a project by script (`DM_AddParameter`) left it `False`, so a
change Altium itself does not flag is not listed. Fixed
in `64b8386`, released in `build-20261226-220559`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-220559 (findings 2026-12-26, point
7), as far as it was met: `list_open_documents` marked the one edited board modified and in
front. Not covered: the memory refusal itself, as the limit was not reached (about 1.3 GB) and
not forced; its text was read in the code, and the live test `test_live_altium_busy` covers it
with the limit lowered.

### A61 - `edit_schematic` leaves Altium's focus or selection changed - CLOSED 2026-12-26

2026-11-19 (eighth), point 1: `place_component` from a `.SchLib` left the focus on that
library; the next `get_screenshot(view_type="sch")` was refused ("Altium has a SCHLIB
document focused"), twice, each time one script of `Client.ShowDocument` on the sheet first.
Reported success. Near A26. 2026-11-19 (fifteenth), point 4: after `move_component` the last
part moved stayed selected, its handles in the next screenshot; harmless.

Proposed: local; the edit puts the sheet back in front and clears its selection. Not
decided.

Met again 2026-11-23 (findings 2026-11-23, the group 2 entry, point 6), build
0.7.0-20261123-103915: the same in `build_schematic`. After a build the focused project is
Free Documents, and the symbol library the build used, already open, is left in front,
where another project's board was before; a tool called without `project_path` next reads
Free Documents (`get_project_info` did). Not reported in the result. Local: the document
that was in front shown again at the end.

Decided 2026-11-23 by the run, not the owner: into A61, not a step of this run, because A61
is out of this run by the owner's choice of three groups and the point is the same fault in
another tool.

Met again 2026-12-02 (findings 2026-12-02, "parts added to two existing sheets", point 3), build `0.7.0-20261115-172812`:
`search_library_symbol` with `library_path` left the vendor `.SchLib` open as Altium's current
view; closed by script.

Met again 2026-12-05 (findings 2026-12-05, point 8), the scenario test of build
`0.8.0-20261205-114339`: after `build_schematic` into another project, the symbol library it
used was the active document.

Met again 2026-12-06 (findings 2026-12-06, fourth entry, point 4), the scenario test of
build `0.8.0-20261206-090508`: `get_schematic_data` on a new project of two empty sheets,
one closed and the other in front, left the closed sheet open in Altium after the read
(closed by script at the end). The message says the call opens a closed sheet; that it
stays open is not said: a read leaving a document open behind the user's back.

Decided 2026-12-26 by the owner (the opening answer of the run on messages and focus):
`edit_schematic` and `build_schematic` show again the document that was in front and leave no
moved part selected; `get_schematic_data` closes the sheets it opened itself (known cost: a
repeated read can be slower). `search_library_symbol` stays as it is, because showing the
symbol is its purpose.

DONE 2026-12-26 (Run 2026-12-26, messages and focus). Cause: `OpenLibraryDocument` shows the
`.SchLib` it reads a symbol from, open before or not, a new or a closed sheet is shown to be
worked on, and nothing showed the document from before again; the two reads opened a closed
sheet and never closed it. Fix: `ExecuteCommandInPlace` (`Altium_API.pas`) notes the document
in front before `edit_schematic`, `build_schematic`, `get_schematic_data` and
`get_schematic_pins`, and shows it again at the end, also after a failure. For the two reads
every open document is noted first, before the step that focuses a sheet, and a sheet not
among them is closed unsaved at the end; if that list cannot be made, nothing is closed.
`move_component` clears the moved part's selection. No description changed.

Decided 2026-12-26 by the run, not the owner: `get_schematic_pins` closes the sheet it opened
too, because it opened it by the same lines as `edit_schematic` and is a read like
`get_schematic_data`. A sheet `edit_schematic` opened, a sheet `build_schematic` made and the
`.SchLib` files it opened stay open, only not in front, because the item asks for the front
document there and the sheet is for the user to review. A moved part's selection is cleared
also when it was selected before the call; other parts keep theirs. The empty read's "<n> of
them open" still counts the sheet the call's focus step opened, now saying that a closed one
is opened for the read and closed again.

Test before (`test_live_front_document`, new, 11 tests, 10 failing): the open library in front
and "free documents" focused where the sheet or another project's board was, after
`edit_schematic`, `build_schematic` and a failed call of each; the closed sheets left open by
both reads; "['R5', 'R4'] != ['R5']", the moved part still selected. The selection of
2026-11-19 was not met from a part not selected before: the move selects nothing (read by
script, and no handles in a screenshot), it only kept a selection already there. After:
11/11, among them a sheet open with an unsaved change, which stays open, modified and
changed, through both reads; `test_live_schematic_data_message` 4/4 (it expected the sheet
left open; now closed); offline 1167/1167; `test_live_build_focus` 5/5,
`test_live_edit_nothing_applied` and `test_live_place_library_state` 8/8. Not tried: a sheet
that Altium marks modified as it opens it. Fixed in `ac32cb6`,
released in `build-20261226-220559`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-220559 (findings 2026-12-26, point
8), another project's board in front, read by script before and after: the front document and
the focused project were the same after `edit_schematic` placing from an open and from a closed
`.SchLib` and after a failed call, and after `build_schematic` into a project, as a free sheet
and failing. `move_component` on one of two selected parts cleared only that one's selection.
`get_schematic_data` with one of two sheets closed read both and closed it again; a sheet open
with unsaved changes stayed open, modified. Not covered: `get_schematic_pins`, which its live
test covers (`test_live_front_document`). A `.SchLib` that `build_schematic` opened itself is
left marked modified: A170.

### A168 - `run_drc` gives 0 for a name in `rules` whose rules are all disabled - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-220559`),
point 1, left by A164 (closed), which speaks of enabled rules only. With both hole size rules of
the board disabled, `rules` ["Hole Size"] on a finished check gave `matching_count` 0, no
`rules_not_checked`, no note, and `report.rules` []. Reported success. Cost: a kind that nothing
checked is read as passed, though the board may fail it.

Decided 2026-12-26 by the run, not the owner: taken into this run; such a name is named as not
checked, its rules being disabled, and the count is null when nothing else was asked for or
found, because the caller asked for it by name and reads 0 as a pass. This replaces A164's
choice not to name it.

Built 2026-12-26. Cause: the saved flag of a rule's checkbox is `IPCB_Rule.DRCEnabled` (the
file's `ENABLED`), while the check's script read `Enabled`, True on a disabled rule too; such a
rule was told only by "(Disabled)" in its descriptor, and `drc.not_checked` left a name with no
other rule unnamed. A finished report holds a disabled clearance rule's line, with
"(Disabled)" and 0, and none for a disabled hole size rule.

Fix: `drc.all_disabled`: a name whose rules on the board are all disabled is in
`rules_not_checked`, the note saying so apart from the rules this DRC does not check;
`matching_count` is null when nothing else was asked for or found. A disabled rule's own name
beside an enabled rule of its kind is named too. A misspelt name stays in `rules_unknown`, and
without `rules` nothing changes. The check's script reads `DRCEnabled`. The tool's description
says the new case, at the same length.

Decided 2026-12-26 by the run, not the owner: a stopped check names such a rule in
`rules_not_checked` too and not in `rules_not_reached`, because it did not read as clean there
but the note asked to run again with the limit's rule fixed, which would not check it.

Test: `test_live_drc.py`, `test_a_disabled_rule_is_not_given_as_clean`. Before:
`(None, 0) != (['Hole Size'], None)`. After: it passes, with 8 other tests of `LiveDrcTest` on
`rules` and the lists (9 of 9); one new test in `test_drc.py` and one older case changed (a
disabled name among unchecked ones now gives null); the offline tests 1168 in 62 modules, none
failed. Fixed in
`2b3848c`, released in `build-20261226-234745`.

Seen while building, by reading and by a probe, not fixed here: `get_pcb_rules` and other
places in `pcb_utils.pas` and `silk_autoplacer.pas` also read `Rule.Enabled`, so they take a
disabled rule for an enabled one, and `Rule.Enabled := False` on the temporary query rule does
not set the checkbox. Setting `Enabled` False by script left a clearance rule checked and did
not survive a save.

Held 2026-12-26: its own live test with the build's code, `test_a_disabled_rule_is_not_given_as_clean`,
with the whole of `LiveDrcTest` 14/14: a kind whose rules are all disabled is named in
`rules_not_checked`, its count null.
The scenario test was not run on this build.

### A169 - A waiting script's result is lost to a next command that Altium never started - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-220559`),
point 5, beside A32 (d) (closed). A script's message was answered in Altium, not by the tool,
and the script then held Altium for 30 s. `list_open_documents`, sent in the first second of the
hold, came back after 22 s with "Altium did not start the command (not executed)". When the
script had ended, `answer_altium_message` said only "No Altium message is open": neither the
script's result nor a word that there had been one. By the code the waiting run is dropped when
the next request is written, before it is known whether Altium takes it. Cost: the script ran to
its end and its result or error is read by no one, so the user does not know what it did, and
running it again may do it twice.

Decided 2026-12-26 by the run, not the owner: taken into this run; the waiting run is dropped
only once another command has started in Altium, because a command that did not run put nothing
in its place.

Built 2026-12-26. Cause: the kept call was dropped as the next request was written (a bridge
command) or its script launched (`run_altium_script`), before either had started. Of the same
class, found by reading, in the offline tests on the old code and in the live run:
- a kept bridge command's reply already in was deleted with the leftovers of the next request,
  and one that came in while the next command waited to start was taken for that command's start;
- the next script took the kept script's next message or error box for its own ("query compiler
  error");
- a script told "Altium never started the script" did run, unwatched, once the kept one ended:
  Altium had queued its launch;
- a request left on disk by a failed launch or a cancelled call could be run later.

Fix (`main.py`): the kept call is dropped once `request.json` was taken, or the next script
logged its start. The kept reply is read before the response file is cleared, and a reply to
another request is no start. "Not executed" is said only once `request.json` was taken back; one
already gone has started. A script that never started has its run file emptied, so its queued
launch does nothing, and the result says so. A box that comes up before the new script started,
while the kept call is unfinished, is left to that call and the new one is refused. A compile
error drops nothing, as nothing ran. With no message open, `answer_altium_message` names the kept
call: still running, or stopped without a reply. No tool description changed.

Decided 2026-12-26 by the run, not the owner:
- a script launch Altium did not take within the timeout is taken back, not left queued, because
  "never started" was untrue once it ran, and a second try would then do its work twice;
- a cancelled call's request is taken back too, when Altium has not taken it, for the same reason;
- a script left waiting on a message clears the mark of an earlier stuck script, because it
  proves Altium free of it, and the recovery of a next call would stop the waiting script.

A script that stopped with no result and no box left is still listed as "still running, or it
stopped without one": from the listing the two are not told apart.

Test: `KeptResultTest` in `test_live_script_message.py`, new, two tests: a script holds Altium
after its message was answered by Win32; `list_open_documents`, then a second script, come back
as not started. Before: both `(None, None) != ('run_altium_script', 'answer 2')`, "No Altium
message is open." After: 2/2, and the second script never ran. `ScriptMessageTest` 7/7,
`LoneOkTest` and `ErrorBoxAfterAnswerTest` 5/5, `test_live_windows.AnswerTest` 4/4, the launch
path of `test_live_resident` 1/1, `test_live_script_wedge` 1/1. Offline 1178/1178 in 62 modules
(10 new, in `test_altium_messages` and `test_sandbox`). `DeadScriptTest` was not run again. Fixed in
`57954a4`, released in `build-20261226-234745`.

Held 2026-12-26: its own live tests with the build's code, `KeptResultTest` 2/2, with
`test_live_script_message` whole 17/17: a script's result is still read after a command that
Altium never started, and a script reported as never started did not run later.
The scenario test was not run on this build.

### A170 - `build_schematic` leaves a `.SchLib` it opened itself marked modified, unchanged, and does not say so - CLOSED 2026-12-26

Sorted out of the entry of 2026-12-26 (the scenario test of build `0.8.1-20261226-220559`),
point 9. A131's fault (closed), fixed in `edit_schematic` only: Altium marks a `.SchLib` modified
as it opens it when a copy of that library is already open. The library was closed before the
call; after a build that placed from it, and after one that found no such symbol in it, it was
open and marked modified, its file unchanged. The result does not mention it. Cost: a user who
closes Altium is asked to save a library nobody edited.

Decided 2026-12-26 by the run, not the owner: taken into this run; the library `build_schematic`
opened itself is treated as `edit_schematic` treats one since A131, because it is the same fault:
a `.SchLib` not open when the call starts is closed unsaved at its end, also where the build
fails, and one open before keeps its state. This replaces A61's "the `.SchLib` files it opened
stay open".

Built 2026-12-26. Cause: as in A131; `build_schematic` opens each `.SchLib` it places from by
`OpenLibraryDocument` and closed none.

Fix: A131's code moved out of `EditSchematic` into two helpers in `other_utils.pas`,
`NoteClosedLibrary` (a library not open, noted before the call opens any) and
`CloseNotedLibraries` (each of them closed unsaved), used by `edit_schematic` as before and by
`BuildCircuit` (`schematic_utils.pas`), new around `BuildCircuitFromSpec`, which closes them in a
`finally`. The sheet made stays open, and the document in front is shown again after it (A61).
No tool description changed.

The other calls that open a `.SchLib` by that helper, read:
- `get_symbol_primitives` had the same fault, by the same line, and only reads: fixed the same way
  (`ExecuteGetSymbolPrimitives`, `Altium_API.pas`);
- `edit_schematic` (`place_component`, `replace_component`) closes its own since A131;
- `create_symbols_batch` edits the library, which stays open and modified for the user to review;
- `search_library_symbol` shows the symbol: left as it is (the owner, A61).

Decided 2026-12-26 by the run, not the owner: after `get_symbol_primitives` closed a library it
opened, the document in front before is shown again, because Altium would pick another one as the
library closes; a library already open is still left in front by the read, because later calls
without `library_path` work on it. Known cost: a library the read opened itself is no longer in
front for such a call, and each read by path of a closed library opens it again.

Test: five new tests in `test_live_place_library_state.py`, a copy of the library held open.
Before, 4 of 5 failed, "True is not None : the library the call opened is left open, marked
modified: True": after a build that placed from it, after one that found no such symbol, beside a
library open with an unsaved change, and after `get_symbol_primitives`. The fifth, that read of a
library open with an unsaved change, passed before too. After: the module 9/9, among them the
library open before with an unsaved description, still open, modified and holding it, its file
unchanged. `LiveBuildFrontTest` 3/3 and one test of `LiveEditFrontTest`, `test_live_build_focus`
5/5, `test_live_replace_component` 2 of its 4 run, 2/2, the symbol tests of
`test_live_library_reads` 5/5. Offline 1178/1178 in 62 modules. Not tried: a build stopped by a
script error, which the `finally` covers. Fixed in
`858cf8b`, released in `build-20261226-234745`.

Held 2026-12-26: its own live tests with the build's code, `test_live_place_library_state` 9/9: a
`.SchLib` the build opened itself is closed at the end, its file unchanged, and one open before
keeps its state.
The scenario test was not run on this build.

### A146 - `run_altium_script`'s lint warns of BeginModify inside an iterator loop for a script with no such loop - CLOSED 2026-12-27, the warning was right

Sorted out of the entry of 2026-12-06 ("net class directives by blanket", point 4), build
`0.8.0-20261206-133918`, the build that carries A99's lint (closed). A script renaming 20 nets on a board
(`IPCB_Net.Name`) drew the warning "BeginModify inside the loop over an iterator" for the
nets; the entry says no loop over an iterator made the change. A warning, the run went
through. The script is not in the entry, so which construct the lint read as the loop is not
known.

Proposed by the sort: local; the lint's test given a script of that shape once one is at
hand. Not decided.

Closed 2026-12-27 on the owner's word, nothing changed. The script was found in the local log of
the session that ran it: a `while` loop over a `BoardIterator` of nets, driven by `NextPCBObject`,
with `BeginModify`, the new `Name` and `EndModify` inside it, the construct the lint names, at
the lines it named. So the entry's "no loop" was wrong and the lint right. That the 20 renames
ended does not make the construct safe: the warning says the loop "may never end", and lets the
script run.

### A44 - A live test leaves a temporary `Parts.SchLib` open in Altium - CLOSED 2026-12-27

After the release's
live tests a `Parts.SchLib` from a live test's temporary folder was still in Free Documents.
Local: find the test (those that build a `.SchLib`) and close the library in its tear-down,
so a scenario test starts from a clean Altium. (2026-11-15, third entry, 8.) For the next
run.
Met again 2026-11-23 (findings 2026-11-23, point 7), build `0.7.0-20261123-001227`, in
kind: at the start of its scenario test the project in focus, not a test project, held three
`PCBn.PcbDoc` with no path, unsaved: a live test made boards while that project had focus.
A live test leaves boards behind as well as a library.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27): taken with A134.

Cause: a document with no path was closed only by the line of the test that made it, so a test
that failed before that line left it open; one opened from a test's folder was closed by the
folder's own `close_all_under`, whose outcome nobody read. Which test left the library and the
three boards of November was not found, and none was open at the start of this work.
Fix, in `tests/` alone (one piece of work with A134): `new_document` in `live_altium.py` (and
`new_board` by it) notes the name of what it made, after comparing it with what was open
before, and closes it at the end of the test module when the test has neither closed nor saved
it. A document with no path that it did not make, the user's, is not known to it and stays.
What is open from a test's folder is closed by A134's `remove_folder`, which then asks Altium
again: a document still open fails the clean-up.
A sheet with no path that a tool made (`build_schematic` with no `sheet_path`) is still closed
by the test's own line.

Tests: offline `test_folder_cleanup` (new, 9 tests, with A134's); live `test_live_cleanup` (new,
3 OK): a library left open and modified in a test's folder is closed with it; of two new boards
the one known as the test's is closed and the other stays. Altium's open documents before and
after all the live tests run for this: the same 22, and the server's own resident project.
Fixed in `c025ea9`, released in `build-20261227-030900`.

Held 2026-12-27: the live pass of the run of 2026-12-27, on the code of `build-20261227-030900`: 121 live tests
passed and 1 skipped in 34 legs, no `LEFT BEHIND` line; 41 folders `*_live_*` in `%TEMP%` before
and after it, the same ones, and no test's document left open in Altium.

### A134 - Live tests leave their `*_live_*` folders in %TEMP% - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-06 (third, the scenario test of build
`0.8.0-20261206-083001`), point 10, a lesson for the fork's sessions. 26 folders `*_live_*`
(`intlib_live_` and others) from live tests run between 2026-11-12 and 2026-12-06 remain in
`%TEMP%`, though the tests' cleanup removes them with `ignore_errors`; Altium probably still
held a file in them when the cleanup ran, so the removal failed unsaid. Near A44 (a live
test leaves a library open in Altium).

Proposed: a live test closes in Altium what it opened from its folder before removing it,
and a removal that fails is said. Not decided; not taken into the run of 2026-12-01, for
the owner.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27): taken with A44.

Decided 2026-12-27 in the plan, not the owner: the test's helper
closes, then removes, and says a removal that fails; the folders already in `%TEMP%` on 2026-12-27
(28 of them `intlib_live_`) are not deleted by the run, because the owner was not asked for that.

Cause: not an open document. Altium keeps an `.IntLib` it has just placed a part from open for
a second or so after every document is closed (measured: 1.1 s after the last close, with no
other call), and `shutil.rmtree(..., ignore_errors=True)` ran within that second, once, and said
nothing. 33 of the 41 folders of 2026-12-27 hold only such a library; the rest hold a board, a
sheet's or a library's copy, or nothing, and what held those was not found.
Fix, in `tests/` alone: `remove_folder` in `live_altium.py` closes unsaved every document open
from the folder (by its long, short or `file:///` name), removes the folder, tries again for up
to 10 s, and prints `LEFT BEHIND: <folder>` with the files left when it still stands. It refuses
a folder that is not under `%TEMP%`. The 53 live modules that removed a folder take it in place
of `shutil.rmtree`; a `close_all_under` of the same folder right beside it went into it.

Decided 2026-12-27 by the run, not the owner: a folder that could not be removed is said on
stderr and fails nothing, while a document still open in Altium fails the clean-up, because a
file held a while longer says nothing of what was tested and would make sound tests fail by
chance, and a document left open is what the next test starts from.

Before: `test_live_libraries.LiveIntLibTest` run once, 5 OK, and a 42nd folder in `%TEMP%` with
`QTouch.IntLib` in it, unsaid. After: the same class, 5 OK, no new folder; `test_live_cleanup`
(new, 3 OK), where the old removal is made first and leaves the library, and `remove_folder`
then takes it; 13 tests of eight other changed classes OK, no folder left. On the first
run the set-up of `test_live_sch_second_window` failed (the new editor window did not show the
sheet it was given), code this does not touch, and it passed when run again. Offline
`test_folder_cleanup` (new, 9 tests, one with a file held open: the removal that fails is said)
and all 1187 in 63 modules OK. The 41 folders there before are not deleted; the plan leaves
them to the owner. Fixed in `c025ea9`, released in `build-20261227-030900`.

Held 2026-12-27: the live pass of the run of 2026-12-27, on the code of `build-20261227-030900`: 121 live tests
passed and 1 skipped in 34 legs, no `LEFT BEHIND` line; 41 folders `*_live_*` in `%TEMP%` before
and after it, the same ones, and no test's document left open in Altium.

### A171 - `get_pcb_rules` and other scripts give a disabled rule as enabled - CLOSED 2026-12-27

Found in the run of 2026-12-26 on messages and focus while A168 was built, by reading and by a
probe on a copy of an example board: a rule's checkbox in Altium is `IPCB_Rule.DRCEnabled` (the
file's `ENABLED`), while `Enabled` is True on a disabled rule too. A168 changed the one script
`run_drc` reads its rules by. Still on `Enabled`, by the code: the rule lists in `pcb_utils.pas`
(three places that give `enabled`), its clearance and hole-to-hole reads (three), and the board
outline clearance in `silk_autoplacer.pas`. `Rule.Enabled := False` on the temporary query rule
does not untick it either; set so by script, a clearance rule stayed checked and the setting did
not survive a save. Cost: a rule the user switched off is listed as on, and its limit is used.

Proposed: local; those reads take `DRCEnabled`, first a live test with a disabled rule of each
kind. Not decided: out of the run that found it, because it reaches tools outside its group.

Decided 2026-12-27 in the plan, not the owner: every place that
reads `Enabled` to list a rule or use its limit takes `DRCEnabled`, one more among them that the
text above does not name (the largest silk clearances the silkscreen tools read,
`pcb_utils.pas`), because a rule switched off is then neither listed as on nor used. The
temporary query rule is left as it is, because it is on the board only while a call runs. Where
the dominant rule of an object is a disabled one, the check does not pass the object as clean,
because the rule below it may be the one the DRC applies: probed first. Named by the owner for
the run of 2026-12-27.

Probed 2026-12-27, two rules of a kind, the upper one switched off by `DRCEnabled`: for all six
kinds tried (clearance, width, hole size, hole to hole, silk to silk, silk to solder mask)
`FindDominantRuleForObject` and `FindDominantRuleForObjectPair` give the lower rule, which is
on. Altium's DRC on the same board applied the lower rule too: 11 violations by it, of every
kind but silk to silk (that pair was reported by neither rule), and none by the upper. With
every rule of a kind off they give no rule. `Enabled` read True on every rule, so it is not
used. The object check thus never skipped an object for a disabled dominant rule; it did say "No
violations." where a kind had no rule on.

Cause: the scripts read `Enabled`. Fix: `DRCEnabled` at the eight places: the three that give
`enabled` (`create_pcb_rule`, `get_pcb_rules`, `which_rule`), the silkscreen tools' largest
clearances, the reach of the object check, its two tests of the dominant rule, and the auto
placer's distance to the board edge. The search of the scripts found no other place. The
temporary query rule is as it was.

Decided 2026-12-27 by the run, not the owner: `check_objects_drc` and `route_path` name in
`kinds_not_checked` each kind that has no enabled rule on the board, and the note is then not
"No violations."; `check_silkscreen` does so in `drc_not_checked`, because nothing of the kind is
tested then and an empty list reads as clean (as A168 for `run_drc`). The keys are there only in
that case. `which_rule` says "No enabled ... rule applies". No tool's description changed.

Test: live `test_live_disabled_rules` (new, 6 tests), a copy of the WiFi example with a rule of
seven kinds switched off, read back by script. Before, 5 of 6 failed: seven rules listed as on;
`(300.0, 310.0, 3000.0)` for the silkscreen limits, the disabled rules'; `1211.0 != 31` for the
search margin; no label placed by the auto placer; `None != ['clearance']` with every clearance
rule off. The sixth, the lower rule applied, passed before too. (The scopes of that run's rules were
All; one net since, as Altium's online check took 50 s a rule.) After: 6 of 6. Beside it, 25
others of the tools touched: `test_live_pcb_rules` and `test_live_create_pcb_rule` 12,
`test_live_silk_vias` 5, `LiveRouteTakenOffTest` 5, `LiveRouteViaHoleTest` 3, all OK.
Offline: one new test in `test_silkscreen`, cases in `test_pcb_geometry` and `test_pcb_query`;
all 1188 in 63 modules OK. Fixed in `293202a`, released in `build-20261227-030900`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-030900 (findings 2026-12-27, point 1):
on a copy of a small 2-layer board, in three states, each compared with `run_drc`. With the upper
clearance, width and silk-to-silk rules off by `DRCEnabled` (`Enabled` still True), `get_pcb_rules`
gave them `enabled` false, `which_rule` the lower rule, the object check and the DRC the same two
violations of the lower rules, and `route_path` with `undo_on_violation` and `check_silkscreen`
went by the lower rule too; the search margin fell from 131 to 31 mil. With every rule of the
three kinds off, `kinds_not_checked`, `drc_not_checked` and `run_drc`'s `rules_not_checked` (a null
count) said so. Seen beside it: A173 and A174.

### A145 - `run_altium_script`'s automatic snapshot misses a document whose path the script builds from parts - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-06 ("net class directives by blanket", point 3), build
`0.8.0-20261206-133918`. A script building every path from one prefix
(`P := 'C:\...\'; OpenSchDoc(P + 'x.SchDoc')`) got no snapshot, the note saying "the script
names no document by its full path". Two sheets changed with no rollback. Passing
`snapshot=[...]` works.

Proposed by the entry: usage; the note (`nothing_snapshotted_note`) says a path built from
parts is not seen either. Not decided.

Met again 2026-12-25 (findings 2026-12-25, point 8), build `0.8.1-20261225-115647`: a run that
saved a library under a path joined from two strings took no snapshot, the same note.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27): a path
joined from literals, or from a variable given one literal value, is resolved and its document
copied; one still not seen is named in the result. No new argument. Not taken: the note alone.

Decided 2026-12-27 by the run, not the owner: a variable also stays unresolved when its name is
declared twice (a local or a parameter shadows it), when it is a routine or a parameter, when it
is given bare to `Delete`, `Insert`, `SetLength`, `Str`, `Val`, `Read`, `ReadLn`, `InputQuery`
or a routine of the script with a `var` or `out` parameter, or when one of its characters is
assigned, because a copy of the wrong file reads as a rollback that exists. A `with` counts as a
loop here. A name only compared or shown (`=`, `<>`, `Pos`, `SameText`, `SandboxLog`,
`ShowMessage`, `ResultText :=`) is not listed as not snapshotted, because no document is changed
by it. A full path in a comment is still copied, as before. `snapshot=[...]` or `[]` lists no
names, because the caller chose.

Cause: `doc_paths` matched only one literal holding a whole path. Fix: `sandbox.py` reads the
script's tokens once and resolves a whole `+` expression of literals and of variables set once,
outside every loop, to literals; `unresolved_doc_names` gives the other names ending in a
document's extension, shown in the result's `snapshot.not_snapshotted`, also when other
documents were copied; the note for no document says a path built from parts may not be seen.
The tool's description grew 133 characters.

Test: live `test_live_snapshot_paths` (new): a script changes and saves a sheet's copy through
`P + 'Sheet.SchDoc'`, then the rollback, the file's hash before and after. Before:
`AssertionError: Lists differ: [] != ['...\\Sheet.SchDoc']`, no snapshot. After: 1 of 1. Offline:
4 new tests in `test_sandbox` (173 OK), one of them a script over 300 kB read in under 3 s; all
1192 in 63 modules OK. Fixed in `3e2b10b`, released in `build-20261227-030900`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-030900 (findings 2026-12-27, point 5):
a sheet reached by a prefix variable plus a file name and one by two joined literals were both
copied, though closed before the run; a third, its prefix variable set twice, was named in
`not_snapshotted` beside the two copies. The script changed and saved all three, and the rollback
gave the first two back byte for byte. A name joined to a function's result was named too, though
the script only showed it.

### A140 - `set_pcb_layer_stackup`'s dry run lists 16 values where the call counts 15, and both new layers say `above` the same layer - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-06 (sixth, the scenario test of build
`0.8.0-20261206-133918`), point 7, minors on A37's fix, which held. The 4-layer preset's
dry run on a 2-layer stack listed 16 values (`would_change` the two outer coppers and the
existing dielectric's four; `would_add` two layers, each with its copper thickness and a
dielectric's values); the real call counted `changed` 15, `differences` []: which listed
value was not written is not said (perhaps a new layer's value already at Altium's
default). Both `would_add` entries say `above` "Bottom Layer", so their order is only the
list's.

Proposed: local; the dry run marks a listed value the call will find already set (or the
call counts it), and `above` names each new layer's own place. Not decided; out of the run
of 2026-12-01, for the owner.

Decided 2026-12-27 in the plan, not the owner: `above` names the
layer that comes right below in the final stack, a new one too, and the real call says how many
of the listed values were already set (`already_set`), because the dry run cannot know Altium's
values for a layer that does not exist yet. In Python alone. Named by the owner for the run of
2026-12-27.

Cause: `layer_stack.plan` anchors every new layer above the next *kept* copper below it, which
is what Altium's insert needs, and the dry run showed that anchor. The listed and written counts
differ because a dry run cannot read a layer that does not exist yet.

Fixed in `4244521`, released in `build-20261227-030900`, in Python alone. The dry run's `above` names the next
copper below in the final stack (`new layer 2`, then the bottom layer's name, for the 4-layer
preset on 2 layers); the spec sent to Altium keeps its anchor. The real call gives `already_set`,
the values a dry run lists less `changed`, left out at 0.

Decided 2026-12-27 by the run, not the owner: `already_set` is left out of a call that fails (a
value refused, `differences`, no read back) and of one that removes a layer, because listed less
written may not be true there (which dielectric Altium keeps on a removal is its own).

Test before (`test_dry_run_and_call_count_the_same_values`, live): "Lists differ:
['Bottom Layer', 'Bottom Layer'] != ['new layer 2', 'Bottom Layer']". After: passes, 16 listed,
15 `changed`, `already_set` 1, the same as counted against the same layers added with no value
and read back. The module's other 4 live tests and the offline tests (1196 in 63 modules) pass.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-030900 (findings 2026-12-27, point 6):
the 4-layer preset on 2 layers listed 16 values, then gave `changed` 15 and `already_set` 1;
`above` read "new layer 2", then the bottom layer, and the stack read by script was as asked. The
same preset again: `changed` 0, no `already_set`.

### A143 - `get_screenshot` with a `document:` target says no Altium window was found while Altium runs, and leaves a sheet unfitted - CLOSED 2026-12-27

Sorted out of the entries of 2026-12-06 ("a second project's sheets edited", point 2;
"audit follow-up on a four-sheet schematic", point 1; "net class directives by blanket",
point 2), build `0.8.0-20261206-133918`.
(a) `get_screenshot(target="document:<full path of a closed sheet>", open_if_closed=true)`
failed with "No Altium window found", `restored_document` and `closed_again: true` in the
same result, while Altium answered every other call that minute (`get_server_status`'s
resident bridge alive, `edit_schematic`, `run_altium_script`). In another session Altium was
minimized: the `document:` target gave the same "No Altium window found", which reads as
Altium not running, where `view_type` `sch` said "Altium window is too small to capture
(199x34); is it minimized?". Whether the first session's Altium was minimized is not said.
Both worked around by `render_sheet`. Not reported as success.
(b) a `document:` capture of a sheet whose view was panned to an empty area came back blank
grey; after `Sch:Zoom Action=Document` by script the next showed the sheet. Whether this
target goes through A60 (a)'s fit is not read here.

Proposed by the entries: (a) the `document:` target gives the minimized message. Not
decided; (b) not proposed.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): (a) as proposed. (b) is not
in that run.

(a) built 2026-12-26, proof: the scenario test of `build-20261226-124120`. The window search leaves a
minimized window out, so every caller said there was none. `get_screenshot` with a `target`,
`get_altium_windows` and `dismiss_dialog` now answer "Altium is minimized: restore its window,
and try again" when a main window of Altium's is there minimized, and "No Altium window found"
only when none is. Test before (`tests/test_live_screenshot_covered.py`): `'minimized' not
found in 'No Altium window found'` for all three; after, it passes. In the commit that adds
this. (b) stays open.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
11): (a) only; the item stays open for (b), not covered. `document:` (an open board and a
closed sheet), `current`, `get_altium_windows` and `dismiss_dialog` say "Altium is
minimized"; a read of the board still answers. `view_type` keeps its own sentence ("too small
to capture ...").

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27): (b) a sheet
captured by `document:<name>` is always fitted whole, as `view_type` `sch` does; `document` and
`current` stay as they are, so a view zoomed by hand can still be captured. Known cost: the
sheet's zoom in Altium changes too. Not taken: fitted only when the capture is blank.

(a) held (above); (b) is what waits. (b) cause: `focus_document`, which a `document:<name>`
capture goes through, only showed the document (`Client.ShowDocument`); the whole-sheet fit of A60
was in the `view_type` path alone. Fix: a capture that names a document sends `fit_sheet` with its
request (`screenshot_target.focus_params`), and `focus_document` then sends `SCH:Zoom
Action=Document` when that sheet is the one in front, not a library or a board, and answers
`fitted_sheet`; the request that only brings the earlier document back does not send it. The
description's line for `document:<name>` gained "a sheet is fitted whole" (25 characters). Test
before (`tests/test_live_screenshot_fit.py`, `LiveScreenshotDocumentFitTest`, a copy of an example
project): for a sheet panned off, `no closed sheet border in the capture: the sheet is cut`. A sheet
opened for the capture already showed whole on the old code, where only `fitted_sheet` was missing;
the test that the board's view and the sheet brought back are untouched passed before and after.
After: that class 3 of 3, `LiveScreenshotFitTest` 2 of 2, `test_live_screenshot_view_document` 2 of
2, `test_live_screenshot_covered` 4 of 4, offline 1196 tests in 63 modules, 0 failed. The test's
border finder was made to read a sheet whose top line Altium's Active Bar lies over and whose inner
bottom line the title block takes over: without it `LiveScreenshotFitTest`, code untouched, failed
2 of 2 on a whole sheet in this window layout. Fixed in `655732c`, released in `build-20261227-030900`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-030900 (findings 2026-12-27, point 7):
(b): a sheet zoomed into an empty part came whole by its name, `fitted_sheet` true; a closed one
with `open_if_closed` came whole, was closed again and the board brought back; the board, zoomed
to a part, had the same view after both, with no `fitted_sheet`. (a) held on 2026-12-26, above, so
both parts have.

### A31 - A22's guard misses a call that starts with no window in front - CLOSED 2026-12-27

`ForegroundGuard`
keeps nothing when `GetForegroundWindow` is 0 at the start, so for that whole call Altium
is never sent back: in the scenario test of `build-20261114-225815` it took the foreground
in the middle of a `run_altium_script` (its recovery's `-REditScript:Stop`) and kept it 4
minutes, and every call after found Altium in front and left it there, by design. The 0
came from the server's own path: a probe launch refused by a busy Altium raised its
"Information" box, the guard gave the foreground back, then the box was closed and the
foreground fell to no window (15 s, 15 s, 31 s). Also, a `run_altium_script` that closes one
project and opens another left Altium in front about 3.4 s, 2.75 s of it with no foreground
event (only a 20 ms poll saw it); the same open without the close, 7 ms. Local: keep the
last window that was not Altium's (from the previous call) when the start reads 0, give it
back once more after a box the server closes, and a poll beside the events while a call
runs; a live test for each. (2026-11-14, sixth entry, 2 and 3.) For the next run.
Met again in the scenario test of `build-20261115-114630` (2026-11-15, first entry, 2 (a)
and 3): the resident bridge's start kept Altium's main window in front about 1.5 s, and a
`run_altium_script` closing one project and opening another 2.9 s (the closing script
1.6 s), each with no foreground event, seen by the poll only.

Checked 2026-12-05 after the update (R1), code: not met. The merge kept `ad25`'s
`ForegroundGuard` (A84); upstream's guard (`foreground_guard.py`, not started on the fork)
also does nothing when no window was in front at the start.

Met again 2026-12-26 (the run of that date on messages and focus): `ForegroundTest` failed in
each of its runs by the run's main session, Altium in front for 1.6 s and up to 2.8 s during a
bridge read and 0.16 to 0.23 s during a script (limit 50 ms), the same on the commit before the
run's first fix, whose server code is the release before. It passed 2 of 2 earlier the same day,
and the resident's own case (`ResidentForegroundTest`) passed at the end. The cause was not
looked for.

Decided 2026-12-27 in the plan, not the owner: a probe of why the
give-back came late or not at all on 2026-12-26 first, then the three parts named above, the poll
giving the foreground back again while Altium still has it, because one event gives one try. A
user who clicks Altium while a call runs is sent back, as now. Named by the owner for the run of
2026-12-27.

Cause, probed 2026-12-27 (`GetForegroundWindow` read every 5 ms, each event and each give-back
logged): the give-back was late, never refused and never taken back. (1) In some calls the hook
told nothing while Altium's main window was in front (2.23 s of a resident start, 0.18 to 0.26 s of
a script): the event came only once Altium's UI thread was free again. In the next call of the same
kind it came in time, which is why the test passed and failed by turns. (2) A give-back moves the
foreground in 2 to 6 ms, but its call returns only when Altium's UI thread takes the change, 0.15 to
2.8 s later, and the guard, one thread, saw nothing meanwhile. (3) The test read a late event as
Altium in front, after the foreground was back: part of its times were its own. A box of Altium's
that the server closes over another leaves no window in front from about 10 ms after.

Fix (`foreground.py`): a poll every 20 ms beside the events, both reading what is in front; each
give-back in a thread of its own, and again while Altium still has the foreground; the last window
kept from the call before for a call that starts with none in front, none after a call that found
Altium in front; one more give-back when no window is in front within a second of a box the server
closed (`foreground.box_closed`, called where `altium_messages.py`, `sandbox.py` and `main.py` close
one). A window gone, hidden or minimized is not brought up. No tool or description changed.

Decided 2026-12-27 by the run, not the owner: at most 10 give-backs in a row, 20 ms apart for the
first four and then twice as long each time, a new row once another window kept the foreground
0.2 s, and one or two more as the call ends, because a give-back Windows refuses, or that Altium
undoes each time, would flash the windows for the whole call; the ten span about 1.3 s.
Decided 2026-12-27 by the run, not the owner: a guard stands down for the rest of its call once a
capture brings Altium up (`foreground_guard.altium_wanted`, which only upstream's guard heard),
because a poll would fight the capture for the foreground; the capture gives it back itself.

Tests before, on the old guard with the watch reading what is in front: "Altium had the foreground
for 2234 ms during the call (1 time(s))" (three resident starts, new), 1106 ms (a call that starts
with no window in front, new), and after a box the server closed no window in front (`0 != <the
test window>`, new); `ForegroundTest` and a script that closes one project and opens another (new)
passed in that run, by (1). After, the 50 ms limit unchanged, nobody typing (idle time read around
each run): `ForegroundTest` 3 of 3 runs, `ProjectForegroundTest` 3 of 3, the resident's starts 3 of
3 (nine starts), `NoWindowInFrontTest` 2 of 2; by the probe 0 to 16 ms in each of 11 calls, one of
them with no event for 2.3 s.
Also `MessageOpenBeforeTest` 2 of 2, `MessageTest` 3 of 3, `AnswerTest` 4 of 4, `ResidentTest` 4 of
4, `test_live_screenshot_covered` 4 of 4, `test_live_script_message` 17 of 17, `LiveDrcRepourTest` 4
of 4; offline (`test_foreground` rewritten, 25) 1210 tests in 63 modules, 0 failed. Fixed in `3587dac`, released in `build-20261227-030900`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-030900 (findings 2026-12-27, point 10):
a window of another process in front, the foreground read every 5 ms or so by a thread: Altium
was never seen in front in three reads by the resident (a DRC among them), in a plain script, in
two scripts that closed one project and opened another (about 3 s before), and in one whose
message the server closed; the window was in front after each. The same poll saw a capture's
550 ms. Not covered: a call that starts with no window in front, whose own live test
(`NoWindowInFrontTest`) passed twice when it was built and was skipped in the group's live pass, a
window being in front; and the resident's start, whose own live test passed.

### A141 - `run_altium_script` froze Altium opening and compiling a project not yet open - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-06 ("a footprint copied between two project libraries",
point 1), build `0.8.0-20261206-133918`. A script `GetWorkspace.DM_OpenProject(<path>, True)` then
`DM_Compile`, for a project not yet open in the workspace, a few seconds after
`edit_schematic` had saved two of its sheets and a library of it had been saved by
`SaveDoc`, gave after 120 s "no result after 120 s: the script is still running and Altium
is not responding", last step `sandbox start` (the hang before the first `SandboxLog`, in
the open), `executor_wedged` true. Altium stayed Not Responding, CPU flat (0.14 s in 5 s),
over 5 minutes; `get_altium_windows` listed only the resident script form, no modal dialog;
`get_screenshot` (`current` and `dialog`) "Screenshot operation timed out". Only ending
X2.EXE freed it. After the restart `get_erc_violations(project_path)` opened and compiled
the same project at once, and a script reading the workspace project's
`DM_DocumentFlattened` (no open, no compile) ran in seconds. Not reported as success.
Whether the open or the compile hung is not known. A112 (closed, its fix in this build)
names what Altium shows; here Altium showed nothing, so there was nothing to name or close.
The intro's line on a script that opens a project names exactly `DM_OpenProject(<path>,
True)`.

Proposed by the entry: usage; the line says a project is opened and compiled by
`get_erc_violations(project_path=...)` first, and a script only reads the flattened
document. Not decided: met once, its cause unknown.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27): a bounded try
to bring the freeze back (at most six tries, or two hangs), and either way the usage as proposed:
a project not yet open is opened and compiled by `get_erc_violations(project_path=...)` first.

Probed 2026-12-27 (Run 2026-12-27), not reproduced in six tries, none of them a hang; the cause
is still unknown, and nothing in the server was changed. Each try took a fresh copy of an Altium
example project not open in Altium, with three other projects open: two sheets saved by
`edit_schematic`, a library by `SaveDoc`, and the script at once after the last save. With the
steps before the script and the server it ran on:

1. SpiritLevel-SL1, the `.PcbLib` saved; `DM_OpenProject` alone: 2.1 s.
2. The same, `SandboxLog`, then `DM_Compile` and `DM_DocumentFlattened`: 2.6 s, both steps logged.
3. On build `0.8.0-20261206-133918`, the one that froze, and nearer the entry: a part placed from
   the project's `.SchLib` with a parameter, a footprint made by `create_footprints_batch` before
   the `SaveDoc`, open and compile with no `SandboxLog` between: 2.1 s.
4. As 3, the copy in a git repository of its own, its files changed since the commit: 2.1 s.
5. As 2, in a git repository, the `.SchLib` saved first and the sheets last: 2.6 s.
6. As 4, on Bluetooth Sentinel (more sheets, device sheets among them): 3.1 s.

Every script gave the flattened document's parts (1 did not compile), and `get_erc_violations`
compiled each project after it. Not tried: a fresh Altium, a project open earlier in the session
and closed, a larger project, somebody working in Altium meanwhile.

Written, the usage only: the recipe A62 in `docs/recipes.md` and the intro's line here say that a
project not yet open is opened and compiled by `get_erc_violations(project_path=...)` first, and
that a script then only reads it. This keeps a session away from the freeze; it does not fix it.
If it comes back, the item is open again: a `SandboxLog` between the open and the compile then
says which of the two hung. `test_recipes` passes; no tool or description changed. Written in `9a9a633`, released in `build-20261227-030900`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-030900 (findings 2026-12-27, point 11):
the usage held. For two projects not open, one of them with a sheet saved seconds before,
`get_erc_violations(project_path=...)` opened and compiled it, and a script reading only
`DM_DocumentFlattened` gave its parts and nets at once; the document in front and the focused
project stayed. No freeze. The freeze itself was never reproduced and its cause is unknown: if it
comes back, this item opens again.

### A173 - `run_drc` with `rules` naming a silk-to-silk rule leaves its report rows out - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-030900`),
point 2. On a board with one violation of a silk-to-silk rule, `run_drc` with `rules` naming that
rule gave `report.rules` [] and `rules_omitted` 18 of 18; without `rules` the report has its three
silk-to-silk rows. The violation listed and `matching_count` were right. Reported success. Cost:
the report reads as if it held nothing on the rule asked for.

By the code (`narrow_report` in `server/drc.py`): a row is kept when the words that lead it, up to
its values, are the kind asked for. This kind's row leads with "Silk to Silk", its violations with
"Silk To Silk Clearance Constraint", and `rule_key` drops only the "Constraint", so the two never
match. Silk to solder mask reads the same way ("Silk To Solder Mask"); not tried. `not_reached`
compares a stopped report's rows by the same words.

Decided 2026-12-27 by the run, not the owner: taken into this run, because it is small and a read
that gives a partial answer, the group's kind. A row's lead is compared with its rule in a way
that holds for silk to silk and for silk to solder mask, and every rule kind's lead is checked
against its kind name, because another kind may differ the same way.

Cause, read from Altium: a report row leads with its rule's Descriptor and a violation with the
kind's name, and the two differ for more kinds than the two silkscreen ones: board outline
("Board Clearance Constraint"), routing via ("Routing Via"), plane connect, polygon connect,
differential pairs, matched lengths and others. A rule asked by its own name also kept no row
when it had no violation. Fixed: `rule_key` (`server/drc.py`) takes a row's words for the kind's
name (`_ROW_WORDS`), so the filter, `not_reached` and the rest compare them in one place, and
`_kind` reads a room's row, which leads with the room's name; `narrow_report` also takes a named
rule's kind from the board's rules (`main.py` passes them). Component Orientations (no
descriptor) and Nets to Ignore ("Rule") have no row to be told by. Test before, offline: three
new tests of `test_drc.py` failed (`[] != ['Silk to Silk']`); live,
`test_a_silk_rules_rows_are_in_the_report`: `'Silk to Silk'` missing, `'rules': []`,
`'rules_omitted': 9`. After: offline 1213 of 1213 in 63 modules; live `test_live_drc.py` 23 of
29 (`LiveDrcTest` 15, `LiveDrcProjectTest` 8). `LiveCompileFolderTest` and
`LiveDrcRepourTest` (6) were not run: 405 MB free on the host, under the run's 450.

Decided 2026-12-27 by the run, not the owner: a rule asked by its own name keeps its kind's rows
also with no violation, by the board's rules, because an empty list there reads as if the report
held nothing on the rule.

Fixed in `6ce4b87`, released in `build-20261227-045854`.

Held 2026-12-27: its own tests with the code of `build-20261227-045854`, `test_live_drc` 29 of 29:
with `rules` naming a silk-to-silk rule its rows are in `report.rules`; every kind's lead is matched
to its own name offline. The scenario test was not run on this build.

### A174 - `check_silkscreen` gives another distance than the DRC for the same violation - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-030900`),
point 3. For one silk-to-silk violation, limit 30 mil, `check_silkscreen` gave `distance_mils`
24.6 where the DRC gave 29.596. With a 100 mil rule three different tracks all read 24.6. That the
pair is a violation is Altium's own check and was right. Reported success. Cost: somebody who
moves the text by that figure moves it too far.

By the code the figure is `Board.PrimPrimDistance` on the text (`pcb_utils.pas`), which the notes
at the top of `server/silkscreen.py` say uses the text's box, half a stroke beyond its ink. That
may be the 5 mil between the two figures; it does not explain one figure for three tracks. The
`board_edge` violations take their distance by the same call.

Decided 2026-12-27 by the run, not the owner: taken into this run, because it is small and a wrong
figure. A probe first of what gives the DRC's figure (the violation's own text, or the text's true
outline). If nothing does, the figure is left out or said to be to the text's box, because a wrong
number is never to be given as the distance.

Cause, read from Altium on a copy of an example board: `PrimPrimDistance` measures a text by its
box. Tracks 5, 12, 18 and 24 mil from the box of a stroke-font text read just that, in either
argument order, where the DRC gave 6.97, 13.98, 19.96 and 25.98: half the stroke (1.97 mil) more,
as the 5 mil of the finding is half a 10 mil stroke. One figure for three tracks is the box too:
three tracks on one line below a TrueType text all read 8, the DRC 7.99, 7.99 and 8.43, by the ink
nearest each. The finding's three tracks fit that (one part's outline, one of them failing a 30 mil
rule and two not); no argument order, cache or first pair is at work. For a text and a pad it gives
99999 mil, and a text put 1000 mil off the board read 999.49 mil from the edge.

Fixed: the violation that `ActualCheck` returns holds the DRC's own words in its `Descriptor`, the
same figure to the digit (`Description` holds it too, `Name` does not). `check_silkscreen` sends that
in place of the distance, for silk to silk and for the board edge, and `drc.silk_distances` reads the
figure with the parser `run_drc` uses, to 2 decimals as before. `set_designator_positions`' verify
and `place_label_block`'s check take it from the same call. The verdicts, the arguments and the
descriptions are unchanged. `silk_to_mask` lines never had a distance and still have none.

Others that use `PrimPrimDistance`: `which_rule` reported it as the distance for the silk kinds,
fixed the same way (`drc.rule_distance`; silk to a pad had read 99999). `clearance` and
`check_objects_drc` are left: the clearance rule itself takes a copper text by its box (9 mil, the
DRC 0.229 mm). `check_placement` leaves texts out. The auto placer and `get_designator_options` do
not use it; they measure to the ink by their own geometry.

Decided 2026-12-27 by the run, not the owner: a text on or past the board edge gets no figure,
because Altium calls it a collision however far off the board it is; silk that touches stays 0.
Decided 2026-12-27 by the run, not the owner: `which_rule` gives a silk pair with a text that passes
as `distance_to_text_box_mils`, because there is no violation to read and the box's figure is not
the distance; a pair Altium does not measure (99999) gets none.

Not changed, seen on the way: `check_silkscreen` looks 30 mil around a text's box, so under a silk
rule of more than that it lists fewer violations than the DRC.

Test before, live (`test_live_silk_distance.py`, against the violations a batch DRC leaves on the
board, read by script): `[5.0, 12.0, 18.0, 24.0] != [6.97, 13.98, 19.96, 25.98]`,
`[8.0, 8.0, 8.0] != [7.99, 7.99, 8.43]`, `[999.49] != [None]`, and `which_rule` `5 != 6.97`; the
100 mil limit failed as the 30 mil one. After: 5 of 5; `test_live_disabled_rules.py` 6 of 6,
`test_live_silk_vias.py` and `test_live_designator_visibility.py` 7 of 7; offline 1215 of 1215 in 63
modules, two of them new in `test_drc.py`. The batch DRC listed no board outline violation for the
label 3 mil from the edge, so that figure is held against where the label was put.

Fixed in `64b5a37`, released in `build-20261227-045854`.

Held 2026-12-27: its own tests with the code of `build-20261227-045854`, `test_live_silk_distance` 5
of 5: the figures of `check_silkscreen` and `which_rule` are the DRC's own. The scenario test was
not run on this build.

### A175 - Two `get_screenshot` calls sent in one message run over each other - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-030900`),
point 8. Each call switches the document, waits, copies the screen and brings the earlier document
back, and nothing keeps another call out meanwhile. Met three ways: "No visible editing area for
'<A>'. Visible documents: <B>" while A was open (one of two failing again when repeated on
purpose); target `document`, meant for the sheet in front, reported success with the other call's
board, only `captured_document` saying so; and a sheet's zoomed view already fitted by the other
call. The document each brings back may be the other's as well. The description does not say to
send them one at a time, and a client sends independent calls together. Worked around by one call
per message.

Decided 2026-12-27 by the run, not the owner: taken into this run, because it is a wrong capture
given as success, in the group's files. The calls wait for each other: one lock around the whole
capture, the bringing back of the earlier document included. No new argument.

Cause: a capture is two or three commands with waits of up to seconds between them, and only each
command was held (`_command_lock`). Fixed in `main.py`: `AltiumBridge.capture_alone` runs the whole
of `get_screenshot`, for every `target` and `view_type`, under a lock of its own
(`_capture_lock`), from its first look at the screen to the bringing back of the earlier document,
and lets it go on an error too. It is taken before the command lock, never inside it, so the two
cannot deadlock. A capture's time limits start when its turn comes. A call cancelled while it
captures leaves the capture to end by itself, so the earlier document still comes back before the
next one starts; one cancelled while it waits never runs. No other tool captures by this code
(`render_pcb` and the silkscreen pictures are drawn, not copied from the screen). No argument and
no description changed.

Decided 2026-12-27 by the run, not the owner: the other tools' commands, `run_altium_script` and
`rollback_altium_script` wait for a capture that is running (`capture_over`), because one sent in
the same message could switch the document between the capture's switch and its copy. A capture
does not wait for a command already running unless it needs one itself, as now, because
`get_screenshot(target="dialog")` must still show the dialog a running command is held by.

Not covered: a command or a script that started before the capture and is still running, when the
capture needs no command of its own (`current`, `document` with no name, `dialog`, `panel`,
`region`) or the script reaches Altium after the capture's switch; another server (another
session) using the same Altium; the user.

Test before, offline (`test_screenshot_turns.py`, Altium faked, the order of switch, copy and
bringing back recorded): 7 of 8 failed, among them `('B.PcbDoc', 'B.PcbDoc') != ('Mine.SchDoc',
'Mine.SchDoc')` for target `document` beside another call; live
(`test_two_captures_sent_together_show_each_its_own_document` in `test_live_screenshot_fit.py`, a
sheet and a board by `asyncio.gather`), the document in front after it was the other call's sheet
and not the one before. After: 8 of 8, and the live one, each picture the same as that of the
capture sent alone; live `test_live_screenshot_fit.py` 6 of 6, `test_live_screenshot_view_document.py`
2 of 2, `test_live_screenshot_covered.py` 4 of 4; offline 1224 of 1224 in 64 modules.

Fixed in `cfae683`, released in `build-20261227-045854`.

Held 2026-12-27: its own tests with the code of `build-20261227-045854`, `test_live_screenshot_fit`
6 of 6, among them a sheet and a board captured at once, each its own; offline
`test_screenshot_turns` 8 of 8. The scenario test was not run on this build.

### A176 - `get_screenshot`'s refusal over a taskbar preview names only explorer.exe - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-030900`),
point 9. A capture was refused, rightly (A133, closed), with "a window of explorer.exe lies over
the area". It was a taskbar preview left open over Altium while the pointer was on the other
monitor. The message names the program only and says to move the window away, which a preview does
not allow, so it cost several calls to see what it was. Moving the pointer onto that taskbar
button and off again closed it.

Decided 2026-12-27 by the run, not the owner: taken into this run with A175, because the files are
the same. The refusal says that it is a taskbar preview when it is one, and how it is closed: move
the pointer off it, or onto that taskbar button and off again.

Read on Windows 11: the preview's window is of class `XamlExplorerHostIslandWindow`, but Alt+Tab and
Task View are windows of that class too. The preview alone has a window region (the preview's box),
the other two have none; the titles were not used. Fixed: `screenshot_target.is_taskbar_preview`
goes by class and region, and the refusal reads "Nothing was captured: a taskbar preview lies over
the area. Close it by moving the pointer off it, or onto its taskbar button and off again, and try
again." With another program's window over the area as well, the present words come first and the
preview is said after them. Any other window of explorer.exe keeps the present words. The same for
`target` and `view_type`.

Not covered: Windows 10, whose preview was not at hand to read; it keeps the present words there
unless it is the same window.

Test before, live (`test_live_screenshot_covered.py`, a preview raised by Win+T): `'a taskbar
preview lies over the area' not found in 'Nothing was captured: Altium is not in front, a window
of explorer.exe lies over the area. ...'`. After: 4 of 4; offline, one new test in
`test_screenshot_target.py`, in the counts of A175.

Fixed in `cfae683`, released in `build-20261227-045854`.

Held 2026-12-27: its own tests with the code of `build-20261227-045854`,
`test_live_screenshot_covered` 4 of 4: the refusal says a taskbar preview lies over the area and how
to close it. The scenario test was not run on this build.

### A178 - The order of two Altium boxes open before a call can be the other way round, not tested - CLOSED 2026-12-27

Met in the live pass of the run of 2026-12-27, second round. `test_the_busy_box_over_it_is_closed_first`
(`test_live_windows.py`) opens a script's message and then Altium's busy box, and expects the busy
box on top. In one Altium session, about 35 minutes old and after some twenty other tests, the
message lay on top instead: 4 of 4, on the code of the release before too; after a restart of Altium
the test passed. The test stops at that point, before it calls the server, so nothing is known of
what the server does with the boxes in that order. The cause of the order was not looked for.

Proposed: local; the test takes either order, and checks that both boxes are closed and named and
that the next call runs. Not decided: met after the run's last check, for the next run.

Decided 2026-12-27 in the plan, not the owner: the test makes both orders itself, by putting one box
over the other through Win32, because waiting for Altium to give the other order proves nothing. If
the server fails in one order, that is fixed in the same step.

Cause of the gap: the test took the order Altium gave, and stopped before the server was called
when it was the other one. The cause of that order was still not looked for.

Fix, in the test alone: two cases, `test_the_busy_box_over_it_is_closed_first` and
`test_it_over_the_busy_box_is_closed_first`, each putting one box behind the other with
`SetWindowPos` and reading the order back by `EnumWindows` before the call. The server held in both
orders (the new case, message over busy box, passed on the server as it was, so there is no failing
run): both boxes closed and named, the topmost first, and the next call run. No server file is
changed. `MessageOpenBeforeTest` 3 of 3 (35.5 s), offline 1230 tests in 64 modules, none failed.

Fixed in `01b876c`, released in `build-20261227-101910`.

Held 2026-12-27: its own live test on the code of `build-20261227-101910`, in the live pass of the second
run of 2026-12-27: `MessageOpenBeforeTest` 3 of 3, with the two boxes put in either order.

### A177 - `check_silkscreen` looks only 30 mil around a text, so a larger silk limit gives fewer violations than the DRC - CLOSED 2026-12-27

Seen in the run of 2026-12-27 while A174 was built: `check_silkscreen` tests a text against the
objects within 30 mil of its box. Under a silk-to-silk rule with a larger limit (100 mil was
tried) it lists fewer violations than `run_drc` on the same board, and does not say so. Cost: a
label can read as clean that the DRC reports. A limit above 30 mil is rare for silk.

Proposed: local; the reach is the largest enabled silk limit on the board, which the silkscreen
tools already read (A171), or 30 mil when that is smaller. Not decided: seen after the run's
last check, for the next run.

Decided 2026-12-27 in the plan, not the owner: the reach is the largest enabled silk-to-silk or
silk-to-solder-mask limit on the board, and never under 30 mil, because the check then sees every
pair the DRC can report. Both places that look 30 mil around take it: the designators' check and the
one of a label block's line (`CheckSilkscreen` and `SilkGraphicViolations`, `pcb_utils.pas`).

Cause: both checks searched a fixed 30 mil around the text's box. Fix: `SilkReach`
(`pcb_utils.pas`) gives the largest enabled silk limit, never under 30 mil; `CheckSilkscreen`
reads it once per call, `EditSilkGraphics` once before its lines and passes it to
`SilkGraphicViolations`. A pad's bounding box already holds its mask opening (14 mil for a 6 mil
pad with 4 mil expansion, read by script), so nothing is added to the limit.

Test: `test_6_pairs_beyond_30_mil` (`test_live_silk_distance.py`): a track and two pads 62 to
105 mil from a designator under 100 mil limits, `check_silkscreen` against the DRC's violations,
and a label block's line 62 mil above it. Before: "Lists differ: [6.97, 13.98, 19.96, 25.98] !=
[6.97, 13.98, 19.96, 25.98, 61.97]". After: the module 6 of 6 (tests 1 to 4, under limits of
30 mil, unchanged); `test_live_silk_vias` 5 of 5, `test_live_disabled_rules` 6 of 6,
`test_live_designator_visibility` 2 of 2; offline 1224 in 64 modules.

Fixed in `ba58a21`, released in `build-20261227-101910`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-101910 (findings 2026-12-27, point 1):
silk to silk at 100, 29.8 and 20 mil, the same pairs and distances as `run_drc` (6, 1 and 0); with
every designator shown, 62 silk pairs in both, the farthest 96 mil, and the same 40 pads and vias.
A label block's line was not tried there; it is shown by the item's own live test (`test_6`). What
the check leaves out whatever its reach, tracks and pours against the mask rule, is A179.

### A172 - `query_objects` by a net's tracks also gave an overlay arc with no net, with every rule switched off - CLOSED 2026-12-27

Seen in the run of 2026-12-27 while A171 was built, on a copy of an example board whose rules
were all unticked: `query_objects` with `IsTrack And InNet('<net>')` also returned an arc on
Bottom Overlay that has no net. `which_rule` had matched one object for the same expression with
the rules on. Not looked into: whether it needs the rules off, or comes with that board either
way, is not known.

Proposed: local; the same expression on the same board with the rules on and off, against what
the PCB filter in Altium selects. Not decided.

Decided 2026-12-27 in the plan, not the owner: probed first, because the cause is not known and the
tool asks Altium's own engine. Named by the owner for the second run of 2026-12-27.

Probed 2026-12-27 on a copy of the same example, two tracks of two new nets added: the expression
gave 1 object with the rules on, 2 with all 39 off by `DRCEnabled`, 1 with them on again. Asked by
script, twice for each object, with every rule off: the first object the iterator gives (that arc,
no net) answers True, then False; every other object the same twice. So for `IsTrack` alone,
`InNet` alone, both, and the same text again. It is the first question a new rule is asked, not
the arc. Only the width rules on: the same; only the width rules off, or only the clearance rules
on: right. `which_rule`, compared with above, had been given an area the arc is not in.

Cause: with those rules off, Altium answers True to the first question about the scope of a rule
just added, whatever the object (seen); that the scope is compiled only at that question is
inferred. All that ask by the temporary rule had it: `query_objects` gave one object too many;
`which_rule` refused a pair as it matched 2; `create_pcb_rule` gave a scope that matches nothing as
"1 of 1064". The engine's unit is found by one question, so it would read mm with the rules off
whatever it is: by the code only, as this board's is mm.

Fix: `QueryAddRule` (`pcb_utils.pas`) asks the new rule one question, about itself, and does not
use the answer. No filter over the engine's answers, no tool or description changed. Whether one
question is always enough was counted, every rule off, one board opening: 24 `which_rule` and 48
`query_objects` calls, 96 rules, each with the objects a script reads.

Decided 2026-12-27 by the run, not the owner: the one question stays, with no loop until two
answers agree, because none of the 96 was wrong after it.

Test: `test_7` and `test_8` in `test_live_disabled_rules`, every rule off, the net's tracks read by
script, `which_rule` asked five times about two vias. Without the fix: `[('arc', '', '474'), ...] !=
[('track', 'LIVE_0', '2166'), ('track', 'LIVE_0', '2176')]`, `1 != 0` for a net that is not there,
"object_a matched 2 and object_b 2" five times of five, `'1' != '0'` in `scope_matches`. The first
form of `test_7` failed in the group's pass ("matched 2 and object_b 1") by its own fault, not the
fix's: it asked for the one track of a net to which `test_6` routes a second. After: the class whole
in one leg 8 of 8; `LiveRuleScopeTest` 7 of 7 (a scope Altium cannot compile is still refused),
`test_live_region_kind` and `test_live_pcb_rules` 5 of 5; offline 1230 in 64 modules.

Fixed in `ac618d8`, its test corrected in `38ee54e`, released in `build-20261227-101910`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-101910 (findings 2026-12-27, point 3):
`IsTrack And InNet('<net>')` for nets of 13, 52 and 1 tracks and one that is not there, first with
all 41 rules off by `DRCEnabled`, then with all on: 13, 52, 1 and 0 both times, the same objects,
only tracks of that net, each box equal to the one a script read.

### A111 - `place_components` refuses `designator_text` with `visible` alone, and takes its list only inline - CLOSED 2026-12-27

Sorted out of the entries of 2026-11-30 ("placement of 115 parts", point 1; "a placement of
138 parts", point 1; "a placement of about 300 parts", point 1), build
`0.7.0-20261115-172812`.
(a) `designator_text: {"visible": false}` alone was refused, "placements[31] designator_text
needs x", the whole batch of 81 with it, sent again whole; the description lists `visible`
as a key of its own, and `set_designator_positions` takes it alone. Nothing placed, and said
so.
(b) The list goes only inline, so 115 parts are sent in the call and all come back (A105
(a)); two sessions moved 92 and 337 parts by a script reading a file instead, one not
finding `place_components` at all (it looked at `move_components` and
`set_component_position`).

Proposed by the entries: `visible` alone taken, and an `in_file`. Not decided.

(b) met again 2026-12-01 (findings 2026-12-01, "an existing four-layer board of about 260 parts", point 3),
build `0.7.0-20261115-172812`: a session looking for a tool to place 258 parts at absolute positions with rotations
found `set_component_position` (one part a call) and `move_components`, which by its
description leaves the rotation alone when given 0, so a part cannot be turned to 0 with it
(two were, by script); `place_components` was not found. Done by a CSV read by one script,
checked by `get_layout(out_file)`.

Decided 2026-12-27 by the owner (the opening answer of the second run of 2026-12-27): (b)
`placements` takes the list or the full path of a JSON file that holds it; no new argument. Not
taken: a `spec_file` argument as `build_schematic` has; (a) alone. In the plan, not the owner: (a)
`designator_text` or `comment_text` with `visible` alone shows or hides that text and changes nothing
else of it, because `set_designator_positions` already reads it so; with any other key all the
fields are needed as now.

Built 2026-12-27. Cause: `text_spec` asked every dict for x, y, rotation, height and stroke_width,
and `placements` was typed as a list alone. Fix: a text dict with `visible` alone (true or false) is
sent with the other fields empty, and `PlaceComponentText` then sets `NameOn` or `CommentOn` only;
`placements` also takes the full path of a JSON file holding the list, read by `spec_args`' reader
(`read_json`), a relative path, a missing file, not JSON or not a list refused with nothing placed.
The listing grew 177 characters (231,295 to 231,472). Tests before, in Altium Designer 25 on a copy
of an example board, `tests/test_live_layout.py`, both failed: "placements[0] designator_text needs
x", and a path given as `placements` answered "placements[0] must be an object; ..." once per
character. After: `test_live_layout` 6 tests and `test_live_move_ratsnest` 4 tests pass; offline
1227 tests in 64 modules pass. A part placed at the position read from it moved by about 0.0003 mil,
so the test compares each text's anchor from the part's.

Fixed in `2087b0d`, released in `build-20261227-101910`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-101910 (findings 2026-12-27, point 4):
80 placements from a JSON file, read back right by `get_layout`, the other 35 parts unchanged; a
UTF-16 file taken; a missing file, a relative path, broken JSON, an object, a string and a wrong
`visible` refused, the layout the same after; `visible` alone on designators and comments changed
only that. Two other faults of the tool met there: A180 and A181.

### A98 - No read gives a placed part's box against its origin - CLOSED 2026-12-27

Sorted out of the entries of 2026-11-23 ("placing about 270 parts", point 4), 2026-11-25
(fifth), point 6; (sixth), point 2; (eighth), point 1; (eleventh), point 8; 2026-11-30
("placement of 115 parts", point 1), build `0.7.0-20261115-172812`: met in six sessions,
each placement run. `get_component_data` gives `width` and `height` only, `get_layout`'s
components x, y and rotation, `get_component_primitives` no coordinates; connectors, module
sockets and SOT-223 are far off-centre, so edge placement, corner and hole clearance were
estimated, worked out from `check_placement`'s overlap figures, or read by eye from
`get_footprint_primitives` (four calls of 3 to 8 KB, the rotation worked by hand). Done by
one `run_altium_script` for all parts: the variable typed `IPCB_Component` and
`BoundingRectangleNoNameComment` read into a `TCoordRect` (the lint lets the typed form
through and refuses the same read through an `IDispatch` variable, A53); `BoundingRectangle`
includes the designator (a 463 mil body read 485 mil wide). A placement computed outside
from that dump had exactly the violations `check_placement` then gave.

Proposed by the entries: the box `[x1, y1, x2, y2]` from the origin at the placed rotation
(the one `check_placement` uses, or the courtyard) in `get_layout`'s components or
`get_component_data`. Not decided.

Met again 2026-12-02 (findings 2026-12-02, "four boards of one project group read", point 3), build `0.7.0-20261115-172812`:
`get_component_primitives` on five diodes gave pads and overlay tracks with no coordinates, so
a polarity mark against pad 1 could not be checked; a script with a `GroupIterator` reading
X/Y served.

Decided 2026-12-27 by the owner (the opening answer of the second run of 2026-12-27): taken,
`get_component_data` gives the box. In the plan, not the owner: the key is `box`, `[x1, y1, x2, y2]`
in mils from the board origin at the placed rotation, from the `BoundingRectangleNoNameComment` that
`width` and `height` are read from, which stay, because callers read them; not in `get_layout`,
because its result is larger already.

Cause: `GetAllComponentData` read `BoundingRectangleNoNameComment` and gave only its two sides,
not where it lies against the part.

Fix: `get_component_data` gives `box`, `[x1, y1, x2, y2]` in mils from the board origin, from that
rectangle; `width` and `height` stay, `get_layout` is unchanged. `get_all_component_property_names`
and `get_component_property_values`, which share the export, leave `box` out, so they give what they
gave. The description gains 69 characters (listing 231,472 to 231,541).

Test before (`test_live_component_box`, a copy of the Mini PC WiFi example, four rotated, bottom-side
or off-centre parts): `AssertionError: 'box' not found in {'designator': 'U1', ...}`. After: its 2
tests pass, each box equal to the rectangle read by script, its sides equal to `width` and `height`.
Offline: 1229 tests in 64 modules, none failed.

Fixed in `c6b6f77`, released in `build-20261227-101910`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-101910 (findings 2026-12-27, point 7):
`box` for 12 parts at 0, 30, 45, 90, 180 and 270 degrees, five on the bottom side and some far
off-centre, equal to `BoundingRectangleNoNameComment` read by script, within 0.001 mil of rounding.

### A101 - No tool places or moves a free pad - CLOSED 2026-12-27

Sorted out of the entries of 2026-11-23 ("setting up an existing empty board", point 2),
2026-11-25 (fifth), point 3; (eleventh), point 4, build `0.7.0-20261115-172812`: every
mounting hole went through `run_altium_script`; `place_copper` takes tracks, arcs, vias,
fills, regions and pours, not pads. Held: `PCBServer.PCBObjectFactory(ePadObject,
eNoDimension, eCreate_Default)`, `Plated := False`, `HoleSize`, the three `*Shape` and
`*XSize`/`*YSize`, `Board.AddPCBObject`, `PCBM_BoardRegisteration`; read back by
`get_layout(include_pads)`. Nothing lists the free objects either: `get_board_summary`'s
free Multi Layer count was the only check (A25's region among them).

Proposed: a pad record in `place_copper`, or a recipe. Not decided.

Met again 2026-12-01 in three entries (findings 2026-12-01, "a new board's stack", point 2; "a board's
outline cut", point 1; "an existing four-layer board of about 260 parts", point 4), build `0.7.0-20261115-172812`: four
mounting holes placed by script as above; two moved by script after the outline was cut (no
tool moves a free pad); two more by `Replicate` of an existing free hole, `Name`, `MoveToXY`,
`AddPCBObject`, read back by `get_layout(include_pads)`.

Checked 2026-12-05 after the update (R1), code: upstream's `objects_in_area` lists a box's
pads, and every other kind, each with the component it belongs to, so a box over the board
lists its free objects. Not met: placing or moving a free pad (`drag_copper` moves vias and
tracks; `place_copper` takes no pad).

Decided 2026-12-27 by the owner (the opening answer of the second run of 2026-12-27): a recipe in
`docs/recipes.md` that places, moves and reads back free pads, proved by a live test. Not taken: a
`pads` argument in `place_copper`, as an argument is sent in every turn.

Cause: no tool places, moves or lists a free pad; sessions wrote the script each time, and one that
moved a pad under its iterator did not end.

Fix: a section *A101* in `docs/recipes.md` with three scripts (place, move, list); no tool and no
description changes. The list divides the internal units by 10000 itself, as `CoordToMils` gave
940.945 for 9409449 units, which two decimals then showed as 940.95. `tests/test_recipes.py` takes
a section with several scripts, and one whose live test reads its text out of the file.

Test before (`test_live_free_pads`, a copy of the Mini PC WiFi example, with no section):
`KeyError: 'A101 (1)'`. After: its 4 tests pass; offline 1230 tests in 64 modules, none failed.

Fixed in `3fc6aae`, released in `build-20261227-101910`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-101910 (findings 2026-12-27, point 8):
the three scripts run as written, another board in front before the first: a plated pad with a net
and an unplated one without placed, listed and moved, no component's pad listed; the same after a
save and reopen, and in `get_layout(include_pads)`. A net that is not there gave NOT FOUND (that
branch only, the placing part left out of the script).

### A181 - `place_components` with `layer` and no `rotation` turns a part at 0 or 180 by 180 degrees - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-101910`), point 6.
The description says to omit `rotation` to keep the current one. Two parts moved to the other side
without it went from 180 to 0 and from 0 to 180, in a batch and again alone on the reloaded board;
parts at 90 and 270 kept theirs. `not_as_asked` was empty, as it compares a rotation only when one
was asked for. Worked around by giving `rotation` with `layer`.

By the code: `PlaceComponentsFromList` (`pcb_utils.pas`) sets `Component.Layer`, which mirrors the
part, and sets the rotation after it only when one was given. Not tried: other angles.

Proposed: local; the rotation read before the side is changed and put back after it when none was
given.

Decided 2026-12-27 by the run, not the owner: taken into group 1, second round, by the run's rule for a
new point small and in these files, its own test its proof, because the part
ends turned the other way round, against the description, unsaid.

Cause, probed on a copy of an example board at 0, 90, 180, 270 and 37 degrees, both ways: setting
`Component.Layer` turns rotation r into 180 - r, so every angle but 90 and 270 changed, not only 0
and 180. `set_component_position` and `move_components` change no side.

Fix: `PlaceComponentsFromList` reads the rotation before it changes the side and puts it back after,
when none was asked for; the texts turn with the part, where a call giving that rotation puts them.
A part already on the side asked is left alone. No description change: "Omit ... to keep the current
rotation" is now true.

Test (`test_live_layout.py`, `LivePlaceReplyTest`, five parts at those angles, top to bottom and
back, read by script): before, failed with "0.0 != 180 within 0.001 delta (180.0 difference) : C25
at 0 degrees, put on bottom, rotation not asked: it reads 180.0"; after, the class 5 of 5 OK,
offline 1230 tests in 64 modules, none failed.

Fixed in `d029973`, released in `build-20261227-114039`.

Held 2026-12-27: its own tests with the code of `build-20261227-114039`,
`test_live_layout` 7 of 7: parts at five angles put on the other side and
back with no rotation asked, each read by script with its rotation as before.
The scenario test was not run on this build.

### A180 - `place_components` splits the tracks of the nets it touches, and does not say so - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-101910`), point 5.
After 80 placements `get_layout` gave 1571 free tracks for 1459; two parts "placed" where they
already were took an area's 918 tracks to 973. No copper is lost, but a routed board comes back with
its tracks cut, reported as success. The same fault as A154 (closed), which was in `route_path`, by
another call.

Cause, seen by script on the board just loaded, nothing moved: `Board.CleanNet` on one net took its
tracks from 279 to 363, the total length the same (42209.1 mil); a second call added none.
`CleanMovedNets` (`pcb_utils.pas`) calls it on every net of the parts moved, to bring the ratsnest to
their new places (A94, closed); its comment says it changes no copper, as counted on A94's board.
`set_component_position` and `move_components` call it too, so likely the same; not tried.

In A154 the call was `Board.AnalyzeNet`, and `Net.Rebuild` served in its place. Here A94's probe
found that `Net.Rebuild` leaves the connections of a moved part at the old place.

Proposed: local; the ratsnest brought up to date with no track split, or, if nothing does both, only
the nets that need it touched and the result saying so.

Decided 2026-12-27 by the run, not the owner: taken into group 1, second round, by the run's rule for a
new point small and in these files, its own test its proof, because it changes
a routed board's copper, unsaid.

Cause, probed on a copy of a routed example board (8229 tracks): the three tools moved the part
between `PCBM_BeginModify` and `PCBM_EndModify` sent by `PCBServer.SendMessageToRobots`, and Altium
then kept its connections at the old place, whatever rebuilt the net after it: `Net.Rebuild`,
`ConnectivelyInValidate` with `ConnectivelyValidateNets`, the notices sent for each pad or by
`Board.DispatchMessage`, `HideNetConnects` with `ShowNetConnects`, the pads' nets taken off and put
back. Only `CleanNet` moved them, and it does change copper: run on the nets of a 139-pad part it took
the board from 8229 tracks to 8347 and their length from 1194753.7 to 1194700.5 mil. Moved between the
component's own `BeginModify` and `EndModify`, the part's connections go to its pads at once, and no
track is touched. For the 139-pad part, turned by 90, they were 119, as many as `CleanNet` then gave (7
of them to another point of the same net).

Fix: `set_component_position`, `move_components` and `place_components` move the part between
`Component.BeginModify` and `Component.EndModify`, and then run `Net.Rebuild` on its nets in place of
`Board.CleanNet` (`RebuildMovedNets`, before `CleanMovedNets`, in `pcb_utils.pas`; its comment
corrected). Nothing is split, so the result has nothing to say; no description changed. Read by script
too: a part put on the other side, one turned by 33 and locked, and a locked part moved have their
lines at their pads, and one Undo takes a placement back, where the old code needed two (the first took
only `CleanNet`'s change back).

Decided 2026-12-27 by the run, not the owner: `Net.Rebuild` is kept after the move, though the lines
were right without it on the one part tried, because the tools brought the whole net's lines up to date
before, the ones wrong for another reason too (A3), and it changes no copper.

Test (`test_live_move_ratsnest.py`, new class `LiveMoveKeepsCopperTest`: every track, arc and via of a
routed board read by script before and after, a part on nets of its own for each tool, and one placed
where it is): before, 4 of 4 failed, "tracks, arcs, vias or the tracks' length changed": 7703 tracks to
7711 (`move_components`), 7711 to 7734 (`place_components`), 7734 to 7818 (placed where it is), 7818 to
7824 (`set_component_position`). After: the module 8 of 8 OK, A94's four among them;
`test_live_layout` 7 of 7; offline 1230 tests in 64 modules, none failed.

Fixed in `4813ac5`, released in `build-20261227-114039`.

Held 2026-12-27: its own tests with the code of `build-20261227-114039`,
`test_live_move_ratsnest` 8 of 8: the tracks, arcs and vias of a routed
board the same before and after each of the three tools, the connections at the moved pads.
The scenario test was not run on this build.

### A179 - `check_silkscreen` does not ask silk to solder mask about copper tracks and pours, which the DRC reports - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-101910`), point 2.
Every designator shown, a 60 mil silk-to-mask rule whose second scope is `All`: `run_drc` gave 71
silk-to-mask violations, `check_silkscreen` 40. The other 31 were 16 tracks and 15 poured regions on
the copper layer under the text, 5 of them collisions and 15 within 30 mil, so the reach (A177) is
not the cause. Nothing in the result says so: `drc_not_checked` names only the board edge, and the
description calls the check the test a batch DRC runs. A label can read as clean that the DRC
reports. A board whose mask rule is scoped to pads does not show it.

By the code: `CheckSilkscreen` asks the mask rule about pads, vias and objects on the mask layer
only, and `SilkGraphicViolations`, for a label block's line, the same (`pcb_utils.pas`). Not looked
into: why Altium counts copper with no mask opening.

Proposed: local; the same rule asked about the other copper on the text's side, or the result says
that it was not.

Decided 2026-12-27 by the run, not the owner: taken into group 1, second round, by the run's rule for a
new point small and in these files, its own test its proof, because the check then
misses what the DRC reports and does not say so.

Cause, probed on copies of three boards: the engine and the DRC agree. `ActualCheck` of the mask rule,
asked by script about every track, arc, fill, region, pad and via near the texts, gave the DRC's 71
violations on the finding's kind of board (60 mil, second scope `All`), the same pairs and figures: 16
tracks, 15 poured regions, 40 pads and vias. What counts is the copper that a solder mask opening
bares, on the text's side: a track where it enters its pad, a pour over a pad, an arc, a fill or a
region in the opening, measured to the bared part (a track into a pad read 1.472 mm, the pad itself
1.574). Not counted by either: a track under the text in no opening, the other side's copper, a pour
cutout, a copper text in the opening. With the second scope `IsPad` no rule holds for the pair. The check asked about pads, vias and the mask layer only.

Fix: both places (`CheckSilkscreen`, `SilkGraphicViolations`, `pcb_utils.pas`) ask the mask rule about
every object on the copper layer of the text's side. `check_silkscreen`'s description says "silk,
copper, mask objects" for "silk, pads, vias, mask objects", 4 characters less.

Cost of the script's check, every designator shown, one run each before and after: a board with 5055
copper objects on its outer layers, 73 texts, 3.7 and 4.0 s with its own rules, 3.9 and 4.9 s with
the mask rule on `All`; two small boards 0.1 to 0.3 s more. With their own rules the three boards gave
the same count of each kind of violation as before; on `All`, one text of a small board had only a pour
against it and had read as clean.

Decided 2026-12-27 by the run, not the owner: the new lines have no distance, because no `silk_to_mask`
line has one (A174) and those of pads were to stay as they are; the engine's figures were compared
with the DRC's by script instead.
Decided 2026-12-27 by the run, not the owner: the auto placer (`silk_autoplacer.pas`) is left as it is,
because it does not judge by this rule: it keeps a text's box off the pads, and the vias if asked, by a
gap of its own, and asks about no mask object. Nor do `get_designator_options` and `view_silkscreen`,
which measure to the openings themselves, and bared copper lies inside one.

Test (`test_live_silk_distance.py`, `test_7_copper_in_a_mask_opening`: a text and a label block's line
beside a pad with a track, an arc, a fill and a region over it, and a text of the example board near a
pour, on the bottom side; the count of each kind against the violations a batch DRC leaves): before,
listed and the DRC's: `'C11': ({}, {'PolyRegion': 1})`, `'C37'` and `'the line'`: `({'Pad': 1}, {'Arc':
1, 'Fill': 1, 'Pad': 1, 'PolyRegion': 1, 'Track': 1})`; with the second scope `IsPad` it passed before
and after. After: the module 7 of 7, `test_live_silk_vias` and `test_live_designator_visibility` 7 of
7, `test_live_disabled_rules` 8 of 8; offline 1230 tests in 64 modules, none failed.

Fixed in `3638c11`, released in `build-20261227-114039`.

Held 2026-12-27: its own tests with the code of `build-20261227-114039`,
`test_live_silk_distance` 7 of 7: the pairs `check_silkscreen` and a label
block's line give on tracks, arcs, fills and pours are the DRC's.
The scenario test was not run on this build.

### A182 - A live test's library is left installed in Altium, so its folder cannot be removed - CLOSED 2026-12-27

Met in the second run of 2026-12-27, at its step on the old test folders. Altium has a live test's
library still installed, `Parts.IntLib` in the test folder `intlib_live_89jw36kt` in `%TEMP%`, so the
folder cannot be removed, also after a restart of Altium. Read 2026-12-27 by a read-only script
(`IntegratedLibraryManager.InstalledLibraryPath`): it is one of three installed. Which test installs
one and leaves it was not looked for.

Proposed: local; the library uninstalled and the folder removed, and the test that leaves it found
and made to take it out at its end. Not decided, for the owner: may the library be uninstalled and
the folder removed, as taking it out changes the owner's Altium, which no grant of that run covers;
and the test found that leaves it.

Decided 2026-12-27 by the owner ("library sisa tes boleh dihapus"): the library is uninstalled and
its folder removed, in the run of 2026-12-27 on schematic reads and builds; the test that can leave
one is made to take it out. Read at the plan: the folder's prefix is `test_live_libraries`', and it
holds that one file, of 2026-12-06.

Done 2026-12-27 in that run, the library's part: uninstalled by its path as Altium lists it, the list
read back with the other two still there, and the folder removed. The test's part is the next step.

Done 2026-12-27, the test's part. Cause: `compile_intlib` registered its uninstall only after the
compile returned, and `uninstall` did not read back what it did. `test_live_multipart`, which also
compiles a library (the plan named one module), had the same gap. Fix, `server/tests/` only:
`live_altium.uninstall_libraries(folder)` takes out every installed library under the folder, each by
the path as Altium lists it (long or 8.3 short), reads the list back and fails by name on one still
there; it is registered before the compile in both modules and before the install in
`test_live_symbol_footprint`; `compile_intlib` closes its project also when the compile raises. Test
before, `LiveIntLibCleanupTest`, the compile made to raise after Altium installed the library: "a
library of the failed set-up is still installed", with its folder `LEFT BEHIND`. After: 1/1, and
`LiveIntLibTest` 5/5 and the symbol footprint test that installs a library 1/1; the installed list
read back as before, no test folder left; 2 new offline tests, 1232 in 64 modules, none failed. Seen
in the same work: the test's own clean-up on the old code passed the path in lower case, and the
library stayed installed. Not from this change: `test_live_multipart`'s `test_parts_from_an_intlib`
did not run its build, its guard saying "the focused project is not the test's" (another project
open in Altium was focused), the same on the code before; its class set-up and clean-up ran without
error. Fixed in
`97bb334`, released in `build-20261227-171738`.

Held 2026-12-27: its own live test with the code of `build-20261227-171738`, `test_live_libraries` 6 of 6: a set-up
made to fail after Altium installed its library left none installed. The multi-part (9) and the
symbol footprint (11) tests, which use the same clean-up, passed, and no test folder was left.

### A183 - `set_parameter` changes a simulation model's parameter in place of the part's - CLOSED 2026-12-27

Found in the run of 2026-12-27 on schematic reads and builds, in A107's step, live on a copy of an
example of Altium's: `edit_schematic`'s `set_parameter` takes the first parameter of that name, in any
case, that the part's iterator gives, and the iterator gives the parameters of the part's models too.
"Value" set on a capacitor with no such parameter of its own answered `applied` 1 and, read from the
saved sheet, had changed its simulation model's `VALUE`; the part got none.

Proposed: local; only the part's own parameters are matched, as `get_schematic_data` lists them since
A107.

Decided 2026-12-27 by the run, not the owner: taken into the run, its own live test its proof, because
the call reports success while it changes something else in the saved sheet, and the fix is small and in
the files of A107.

Cause: the places that look a part's parameter up by its name walked the part's iterator without asking
whose parameter it gave; a simulation model's sit under the model, not the part.

Fix (`schematic_utils.pas`): `IsOwnParameter` (A107's) is asked in `FindSchText` (`set_parameter`,
`move_text`, a DbLib part's parameters), in `build_schematic`'s `parameters`, in `StyleComponentText`'s
lookup by name, and in `replace_component`'s noting, giving and listing of the parameters' places. Read
and left as they were: `FindChildParameter`, `SetSymbolComment` and `AddSymbolPropertiesJSON` asked
already; `get_project_components` reads the compiled project's parameters, not the iterator.
`StyleComponentText` still hides every parameter the iterator gives, a model's too, before it shows the
ones it places; it finds none by name there.

Before, `test_live_model_parameter` 3 of 3 failed: "1 != 0" (`move_text` of "Value" answered `applied` 1
on a part with none), and twice "{'TYPE': 'Capacitor', 'VALUE': '22nF'} != {'TYPE': 'Capacitor', 'VALUE':
'0.1uF'}" (with '1uF' for the build). After, 3 of 3, and `test_live_replace_component` 4,
`test_live_schematic_data_fields` 4, the offline modules 1,239. `replace_component`'s part of the fix has
no test that fails without it. Fixed in
`9162639`, released in `build-20261227-171738`.

Held 2026-12-27: its own live test with the code of `build-20261227-171738`, `test_live_model_parameter` 3 of 3: the
simulation model's `VALUE` as it was in the saved sheet, the part's own parameter there.

### A184 - `build_schematic` says a ground port's "GND" label cannot be hidden - CLOSED 2026-12-27

Found in the run of 2026-12-27 on schematic reads and builds, in A67's step, live: the description of
`build_schematic`, and a comment in `schematic_utils.pas`, say that a ground port's "GND" label is
always drawn and that `ShowNetName` cannot hide it. A `power_ground` port added by `edit_schematic`
with `show_net_name` false drew no name. Not tried on a port `build_schematic` places.

Proposed: local; tried there, each ground style, and the line made true.

Decided 2026-12-27 by the run, not the owner: taken into the run, its own live reading its proof,
because the line sends a session to work around a thing Altium does, and the same tools are in it.

Read 2026-12-27 (AD25): `build_schematic` placed, on a project-less sheet, one port of each ground
style (`power_ground` 4, `signal_ground` 5, `earth` 6) with `show_net_name` false and one with true,
once named apart and once all named "GND". `ShowNetName` read back by script False and True, and the
capture of the sheet showed the name only under the ports with true. No style always draws its
label: the claim was wrong. Cause: the claim stood in the text unread against Altium.
Fix: the line in `build_schematic`'s description, the comment in `schematic_utils.pas` and the same
claim in `dev/SCHEMATIC_CONVENTIONS.md` (which the description tells a caller to read) say that
false hides the name; no code changed, so no failing test. Listing 232,292 to 232,270. Offline 1,256
tests in 64 modules, 0 failed. Fixed in
`bc23007`, released in `build-20261227-171738`.
`port_overlap` and `render_sheet` against the same capture: right. Hidden, neither has a name box or
draws a name. The symbols agree within the line's width (6 mil). Shown, the name of `signal_ground`
and `earth` is within 4 mil; `power_ground`'s is drawn 14 mil further from the point than the
server's (224 to 282 against 210 to 270), within the 15 mil A72 held its print to; not changed.
Decided 2026-12-27 by the run, not the owner: `dev/SCHEMATIC_CONVENTIONS.md` is corrected too and the
14 mil left, because a caller reads that file before building, and a screen capture (2.5 mil a
pixel) is coarser than the print A72 measured.

Held 2026-12-27: its own live reading, above, and the line read in the listing of `build-20261227-171738`.

### A87 - Offline tests that reach the real server's folders and Altium's windows - CLOSED 2026-12-27

From Run 2026-11-22, its recipes step (`closed_items.md`, A55): `test_build_info`'s
`ServerStatusTest` calls the real `get_server_status`, so an offline run looks for Altium's
windows and may write and prune the resident's folder; `test_symbol_footprint` made and
removed a temporary file in the real exchange folder, and the server's log grew. The step
then ran the list with a scratch exchange and data folder. Nine tests of the offline list
(`InUseTest` 2, `ExchangeLockTest` 2, `test_dblib`'s database tests 4, `ServerStatusTest`
1) start or stop processes or look for Altium's windows.

Proposed: local; the offline tests given a scratch exchange and data folder by default, and
those that touch processes or windows marked apart. Not decided.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27 on schematic reads and
builds): taken, the tests only, the server unchanged.

Built 2026-12-27, tests only, the server's files unchanged. Cause: the test modules import
`main` as a server does, so an offline run used the real exchange folder and data folder.
Seen on the old code with an audit hook in the test processes: writes and removals of spec,
pin-map and symbol-spec files in the exchange folder, 8 removals of `mcp_script_stuck.txt`
there, 30 writes to the real log (151,710 to 206,394 bytes), and removals tried in the
user's `snapshots` (`test_sandbox`, through `Sandbox.prune`).

Fix: `server/tests/__init__.py` gives each test process a scratch folder under `%TEMP%`,
removed at its end: `ALTIUM_MCP_HOME` for the data folder, and for the exchange folder,
which has no setting, `main` loaded with that one path replaced in its source (an
`ImportError` if the line is no longer there once). `ALTIUM_LIVE=1` changes nothing.
`ServerStatusTest` fakes the process and window lookups. `InUseTest`, `ExchangeLockTest`
and `SearchDatabaseTest` say they start processes of their own; the last is in
`test_dblib_search`, not `test_dblib` as above, whose database tests fake `run_selects`.
Not covered: a test file run as a script (`python tests/test_x.py`) or `discover -s tests`,
which do not import the package before `main`.

Test before: `ScratchFoldersTest`, "AssertionError: True is not false :
C:\Users\Public\altium_mcp is in the real C:\Users\Public\altium_mcp". After: the
offline list 1,257 tests OK, three at a time and as `tests.yml`'s one process; both folders
listed (name, size, time) the same before and after, the audit hook no write in either, no
scratch folder left; one test alone OK; `test_live_spec_file` 1 test OK on the real folders.
Fixed in
`af64855`, released in `build-20261227-171738`.

Held 2026-12-27: its own tests with the code of `build-20261227-171738`: offline 1257 of 1257 in 64 modules, three
at a time, the scratch folders in use; the 19 live modules of the group on the real folders.

### A85 - Small points of `build_schematic` seen by A45 and A46 - CLOSED 2026-12-27

From Run 2026-11-22, what A46 and A45 (`closed_items.md`) list as seen and left, by reading
the code, not tested: (a) a build with a missing part comes back as the error text, with no
pin map, and a failed build's warnings are inside that text; (b) `pin_map.txt` in the
exchange folder is read after the bridge's lock is released, so two sessions building at
once could read each other's map; (c) the same part given twice under one designator is
placed twice, unreported; (d) text placement by `param_placement.txt` measures the body
over all of a symbol's parts, not the part placed.

Proposed: local; each confirmed by a test first. Not decided.

(e) Found at the plan of 2026-12-27, by reading the code, not tested: (b) is wider than the pin map.
`build_schematic` writes `circuit_spec.txt` and `edit_schematic` writes `sch_edit_spec.txt`, each
under one fixed name, before the exchange lock is held, so of two sessions calling at once the first
can build, or edit its sheet, from the second's spec, reported as success.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27 on schematic reads and
builds): (c) is refused before anything is drawn, the designators named, one not numbered yet (`R?`)
still free to repeat; (d) is not taken: the text placement runs only where `param_placement.txt` was
made by hand with the script in `dev/`, no tool writes it, and it was never met.

Decided 2026-12-27 in the plan, not the owner: (b) and (e) by a file name of each call's own, as
`place_copper` has, because a longer lock would hold the bridge for work that needs no Altium; (a) as
fields of the reply with no pin map, because the sheet is built again anyway.

Built 2026-12-27, (a), (b), (c) and (e); (d) is not taken (the owner, above), and the item moves
whole. The causes were as read above. Fix: each `build_schematic` call writes its spec to
`circuit_spec_*.txt` and has its pin map written to `pin_map_*.txt`, each `edit_schematic` call its
spec to `sch_edit_spec_*.txt`, the names passed to the script (`spec_file`, `pin_map_file`) and the
files removed after, also when the call fails; a build with parts missing answers as its fields
(`success` false, `error`, `sheet`, `missing_parts`, `warnings`, the counts, no pin map,
`_lift_failed_result` unchanged; the `project_note` no reply could reach is gone); the same part
given twice under one designator is refused before Altium is called, every one named. The listing
grew 135 characters (231,537 to 231,672); no tool or argument added.

Test before, offline (`test_spec_args.CallsAtOnceTest`, a faked bridge that waits for both calls):
"built from the other call's spec" for two builds, and "'ONE' not found in 'LABEL|0|0|0|0|TWO'" for
two edits. Live, `test_part_missing_from_an_intlib_is_reported` on the old code: "AssertionError:
0 != 1", the reply `success` and the error text only, no `missing_parts`. After: offline 1239 tests
in 64 modules, 0 failed; live, Altium Designer 25: intlib libraries 5, pin map 2, spec file 1, build
focus 5, multi-part 9, edit nothing applied and the build into a project 5, replace wires 14, the
placed part's footprint 1, all passed. The multi-part class refuses to run while another's project is
focused, so its two legs ran with a new library in front that was in no project.

Decided 2026-12-27 by the run, not the owner: designators are compared without regard to case,
because `r1` and `R1` are one part to Altium's compile and refusing is the check that stays honest.

Fixed in
`6afd76a`, released in `build-20261227-171738`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-171738 (findings 2026-12-27, the third
entry, point 1): (a) and (c) seen. A part not in its library: `success` false with
`error`, `sheet`, `missing_parts`, `warnings` and the counts each a field of its own, no pin map, no
file, the project unchanged. One designator twice (`R1` and `r1`, and a two-part symbol's part A by
default and by number): refused, both named, no new sheet; two `R?`, and parts A and B of one
designator, built. An ordinary build and edit read back right, and no per-call spec or pin map file was
left. Not tried there: two sessions calling at once, (b) and (e), which rest on the item's own offline
tests (`CallsAtOnceTest`, two calls at once over a faked bridge).

### A107 - No read gives a placed part's parameters, description or symbol - CLOSED 2026-12-27

Sorted out of the entry of 2026-11-25, point 3, build `0.7.0-20261115-172812`, A67 (a)
beside it. `get_schematic_data` gives a placed part's position and only `Designator_Prefix`
and `Comment`, not its other parameters (manufacturer part number, a distributor code),
description, symbol name or footprint link; `get_component_data` reads the board. Four
scripts in one session to read them.

Proposed: local; `get_schematic_data` lists every parameter, the description, the symbol and
library, and the footprint models with their library path. Not decided.

Met again 2026-12-02 (findings 2026-12-02, "a board updated from its schematic", point 2), build `0.7.0-20261115-172812`:
`get_component_property_values('LCSC')` returned `[]` as success where the placed parts carry
that parameter, set the same day; its description does not say whether it reads the board or
the sheets, and `get_component_data` gives no parameters either.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): in part:
`get_component_property_values` says that it read the board and which properties it has. The
rest, `get_schematic_data`'s, is not in that run.

Built 2026-12-26, the property values' part; `get_schematic_data`'s stays open. Cause:
`get_component_property_values` listed only the parts that had the property, so a property
no part has gave `[]`, with nothing to say that the board was read and not the sheets. Fix:
in that case it answers `read` (the PCB board's parts, not the schematic sheets), the
`property`, `values` [] and `board_properties`; its description says it reads the board (125
characters longer). A property some part has is answered as before. Test before
(`tests.test_bridge_json`, the bridge faked): `AssertionError: [] == []`. After: it passes;
offline 1,085 OK. Proof: the scenario test of
`build-20261226-124120`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
7): the property values' part only; the item stays open for `get_schematic_data`'s and for
the property's case, below.

The property's name, a new part (findings 2026-12-26, point 7), build
`0.8.1-20261226-124120`: `get_component_property_values` matches it by case, so "Footprint"
answers that no part has the property, beside a `board_properties` list holding "footprint".

Decided 2026-12-26 by the run, not the owner: this part taken into group 2, by the run's rule
"a new point, small and in these files, a new item", with A161: the property's name is
matched without regard to case, because the answer names the property and denies it at once.
`get_schematic_data`'s part stays out of the run.

Built 2026-12-26, the property's case. Cause: `get_component_property_values` looked the name
up as written. Fix: a part's property is taken by that name, else by the same name in another
case. Test before (`tests.test_bridge_json`, the bridge faked): "Footprint" answered
`{'read': ..., 'board_properties': [...]}` `!= [{'designator': 'R1', 'value': '0603'}]`.
After: it passes; offline 1,129 OK. Proof: the scenario test of `build-20261226-185127`.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, point
11): the property's case only; the item stays open for `get_schematic_data`'s part.
"Footprint", "footprint", "ROTATION" and "Rotation" give the values; a misspelt name still
answers what was read and which properties there are.

Checked 2026-12-27 at the plan of the run on schematic reads and builds, code: `GetSchematicData`
lists every parameter the component's iterator gives, and did before the build of the entry that
found two only, so why it found two is not known. `get_project_components` gives the symbol's name,
the footprint's name and, asked for, the parameters.

Decided 2026-12-27 by the owner ("gas" to the plan's proposal, which named this part):
`get_schematic_data`'s part is taken. In the plan, not the owner: a probe of the parameters first,
then `description`, `symbol`, `library` and `footprints` for the parts asked for, an empty value left
out, because a result carries only what it has.

Probed 2026-12-27, live, on copies of the SpiritLevel-SL1 example, against the saved sheets' records:
no parameter is missing, for the 69 designators of three sheets as they come, for a part given two
parameters by `edit_schematic` and not saved, and for a part `build_schematic` placed with two. Why
the entry of 2026-11-25 found two only stays unknown. The other way round it was wrong: Altium's
iterator also returns the parameters of the part's models, so a capacitor with a simulation model
listed the model's `TYPE` and `VALUE` as its own, and a diode `Netlist`, `Kind` and more.

Built 2026-12-27, `get_schematic_data`'s part. Fix, in `GetSchematicData`: a parameter is listed only
when it is the part's own (`IsOwnParameter`, as the symbol dump does), and each part gains
`description`, `symbol`, `library` and `footprints` (`name`, `current`, `library`), an empty value
left out. No tool or argument added; the description names the fields, the listing 78 characters
longer (231,672 to 231,750). One part's reply, compact, without the new fields and with them: a
resistor with eight footprints 402 to 877 characters, a part with one footprint 823 to 1,064; all 69
22,247 to 43,346.

Test before (`tests.test_live_schematic_data_fields`, new): "AssertionError: {} != {'description':
'A resistor, 1%', 'symbol'..." for the built part, the same for the 69, and `'TYPE': 'Capacitor',
'VALUE': '0.1uF'` in a part's parameters where the saved sheet has none. After: its 4 tests pass in
one process; `test_live_schematic_data_message` 4 and the read half of `test_live_front_document` 4
pass; offline 1,239 tests in 64 modules, 0 failed. Proof: the scenario test.

Decided 2026-12-27 by the run, not the owner: a model's parameters are left out, because the reply
says they are the part's; `library` is the source library's name as the part holds it, not a path,
because the example's saved parts hold no path; `current` is given on every footprint, true or false,
because the plan names it.

Seen beside it, not fixed, as it is `edit_schematic`'s: `set_parameter` takes the first parameter of
that name in any case, a model's too. "Value" set on a capacitor with no such parameter of its own
answered `applied` 1 and, read from the saved sheet, had changed its simulation model's `VALUE`; the
part got none.

Fixed in
`39728de`, released in `build-20261227-171738`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-171738 (findings 2026-12-27, the third
entry, point 2): `get_schematic_data`'s part, the last one open: seven parts of an
example design and five placed by `build_schematic` and `edit_schematic`, from a `.SchLib` and an
`.IntLib`, against a script or the saved file's records: description, symbol, library, every
footprint with its `current` and library, and every parameter the same, two just set and not saved
among them; the parameters of a part's simulation model left out.

### A83 - `get_project_components` returns too much - CLOSED 2026-12-27

From Run 2026-11-22, A57's line of 2026-11-22 (`closed_items.md`, A57; findings 2026-11-22,
point 1): `get_project_components` gave 63k characters of results in one session (7
calls). A57's fix took the library reads only; the run left this one out.

Proposed: local; a smaller result by default, by the owner's token rule (the intro). Not
decided.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27 on schematic reads and
builds): parts alike in every field returned are one entry with their `designators`; `offset` and
`limit` then count entries. Not taken: column names once and a row per part; no change.

Cause: the reply listed every part on its own, parts alike repeating the same comment, footprint,
library reference, sheet and parameters.

Fix (`project_components.py`): after the filters, parts alike in every field returned (the
parameters returned among them) are one entry, `designators` a list in the project's order; a part
alone has a list of one. `offset`, `limit`, `returned`, `next_offset` count entries,
`component_count` and `matched` parts. No new tool or argument; the listing is 231,750 characters
before and after (the description's new words taken out of its old ones). README, and the live test
that read `designator` (`test_live_compile_refresh`), follow.

Decided 2026-12-27 by the run, not the owner: the order Altium lists parameters in does not tell
parts apart, because every name and value returned is the same; the entry shows its first part's
order.

Test: `test_live_project_components` (a copy of SpiritLevel-SL1, the designators over all pages
against the compiled project's by script). Before: `AssertionError: 117 not less than 117 : no
parts alike are one entry`, without and with `parameter_names`. After: passes (1 test);
`LiveCompileAfterScriptEditTest` 7 (2 expected failures), `LiveCompileFolderTest` 2; offline 1,244
tests, 0 modules failed.

Sizes on copies of Altium's examples, all pages, each designator once, before to after:
SpiritLevel-SL1 (117 parts, 56 entries) 14,935 to 8,034 characters, with parameters (57 entries)
80,207 in 2 pages to 39,198 in 1; Mini PC motherboard (1,041 parts, 360 entries) 153,325 in 3
pages to 57,856 in 1, with parameters 2,086,761 in 36 pages to 687,872 in 12.

Fixed in
`130e335`, released in `build-20261227-171738`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-171738 (findings 2026-12-27, the third
entry, point 5): 117 parts in 56 entries, 8,049 characters, the same in three
pages by `limit` and `offset`; 1,041 parts in 360 entries, 57,871 characters in one page, with two
`parameter_names` two pages (60,066 and 27,472). Against a script's list: `component_count` parts, none
missing, none twice, no two entries alike, and every field right for each of the 1,041; wildcards in
either case matched the right number, with `offset` and `limit` too.

### A72 - `check_schematic` misses overlaps a screenshot shows - CLOSED 2026-12-27

2026-11-19 (thirteenth), point 1: a sheet reported clean while a placed symbol's own pin
names crossed (a top pin's vertical name over the left pins' names, three bottom pins' names
over the right side's). (fifteenth), point 1: two power ports overlapping (a ground port 300
mil above a rail port at the same x, twice); `text_overlap` takes a port's text against
wires, pins, parts and other text, but not a port's graphic against another's text.

Proposed: local; a `pin_name_overlap` issue (each shown pin name's box against the part's
others, the library symbol named as the fix), and each power port's box (symbol and shown
name) against the other ports and part bodies. Not decided.

Decided 2026-12-27 in the plan, not the owner (the run of 2026-12-27 on schematic reads and builds):
as proposed, one `pin_name_overlap` per library symbol and not per placed part, because each part of
one symbol would repeat it; and a kind the example sheets' pictures show to be wrong is not built,
because a false report costs a session more than a missing one.

Cause: `check_schematic` read no pin's name, and `check_text` drops every hit named `port ...` for a
port's text, other ports' symbols and names among them; a port's symbol was compared with nothing but
texts.

Fix (`schematic_check.py`), two new kinds:
- `pin_name_overlap`: each shown pin name's box against the part's others, one issue per library
  symbol (`symbol`, `library`, `designators`, the first five `pairs`, `pair_count`). Pins stacked at
  one point with one name are drawn as one and are not reported.
- `port_overlap`: a power port's symbol (its strokes, per style) and net name against the power ports
  after it and the sheet's ports, and its symbol against the lines a part's body is drawn with, so
  the corner beside a triangle is clear. Ends that only touch do not count.

No new tool or argument. The description names the two kinds: the listing 231,750 to 232,025
characters (+275). README follows.

The geometry was measured on a PDF Altium itself printed of a sheet with every power port style in
four orientations and pins of every kind, and `render_sheet` now draws by it: it had put a pin's name
20 mil inside the pin's base (Altium: 70), a top or bottom pin's name outside the body, and every
power port as one short bar.

A name with a place of its own can be read and is compared: `PINNAME_POSITIONCONGLOMERATE` (1 own
place, 2 its turn counted from the part, 4 a quarter turn, 16 own font) and
`NAME_CUSTOMPOSITION_MARGIN`; all 8 combinations on four sides, and 16 names on parts turned by 90
degrees, fell within 15 mil of Altium's. Not in the sheet, so taken at its default: the preference
"Pin Names Margin" (50 mil). Of off-sheet connectors one style was measured, the other taken as alike.

Decided 2026-12-27 by the run, not the owner:
- the power ports have a kind of their own and `check_text` is unchanged, because the same overlap
  would else come twice and the existing `text_overlap` counts would move;
- names whose boxes overlap by 12 mil or less are left out, because in 97 of 422 such
  pairs the letters did not touch, and a false report costs more than a missing one;
- `render_sheet` follows the measured geometry, because a session that holds a report against its
  picture would else see it clear.

Test before (`test_schematic_check`, `test_render`, synthetic sheets, offline), 11 of 44 failed, e.g.
`AssertionError: 0 != 1 : one issue per library symbol, not per placed part` and `AssertionError:
Lists differ: [] != [('3V3', ['power port GND'], [1000, 1000])]`. After: 44 of 44; offline 1,256
tests, 0 modules failed; live `test_live_replace_wires` 14, `test_live_multipart` 9.

The 84 example sheets: the 678 `text_overlap` and 1,152 other issues the same one by one, and none of
either new kind (951 power ports, 3,802 shown pin names). That is true of the sheets: with every box
grown by 10 mil still none, and the six nearest, met at 20 mil, are clear in the picture. As they hold
none to read, random ones were drawn and printed by Altium (110 pairs of ports, 24 ports by a body,
40 symbols) and each verdict held against the ink of the print:
- pin names: 854 pairs reported, 853 with letters on each other; 326 left out that graze;
- ports: 30 pairs reported, 29 with ink on each other (the other: a stem just over a lower-case
  letter); 80 not reported, 3 of them touching end to end;
- bodies: 9 reported, all right; 15 not, 2 of them touching the edge.
The pictures of 36 port pairs, the 24 bodies and 20 symbols were read as well. Both of the item's
cases, drawn on a small sheet, are reported, and `get_screenshot` of it shows them so; a pair of ports
500 mil apart and a symbol with room are clear in both.

Fixed in
`c6a13c8`, released in `build-20261227-171738`.

Held 2026-12-27: the scenario test of build 0.8.1-20261227-171738 (findings 2026-12-27, the third
entry, point 7): no wrong report. A test sheet with colliding pin names, a ground
port over a rail port and one at its very point, a port over a part's body and two long names side by
side: all reported and seen in Altium's own capture; the roomy cases not reported and clear there. The
84 example sheets: none of either kind. 29 sheets of other real designs: 8 reports, 3 of ports and 5
of three symbols' pin names, every one a real overlap.

### A186 - `get_schematic_data` gives only the first placed part of a designator, and does not say so - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-171738`), points 3
and 4. A symbol of three parts, all placed on one sheet, came back as one entry with the place and size
of part A; a two-part one the same; two parts both named `R?` as one. Reported as success, and the entry
has no `part` field, so a caller cannot tell. `get_schematic_pins` does list the parts.

Beside it, in the same reply: `schematic_height` is negative for every part, and a mirrored part is
given its rotation with nothing to say that it is mirrored.

Cause, read in the code: the script returns every placed part; `get_schematic_data` (`server/main.py`)
stops at the first match for each designator asked for. The height is computed bottom minus top in
`GetSchematicData` (`schematic_utils.pas`).

Decided 2026-12-27 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, its own test its proof, because the reply leaves out parts that are placed and
reads as whole.

Read again 2026-12-27: that is the cause. Nor did the script say which part an entry is, or read
whether it is mirrored.

Probed by script on ten placed parts whose pins show a mirror, nine from `build_schematic` and one from
`place_component`, three of them then turned, mirrored or unmirrored by `move_component`, not saved:
`IsMirrored`, when read, agrees with where the pins are, mirrored at each of the four rotations; it is
setting it that leaves the pins. The rotation read is the one before the mirror, so rotation and mirror
as read are the ones to give to `place_component`.

Fix: every placed part of each designator, in the order asked, a designator asked for twice taken
once; `part` (1, 2, ...), as `get_schematic_pins` gives it, only for a symbol of several parts;
`schematic_mirrored`, true, only on a mirrored part; `schematic_height` is top minus bottom.

Decided 2026-12-27 by the run, not the owner: the field is `schematic_mirrored`, beside
`schematic_rotation`, because the reply's other fields of the placement are named so. The parts of one
designator come in the project's order, not sorted by part, because parts that share `R?` have no other
order. The description and the README stay as they are, because nothing in them is untrue; the listing
does not grow (100 tools, 232,270 characters).

Test before: live, `LiveSchematicDataPartsTest` (`test_live_schematic_data_fields`), 4 of 5 failed:
"{('U1', 2000, 2000): {'schematic_rotation': 0}} != {('U1', 2000.0, 2000.0): {'part': 1, ..." (one part
of three), "['U4', 'R?', 'U1', 'R?'] != ['U4', 'R?', 'R?', 'U1']", no `schematic_mirrored`, and a
height of -440 where the box is 440; offline, `PlacedPartsTest` (`test_schematic_data_message`), 3 of 3
failed. The live test takes the parts, rotation and mirror from the saved sheet's pins, the box by
script. After: live 17 of 17 (the new class 5, the fields 4, `test_live_schematic_data_message` 4,
`LiveReadFrontTest` 4); offline 1262 of 1262 in 64 modules.

Fixed in `f745c4e`, released in `build-20261227-204323`.

Held 2026-12-27: its own live test with the code of `build-20261227-204323`, `test_live_schematic_data_fields` 9 of
9, both classes run whole: each part of a symbol and each `R?` an entry, against the saved sheet's pins.

### A187 - `get_project_components` does not say that a name in `parameter_names` is on no part - CLOSED 2026-12-27

Sorted out of the entry of 2026-12-27 (the scenario test of build `0.8.1-20261227-171738`), point 6.
With a name in `parameter_names` that no matched part has, every entry comes back with
`"parameters": []` and nothing says that the name is not there, so a wrong name reads as parts without
a value, reported as success.

Decided 2026-12-27 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, its own test its proof, because a misspelt name reads as an answer about the
parts.

Cause: `select` (`project_components.py`) keeps the parameters whose name was asked for, and a name
that matches none left `"parameters": []` with nothing said.

Fix: a field `missing_parameters`, the asked names that no matched part has, over the matched parts of
all pages, in any case, each once in the spelling first asked; it is there only when there is one. A
parameter a part has with an empty value is not named.

Decided 2026-12-27 by the run, not the owner: no name is listed when no part matched the filters,
because the names were then looked for in no part, and `matched` 0 already says so. The description and
the README stay as they are, because nothing in them is untrue; the listing does not grow.

Test before (`test_project_components`, offline): "KeyError: 'missing_parameters'". After: 15 of 15.

Fixed in `7afaae1`, released in `build-20261227-204323`.

Held 2026-12-27: its own offline test with the code of `build-20261227-204323`, `test_project_components` 15 of 15:
a wrong name is under `missing_parameters`, on every page, and one that only some parts have is not.

### A73 - The tool listing weighs about 41k tokens - DECIDED AGAINST 2026-12-28

The tools' names, descriptions and schemas, as `main.mcp.list_tools()` gives them, were 80 tools and 164,529 characters at `f120b3f` (about 41k tokens). Whether Claude Code sends it in every turn or defers it to tool search was not measured. Written 2026-11-22 by the owner's choice (the opening answer of `## Run 2026-11-22`), for a later run, not that one: measure what a session is sent, then trim the descriptions (examples and repeated advice first) where it is sent.

Decided 2026-12-01 by the owner (the opening answer of the run of 2026-12-01): the measure taken into that run after the update (what a session is sent, deferred or whole); the trim stays for a later run.

Measured 2026-12-05 (Run 2026-12-01), release `0.8.0-20261205-114339` (100 tools, 211,618 characters of names, descriptions and schemas, about 53k tokens if sent whole): `claude -p "Balas: ok" --output-format json`, no tool called, once as registered and once with `--strict-mcp-config` and an empty `--mcp-config`, one turn each. Registered: input 2 + cache creation 20,302 + cache read 14,930 = 35,234 tokens. No server: 2 + 9,189 + 22,050 = 31,241 tokens. Difference 3,993 tokens, the cache split differing with what was cached, so the sums are what compares. **Deferred, not sent whole**: 3,993 tokens is the 100 tool names, not 53k. A session that ran the scenario test of the release (transcript read, not printed): its first request was 2 + 20,746 + 14,805 = 35,553 tokens, the same size as the bare prompt above; it called `ToolSearch` once (23 assistant messages in all), one `select:` query naming 10 `mcp__altium-mcp__` tools, the reply holding 10 `tool_reference` blocks, then called the tools. So what a session pays is about 4k tokens a turn for the names, plus the descriptions and schemas of the tools it loads, in the turn it loads them (about 2k tokens each on average, 53k / 100 by characters; a load of ten is about 5k). For the trim, a later run's: shortening descriptions does not lower the 4k a turn (names only) and lowers only the load of a tool a session uses, so it is worth less than A73 assumed; a session that loads many tools (a design session) pays most. Not measured: the characters per tool, to find the largest descriptions before cutting. Item stays Open.

Decided 2026-12-28 by the owner: closed, no trim. As measured on 2026-12-05 the listing is deferred: a
session pays about 4k tokens a turn for the tools' names, which shorter descriptions do not lower, and
the descriptions only of the tools it loads. The listing stays measured in every run (232,270
characters, 100 tools, at `build-20261227-204323`).

### A185 - Snapshot folders with a read-only file in them are never pruned - CLOSED 2026-12-28

Found in the run of 2026-12-27 on schematic reads and builds, in A87's step: `Sandbox.prune`
(`server/sandbox.py`) keeps the newest 20 snapshot folders and removes the older ones by
`shutil.rmtree(old, ignore_errors=True)`. A copy of a read-only file is read-only too, Windows does not
delete it, and the failure is not said. Counted that day in `%USERPROFILE%\.altium-mcp\snapshots`: 42
folders in place of 20, 27 read-only files in them, 8.7 MB in all.

Proposed: local; the read-only mark taken off before the removal, as the offline tests' own clean-up
does since A87, and a folder still there named in the log. Not decided.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): taken into the run as proposed.

Fixed (2026-12-28). Cause: as above, `shutil.rmtree(..., ignore_errors=True)` on a folder holding a
read-only copy left the file and the folder and said nothing. Fix: `_remove_folder` (`sandbox.py`)
takes the read-only mark off every file under the folder before the removal, for the snapshot folders
past the newest 20 and the old `*_snapshot` folders beside the runs, and a folder still there is named
in the log as a warning. A kept snapshot keeps its marks. Tests (`tests/test_sandbox.py`):
`test_prune_removes_a_snapshot_with_a_read_only_file`, before the fix `AssertionError: Lists differ:
['Sbx_0', 'Sbx_1'] != ['Sbx_1']`, and `test_prune_names_a_folder_it_could_not_remove`, before `no
logs of level WARNING or higher triggered on AltiumMCPServer`; after, both pass, and the offline
modules in full, 1,264 tests in 64 modules, none failed. The owner's snapshot folder was not pruned
by a test: the released server does it at its next script run. Fixed in the commit that moves it
here.

Fixed in `d5f9a6f`, released in `build-20261228-031400`.

Held 2026-12-28: its own offline tests with the code of `build-20261228-031400`, `test_sandbox` (the offline list in
full, 1274 of 1274): a snapshot folder past the newest ones that holds a read-only file is removed, a
folder that cannot be is named in the log, and a kept one keeps its mark.

### A82 - `check_schematic` does not report a part that lacks its body lock flag - CLOSED 2026-12-28

From Run 2026-11-22, the part of A71 its plan left out (`closed_items.md`, A71): a placed
part whose children lack the flag that locks its body (`IsNotAccesible=T` in the saved file)
passes `check_schematic` unreported. A71's toggle fixed the tools' own placements, not
sheets drawn before it or by other means. The flag is not readable from DelphiScript
("Undeclared identifier: IsNotAccesible"), only from the saved file.

Proposed: local; `check_schematic` reads the saved sheet and reports such a part, A71's
toggle named as the fix. Not decided.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): taken into the run as proposed.
Decided 2026-12-28 in the plan, not the owner: one issue per library symbol with its designators, not one per
part, because the fault comes from how a symbol was placed and a sheet can hold many of it; and the
toggle written as a recipe, because the issue has to name a fix a session can run.
Decided 2026-12-28 by the run, not the owner: the recipe goes over every part of the sheet, not the
issue's designators alone, because one call then serves every issue of a sheet and the value set
back changes nothing on a part that had the flag.
Decided 2026-12-28 by the run, not the owner: the recipe saves nothing and says to save, as the other
recipes do, because a save would take the sheet's other unsaved edits with it.

Cause: `check_schematic` never read `IsNotAccesible` (`schematic_check.py` had no check of it).

Fixed in the commit that moves it here: a new kind `body_not_locked`, one issue per library symbol
with its designators, for a part with any body graphic (record types 4 to 14 of `GRAPHICS`, its
other parts' and display modes' too) without `IsNotAccesible=T`; recipe A82 in `docs/recipes.md`
toggles `PinsMoveable` on every part of a sheet. The tool listing 232,270 to 232,415 characters.

Test: `test_schematic_check` (`BodyLockTest`) and `test_live_body_lock` (`LiveBodyFlagReportTest`:
a copy of `Connector_WiFi.SchDoc` with its flags turned off in the file; an open and save without
the recipe leaves them off; after the recipe and a save every body graphic has the flag and none is
reported). Before: offline "Lists differ: [] != [('AMP', 'Parts.SchLib', ['U1', 'U3']), ('BUF',
'Parts.SchLib', ['U4'])]"; live "Lists differ: [] != ['C10', 'C11', 'C12', ...]". After: the new
live test 1/1, `LiveBodyLockTest` 2/2, the offline list 1,266 OK. The check, offline, over Altium's
84 example sheets: 1,581 parts, none reported, as counted at the plan.

Fixed in `61560f3`, released in `build-20261228-031400`.

Held 2026-12-28: the scenario test of build-20261228-031400 (findings 2026-12-28, point 1): two copies of
example sheets with the flag taken off in the file, once `=F` and once the field gone: every part
reported, one issue a library symbol, a three-part symbol as one; the untouched copy and the five
sheets of an example project, none. Seven sheets of real designs lacked it on their own, on 1 to 6
graphics of one or two parts: all reported, no other part. The recipe as written on four sheets, then
saved: no graphic without the flag and no report; a sheet only opened and saved kept its fault. A part
saved with `PinsMoveable` true and its body locked is not reported. What the recipe's section leaves out
is A192, the issue's place in the list A191.

### A144 - `render_sheet` draws neither parameter sets nor blankets - CLOSED 2026-12-28

Sorted out of the entry of 2026-12-06 ("net class directives by blanket", point 2), build
`0.8.0-20261206-133918`. A directive's glyph over a pin, or a blanket over wires, is not in `render_sheet`'s
picture, so a check of a sheet made on it does not see them; seen only by `get_screenshot`
of the document (A143 (b)).

Proposed by the sort: local; `render_sheet` draws both, or its description says it leaves
them out. Not decided.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): `render_sheet` draws both.
Decided 2026-12-28 by the run, not the owner: a blanket is drawn without its fill and without the
triangle Altium draws in it, because the plan asks for its outline, and the triangle is the
handle that collapses it, over the labels there.
Decided 2026-12-28 by the run, not the owner: a parameter whose own name is switched on (`SHOWNAME`) is
drawn "Name: value", on a component too, because a directive's class name is read by it and
Altium draws both so; before, the value alone was drawn.

Cause: `render.py` had no branch for record 43, and `render_sheet` read only the file's first stream
(`read_schdoc`): a blanket is record 225 in the second, `Additional`.

What the format and Altium's picture say, from sheets made by script, made small so that
`get_screenshot` magnifies them:
- A set has three symbols: a circle with an "i" and the name; the tiny style (`STYLE` 1), a small
  circle and no name; and, with a parameter `DifferentialPair` that is true (either case), the
  pair's symbol with its shadow and no name, whatever the style. All of the 488 sets on the
  example sheets are of the third kind. The name is upright at every turn, in the sheet's system
  font, the "i" always in Times New Roman 10; all in the set's colour.
- A blanket's record holds no `IsSolid` and no `Transparent`: opened again, every blanket is
  see-through in Altium. Dash-dot is in `LINESTYLEEXT` alone, and Altium draws it dotted. A
  colour of 0 is left out of the file, for both kinds of record.
- A collapsed blanket is a box of 100 x 100 mil in its top left corner. One whose top left corner is cut
  off has a narrower box somewhere along the cut in Altium, and is drawn in the corner here:
  the rule was not found.

Fixed in the commit that moves it here: `render.py` draws both, `render_sheet` reads both streams, and
its description names them (41 characters more).

Test: `test_render`, eight new, and `test_live_render_directives` (the three kinds of set at the four
turns and a five-cornered dashed blanket, on an emptied copy of an example; `render_sheet`'s
picture against Altium's capture, the share of ink more than 2 pixels from the other's). Before:
offline "Tuples differ: (255, 255, 252) != (255, 0, 0)", nothing drawn; live "100% of Altium's
parameter sets is not in the other picture" and "render_sheet draws no blanket". After: under 2%
both ways, 2/2, the offline list 1,274 OK; the 84 example sheets are all drawn without an error.

Seen beside it, not changed: `render_sheet` draws a text anchored at its bottom (net labels,
parameters) 10 mil lower than Altium does, and one anchored at its middle 5 mil, as it takes a
line's height for one em; it leaves out bold; and harness connectors and signal harnesses are not drawn.

Fixed in `aa11c73`, released in `build-20261228-031400`.

Held 2026-12-28: the scenario test of build-20261228-031400 (findings 2026-12-28, point 3): parameter sets at
the four turns, large, tiny and pair, their names, a visible parameter with and without its name, one
upright, a six-cornered blanket and a dotted one, and the pairs of an example sheet: place, turn and
text as in Altium's own capture. Points 4 and 5, a low blanket's collapsed box and a shown
`DifferentialPair` parameter, are A190; the texts' height, bold and harnesses seen beside it are A193.

### A54 - No tool returns the compiled netlist - CLOSED 2026-12-28

Sorted out of the entries of 2026-11-18 (second), point 12, and 2026-11-19 (first), point 3:
checking a drawn schematic against its source table needed the nets with pin number and
name, done in each session by `run_altium_script` (`DM_Compile`, `DM_DocumentFlattened`,
`DM_Nets`, `DM_Pins`) saved to a file.

Proposed: local; a read of the flattened netlist (net, designator, pin number, pin name), to
a file when large. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Not written 2026-11-23, still Open: the record holds no script a session proved, only the
calls. Missing: the script that walks `DM_Nets` and `DM_Pins` (pin number and name, saved
to a file), with how it brings a stale compile up to date first: a script's own
`DM_Compile` reads stale after a script's edit (A48). `test_live_multipart`'s compile
script lists designators only.

Met again 2026-11-25 (findings 2026-11-25 (second), point 5), build `0.7.0-20261115-172812`:
the compiled netlist read by the usual `DM_Nets` / `DM_Pins` script for a before and after
compare of three projects in one run.

Met again 2026-12-02 (findings 2026-12-02, "four boards of one project group read", point 1; "a board's
nets named", its closing lines), build `0.7.0-20261115-172812`: the compiled netlist read by a read-only script on four
boards (932, 76, 79 and 143 pins), and before and after a sheet edit; `get_all_nets` and
`get_net_connections` read the board only. Upstream's `compare_netlist` is merged in `ad25`,
not released: R1 says what it meets.

Checked 2026-12-05 after the update (R1): upstream's `compare_netlist` compiles the project and
saves its netlist as a JSON file under the server's exchange folder (`netlists\`), designator
and pin to net (`"C1-1": "5V"`; 600 pins and 209 nets on a copy of Altium's SpiritLevel-SL1
example); its reply gives the changes between two snapshots, not the netlist, and does not
name the file. That meets the before-and-after compares of the entries. Not met: pin names,
and the netlist returned or its file named.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): its recipe is proved in the run.

Built 2026-12-28 (the run of 2026-12-28). Cause: no tool gives the netlist with pin names, and
`docs/recipes.md` held no script a session had proved. Fix: its section there, one script that
takes the project by its path among the open ones, only reads `DM_DocumentFlattened` (every pin of
every component, alternate parts left out as `compare_netlist` does) and returns `pins <count>` and
one `net|designator|pin|name` line a pin; its line under *No proved script* is gone. No tool,
argument or description changed. On AD25 a multi-part component is one compiled component holding
the pins of all its parts. `NOT COMPILED` (a nil flattened document) was not provoked: every project
opened had one, a project with no sheet reading `pins 0`, so the compile the section asks for first
is what makes the netlist current.

Decided 2026-12-28 by the run, not the owner: the script returns the netlist in `ResultText` and
saves no file, because `run_altium_script` refuses a script that writes one unless the owner sets
`ALTIUM_MCP_SCRIPT_HOST_ACCESS`; the session saves the result with its own tools.

Test: `test_live_netlist_recipe` (new; a copy of the WiFi example, 2 tests: not open; every pin and
net equal to `compare_netlist`'s snapshot, every name to `get_schematic_pins`', two multi-part
components among them, the project not focused). Before: both failed, `KeyError: 'A54'`. After:
2 ran, OK. Offline: 1274 tests in 64 modules, 0 failed. Fixed in the commit that moves it here.

Fixed in `fcbea39`, released in `build-20261228-031400`.

Held 2026-12-28: the scenario test of build-20261228-031400 (findings 2026-12-28, point 6): on a project of five
sheets with a three-part symbol of 208 pins, `NOT OPEN` before the compile, then 600 pins and 209 nets,
every pin's net equal to `compare_netlist`'s snapshot, and the 356 pin names of two sheets equal to
`get_schematic_pins`'. A pin with no net, listed under `?` (point 7), is A189.

### A47 - No tool sets a sheet's size, title block or document parameters - CLOSED 2026-12-28

Sorted out of the entries of 2026-11-18 (second), point 5, and 2026-11-19 (twelfth), point
5. `build_schematic` makes the sheet in Altium's default size; the size (`SheetStyle`) and
the document parameters (Title, DocumentNumber, Revision) went through `run_altium_script`,
one call per sheet (9 in one session). A lesson met on the way: names and values read from
one `TStringList` (`Names`, `ValueFromIndex`) failed with "Could not convert variant of type
(OleStr) into type (Double)"; two lists by index worked.

Proposed: local; `sheet_style` and `parameters` on `build_schematic`, and an
`edit_schematic` op for an existing sheet. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Not written 2026-11-23, still Open: the record holds no script a session proved, only the
calls (`SheetStyle`, the parameters by an iterator, two lists by index). Missing: the
script that sets a style and the parameters, run and read back from the saved sheet.
`test_live_compile_refresh` has a script setting `UseCustomSheet` and `CustomX/Y` to 2000,
not taken as a recipe: it sets no style and no parameter, saves nothing, and its check
(over 100 objects out of bounds) passes whatever unit the 2000 is in.

Met again 2026-11-23 (findings 2026-11-23, "a second board's project library", point 6),
build `0.7.0-20261115-172812`: A3, title block on and the title-block parameters of eight
sheets by `run_altium_script` (`SheetStyle`, `TitleBlockOn`, document parameters).

Met again 2026-12-01 (findings 2026-12-01, "a second board's project made from the first's library", point
4), build `0.7.0-20261115-172812`: a sheet's title parameter set by script.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): its recipe is proved in the run.

Cause: no tool sets these, and no session had left a script that was run and read back from
the saved sheet.

Fix: the recipe "A47" in `docs/recipes.md`, no tool: `SheetStyle` (a custom size turned
off) and `TitleBlockOn` between the sheet object's notices, the sheet's own parameters by
two lists read by index, one the sheet lacks added by `SchObjectFactory(eParameter)`, then
`SaveDoc`. Its line under *No proved script* is gone; `test_recipes` counts an added object
among those a `SCHM_PrimitiveRegistration` tells.

Decided 2026-12-28 by the run, not the owner: a parameter the script adds is hidden, as a
new sheet's own are, because a shown one would be drawn at the sheet's corner.

Decided 2026-12-28 by the run, not the owner: the recipe turns a custom size off, because
the standard size it names would otherwise not apply.

Test before: `tests/test_live_sheet_recipe.py` (new), on the file without the recipe:
`KeyError: 'A47'`. After: 1 ran, OK, on a copy of an example sheet of size B: the saved file
reads A3, the title block on, three parameters set and one added; the second call A4, the
block off, the added one changed and not added twice; the objects as a plain save writes
them. Seen on the way: AD25 gives each `PinUniqueId` parameter a new record id on every
save, and renumbers the sheet's fonts. Offline: 1274 tests in 64 modules, 0 failed. Fixed
in the commit that moves it here.

Fixed in `bf645a2`, released in `build-20261228-031400`.

Held 2026-12-28: the scenario test of build-20261228-031400 (findings 2026-12-28, point 11): on a sheet in a
project, size B to A3 with the title block on: three parameters changed and one added, quotes and
non-ASCII too, no object moved, the netlist and the ERC counts the same; and a sheet of custom size to
A4. A template's drawing, which stays at the old size, is for the section: A192.

### A52 - No tool takes a sheet out of a project, so a sheet cannot be built again in place - CLOSED 2026-12-28

Sorted out of the entries of 2026-11-18 (second), point 10, and 2026-11-19 (thirteenth),
point 3. No tool removes a document from a project or deletes its file: a sheet rebuilt from
scratch needed `run_altium_script` (`DM_RemoveSourceDocument`, `DeleteFile`) 3 times, and a
removal by script once left two `[DocumentN]` sections for one sheet (A26's line of
2026-11-18). `build_schematic` refuses an existing path; the workaround held: every object
removed by script (title block parameters and notes kept), then the sheet placed again by one
`edit_schematic` call of 209 operations.

Proposed: local; `build_schematic` with `replace: true` on a sheet of the project, keeping
its sheet style and parameters, and a remove in `add_project_document`. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Written in part 2026-11-23, still Open: `docs/recipes.md` has the one removal script
proved, `remove_by_script` of `test_live_compile_refresh` with its
`SCHM_PrimitiveRegistration` (A48 b): the last no-ERC marker or part of a sheet, one per
call. Missing, each with only its calls in the record: a script that clears a whole sheet
keeping its parameters and notes (the workaround that held), and one that takes a sheet out
of its project and deletes its file (`DM_RemoveSourceDocument`, `DeleteFile`; a removal by
script once left two `[DocumentN]` sections, A26).

Checked 2026-11-23 by the run's check: its recipe in docs/recipes.md ran as written in the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 10): A52: the no-ERC marker removed, the next compile dropping it.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): its two missing recipes
are proved in the run.
Decided 2026-12-28 in the plan, not the owner: the file's deletion is the last line of the recipe and can be
left out, because a sheet taken out of a project can be added again and a deleted file cannot.

Written 2026-12-28 in the run: `docs/recipes.md`'s A52 section now holds three scripts, the one
object removed as before, a sheet cleared, and a sheet taken out of its project. Cause of the two
`[DocumentN]` sections (A26's line), found in this run: after `DM_RemoveSourceDocument` AD25's save
rewrites the sections from 1 up to the documents left and keeps the old last one. A sheet listed last
is then still in the file and is back when the project is opened again; any other leaves a second
section for another document. `DoFileSave('PrjPcb')` and a compile before the save changed nothing.
The planned script alone therefore does not hold: the section adds a step, the session deleting the
highest-numbered section of the `.PrjPcb` with its own tools, the project left open (no dialog seen,
compile, save and reopen held).

Test `test_live_sheet_clear_recipe`, before: `KeyError: 'A52 (3)'`; with the script alone as planned,
test_4 failed `Lists differ` (the removed sheet's section still in the file). After: 4 of 4 live, 14 of
14 `test_recipes`, offline 1,274 tests in 64 modules, 0 failed. `test_recipes` now holds the one-object
script to `test_live_compile_refresh`'s as `A52 (1)`. Fixed in the commit that moves it here.

Seen beside it, read in the code, not tried: `add_project_document`'s detach from another project
(`other_utils.pas`, `Other.DM_RemoveSourceDocument`) saves nothing, so that project's file still
lists the document, and a later save there would leave the stale last section.

Decided 2026-12-28 by the run, not the owner: the stale section is deleted by the session, not by
the script, because `run_altium_script` refuses a script that writes a file and no API call tried
drops the section.
Decided 2026-12-28 by the run, not the owner: the file's deletion is not in the script; the section's
last lines leave it to the session, because `run_altium_script` refuses `DeleteFile` unless the owner
allows it.
Decided 2026-12-28 by the run, not the owner: the clear keeps text strings, notes, text frames, the
parameters and the sheet's template and removes every other object, drawn shapes and images too,
because those are what "parameters and free text notes" and the title block need.
Decided 2026-12-28 by the run, not the owner: the clear saves the sheet, as the A47 recipe does,
because what it did is read back from the saved file.

Fixed in `2467d18`, released in `build-20261228-031400`.

Held 2026-12-28: the scenario test of build-20261228-031400 (findings 2026-12-28, point 12): a sheet with a
three-part symbol, buses, ports, no-ERC markers and wires cleared (615 objects), and one with sheet
symbols (257): only parameters, texts, note and template left, the compile without its 208 pins, a part
placed on it after. A sheet taken out of the middle of the list, open and unsaved: its file unchanged,
the last section doubled as the recipe says and deleted by its step; then the last one listed, its own
section left over and deleted. After the project was closed and opened again both were gone and the
rest listed once. The sheet symbol left behind is for the section: A192. The detach seen beside it is
A195.

### A189 - A pin with no net is listed under the net `?`, by `compare_netlist` and by recipe A54 - CLOSED 2026-12-28

Sorted out of the entry of 2026-12-28 (the scenario test of build `0.8.1-20261228-031400`), point 7. A
hidden pin with no net name reads `?`, and so do the pins of a multi-part component's parts that are not
placed. With one part of three placed, `compare_netlist` listed `?` as a net of 197 pins that "gained"
196, and `?` counts in `nets`. Neither it nor the recipe says that `?` is no net, so those pins read as
joined. Reported as success.

Cause, read in the code: Altium gives `?` as such a pin's `DM_FlattenedNetName`, while `netlist_diff.py`
takes only an empty name as unconnected.

Decided 2026-12-28 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, its own test its proof, because pins that are on no net read as one net.

Built 2026-12-28 (the run of 2026-12-28, its second round). `netlist_diff.py` reads `?` as no net
(`net_name`), in `from_source` and, in `compare`, on both sides, so a snapshot saved before is read the
same way. `preview_eco` reads the same `get_eco_source` output and had the same fault: `parse_source`
(`eco_preview.py`) holds `?` to the same rule, before the pick between a shared pin's copies, where `?`
would have beaten a real net listed after it. No other reader: `get_project_components` gives no net, and
the net names elsewhere in the server are a board's, where no net is already empty. Only the name reaches
the server (`DM_FlattenedNetName`), so a net really named `?` could not be told from no net and is taken
as none; whether Altium lets a net label be `?` was not tried. Recipe A54's script is unchanged and still
prints `?`; its section says what it is, and its live test takes it as no net.

Decided 2026-12-28 by the run, not the owner: the recipe's script keeps `?` and its section explains it,
because it gives the netlist as Altium has it and a change to the script is the smaller gain.

Test before (offline, new): `test_netlist_diff` "Lists differ: ['?', 'GND', 'VCC'] != ['GND', 'VCC']" and
"Tuples differ: (3, 2) != (3, 1)"; `test_eco_preview` "Tuples differ: ('?', '?') != ('GND', '')". After:
both modules with `test_recipes` 60 ran, OK; `test_live_netlist_recipe` 2 ran, OK. Fixed in the commit
that moves it here.

Fixed in `38732cf`, released in `build-20261228-051320`.

Held 2026-12-28: its own tests with the code of `build-20261228-051320`, offline `test_netlist_diff` and `test_eco_preview`
(the offline list in full, 1284 of 1284) and live `test_live_netlist_recipe` (2 of 2): a pin on `?` counts as
on no net in both tools, in a snapshot saved before too.

### A190 - `render_sheet` misplaces a low blanket's collapsed box, and draws a shown `DifferentialPair` parameter - CLOSED 2026-12-28

Sorted out of the entry of 2026-12-28 (the scenario test of build `0.8.1-20261228-031400`), points 4 and
5. (a) Of nine collapsed rectangles, the four 150 mil high have their box at the bottom right in Altium,
about 60 x 60 mil and 20 mil in from the edges, whatever the width (300 to 800 mil) and the first corner;
the five 200 or 300 mil high have it at the top left, 100 x 100 mil. `render_sheet` draws 100 x 100 at
the top left for all. In Altium the triangle of an open blanket moves the same way (150 against 200 mil
high); `render_sheet` leaves that triangle out, by a decision in A144. (b) A parameter `DifferentialPair`
that is not hidden is drawn ("DifferentialPair: True", "... False"); Altium does not show it. A visible
`ClassName` on a pair is shown by both.

A known limit of A144's fix, perhaps the same rule as (a) (not tried): a collapsed blanket whose top left
corner is cut off has a narrower box somewhere along the cut in Altium, and is drawn in the corner here.

Decided 2026-12-28 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, its own test its proof, because the picture shows a blanket where Altium has none
and a text that Altium does not show.

Read from Altium's captures of 139 collapsed blankets (rectangles 50 to 300 mil high and 40 to 300 wide, cut
corners, notches, 79 polygons at random), each box measured against the blanket's corners. One rule fits
all of them, the cut corner too, so A144's known limit goes:
- The box hangs on a vertex of the blanket, one that has the box's middle, 50 mil to the side and 50 up or
  down, inside the blanket. Of these the highest vertex wins, a place to its left and above counting as 180
  higher; then the leftmost. Right and above is never used.
- To the left, and above, the box is 20 mil off the vertex and 60 long; to the right, and below, it starts at
  the vertex and is 100 long. So a rectangle under 180 mil high has 60 x 60 at its bottom right, one of 180
  or more 100 x 100 at its top left, and a cut corner can give 60 x 100.
- A blanket with no such place (40 mil wide, or 50 high) has a box of 20 x 20 at the origin of the sheet.
- A parameter set's `DifferentialPair` is not shown whatever its case or value (True, False, another text);
  `DifferentialPairs` is, and so is a `DifferentialPair` on a sheet symbol or a component. A parameter of the
  sheet itself is never shown, whatever its name, and `render_sheet` drew one that is not hidden.

Cause: `render.py` took the box for 100 x 100 mil at the top left of what the blanket spans, and drew every
parameter that is not hidden. Fixed in the commit that moves it here: `_collapsed_box` is the rule above, and
the two kinds of parameter Altium does not show are left out. No tool description changed.

Decided 2026-12-28 by the run, not the owner: the sheet's own parameters are left out too, because Altium's
picture has none of them; on the 84 example sheets all of them are hidden, so nothing changes there.
Decided 2026-12-28 by the run, not the owner: the triangle in a collapsed blanket's box is still not drawn,
because A144 leaves it out and the box says where the blanket is.

Test: `test_render`, two new and one corrected (26 blankets as Altium has them, and the parameters), and
`test_live_render_directives`, a third test (a low, a high and a cut blanket against Altium's capture) and two
shown parameters beside the sets. Before: offline "(0, 49, 101, 150), not (220, 20, 280, 80)" and "True is not
false : ('DifferentialPair', 'True')"; live "100% of the box is not in Altium's picture" (low), 67% (cut), the
high one right, and "29% of render_sheet's parameter sets is not in the other picture". After: live 3/3, the
offline list 1,284 OK, and the 84 example sheets are drawn without an error.

Fixed in `02ecfe4`, released in `build-20261228-051320`.

Held 2026-12-28: its own tests with the code of `build-20261228-051320`, offline `test_render` and live
`test_live_render_directives` (3 of 3): a low, a high and a cut collapsed blanket drawn as in Altium's own
capture, and no `DifferentialPair` of a parameter set.

### A191 - `check_schematic` cuts `body_not_locked` off first when a sheet has many issues - CLOSED 2026-12-28

Sorted out of the entry of 2026-12-28 (the scenario test of build `0.8.1-20261228-031400`), point 2.
`body_not_locked` comes last in a sheet's list, which `max_issues_per_sheet` cuts at its end: with 25, a
sheet of 37 issues showed 3 of its 15, and one of 147 showed none. The counts are complete and
`truncated` is set, but there is no way to ask for one kind.

Decided 2026-12-28 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, its own test its proof, because an issue that is counted and not listed cannot be
acted on: its designators are only in the list.

Built 2026-12-28 (the run of 2026-12-28, its second round). The cause: `check_schematic` cut the list,
which is in the order of the types, at its end. `cap_issues` (`schematic_check.py`) now keeps the first
issue of each type, then the second of each, and so on up to the cap; what stays is in the order it had.
A cut sheet gains `cut`, the number left out per type; `issue_counts` and `truncated` are as before, and a
list within the cap is unchanged. The tool's description gained ", shared among the types" (24
characters).

Decided 2026-12-28 by the run, not the owner: every type takes turns, and no type is favoured, because it
keeps every type listed wherever the cap is at least the number of types, with no new argument; under
that the first types of the order are listed. `body_not_locked` needs no rule of its own: one issue
already holds all a library symbol's designators.

Test before (offline, `test_schematic_check`, new): "{'pin_tap': 3, 'text_overlap': 20,
'pin_name_overlap': 2} != {'pin_tap': 3, 'text_overlap': 10, 'pin_name_overlap': 2, 'body_not_locked':
10}". After: 37 ran, OK. Fixed in the commit that moves it here.

Fixed in `9cdb2b8`, released in `build-20261228-051320`.

Held 2026-12-28: its own test with the code of `build-20261228-051320`, offline `test_schematic_check` (the offline list in
full, 1284 of 1284): a cut list keeps every type, and `cut` counts what was left out.

### A192 - The sections of recipes A82, A62, A52 and A47 do not say what the scenario test saw - CLOSED 2026-12-28

Sorted out of the entry of 2026-12-28 (the scenario test of build `0.8.1-20261228-031400`), points 1 and
10 to 12. To be said in `docs/recipes.md`, text only, no script changed:

- (a) A82: the recipe also locks the pins that were not locked (0x20 of `PINCONGLOMERATE`, 22 pins on two
  sheets).
- (b) A62 and A52: the first save of a `.PrjPcb` last saved by an older Altium rewrites much more than the
  option's line; "the one line changed" held from the second save on. On one example 21 levels of
  `[Electrical Rules Check]` went from 1 or 2 to 0, the ERC's result the same there; a newer example lost
  none. A plain `SaveDoc` of the same file does the same, so it is Altium's, not the recipe's.
- (c) A47: a sheet with a template keeps the template's drawing at the old size: its frame and its own
  title block stay inside the new sheet, over Altium's title block, and still say the old size.
- (d) A52: a sheet taken out leaves its sheet symbol on the sheet above, and the ERC then gives "Missing
  child sheet for sheet symbol" and an error for each of its entries.

Decided 2026-12-28 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, its proof the offline test of the recipes (`test_recipes`) and a reading of the
text, because a session that runs a recipe reads its section and not the findings.

Built 2026-12-28 (the run of 2026-12-28, its second round). Text only in `docs/recipes.md`: (a) in A82,
(b) in A62's *An option changed* and, by reference, in A52's sheet taken out, (c) in A47, (d) in A52.
A47's and A52's "Not shown" lists no longer name what the new text describes. For (d), `edit_schematic`'s
`delete_at` takes no sheet symbol and no proved recipe removes one, so the section says to delete it in
Altium; that the errors then go was not run.

`test_recipes` passed, with the offline modules in full (1282 tests in 64 modules, 0 failed), and the text
was read over. Fixed in the commit that moves it here.

Fixed in `8bfb0a6`, released in `build-20261228-051320`.

Held 2026-12-28: `test_recipes` with the docs of `build-20261228-051320` and a reading of the four sections.

### A62 - No tool changes a project option - CLOSED 2026-12-28

Sorted out of the entries of 2026-11-19 (second), point 9, and (fourteenth), point 5: the
project closed by script (`WorkspaceManager:CloseObject`, ObjectKind Project), its
`.PrjPcb` edited, and reopened by `get_erc_violations(project_path)`;
`Client.OpenDocument('PrjPcb', path)` in a script did not put it back in the workspace. The
file Altium writes is LF only; an edit that adds a CR leaves it mixed.

Proposed: local; a tool setting project options by key, closing and reopening the project
itself. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Written in part 2026-11-23, still Open: `docs/recipes.md` has the proved open by path
(`DM_OpenProject`, `open_project` of `server/tests/live_altium.py`) and the record's steps
around it. Missing: a proved script that saves and closes the project without losing
unsaved work (the record names `WorkspaceManager:CloseObject` only; the live tests' closing
scripts discard changes), and a run showing that the reopened project has the option.

Met again 2026-11-23 (findings 2026-11-23, "a second board's project library", point 5),
build `0.7.0-20261115-172812`, with a close the record lacked: `Client.ShowDocument` of one
of the project's sheets, then `ResetParameters`, `AddStringParameter('ObjectKind',
'FocusedProject')`, `RunProcess('WorkspaceManager:CloseObject')`; no save prompt, the
project gone from `DM_Projects`. `AllowSheetEntryNetNames=0` edited in the `.PrjPcb`,
reopened by `get_erc_violations(project_path)`; held: the compile after named each net by
its label only. Whether that close keeps unsaved work is still not shown.

Met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`, two traps in the close. (findings 2026-12-01, "a second board's
project made from the first's library", point 1) The close above (`Client.ShowDocument` of the
top sheet, `ObjectKind=FocusedProject`, `WorkspaceManager:CloseObject`), which held in an
earlier session, hung `run_altium_script` until the owner freed Altium by hand (A112).
(findings 2026-12-02, "a borrowed footprint", point 1) `ObjectKind=Project` with `FileName` naming another
project closed the focused design project instead, the named one left open; no save prompt,
nothing lost, reopened by `WorkspaceManager:OpenObject` (`ObjectKind=Project`, `FileName`).
What held there: a document of the wanted project shown, `DM_FocusedProject` checked, then
`ObjectKind=FocusedProject`. Asked by the entry: a tool closing a project by path.

Decided 2026-12-28 by the owner (the opening answer of the run of 2026-12-28): its recipe is probed in
the run, first through the project's own API without a close, then by closing, editing and opening
again, the script stopping by itself when another project has the focus or a document is unsaved.

Built 2026-12-28 (the run of 2026-12-28). Probed on copies of three examples; the first way held, so
no project was closed by `WorkspaceManager:CloseObject` and no `.PrjPcb` edited by hand. Cause: no tool
sets a project option, and the sessions knew no call for it. It is the project's own API:
`DM_SetAllowSheetEntryNetNames`, `DM_SetAllowPortNetNames`, `DM_SetAppendSheetNumberToLocalNets`
(each with its `DM_Get...`), then a save of the project document, the project left open. The set alone
does not mark the project modified. Also set and saved in a probe: `DM_SetHierarchyMode`,
`DM_SetNetlistSinglePinNets`. Not in AD25 ("Undeclared identifier"):
`DM_SetNameNetsHierarchically`, `DM_SetPowerPortNamesTakePriority`. Fix: the section of A62 in
`docs/recipes.md` completed with that script: it takes the project by its path, whichever is focused,
and stops with `NOT OPEN` or `PROJECT NOT SAVED`. No tool, argument or description changed.

Not as the plan's lines had it: `AllowSheetEntryNetNames` was changed and read from the file, but no
net got another name by it (on and off on three examples; on one, also with every net label taken off, in
hierarchy modes 0 to 4, and after a close and reopen). The option seen in the next compile's nets is
`AllowPortNetNames`. The record above of a session whose nets changed after
`AllowSheetEntryNetNames=0` was not reproduced. AD25 also saved an example's LF `.PrjPcb` with
CR LF throughout, so "LF only" is not a rule.

Decided 2026-12-28 by the run, not the owner: the close way is not written, because the plan has it only
where the API does not serve; an option with no setter is left to the user in Altium. Decided
2026-12-28 by the run, not the owner: the script stops when the project file itself has unsaved
changes, because its save would write those too; a sheet with unsaved changes does not stop it,
because nothing is closed and the sheet is neither saved nor changed.

Found beside it: `if D.Modified then` reads False on a document whose flag is set, typed
`IServerDocument` too; `BoolToStr(D.Modified, True) = 'True'` reads it right, and the recipe does so.

Test: `test_live_project_option_recipe` (new; a copy of the SpiritLevel example's sheets, the labels
taken off, 5 tests: not open; the one line changed in the file, the nets renamed after ports by the
next compile and back again; each of the three options, a sheet with unsaved changes left as it was; a
project file with unsaved changes refused; the options there after a close and reopen). Before:
`KeyError: 'A62 (2)'`. After: 5 ran, OK. `test_recipes`: the open script is now read from the
file by that live test too. Offline: 1274 tests in 64 modules, 0 failed. Fixed in the commit that
moves it here.

Fixed in `dbca63d`, released in `build-20261228-031400`.

Held 2026-12-28: the scenario test of build-20261228-031400 (findings 2026-12-28, point 8), in part:
`<before>|<after>` right, the option's line in the file, a sheet with unsaved changes left unsaved,
`PROJECT NOT SAVED` with nothing changed, and the option and its net names still there after the project
was closed and opened again.

Failed 2026-12-28 on build-20261228-031400 (findings 2026-12-28, point 9 (a)): the recipe's own next step
does not always use the option, and reports success. Two nets named by nothing but their port: with no
sheet of the project open in Altium, `get_erc_violations(project_path=...)` after the change left the old
names; with one sheet open (unmodified, not one of the two nets') the same call gave the new ones. The
recipe says that the next compile uses the option. Read in the code: `GetERCViolations` announces the
project's open sheets again (`RefreshOpenSheets`) before `DM_Compile`; with none open nothing is
announced, and `DM_Compile` then seems to keep its last result. Worked around: one sheet of the project
opened, then `get_erc_violations`, then the read. The class is shared with A188: a compile that nothing
told of the change keeps its last result.

Decided 2026-12-28 by the run, not the owner: taken again into the run, with A188 in one step, its proof
the scenario test, because the fix did not hold in the recipe's own next step and a round is left.

Built again 2026-12-28 (the run of 2026-12-28, its second round), with A188, one fix for the class.
Cause: `DM_Compile` keeps its last result until something tells it of a change, and an option changed
and saved does not (`DM_NeedsCompile` reads False). `RefreshOpenSheets` told it by the sheets open in
Altium, so with none open, or only one with next to nothing on it, `DM_Compile` gave the old net names.
Every compile a script of its own makes does so still.

Fix, in the server: `CompileProject` (`other_utils.pas`), which all three functions that compile now
call: `DM_Compile`, the open sheets announced as before (A48), one sheet not open in Altium read by
`SchServer.LoadSchDocumentByPath`, `DM_Compile` twice. The read opens, shows and modifies nothing.

Probed on a copy of an example with its labels taken off, the option changed before each. Old names:
`DM_Compile` alone, `DM_CompileEx(True)` and `(False)`, `DM_CompileProjectOrDocument(nil)`,
`DM_LoadAllLogicalDocuments`, `DM_UpdateDateModified`, `SCHM_ProcessStart` and `SCHM_ProcessEnd` with
nothing between, the hierarchy mode toggled, `DM_ScrapCompile(True)` of every sheet; with
`DM_ResetLastCompileTimeForAllDocuments` before it, new names once and old ones after. An option set
and not saved is used by no compile. The load and one compile: new names or old by the sheet loaded, an
empty one failing; with a compile before the load, new names from any sheet, 6 of 6. A sheet opened and
closed again (the findings' workaround) held too, at 1.1 s and with a document opened.

Found on the way, in the first form of the fix, which had one compile after the load: Altium compiles in
the background too, and right after that compile the violations read none, some or all of them, and 1 call
of 20 to 35 stopped with "Undeclared identifier: DM_ErrorLevel". With one more compile: 250 calls of
`get_erc_violations` in a row gave the same counts.

Time of a call, five sheets, none open: `get_erc_violations` 0.22 s before, 0.37 s after. With the first
form, one cached compile (about 0.05 s) short of the final one: `compare_netlist` 0.56 to 0.69 s, with all
five open 0.65 to 1.8 s, as it announces them now; 15 sheets, `get_erc_violations` 0.52 to 0.56 s,
`compare_netlist` 0.43 to 0.57 s, all open 0.57 to 1.87 s. Altium's memory grew by 100 MB over the 250 calls.

Decided 2026-12-28 by the run, not the owner: a sheet not open is read on every compile, not only when
none is open, because an open sheet with little on it tells the compile nothing and no call shows that it
did not. Decided 2026-12-28 by the run, not the owner: a sheet is read, not opened and closed, because
that shows nothing on the owner's screen and is quicker.

Test: `test_live_compile_option` (new; a copy of the example, its labels off and one sheet cleared; the
recipe's script as written, then each of `get_erc_violations`, `get_project_components`,
`compare_netlist` and `preview_eco` as the first call after it, with no sheet open, only the cleared one,
and all, one of them modified; the names held against the project closed and opened again; the documents
open, their modified flags, the one in front and the focused project as before; the violation count the
same over many calls). Before: 8 of 12 cases failed, all four tools with no sheet open and the last two
in each state: "28 pins have the net names from before the change", and `compare_netlist` "0 not greater
than or equal to 2 : The netlist is the same." After: 4 ran, OK. `test_live_compile_refresh` 7 ran, OK (2
expected failures); `test_live_project_option_recipe` 5 and `test_live_project_components` 1, OK. Run
after a restart of Altium, on the group's code: `test_live_erc` 3, `test_live_netlist_recipe` 2,
`test_live_sheet_clear_recipe` 4, `test_live_replace_wires` 14, OK. Offline: 1274 tests
in 64 modules, 0 failed. The recipe's section says which calls use the option, and that a script's own
`DM_Compile` does not. No tool, argument or description changed. Fixed in the commit that moves it here.

Fixed in `0e601c9`, released in `build-20261228-051320`.

Held 2026-12-28: the scenario test of build-20261228-051320 (findings 2026-12-28, second entry, point 1): the
recipe as written on a copy of a five-sheet example with two nets named by nothing but their port, the option
switched before each call, and `get_erc_violations`, `get_project_components`, `compare_netlist` and
`preview_eco` each the first call after it, with no sheet open, with one (not one of the two nets'), with all,
and with all and one edited and unsaved: the new names every time, equal to those of the project closed and
opened again, the unsaved edit compiled too. The documents open, the one in front, the focused project and the
modified marks unchanged; the violation count the same in 11 calls, and in 5 on a 15-sheet example. Not shown:
`get_erc_violations` as the first call with every sheet open and clean; with every sheet open it was the first
call only with one of them unsaved.

### A188 - `compare_netlist` compares a stale compile after a project option was changed - CLOSED 2026-12-28

Sorted out of the entry of 2026-12-28 (the scenario test of build `0.8.1-20261228-031400`), point 9 (b).
Right after a project option was changed by recipe A62, `compare_netlist` said "The netlist is the same",
twice in a row, with sheets of the project open, though two nets had new names; after one
`get_erc_violations` it listed the renames. Reported as success. Worked around: one sheet of the project
open, `get_erc_violations`, then `compare_netlist`.

The class, shared with A62: a compile that nothing told of the change keeps its last result. Read in the
code: of the three functions that call `DM_Compile` (`other_utils.pas`), `GetERCViolations` and
`GetProjectComponents` call `RefreshOpenSheets` before it, and `GetEcoSource`, which `compare_netlist`
and `preview_eco` read, does not. With no sheet open the first two have nothing to announce either
(A62), so the missing call alone does not cover the class. `preview_eco` was not tried.

Decided 2026-12-28 by the run, not the owner: taken into the run, by its rule for a new point, small
and in these files, with A62 in one step, its proof the scenario test, because the reply says that nothing
changed when it did, and the tool is the safety net for an edit.

Built 2026-12-28 (the run of 2026-12-28, its second round), with A62, whose text has the cause, the
probes, the times and the tests. `GetEcoSource`, which `compare_netlist` and `preview_eco` read, called
`DM_Compile` with nothing before it, so with sheets open or not it gave the last result; it now goes
through `CompileProject` like the other two. So a sheet a script edited without notices (A48) reaches
these two tools as well, by the same call; that was not tested on them.

Test before (`test_live_compile_option`, new): `compare_netlist` right after the option was changed, with
no sheet, one sheet and every sheet open: "0 not greater than or equal to 2 : The netlist is the same.";
`preview_eco`, reproduced too: "28 pins have the net names from before the change". After: 4 ran, OK. Fixed
in the commit that moves it here.

Fixed in `0e601c9`, released in `build-20261228-051320`.

Held 2026-12-28: the scenario test of build-20261228-051320 (findings 2026-12-28, second entry, points 1 and
2): `compare_netlist` and `preview_eco`, each the first call after the option was switched, gave the new names
with no sheet open, with one, with all, and with all and one of them unsaved (A62). The part said above to be
untested held too: a power port's text changed by a script with no notice, the sheet open and not marked
modified, was in the next `compare_netlist`.

## Not items

## Run 2026-11-14

**The run of 2026-11-14** (planned with the owner; one long session in this repo,
subagents doing the work, and each group's scenario test run by the session itself). Every
open item is in it, in five groups; each group ends with a release, its scenario test and
the sort of that test's entry, before the next group starts. Every item below is decided;
after the one opening question nothing in it waits on the owner.

How it runs:

- **Unattended.** After reading this brief the session asks the owner **one** question, in
  one `AskUserQuestion` call, then runs to the end without stopping or asking again. That
  question holds everything the run would otherwise stop for: for all five releases, the
  push of `ad25` before each, the tag, the registration in the owner's test project and
  the release page (`CLAUDE.md`, *Release and run*, steps 1 to 5); the scenario tests run
  headless (below); the commit of each scenario test's entry without a question
  (`CLAUDE.md`, *Findings*); anything in this plan the session reads as unclear. The
  plugin questions of the session start go into that call, up to four questions; every
  later one (`clockify`'s offer, `git-workflow`'s notes, `core`'s session note) is not
  asked, as the opening sentence rules out questions for the turn ("tanpa nanya
  apa-apa"), and each is named in one line of the report.
- **A decision met mid-run is the session's own**: the option that keeps the server's
  checks honest and its results true, the smaller change when two are equal. Each is
  written into its item as "Decided 2026-11-14 by the run, not the owner: …, because …",
  and listed in the report.
- **Never stop on one item.** A fix that does not hold after a reasonable try, or a probe
  that finds no way, is left Open with what was tried written into it, its partial code
  not committed, and the run goes on. Altium hung or gone: end `X2.EXE` and start Altium
  Designer 25 again (the path is `get_server_status`'s `altium_exe`). A permission prompt
  or a dialog nobody answers is the one thing the session cannot pass: it writes where it
  stood under *Where the run stands* first.
- **One Altium, so one thing at a time**: live tests and scenario tests drive the same
  Altium, so items go one after another on `ad25` in the main tree, never in parallel,
  and a scenario test never runs beside a live test.
- **The main session stays thin**: it hands each item to **one fresh subagent**, reads its
  report and the diff, commits, and ticks the step below. It runs the scenario test and
  the sort itself.
- **The model fits the task** (the owner, 2026-11-14): Sonnet (`model: "sonnet"`) for a
  step that runs what is written and reads the result: a group's offline and live tests
  before its release, the release steps 2 to 5, and the small items A9, A20 and A16. The
  default model for a fix or a probe that needs diagnosis or design (A19, A5, A3, A10 to
  A15, A8) and for the scenario test, whose job is to catch a result reported right that
  is wrong. A Sonnet item whose test does not pass after its try goes once more to a
  fresh subagent on the default model, and the item says so. These are defaults: the
  main session moves a step up or down by its own reading of it (a small item that turns
  out to need a probe goes up; a probe already settled, leaving a pattern to follow, goes
  down), the goal being high quality at the lower cost. Each change is a line in the
  report, with why.
- **Per item**, as `dev/README.md`, `PLACEMENT_TOOL_REVIEW.md` and `CLAUDE.md` give it:
  first a live test that shows the fault on the current code
  (`server/tests/live_altium.py`'s helpers, `ALTIUM_LIVE=1`, a copy of an Altium example,
  closed unsaved); an item whose test does not fail is closed instead, the test kept if
  worth keeping. A feature's live
  test shows the tool doing what it says, read back through Altium (a board iterator, the
  saved file), and fails before the tool exists. Then the fix; that test and the live
  tests of the tools it touched; the offline unit tests (`.github/workflows/tests.yml`'s
  list, a new module added to it). A probe item is a live probe first, its result written
  into the item; the build follows when the decision covers it.
- **A subagent's brief**: its item as written below and in the item, the decision, the
  files likely touched, and these rules: read `CLAUDE.md`, `README.md`, `dev/README.md`;
  never switch branches, commit, push, tag or reset; a stash only by name and file;
  `findings.md` is not the subagent's to edit. Then `open_items.md`: the item moved to the
  end of Waiting with its cause, its fix, the test before (its message) and after (with
  counts), and "Local: on `ad25`, in the commit that moves it here; not yet in a build.
  Upstream: not yet decided."; a partly done item stays Open with what was tried; the
  `**Open: …**` line updated and `python board.py --check` clean. Report, ten lines: the
  outcome, the failing test before, the tests after with counts, every file changed, its
  "Decided … by the run" lines, a proposed commit subject and body. Nothing that names
  where a finding came from (`findings.md`'s top).
- **Commits**: one per item, its fix with its note, as `git-workflow:pr` gives a commit on
  `ad25` (no trailer). Pushed at the group's release.
- **A group's release**, as `CLAUDE.md` gives it, steps 1 to 5, on the opening answer: the
  offline tests and every `test_live_*` once, Altium restarted before them; push; copy;
  venv; register and tag; the release page. Each Waiting line of the group gets its build.
- **A group's scenario test, run by the session** (the owner, 2026-11-14: no new session
  opened by hand). It replaces, for this run, the ending that tells the owner to open one.
  A headless session in the owner's test project (its path and its procedure are in the
  owner's global `CLAUDE.md`, *The altium-mcp MCP server*): a new process, so it loads
  the release just registered, and its local registration is the one tested. Its id is
  made first and written under *Where the run stands* before it starts:

      cd "<test project>"
      claude -p "<opening sentence>" --session-id <uuid> --permission-mode auto
        --allowedTools mcp__altium-mcp --add-dir "<this clone>" --output-format json

  run in the background, one line. The opening sentence: `Uji skenario release <v>-<stamp>
  (<items>), menurut <procedure>. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status,
  get_project_info, get_board_summary). Skenario baru untuk fitur baru ditulis ke prosedur
  dengan baseline-nya. Finding ke findings.md fork, baris hasil dan pemetaan di prosedur;
  jangan commit. Akhiri dengan laporan sepuluh baris: tiap item lolos atau gagal, finding
  baru.` Cut short (a limit, the laptop off): from the same folder, `claude -p --resume
  <uuid> "lanjutkan uji skenario"`, same flags. Then the session commits the entry alone,
  sorts it into the items (an item that held moves to Closed, a new point a new A-item),
  and updates the release page (step 7). A new item from a scenario test joins a later
  group only when its fix is small and in that group's files; otherwise it stays Open for
  the next run.
- **The report at the end**, in Indonesian, in the reply and in a line here: per item
  Closed, Waiting with its commit, or Open with why; the decisions the run took; the five
  builds; what the scenario tests found.

Groups, in order (the owner's order of importance of 2026-11-14, kept within a group's
files; `run_drc` first, as A3's way out uses it):

1. **`run_drc` and the project's state**: A19, A20, A5.
   - A19: the `.PrjPcb` document's flag read before the check and cleared after when the
     project had no unsaved change, as A17 does the board; `get_project_info` gives the
     project file's own state (`project_modified`) and counts it.
   - A20: with `rules` given, the report lists only those rules; without, as now.
   - A5: a call leaves the project folder as it found it: `run_drc` deletes the `.drc`,
     the `.html` and the outputs folder it created once read, `keep_report=true` to keep
     them; the compile calls remove a `.PrjPcbStructure` they created where none was.
2. **Wrong results, scripts**: A3, A9.
   - A3, a probe first: a live test that deletes a track on a saved copy, reopens it and
     expects the connection, in 2D and in 3D view. If no way gives the connection objects
     reliably, `get_unrouted_connections` takes the open connections from a DRC Un-Routed
     Net run on those nets (board and project left as found, group 1's way), and the
     result says which (`source`: `ratsnest` or `drc`). An honest count over a fast one.
   - A9: every declaration of a `var` line read, `a, b : Integer` included; offline tests.
   - A21 (added by the run, found by A3's probe): `run_drc` presses Run DRC on Altium's
     repour message and says it did.
3. **From schematic to board**: A10, A11, A16.
   - A10: tools to create a `.PrjPcb`, to add a document to it (an existing one, or a new
     `.SchDoc` or `.PcbDoc`), and to set the board shape from an outline (mils or mm,
     arcs allowed) or a closed shape on a mechanical layer; `build_schematic` given a
     project to add its sheet to.
   - A11, a probe first: the ECO from a script, by a process with its parameters
     (`dev/altium_process_catalog.txt`) or by the API, with no dialog left open. Found: a
     tool that updates the board from the schematic, `dry_run` first, returning what was
     added, changed and removed and what could not be. Not found: stays Open, as A8.
   - A16: a `FOOTPRINT` record (model name, library, current or not) in the symbol batch
     and in `create_schematic_symbol`.
4. **The board's setup and its outputs**: A13, A14, A12.
   - A13: a tool that sets the stack from a list top to bottom, in the form
     `get_pcb_layer_stackup` gives, read back equal; presets 2-layer 1.6 mm and 4-layer
     1.6 mm with 7628 prepreg.
   - A14: rule kinds differential pair, length and matched length, routing layers, plane
     connect, component clearance, silkscreen clearances, hole to hole, and `priority`.
     The fabricator preset is a data file naming its source page and the date read, its
     values from that page, not from memory; no page read, no preset.
   - A12: a tool that writes an OutJob from a preset or edits the outputs of one (Gerber
     layers and format, NC Drill, BOM, pick and place, output folder), read back by
     `get_outjob_settings`; an offline step that turns Altium's BOM and pick and place into
     a named service's columns (JLCPCB first) and zips the Gerbers and drills. The
     per-footprint rotation corrections are a table the owner fills, empty to start.
   - A34 (a), added by the owner on 2026-11-15: the resident's tag hashed from the text
     after the CRLF step, so a release copy and a checkout at the same commit give one
     tag; first in the group, as its live tests run from the checkout. A31 to A33 and the
     rest of A34 stay Open for the next run.
5. **Libraries**: A15, A8.
   - A15: `.IntLib` parts in `build_schematic` and `place_component`; the DbLib search as
     a tool. A supplier lookup and a vendor model import are not in this run (an outside
     service and its terms are the owner's call): that part stays Open.
   - A8, a probe first: `PCB:MakeLibrary` with its parameters; else the library built from
     the board's footprints through the PcbLib API. Found: a tool, which the scenario
     test's library step then uses in place of the hand step.

**Where the run stands** (ticked and committed after each step; a session that starts
reads from the first step not ticked):

Opening answer (the owner, 2026-11-14): yes to all of it, for all five groups: the push of
`ad25` before each release (the two plan commits with the first), the tag, the
registration, the release page, the scenario tests headless, the commit of their entries
unasked, and ending and restarting `X2.EXE` when Altium hangs.

- [x] A19: committed
- [x] A20: committed
- [x] A5: committed
- [x] group 1: offline and live tests, pushed, released (build: `build-20261114-163431`;
  Altium not restarted before the live tests, see the report)
- [x] group 1: scenario test (session id: `abd53408-395b-493b-9258-37a2b678aa3b`, stopped
  once for low memory and resumed), entry committed and sorted, release page; A19, A20 and
  A5 held and Closed
  What group 1 taught the rest of the run (2026-11-14): a subagent's `Stop-Process` on
  `X2.EXE` was refused by the auto mode classifier, so Altium was not restarted before the
  live tests: decided by the run to use the Altium the session started, used only by
  tests, not to retry the kill. The headless scenario test was stopped once by Claude
  Code for low memory (about 600 MB free, Altium 1.7 GB) and went on with `--resume`
  and the same id. An item's subagent writes "Fixed in the commit that moves it here";
  the main session puts in the SHA and the build after the release. Commits made after
  group 1's release go out with group 2's push. The run moved to a new session here, on
  the owner's word.
- [x] A3: committed (fixed through the ratsnest, `Net.Rebuild`; no DRC fallback)
- [x] A9: committed
- [x] A21: committed
- [x] group 2: offline and live tests, pushed, released (build: `build-20261114-180059`;
  295 offline, 23 live; Altium not restarted before the live tests)
- [x] group 2: scenario test (session id: `f712df7c-6b4f-4f46-ad91-dacbeb6807ba`), entry
  committed and sorted, release page; A3, A9 and A21 held and Closed, A23 new (Open)
  Stood here 2026-11-14: the run stopped after group 2 on the owner's word, to go on in a
  new session from A10. Group 2 taught: A3's probe found `Board.AnalyzeNet` was the fault,
  so no DRC fallback; it also met `run_drc` waiting on Altium's repour message, which the
  run added to group 2 as A21 (decided by the run, written into it). The owner reported
  A22 mid-run (Altium takes the keyboard and the front at every call), recorded for the
  next run: nothing is typed on the machine while tests run. The scenario test ran once,
  not stopped (about 1.3 GB free before it). The record commits after the release (the
  entry, the sort, this line) go out with group 3's push. Altium was started by the run
  and left running.
- [x] A10: committed
- [x] A11: left Open (RCW error after the ECO twice; code in a named stash, see A11)
- [x] A16: committed
- [x] group 3: offline and live tests, pushed, released (build: `build-20261114-210622`;
  341 offline, 41 live; Altium restarted before the live tests, by the session)
- [x] group 3: scenario test (session id: `42669980-da08-4c52-856a-ddec5bf03954`), entry
  committed and sorted, release page; A10 and A16 held and Closed, A25 to A28 new (Open)
  Stood here 2026-11-14: the run stopped after group 3 on the owner's word, to take A22
  and A24 (a call meeting Altium's windows: the keyboard, and messages nobody answers) in
  a new session first; groups 4 and 5 wait for a later run, from A13. Group 3 taught: A11's
  ECO works by driving its dialog, but Altium fell into a loop of "COM object that has been
  separated from its underlying RCW" after it twice, so A11 stayed Open with its code in a
  named stash; Altium's own modal messages blocked calls twice ("File Not Open", the RCW
  error), which the owner saw on screen before the run did, hence A24. The owner allowed
  ending `X2.EXE` in this clone's `.claude/settings.local.json` (local, not committed), so
  a session here restarts a hung Altium itself (`Stop-Process -Name X2 -Force`, or
  `taskkill //IM X2.EXE //F` in Bash). The scenario test ran once, not stopped. The record
  commits after the release (the entry, the sort, this line) are not pushed: they go out
  with the next push of `ad25`. Altium was restarted by the run and left running.
- [x] A22: committed (a session of its own, 2026-11-14, before groups 4 and 5)
- [x] A24: committed (the same session)
  Next, on the owner's word of 2026-11-14, in a new session: the release of A22 and A24
  (steps 1 to 5 of *Release and run*, the push of `ad25` with it) and its scenario test,
  then A29 (a tool to answer a message), then A30's probe; groups 4 and 5 after.
  Opening answer of that session (the owner, 2026-11-14): yes to all of it: the push, the
  release, the tag, the registration, the release page, the scenario test headless and the
  commit of its entry unasked, A29 committed, A30 a probe only (its decision back to the
  owner), and ending a hung `X2.EXE`.
- [x] A22 and A24: offline and live tests, pushed, released (build:
  `build-20261114-225815`; 368 offline, 46 live; Altium restarted before the live tests)
- [x] A22 and A24: scenario test (session id: `6faad091-22be-4278-adbf-a02f1cf447ef`), entry
  committed and sorted, release page; A22 and A24 held for what they asked and Closed, A31
  to A33 new (Open, for the next run: decided by the run to keep this session to what the
  owner named, A29 and A30's probe). The scenario test ran once, not stopped, 99 turns.
- [x] A29: committed
- [x] A30: probe, its result written into the item
  A30 built on the owner's word of 2026-11-15 ("Build it, launch as fallback"), in a
  session of its own; then, on the owner's yes of the same day: the release of A29 and A30,
  its scenario test headless and the commit of its entry.
- [x] A30: committed (`f1b1559`)
- [x] A29 and A30: offline and live tests, pushed, released (build:
  `build-20261115-114630`; 415 offline, 55 live through the resident)
- [x] A29 and A30: scenario test (session id: `173d1f40-3911-4aed-a69d-f99eb870248b`),
  entry committed and sorted, release page; A29 and A30 held for what they asked and
  Closed, A34 new (Open), A31 and A32 met again. A first run (session id
  `7b30a860-4934-4fb9-9d6a-c5e1b88d69b2`, from 11:47) was stopped by the owner's word after
  about 2 minutes; run again from the start on the owner's word of 2026-11-15, its copy
  moved aside to `uji/0.7.0-20261115-114630.run1-dihentikan/` in the owner's project,
  Altium started fresh. The second run ran once, not stopped, 93 turns. The record
  commits (the entry, the sort) are not pushed: they go out with the next push of `ad25`.
- [x] A34 (a): committed (as A35 in Waiting; Altium started by the run and left running)
- [x] A13: committed (A36 new from it, Open)
- [x] A14: committed (priority by remove and re-add; JLCPCB preset read 2026-11-15)
- [x] A12: committed
- [x] group 4: offline and live tests, pushed, released (build: `build-20261115-143551`;
  519 offline, 63 live; Altium restarted before the live tests)
- [x] group 4: scenario test (session id: `982a2248-9a1b-4881-b5ee-2da83c636478`), entry
  committed and sorted, release page; A35, A13 and A12 held and Closed, A14 Closed but its
  priority (A38), A37 to A39 new (Open). Stopped once by the 5-hour usage limit after 67
  turns and resumed with the same id (32 turns more). Then the run stopped after group 4 on
  the owner's word of 2026-11-15, to go on in a new session from A15.
- [x] A15: committed (split: A15 (a) done as A40, in Waiting; A15 (b), the supplier lookup
  and vendor import, stays Open by the plan)
- [x] A8: committed (found: `PCB:BuildPCBLibrary` run hidden; `make_pcblib_from_board`)
- [x] group 5: offline and live tests, pushed, released (build: `build-20261115-172812`;
  545 offline, 72 live; Altium restarted before the live tests)
- [x] group 5: scenario test (session id: `72025b3d-6b33-4d9b-867b-6c414f8185ed`), entry committed and
  sorted, release page; A40 and A8 held and Closed (A8 but the footprints' descriptions, A41),
  A41 to A44 new (Open), A26 met again and widened. Ran once, not stopped, 111 turns, about
  12 minutes.
- [x] the report (2026-11-15, in the reply): the run's five groups released (`build-20261114-163431`,
  `-180059`, `-210622`, `build-20261115-143551`, `-172812`); Closed by their scenario tests A19,
  A20, A5, A3, A9, A21, A10, A16, A35, A13, A14 (but its priority, A38), A12, A40 and A8 (but
  its descriptions, A41); left Open A11 (the ECO's RCW error, code in a named stash) and A15 (b)
  (an outside service, the owner's call); new from the scenario tests A23, A25 to A28, A36 to
  A39, A41 to A44, for the next run. The record commits after group 5's push are not pushed.

## Run 2026-11-22

Planned 2026-11-22 under the owner's token rule above. Sixteen items in three groups (the
items that report success with a wrong result, those whose results are largest, and the
four missing tools met most, as small changes to existing tools), and a recipes file for
thirteen more, then phase 2 unattended across as many sessions as it needs, from the first
step not ticked below. The opening question was asked in two sessions of 2026-11-22
(*Opening answer*).

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is
  the run's: the option that keeps the server's checks honest and its results true, the
  smaller change when two are equal, written into its item as "Decided <date> by the run,
  not the owner: ..., because ..." and listed in the report.
- **The token rule.** No new tool. No new argument but A58's `spec_file`, which the
  opening answer took; A56's op is one more kind of entry in an existing list. A result
  made smaller is made so by default, not behind a flag.
  Each group's release measures the tool listing (names, descriptions and schemas, as
  `main.mcp.list_tools()` gives them) before and after: 80 tools, 164,529 characters at
  `f120b3f` (2026-11-22). A group that grows it by more than 1% says why in its release
  notes. Decided 2026-11-22 in the plan, not the owner: the measure and the 1%, because
  the owner's word of 2026-11-22 (above) asks that features not keep growing token use.
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that
  finds no way, stays Open with what was tried written into it, its partial code in a
  stash named for it (`git stash push -m "<code> ..." -- <files>`), and the run goes on. A
  permission prompt or a dialog nobody answers is the one thing it cannot pass: it writes
  where it stood below, and stops.
- **One subagent per item**, the main session thin; serial (`serial: true`, one Altium):
  one at a time in the main tree on `ad25`, never beside a live test or a scenario test.
  Models: Sonnet for A27, A70, each group's tests and release; the default model for the
  other items (probes or diagnosis) and for the scenario test.
- **A subagent's brief**: its item as written below and in the item, the decision, the
  files likely touched, and these rules: read `CLAUDE.md`, `README.md`, `dev/README.md`;
  never switch branches, commit, push, tag or reset; a stash only by name and file;
  `findings.md` is not its to edit. First a live test that fails on the current code
  (`server/tests/live_altium.py`'s helpers, `ALTIUM_LIVE=1`, copies of Altium examples
  closed unsaved; read back through Altium or the saved file); an item whose test does not
  fail is closed instead. Then the fix, that test and the live tests of the tools it
  touched, the offline tests (`.github/workflows/tests.yml`'s list, a new module added to
  it). Then in `open_items.md` the item moved to the end of Waiting, `BUILT <date>, proof:
  the scenario test`, with its cause, fix, the test before (its message) and after (with
  counts), "Fixed in the commit that moves it here"; the Open paragraph from `board.py
  --open-line`, `board.py --check` clean. Report in ten lines: outcome, test before, tests
  after with counts, files changed, its "Decided" lines, a commit subject and body.
  Nothing that names where a finding came from (`findings.md`'s top).
- **Per group**: the offline tests and every `test_live_*` once (Altium restarted first);
  the release, `CLAUDE.md` *Release and run* steps 1 to 5 (push `ad25`, copy, venv,
  re-register `altium-mcp` from `C:\Users\Ahmad Aziz\Data\Project\claude_altium`, tag,
  release page); the scenario test (below), its entry committed unasked and sorted, the
  release page's line updated (step 7). The main session puts each Waiting item's SHA and
  build in after the release.
- **Commits**: one per item, its fix with its note, as `git-workflow:pr` gives a commit on
  `ad25` (no trailer); pushed at the group's release.

### The scenario test of a group

A headless session in `C:\Users\Ahmad Aziz\Data\Project\claude_altium`, which loads the
release just registered, by the procedure in its `reports/uji-skenario.md`.

1. **Memory**: read free memory (`(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory`);
   at least 1.5 GB, else close what this run left open (scratch documents in Altium) or
   restart Altium; 1.07 GB free when this plan was written, and a test was stopped at
   about 600 MB on 2026-11-14.
2. **Altium** started from its exe, `C:\Program Files\Altium\AD25\X2.EXE`, never by the
   server's launch, and left to finish loading.
3. **The id first**: a new UUID, written into the group's check line below and committed,
   before the start.
4. **Started detached** by `Start-Process` on a launcher (a `.ps1` in the run's scratchpad)
   that runs, from the test project's folder,
   `claude -p "<sentence>" --session-id <uuid> --permission-mode auto --allowedTools mcp__altium-mcp --add-dir "C:\Users\Ahmad Aziz\Data\Project\altium-mcp" --output-format json`,
   writes stdout and stderr to files beside it and an `EXIT <code>` line at its end. The
   sentence: `Uji skenario release <v>-<stamp> (<items>), menurut reports/uji-skenario.md.
   Tanpa nanya apa-apa. Cek singkat dulu (get_server_status, get_project_info,
   get_board_summary). Skenario baru untuk fitur baru ditulis ke prosedur dengan
   baseline-nya. Finding ke findings.md fork, baris hasil dan pemetaan di prosedur; jangan
   commit. Akhiri dengan laporan sepuluh baris: tiap item lolos atau gagal, finding baru.`
5. **Watched** by its process and the last write of its transcript
   (`~\.claude\projects\C--Users-Ahmad-Aziz-Data-Project-claude-altium\<uuid>.jsonl`), by
   no background task. It should take 60 to 90 minutes. Changed 2026-11-23 by the owner:
   "harusnya run itu tetep bisa jalan tanpa gw": the run never waits on the owner's
   "cek". It watches by a background `Bash` until-loop of its own (the `EXIT` line,
   `tasklist` on the pid, the transcript unwritten over 1800 s, `sleep 60`), re-armed if
   it is ended, and goes on in the same session past 150k tokens (Claude Code compacts
   it; this checklist carries the state). Changed again 2026-11-23 by the owner ("altium udah beres
   kenapa ada nganggur lama? itu harus lo benerin"): the loop polls every 10 s, and the
   next step that uses Altium (a fix again, the next group's first item) starts as soon as
   a check ends, beside the sort; its subagent does not edit `open_items.md` but gives the
   item's text in its report, written in by the main session after the sort.
6. **Stopped with no entry**, or the transcript unwritten 30 minutes with the process
   alive (stopped first by `Stop-Process`): resumed unasked from the same folder,
   `claude -p --resume <uuid> "lanjutkan uji skenario"`, same flags, up to three times;
   then the line below reads Blocked, with why.
7. **What it finds goes four ways**: held (the item to `closed_items.md`, `CLOSED <date>`,
   a `Held` line: the scenario test is its proof); a fix of this group not holding (back
   under `## Open`, fixed and checked again before the next group); a new point, small and
   in the group's files (a later step of the run, a new code); a new point needing the
   owner (a new Open item, for the owner).

### Items

- **Group 1, ERC and the compile** (`get_erc_violations`, `get_project_components`,
  `other_utils.pas`): A49, A50, A48.
  - A49: the result by default grouped by violation type and level, each with its count
    and its first three violations in full; the full list in the file the tool already
    writes, its path given; no new argument. Test first: a live test on a project with
    some hundreds of violations of a few kinds, the result over 30k characters today;
    after, under 10k, the counts summing to the total. Files: `server/main.py`, tests.
  - A50, a probe first: what tells a suppressed violation (a property of the violation,
    else a match of its location against active no-ERC markers with `SuppressAll`). Found:
    left out of the list and counted as `suppressed: n`. Test first: a sheet with a
    floating input pin under a no-ERC marker, its violation listed today. Not found: stays
    Open, what was tried written. Files: `server/AltiumScript/other_utils.pas`,
    `server/main.py`.
  - A48, a probe first: a call that brings the compile up to date after a script edited a
    sheet without marking it modified, short of closing the project. Found: made inside
    `get_erc_violations` and `get_project_components`, no new argument. Test first: a
    script sets a placed part's footprint without `SetModified`, and the compile reads it
    empty today. Not found: stays Open, its usage note (in the item) put where the
    opening answer puts usage notes.
  - A48 (b), taken again: A48's fix did not hold for objects a script removed (point 5 of
    the scenario test of build 0.7.0-20261123-001227). A probe first for a sheet-level
    re-read that also drops removed objects; not found, a short `stale_sheets` in both
    tools' result (or the compile's object count checked against the sheet's) and one line
    in `run_altium_script`'s description on `SCHM_PrimitiveRegistration` after a removal.
  - A74, joining group 1 again (point 2 of the same test): `first` holds the group's first
    three distinct details. Files: `server/erc_summary.py`, tests.
- **Group 2, `build_schematic` and placing parts** (`server/main.py`'s schematic tools,
  their `.pas`): A46, A58, A45, A26, A27, A71.
  - A46: `pin_map` keyed by pin number, the name a field; returned in full only on a call
    with no wires (the pin read the description advises); with wires, a count per part
    and the map written to a JSON file in the server's own folder, its path given.
    Decided 2026-11-22 in the plan, not the owner: the map returned only on a call with
    no wires, because it is the smaller change with no new argument and keeps the read the
    description advises. Test: offline on the keying (pins sharing a name kept), live on
    the result's size with wires.
  - A58, taken by the opening answer: a `spec_file` (the path of a JSON file holding the
    call's other arguments, as the call would give them inline) on `build_schematic` and
    `edit_schematic`; an argument given inline as well as in the file is refused, not
    merged. Decided 2026-11-22 in the plan, not the owner: refused, not merged, because a
    merge rule is one more thing the description must explain. Test first: offline, the
    argument unknown today; then a live build from a file, read back from the saved sheet.
    Files: `server/main.py`, tests.
  - A45: a part entry may carry `part` (letter or number), in `build_schematic`'s parts
    and in `place_component`; an entry with none on a multi-part symbol places part A,
    and the result lists the parts not placed under `warnings`, no longer silent;
    `pin_map` gives only placed parts' pins, each at its own place. Decided 2026-11-22 in
    the plan, not the owner: a key inside an existing list, not an argument, because the
    other parts need places only the caller can give. Test first: a six-part symbol, the
    result silent on parts B to F today.
  - A26: the focused project's modified flag left as found; without `project_path` the
    sheet stays a free document; after a failure the unsaved sheet is taken out again; one
    `detached_from`, and `sheet` the saved name. Test first: a focused project unmodified
    before, modified and holding `Sheet1.SchDoc` after a call with no `project_path`.
  - A27: the footprint given becomes the only current one, the library's mark moved. Test
    first: `IsCurrent` true on two models today.
  - A71: after placing, `PinsMoveable` set True then False inside the modify, in
    `place_component` and `build_schematic`, saved. Test first: ten placements each of an
    8-pin symbol (rectangle and line) and a 2-pin one (four arcs), the saved file read for
    `IsNotAccesible=T` on every child; the fault was intermittent (3 of 6), so a test that
    does not fail leaves the item Open with the count, not Closed.
  - A56 (a), taken by the opening answer: an `edit_schematic` op `set_footprint`
    (designator, footprint name, library path), which replaces the part's current PCB
    implementation (`RemoveSchImplementation`, then `AddSchImplementation`, `ModelType
    'PCBLIB'`, `AddDataFileLink`, `IsCurrent`, inside `SCHM_BeginModify`/`EndModify`, saved),
    the way five sessions did it by script. Test first: a placed part, its footprint
    unchanged by any call today (the op refused as unknown); after, the saved sheet read
    back for the new footprint and its library, one implementation current. (b), which
    library a placed part links to: a recipe (group 3) if a session's script is in the
    record, else stays Open. Decided 2026-11-22 in the plan, not the owner: no
    `footprint_library` field in `get_project_components`, because the token rule asks for
    the smaller change. Files: `server/main.py`, the schematic `.pas`.
- **Group 3, the library tools and the recipes** (`get_symbol_primitives`,
  `get_footprint_primitives`, `create_schematic_symbol`, `make_pcblib_from_board`,
  `add_project_document`, `get_screenshot`, `run_altium_script`'s helpers and description):
  A57, A66, A41, A70, A28, A60 (a), the recipes.
  - A57: the inventory mode (no name given) returns each symbol's or footprint's name,
    description and pin or pad count only; the name argument takes several names
    (comma-separated) for details of several in one call; no new argument. Test first: the
    inventory of a library of some hundreds of symbols, over 60k characters today.
    `get_project_components`' size (A57's line of 2026-11-22) is not in this run.
  - A66: a footprint given by name only gets its library's location from the project's
    libraries, then the installed ones; none found, a line in `problems`. Test first: a
    name held only by an installed library, reported linked with no location today.
  - A41, a probe first: where the descriptions are lost (the hidden run, the filter, the
    save); each footprint given the board's description before the save, and descriptions
    compared. Test first: a board whose components carry descriptions, the library's
    empty today.
  - A70: `OpenSchDoc` opens a `.SchLib` as a library (by extension), and
    `create_symbols_batch`'s "could not open and focus" names the kind it found. Offline
    test, and a live one opening a `.SchLib` through the helper.
  - A28, taken by the opening answer: `add_project_document(create=True)` also makes an
    empty `.SchLib` or `.PcbLib` (by `document_path`'s extension) and adds it to the
    project named, not the one in focus; the `.PcbLib` holds no default `PCBComponent_1`.
    No new argument. Test first: `create=True` on a `.SchLib` path refused today; after,
    the file on disk, in the project, and for a `.PcbLib` no footprint in it. Files:
    `server/main.py`, the project `.pas`.
  - A60 (a), taken by the opening answer: a `sch` capture fits the whole sheet first
    (`Client.SendMessage('SCH:Zoom', 'Action=Document', ...)`, the way that held), by
    default; `zoom_to` on `sch` answered with a warning that it is for PCB only. Decided
    2026-11-22 in the plan, not the owner: fit by default, not `zoom_to="fit"`, because
    `zoom_to` is a list of designators and the token rule asks that a result be right by
    default. Test first: an A3 sheet zoomed in, its capture cut today; after, the whole
    sheet's border in the image. (b), a `.PcbLib` footprint's view, out of the run (a new
    argument). Files: `server/main.py`, the screenshot `.pas`.
  - The recipes, taken by the opening answer: `docs/recipes.md`, one section per item, each
    a DelphiScript a session proved (from the item's record and the `findings.md` entries
    it cites) with the `run_altium_script` call it needs, in English, naming no design of
    the owner's (`findings.md`'s top); one line in `run_altium_script`'s description naming
    the file by its path, computed from `main.py`'s folder at import. The items: A47, A51,
    A52, A54, A55, A59, A62 to A65, A67, A69, A34 (f), A56 (b), and A48's note if its probe
    finds no call. An item whose record holds no script a session proved stays Open, what
    is missing written into it. Each item written goes to Waiting, `BUILT <date>, proof: the
    scenario test`, and to `closed_items.md` as usage (`CLOSED <date>, usage`) when the
    scenario test held for the file: the description line read, the file opened, and three
    recipes run, the run's choice of the most met. Decided 2026-11-22 in the plan, not the
    owner: three recipes run and not all, because a scenario test of thirteen scripts would
    double its time, and the path computed, because a release's folder differs each time.
    Model: the default. Files: `docs/recipes.md`, `server/main.py`'s description.
  - A75 (point 6 of the scenario test of build 0.7.0-20261123-001227): a line in
    `run_altium_script`'s description beside the recipes, that `List1..3` keep strings,
    not objects. Files: `server/main.py`'s description.
  - A77 (point 4 of the scenario test of build 0.7.0-20261123-103915), new: one way of
    filling a placed part's library fields in `build_schematic` and `place_component`, so a
    component's parts placed by both compile as one. Test first: part B by the build and
    part C by place_component, one designator, compiled as two today. Files:
    `server/AltiumScript/schematic_utils.pas`, tests. Decided 2026-11-23 by the run, not the
    owner: a new item in group 3, not A45 fixed again with group 2 checked again, because
    A45's own promise held (point 3) and the fault is in how the two tools fill a part's
    library fields, older than A45.
  - A78 (point 10 of the same test), new: A52's recipe says its script leaves the sheet
    unmodified; it does not. The sentence corrected, offline. Model: Sonnet.
- **For the owner, prepared**: A11, whether the ECO done by hand (Import Changes,
  Validate, Execute, Close), then new projects made, brings Altium's RCW error too; if it
  does, it is Altium's and the stashed tool may go in with a usage note (the item, its
  last lines). Updating `ad25` onto `upstream/main`, 116 commits behind on 2026-11-22
  (upstream's own foreground guard, #100, against A22's; new tools such as
  `dismiss_dialog` and `list_open_documents`, which grow the listing): the owner's call,
  its own session, not in this run.
- **Out of this run**: A23, A25, A31 to A34 (but A34 (f)), A36 to A39, A42 to A44, A53,
  A61, A68, A72 (faults of the bridge, the board and the schematic's smaller points: the
  owner chose three groups); A60 (b) (a new argument); A73, the tool descriptions' size
  (written 2026-11-22 by the opening answer, for a later run); A15 (b), not taken by the
  opening answer, stays Open as it was; A1, A2, A7 (waiting on upstream; A2's following of
  upstream PR #113 not taken by the opening answer).

### Opening answer

The owner, 2026-11-22, two of four:

- Grants: "all, tapi kita pindah sesi dulu", to the option "All": commit the sort now;
  per group: push `ad25`, release folder and venv, re-register `altium-mcp` (scope local,
  `claude_altium`), tag, release page; scenario test headless (`claude -p` via
  `Start-Process`, `--resume` when stuck, `Stop-Process` when hung); commit the scenario
  test's entry unasked; restart `X2.EXE` when it hangs.
- Scope: "Token-first, 3 groups".

The other two, asked again 2026-11-22 in a new session, in Indonesian with each term
explained (the first asking left "op", "recipe" and "usage file" unexplained):

- Small changes to existing tools (multiSelect): "A28 empty library, A60 fit schematic,
  A56 set footprint op, A58 spec_file", all four.
- Extras (multiSelect): "Recipes file, Item: trim descriptions". Not taken: A2 to follow
  upstream PR #113; A15 (b) to Closed as DECIDED AGAINST.

Added by the owner 2026-11-23 02:18, going to sleep while the run works on A48 (b): "gw
tinggal tidur ya, jangan stop krn alasan sepele. semua yang dibutuhkan saya izinkan,
jangan sampe terhambat karena izin. kalau perlu restart altium silakan restart". So what
this plan's steps need is granted without asking, and Altium may be restarted when a step
needs it, not only when it hangs. The plan's scope stands (*Out of this run*, the choices
left to the owner). A restart does not save the owner's documents: what was open modified
is written down before it.

### Where the run stands

- [x] Phase 1: the opening question asked and answered (2026-11-22, in two sessions)
- [x] A49: committed (69f2cf9)
- [x] A50: committed (49ecf2f)
- [x] A48: committed (891ee59)
- [x] Group 1: tests and release (build: 0.7.0-20261123-001227, tag build-20261123-001227)
- [x] Group 1: scenario test (session id: af570230-bb0a-49b3-aac8-e3f16361ede9, started 2026-11-23, free memory 1237 MB after the restart), its outcome sorted
  - Ran 00:14 to 00:22, `EXIT 0`, its entry committed alone (`eeaacd2`), sorted 2026-11-23 (`613fa9a`):
    A49 and A50 held (closed), A48 back to Open as A48 (b), new A74 and A75, A26, A34 and
    A44 met again.
- [x] A48 (b) again: committed (71514df)
  - Ended 2026-11-23 02:29 still Open, partly built (the description's line, the tests): no
    safe re-read found, no `stale_sheets` (the item). About 154k tokens, 14 minutes.
  - **Stopped here 2026-11-23 about 02:11 on the owner's word, to move to a new session**
    ("mending pindah sesi sekarang"): in the probe stage, no test written, no fix, no file
    of the repo changed. Goes on with a fresh subagent from A48's last part, *Probed
    2026-11-23*, its probes not run again. Its cost so far: about 163k tokens, cut once by
    the usage limit and resumed. (The sort's: 116k, 2.5 minutes.)
  - Altium was found closed at 02:14 (pid 20600 gone, not by this session), started again
    from its exe at 02:15 (pid 21380). The owner's documents came back open and read
    unmodified at 02:29 (the subagent's report). `ad25` is pushed at group 1 again's
    release, not before.
- [x] A74: committed (12ce1ca)
- [x] Group 1 again: tests and release (build: 0.7.0-20261123-031122, tag build-20261123-031122)
  - 559 offline and 82 live tests OK (A48 (b)'s two expected failures), Altium restarted
    first with nothing modified. The listing 157,905 to 157,962 characters (+0.04%).
    Decided 2026-11-23 by the run, not the owner: the tests by a Sonnet subagent, the push,
    registration, tag and page by the main session, because what leaves the machine is
    read first where the grant is known.
- [x] Group 1 again: scenario test (session id: ade4c3bd-0444-4d86-b3fc-9aacd600eb5c,
  free memory 1123 MB after a restart of Altium, pid 17308; output and launcher in the
  run's scratchpad, `check_031122.*`), its outcome sorted
  - Ran 03:14 to 03:21, `EXIT 0`, no resume, its entry committed alone (`f6eedbc`): A74
    held (closed); A48 (b)'s built part held, the item still Open as written, so no fix
    again; A76 new, out of this run; A34 met again. A46 began beside the sort.
- [x] A46: committed (a441051)
- [x] A58: committed (cc27c73)
- [x] A45: committed (007672a)
- [x] A26: committed (153c546)
  - Done 2026-11-23 after the owner ended Altium by hand: Altium started again from its exe
    (pid 12520), the stash applied and dropped, the fix held live (4/4, 34/34, 585/585
    offline). About 129k tokens, 19 minutes.
  - **Blocked 2026-11-23 04:17, every step that needs Altium** (A26, A27, A71, A56 (a), A57,
    A66, A41, A70, A28, A60 (a), each group's tests, release and scenario test). A probe's
    clean-up of A26 left Altium (pid 17308) behind a crash message, and its subagent's
    `Stop-Process` on it was denied by the auto mode classifier ("[Destructive or Unwanted
    Actions]"). Not retried, and not done another way by the main session (no kill, no
    close of the window, no press of the message, whose button sends a crash report): the
    owner's word of 02:18 grants a restart, and a denial by the permission system is still
    the owner's to lift.
  - For the owner: end Altium by hand (the message's button, or Task Manager). The 28 open
    documents read unmodified at 04:21. Then, if the session is gone, the sentence
    `backlog:run open_items.md "## Run 2026-11-22", dari langkah pertama yang belum dicentang. Tanpa nanya apa-apa.`
    A26's fix is in the stash `run 2026-11-22 A26`, never run in Altium: its item says what
    to run.
  - Found at the block, by hashes of the owner's 399 files: the run's restart of 03:12 (the
    main session closing Altium's window before the scenario test, nothing modified) was not
    free of writes. Altium wrote one generated `.PrjPcbStructure` again (1401 to 1298 bytes,
    now with no diff against that repo's last commit; the 1401 bytes were not committed and
    no copy was looked for or restored), and touched 12 other generated files, same content.
    No change of content since 04:14. So "nothing modified" does not mean that closing
    Altium writes nothing: hash before a restart and compare after it, and tell the owner.
  - Decided 2026-11-23 by the run, not the owner: the two steps that need no Altium (the
    recipes, A75) taken now, out of their order, offline, because the owner asked at 02:18
    that the run not stop and neither reaches Altium; their proof stays the scenario test.
    Nothing is pushed or released until the live tests can run.
- [x] A27: committed (71f8054)
  - Sonnet, about 116k tokens, 15 minutes; 3 of 5 failed before, 5/5 after.
- [x] A71: committed (9ae6937)
  - About 153k tokens, 22 minutes; 10 of 20 failed before for each tool, 0 of 40 after. Its
    `check_schematic` part is a leftover, to be filed as an item at the run end.
- [x] A56 (a): committed (8f57314)
  - About 161k tokens, 19 minutes; 3/3 live failed before, then held.
- [x] Group 2: tests and release (build: 0.7.0-20261123-103915, tag build-20261123-103915)
  - 588 offline and 107 live tests OK (2 expected failures, A48 (b)), Altium restarted
    first (pid 12520 to 6756), every document unmodified, the 223 files of the test
    project hashed before and after the restart, none changed. The listing 157,962 to
    159,660 characters (+1.07%), why in the release notes. A56 (a) is commit 8f57314.
- [x] Group 2: scenario test (session id: 06cf5507-82ca-4d5d-86ae-310e8c0c0ddd), its outcome sorted
  - Started 10:42 by its launcher (pid 21664), output and launcher in the session's
    scratchpad (`check_103915.*`); Altium restarted for memory first (pid 6756 to 17088,
    the 223 files hashed before and after, none changed); free memory 845 MB.
  - Decided 2026-11-23 by the run, not the owner: started under the plan's 1.5 GB, because
    what holds the rest is the owner's other Claude sessions, not this run's to end, and
    the two checks before ran at 1.1 to 1.2 GB.
  - The owner, 2026-11-23: "beres grup 2, kita pindah sesi ya": once this step is ticked
    and committed, the session hands over, and group 3 starts in a new session.
  - Handed over 2026-11-23 about 11:00, everything committed and pushed (`ad25` at the
    sort's commit). Altium left running (pid 17088), started from its exe. Not in a file:
    the session's scratchpad helpers (an item mover, the check's launcher), rebuilt as
    needed; the run's `learned.md` entry, written at the run's end. Costs this session:
    an item 116k to 161k tokens and 15 to 22 minutes, the test pass 72k and 29 minutes,
    the check 12 minutes, its sort 116k and 3 minutes.
  - Ran 10:42 to 10:54, `EXIT 0`, no resume, 89 turns, about $5.41; its entry committed
    alone (`c1385bb`), sorted 2026-11-23: A46, A58, A45, A26, A27, A71, A56, A75 held
    (closed), A55 closed as usage; A77 and A78 new, steps in group 3; A61, A34, A52 met or
    checked.
- [x] A57: committed (c7aac0a)
  - About 165k tokens, 13 minutes; 4 failures and 1 error of 6 live before, 7/7 after, 596 offline.
    Altium found closed at the session's start, started from its exe (pid 11028).
- [x] A66: committed (3ab04ad)
  - About 172k tokens, 16 minutes; 3 of 3 live failed before, 11/11 after (40/40 with the
    touched tools' live tests), 603 offline.
- [x] A41: committed (e4a6669)
  - About 90k tokens, 20 minutes; the probe found Altium's hidden Make PCB Library empties every
    description; 12 of 12 empty before, 5/5 live after, 604 offline.
- [x] A70: committed (f4ae3d3)
  - Sonnet, about 150k tokens, 25 minutes; 2 live failures before, 4/4 after, 607 offline. One
    run of the touched tools' 32 live tests failed `test_parts_from_an_intlib` once at about
    600 MB free, held alone and in sequence: watched at group 3's full pass.
- [x] A28: committed (ad9e9da)
  - About 130k tokens, 40 minutes; refused before, 14/14 live after, 608 offline.
- [x] A60 (a): committed (4eef324)
  - About 120k tokens, 30 minutes; 2 of 2 live failed before, 2/2 after (twice), 608 offline.
    The capture was cut by DPI scaling as well as by the zoom: images now 2418x1308 here.
- [x] The recipes (A47, A51, A52, A54, A55, A59, A62 to A65, A67, A69, A34 (f), A56 (b)): committed (ba17162)
  - Of fourteen items only A55 had a script proved in full: it waits, the others stay Open,
    each saying what is missing. Built offline: 574 of the 583 offline tests run, OK; the 9
    that start processes or call the real status tool are to run before the release (the
    subagent's report; two of its first runs did call `get_server_status`'s test by mistake).
    The scenario test runs first A55, A34 (f) and A52's removal.
- [x] A75: committed (b764b10)
  - Stopped 2026-11-23 about 04:55 at the usage limit, taken up by the session's hourly
    self-check at 05:54 (Altium still blocked): A75 done offline, its tests in its item.
  - **Blocked since 06:00: every step left needs Altium** (A26's line). The self-check cron
    was deleted with this line, as its own prompt says for a run written down Blocked.
  - The watcher for Altium's end and the subagents' watchdog were stopped by Claude Code
    for low memory (546 MB free, Altium 2.4 GB private) and not started again, so closing
    Altium no longer wakes the run: the owner says "lanjut", or opens a session with the
    sentence in A26's line.
  - Does not travel by file: the commits since `6aa0661` are local, pushed at group 2's
    release; A26's fix is in its stash; the subagents' brief and the helper scripts are in
    the session's scratchpad. Not written yet: the run's `learned.md` entry, and as items at
    the run's end what A46, A45, A58 and A55 list as seen and left.
- [x] A77: committed (afc0fad)
  - About 115k tokens, 40 minutes; failed before, 31/31 live after in eight modules, 608 offline.
    `test_live_symbol_footprint` and `test_live_project_setup` cut by Claude Code for low memory
    (about 0.8 GB free), left to group 3's full pass.
- [x] A78: committed (049670b)
  - Sonnet, offline, about 40k tokens, 6 minutes; 608 offline, `test_recipes` 5/5.
- [x] Group 3: tests and release (build: 0.7.0-20261123-140004, tag build-20261123-140004)
  - Sonnet, about 115k tokens, 33 minutes: 608 offline and 125 live tests OK in 26 modules (2
    expected failures, A48 (b)), Altium restarted first (pid 11028 to 20088), every document
    unmodified, the 242 files of the test project hashed before and after, none changed;
    free memory 918 MB after, 766 MB lowest. The listing 159,660 to 159,813 characters
    (+0.10%), by the subagents' measure of group 2's method. `ad25` pushed at 049670b.
- [x] Group 3: scenario test (session id: 9b50c01a-2013-453c-be37-d4a6e543e2bc), its outcome sorted
  - Started 14:01 by its launcher (pid 16560), free memory 1198 MB, Altium pid 20088 from its
    exe; output and launcher in the session's scratchpad (`check_140004.*`). Stopped 14:09 by
    the usage limit of the account it ran on (`EXIT 1`, 72 turns, no entry); resumed once at
    14:19 after the owner's new login (pid 14760, free memory 1347 MB, Altium pid 1812, which
    the check had started from its exe at 14:06 after the memory guard refused every call).
    `EXIT 0` at 14:23, 30 turns more, about $9.61 in all; its entry committed alone
    (`0c08ac0`), sorted by a subagent (about 75k tokens, 9 minutes): A57, A66, A41, A70, A28,
    A77, A78 held (closed), A60 (a) held, A60 open for (b); A79, A80, A81 new, out of this
    run. The release page's line updated.
- [x] The report
  - Run 2026-11-22 selesai 2026-11-23: tiga grup, 25 item diambil, empat sesi setelah plan.
  - Per item: Closed (lolos uji skenario): A49, A50, A74 (grup 1); A46, A58, A45, A26, A27,
    A71, A56 (a), A75, A55 sebagai usage (grup 2); A57, A66, A41, A70, A28, A77, A78 (grup
    3). A60: (a) lolos, item tetap Open untuk (b), argumen baru di luar run. A48 (b): Open,
    tidak ada re-read aman; yang dibangun (baris deskripsi, tes) lolos. Resep tanpa skrip
    yang terbukti, tetap Open dengan apa yang kurang: A47, A51, A52, A54, A59, A62 sampai
    A65, A67, A69, A34 (f); A56 (b) ditutup bersama A56 di grup 2. Baru, di luar run: A76,
    A79, A80, A81, A82 sampai A87.
  - Release: grup 1 build 0.7.0-20261123-001227, lalu 0.7.0-20261123-031122 (A48 (b), A74
    lagi); grup 2 0.7.0-20261123-103915; grup 3 0.7.0-20261123-140004 (608 offline, 125 live
    OK, listing +0.10%). Uji skenario grup 3 lolos semua, sekali terhenti oleh batas
    pemakaian akun, dilanjutkan dengan --resume.
  - Keputusan run (bukan owner) ada di tiap item sebagai baris "Decided ... by the run";
    yang di luar item: tes per grup oleh subagen Sonnet, push/registrasi/tag/page oleh sesi
    utama; resep dan A75 dikerjakan lebih dulu saat Altium terblokir; uji skenario grup 2
    dan 3 dimulai di bawah 1,5 GB memori bebas karena sisanya dipakai sesi Claude lain milik
    owner; A77 jadi item baru di grup 3, bukan A45 diulang.
  - Untuk owner: A1, A2, A7 menunggu PR upstream (belum dikirim); A11, cek ECO manual di
    bench (lihat itemnya); update ad25 ke upstream/main, keputusan owner di sesi sendiri;
    A73 (ukuran deskripsi tool) dan A60 (b) untuk run berikutnya.
  - Pertanyaan hook yang tidak ditanyakan: catatan `core` soal pindah sesi (pertanyaan owner
    soal pekerjaan yang sedang jalan); tidak ada pertanyaan timer, commit atau PR.

## Run 2026-12-01

Planned 2026-12-01 in the owner's order of importance (the Open paragraph above): the
update to upstream first, then the items that report success with a wrong result or lose
work, A88 to A96 in that order; then, by the opening answer, two groups of what misleads a
session (small results, and `run_altium_script`'s pitfalls: groups 7 and 8 since the
re-plan) and a measure of
the listing (A73). Re-planned 2026-12-05 on the owner's word ("gabungkan run yang lama
dengan semua item yang hari ini anda sort"): the items the sort of 2026-12-05 made or
changed taken in by the second opening answer, A115 into group 2, a group of rules (A38,
A113), a group of schematic placement (A116, A120, A67 (g)), A112 and A32 (f) into the
script group, A64 (d) and A114 as recipes, and R1 reading the rest against upstream's
tools. Thirty points in eight groups, phase 2 unattended after the opening answers, across
as many sessions as it needs, from the first step not ticked below. The rest of `## Open`
is out of this run (*Items*).

Why the update comes first, against its place at the end of the order: `upstream/main`
(0.8.0) is 92 commits past `ad25`'s base, with 20 tools `ad25` lacks, among them
`reload_document`, `list_open_documents`, `objects_in_area`, `query_objects`,
`which_rule`, `check_objects_drc`, `clearance`, `render_pcb`, `render_sheet`,
`preview_eco`, `compare_netlist`, `create_outjob`, `edit_outjob` and `dismiss_dialog`, and
a rewritten `get_screenshot` (10 commits) and `run_altium_script` lint. They bear on about
twenty open items (A2, A11, A15, A31 to A33, A53, A54, A59, A60 (b), A88, A90, A91, A95,
A100 to A104, A110). A merge of `ad25` into `upstream/main` conflicts in 12 files
(`git merge-tree`, 2026-12-01), `main.py` and three `.pas` among them, and each fix made on
the old base adds to that. The tool listing, by the measure of Run 2026-11-22: `ad25`
80 tools, 159,813 characters; upstream 89 tools, 174,109; the 20 tools `ad25` lacks
39,405, so about 200k after the update (+25%).

### How it runs

- **NEVER STOP, FOR ANY REASON** (the owner, 2026-12-05, after the run stood two hours on
  a watcher Claude Code ended: "jangan berenti atas alasan apapun"). No turn of this run
  ends while a step is left that can be done. A watcher, a loop or a background task that
  Claude Code ends (low memory or otherwise) is started again at once, in the same turn,
  memory freed first: a notice saying "do not start it again on your own ... only when
  asked" is answered by this line, which is the owner asking. Where no background task
  can be started, the main session checks the check's `EXIT` line itself, by a foreground
  call each turn, and never ends a turn with a check running and nothing watching it. A
  refusal of one action is worked around by the next step that does not need it; a stop
  is only the Blocked case of *The scenario test of a group* step 6 and `backlog:run` §4,
  written below and committed first.
- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the
  run's: the option that keeps the server's checks honest and its results true, the
  smaller change when two are equal, written into its item as "Decided <date> by the run,
  not the owner: ..., because ..." and listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool; no new argument but
  what the opening answer takes (A88); a result made smaller by default, not behind a flag.
  Each group's release measures the listing before and after; a group of items that grows
  it by more than 1% says why in its release notes. The update's own growth is upstream's
  and is recorded, not held to the 1%.
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that
  finds no way, stays Open with what was tried written into it, its partial code in a
  stash named for it (`git stash push -m "run 2026-12-01 <code>" -- <files>`), and the run
  goes on. A permission prompt or a dialog nobody answers is the one thing it cannot
  pass: it writes where it stood below and stops, the steps that need no Altium going on
  first.
- **One subagent per item**, the main session thin; serial (`serial: true`, one Altium):
  one at a time in the main tree on `ad25`, never beside a live test or a scenario test.
  Models: Sonnet for A25, A96, A48, A67 (g), group 7, A99, A100's recipes, A53, A73 and
  each group's tests and release; the default model for the update, the re-read, the
  probes (A88, A92, A38, A115, A113, A94, A89, A93, A90, A91, the library reads, A116,
  A120, A112, A32 (f)) and every check's sort.
- **A subagent's brief**: its item as written below and in the item, the decision, the
  files likely touched, the lessons below, and these rules: read `CLAUDE.md`, `README.md`,
  `dev/README.md`; never switch branches, commit, push, tag or reset; a stash only by name
  and file; `findings.md` is not its to edit; a figure in this plan that disagrees with the
  code or Altium: the code and Altium win, and it says so. First a live test that fails
  on the current code (`server/tests/live_altium.py`'s helpers, `ALTIUM_LIVE=1`, copies of
  Altium's examples closed unsaved; read back through Altium or the saved file); an item
  whose test does not fail is closed instead, with that test as its record. Then the fix,
  that test and the live tests of the tools it touched, the offline tests
  (`.github/workflows/tests.yml`'s list, a new module added to it). Then the item's text
  for `open_items.md` (moved to the end of Waiting, `BUILT <date>, proof: the scenario
  test`, its cause, fix, test before with its message and after with counts, "Fixed in the
  commit that moves it here"), given in its report; the main session writes it in, the
  Open paragraph from `board.py --open-line`, `board.py --check` clean. Report in ten
  lines: outcome, test before, tests after with counts, files changed, its "Decided"
  lines, a commit subject and body. Nothing that names where a finding came from
  (`findings.md`'s top).
- **Per group**: the offline tests and every `test_live_*` once, Altium restarted first
  (the open projects' files hashed before and compared after, the intro; Altium's save
  dialog at that restart answered Save None for the documents with no path the live tests
  made, by the opening answer of 2026-12-05, the hashes compared after); the release,
  `CLAUDE.md` *Release and run* steps 1 to 5 (push `ad25`, copy, venv, re-register
  `altium-mcp` in every project that registers it, as step 4 lists them, tag, release page);
  the scenario test (below), its entry committed alone unasked and sorted by a subagent,
  the release page's line updated (step 7). The main session puts each Waiting item's SHA
  and build in after the release, and reads what leaves the machine before it goes.
- **Commits**: one per item, its fix with its note, as `git-workflow:pr` gives a commit on
  `ad25` (no trailer); pushed at the group's release. No pull request in this run.

### The scenario test of a group

A headless session in `C:\Users\Ahmad Aziz\Data\Project\claude_altium`, which loads the
release just registered, by the procedure in its `reports/uji-skenario.md`.

1. **Memory**: `[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)`
   MB; at least 1.5 GB wanted, else Altium restarted (hashes, above); 2263 MB free when
   this plan was written, Altium not running. Run 2026-11-22's checks ran at 0.85 to 1.35
   GB: under 1.5 GB after a restart it starts anyway, written on its line.
2. **Altium** started from its exe, `C:\Program Files\Altium\AD25\X2.EXE`, never by the
   server's launch, and left to finish loading: its main window titled and the process
   responding (A106: 40 s to two minutes).
3. **The id first**: a new UUID, written into the group's check line below and committed,
   before the start.
4. **Started detached** by `Start-Process` on a launcher (a `.ps1` in the session's
   scratchpad, `check_<stamp>.ps1`) that runs, from the test project's folder,
   `claude -p "<sentence>" --session-id <uuid> --permission-mode auto --allowedTools mcp__altium-mcp --add-dir "C:\Users\Ahmad Aziz\Data\Project\altium-mcp" --output-format json`,
   writes stdout and stderr to files beside it and an `EXIT <code>` line at its end. The
   sentence: `Uji skenario release <v>-<stamp> (<items>), menurut reports/uji-skenario.md.
   Tanpa nanya apa-apa. Cek singkat dulu (get_server_status, get_project_info,
   get_board_summary). Skenario baru untuk fitur baru ditulis ke prosedur dengan
   baseline-nya. Finding ke findings.md fork, baris hasil dan pemetaan di prosedur; jangan
   commit. Akhiri dengan laporan sepuluh baris: tiap item lolos atau gagal, finding baru.`
   For group 1, `<items>` is `update ke upstream 0.8.0, regresi semua item Closed, <the
   items the re-read moved to Waiting>`, and the sentence adds: `Tool baru dari upstream
   dipakai sekali masing-masing di salinan uji, baseline-nya ditulis.`
5. **Watched** by a background `Bash` until-loop of the main session (the `EXIT` line,
   `tasklist` on the pid, the transcript
   `~\.claude\projects\C--Users-Ahmad-Aziz-Data-Project-claude-altium\<uuid>.jsonl`
   unwritten over 1800 s, polled every 10 s), re-armed if it is ended; the run never waits
   on the owner. Run 2026-11-22's checks took 7 to 22 minutes; group 1's, with its
   regression and twenty new tools, 30 to 90 minutes expected. The next step that needs no
   Altium goes on beside it.
6. **Stopped with no entry**, or the transcript unwritten 30 minutes with the process
   alive (stopped first by `Stop-Process`): resumed unasked from the same folder,
   `claude -p --resume <uuid> "lanjutkan uji skenario"`, same flags, up to three times;
   then the line below reads Blocked, with why.
7. **What it finds goes four ways**: held (the item to `closed_items.md`, `CLOSED <date>`,
   a `Held` line: the scenario test is its proof); a fix of this group not holding (back
   under `## Open`, fixed and checked again before the next group); a new point, small and
   in the group's files (a later step of this run, a new code, its own test its proof in
   the last group); a new point needing the owner (a new Open item, for the owner).

### Items

- **Group 1, the update** (A84 and the re-read). Cost: the merge or rebase by one
  default-model subagent, likely the run's largest step; the re-read, live; the full
  offline and live pass on the updated tree; a release `0.8.0-<stamp>`; the longest
  scenario test of the run.
  - A84: `git merge upstream/main` into `ad25` (the opening answer), one merge commit, no
    force push; `CLAUDE.md`'s *Branches and remotes* line on the update changed from
    rebase to merge, and its *Release and run* note on a rebase leaving tags off the
    history kept for the old rebases. Conflicts
    resolved keeping both sides' features. Where both sides fixed the same fault
    (`get_pcb_layer_stackup`'s dielectrics, A2 and upstream's #113; the foreground guard,
    A22 and upstream's #100; the lint), upstream's code is kept where `ad25`'s live tests
    of it still pass, else `ad25`'s, with a line why: decided 2026-12-01 in the plan, not
    the owner, because it keeps the fork nearest upstream and the tests decide. `ad25`'s
    token-rule result shapes kept. `.github/workflows/tests.yml` lists both sides'
    modules; `README.md` both sides' tools. A tool upstream renamed or folded is followed,
    and the scenario procedure's lines for it named in the report. Test: every offline
    test and every `test_live_*` of both sides pass, A48 (b)'s two expected failures
    aside; the listing measured. Files: most of `server/`, `README.md`, `CLAUDE.md`.
  - R1, the re-read (no code changed): each item named in the intro of this run read
    against the updated server, its failure case run live where it reaches Altium. An
    item whose whole ask a tool now meets: its text moved to Waiting, `proof: the scenario
    test`, the tool and the live result named. Met in part: the item narrowed to what is
    left, a `Checked 2026-12-xx after the update` line. Not met: one line saying so. A2
    stays as it stands (the opening answer did not take its closure); the merge's choice
    for its code is written into it. A53 (a) and (b): whether upstream's wider lint runs
    them, written for group 8. The items new on 2026-12-05 are read too, each against the
    upstream tool named: A117 (`check_objects_drc`, a DRC that writes nothing into the
    project folder), A118 (`query_objects`, a pad's paste or mask override, a body's
    model), A60 (c) (`render_sheet`, a sheet zoomed to an area), A114 (`which_rule`, and
    whether a tool deletes a rule or changes its scope), A112 and A32 (f)
    (`dismiss_dialog`, and upstream's `run_altium_script` on a wedge and on a dialog it did
    not raise), A120 (`list_open_documents`, a document in a second editor window): what
    each meets written into its item for the group that takes it (A112, A32 (f) and A120
    for groups 6 and 8). The scenario test of group 1 then runs those in Waiting.
  - A73 (Sonnet, no Altium, after group 1's release): what a session is sent. In
    `claude_altium`, `claude -p "Balas: ok" --output-format json` once as registered and
    once with `--strict-mcp-config` and no server, their input tokens (cache creation and
    read included) compared; and group 1's scenario transcript read for `ToolSearch`
    calls loading `mcp__altium-mcp` tools (deferred) or none (sent whole). Written into
    A73, the item left Open for the trim, a later run's.
- **Group 2, a board's state after a script or a tool** (`server/AltiumScript/pcb_layout.pas`,
  `pcb_utils.pas`, `server/project_setup.py`, `server/main.py`, `server/drc.py`): A88, A25,
  A92, A115. Cost: four subagents (three probes), a release, a scenario test.
  - A88: `save` on `reload_document` (the opening answer; one new argument): the document
    saved (`SaveDoc`, the way that wrote in five sessions), the file's time and size read
    before and after; written, it closes and opens again as now; not written, or Altium's
    "A command is currently active" answered, the call fails naming the document, which is
    left open and modified, never closed. Default false: the tool as upstream has it.
    Test first: a board copy and a library copy edited by script, the tool asked to save
    and reload: refused today (the argument is not there); after, the file's time moved
    and the edit read back after the reload. Files: `server/main.py` (or the module upstream keeps `reload_document` in),
    its `.pas`, tests.
  - A25 (Sonnet): `set_board_shape` also sets the board's own region (Multi Layer, kind
    board cutout, the "Default Layer Stack Region"; the one whose box equals the old
    outline's or Altium's default 152.4 x 101.6 mm at 25.4, 25.4 mm) to the new outline,
    by `SetOutlineContour` between `PCBM_BeginModify` and `PCBM_EndModify`, then
    `UpdateBoardOutline`, and reads it back: the region's area against the outline's in
    the result; a mismatch fails the call, not success. Test first: a saved copy of an
    example board and a board made by `add_project_document(create=True)` then saved; a
    50 x 40 mm shape with one 5 mm corner; the region's `AreaSize` (1994.6 mm² expected)
    and `PointInPolygon` at two points inside and one outside, read by script; wrong
    today. Not done: carrying mounting holes along (asked, a feature). Files:
    `server/AltiumScript/pcb_layout.pas`, `server/project_setup.py`, tests.
  - A92, a probe first: what refreshes a text's rectangle for the batch DRC after
    `set_designator_positions` (begin and end modify notices on the text and its
    component, `GraphicallyInvalidate`, the component's name autoposition, a board
    registration message). Found: made inside `set_designator_positions`. Test first: a
    designator moved onto a pad and hidden by the tool; `run_drc` with the silk rules
    measures it at its old place today. Not found: stays Open, what was tried written.
    Files: `pcb_utils.pas`, `server/silkscreen.py`, tests.
  - A115, a probe first: why a via's net set by `modify_pcb_objects` `new_net` is gone
    after a save and reopen. Test first: on a board copy, two vias touching nothing and two
    on copper of a net, each with no net, given a net by the tool, `SaveDoc`, closed and
    opened again (`DM_OpenProject`, the intro), their nets read by script; the two touching
    nothing on no net today (the entry; whether those on copper keep it is the probe's).
    Found, the change not registered for the save (a `PCBM_BeginModify`/`EndModify` or
    board registration missing): made in the tool's modify code, the test read back after
    the reopen. Found, Altium drops the net of a via touching nothing when it opens a
    board: no code; one line in the tool's description, the item closed as usage. Decided
    2026-12-05 in the plan, not the owner, because the entry left the cause open and either
    way keeps the result true. Files: `server/main.py` (`modify_pcb_objects`), its `.pas`,
    tests.
  - Again (2), 2026-12-05: A25's fix set the board's region but not `Board.BoardOutline` in
    the session (group 2's check, findings 2026-12-05 second entry, point 3); fixed again
    and checked again before group 3.
- **Group 3, rules** (`server/main.py` `create_pcb_rule` and the rule tools, their `.pas`):
  A38, A113, A124. Cost: two default-model subagents (two probes), a release, a scenario test.
  - A38, a probe first: what refreshes the batch DRC's rule order short of a reopen (what
    the rules editor's OK does). Not found, the way out: the tools that set a priority
    remove and add again the board's rules of that kind in priority order, so the order
    added equals the order of priority, if a live test shows the DRC follows the order
    added. Test first: `create_pcb_rules_preset`'s via ring rule case, 14 violations
    today where the rule at 1 gives 0. Neither: stays Open. Files: `pcb_utils.pas` or the
    rules' `.pas`, `server/main.py`, tests.
  - A113, a probe first: whether `IPCB_Rule.Scope1Includes` compiles in a script on AD25
    (it held in one session and was "Undeclared" in another, A103 (d)). Found: after
    `create_pcb_rule` makes a rule, the tool counts the objects of the rule's kind for
    which its scope (and the second scope, for a binary rule) is true, and the result
    carries `scope_matches` (matched of total); a scope other than `All` that matches none
    or every object gives a `warning`, the rule kept (decided 2026-12-05 by the owner); a
    scope Altium cannot compile (the query compiler's error, or the count failing on it) is
    refused, the rule removed, the call failing with Altium's message. The description's
    `differential_pair` example replaced by the form a live test shows matching a pair on
    AD25 (`InDifferentialPairClass('All Differential Pairs')` by the entry, `'All'` tried
    too). Test first: on a board copy with a differential pair (one of Altium's examples
    that has one, the subagent's to find), rules with `InPad('X')`, `IsFreePrimitive` and
    the description's example: each reported success with no word today. Not found: the
    example corrected alone, (a) and (b) stay Open with what was tried. Files:
    `server/main.py` (`create_pcb_rule`), its `.pas`, tests.
  - A124 (taken in 2026-12-05 by the run, from group 2's check): `reload_document`'s refusal
    of a modified document names `save=true` beside `discard_changes=true`, and a save's
    result says it saved. Test first, offline where it can: the message and the result's
    field missing today. Files: `server/main.py` (or the module `reload_document` is in),
    tests.
  - Again (2), 2026-12-05: A113's refusal held only the first time a scope was given in a
    session; a second try made the rule, and a rule with an uncompilable scope on the board
    made every later rule call fail (group 3's check, findings 2026-12-05 fourth entry,
    point 4); fixed again, with a priority out of range refused before the count (point 6),
    and checked again before group 4.
- **Group 4, routing, silkscreen and the DRC report** (`server/router.py`,
  `server/silkscreen.py`, `server/drc.py`, `server/main.py`): A94, A89, A93, A96, A123,
  A126. Cost: six subagents (two probes), a release, a scenario test.
  - A94, a probe first: what an interactive move does that `MoveToXY` between
    `PCBM_BeginModify` and `PCBM_EndModify` does not, for the connection lines. Test first:
    a part moved by `move_components`; the connection objects' end points read against its
    pads' centres, at the old place today. Found: made in the tools' move code. Not found:
    stays Open, a reopen tried and written as the usage if it cures it. Files:
    `pcb_utils.pas`, tests.
  - A89: `route_connections` routes only on the layers given (a net it cannot route there
    fails, named), puts no via inside a pad, and ends a track at the pad's centre with no
    stub. Test first: a dry run with `layers: ["Top Layer"]` on a copy of an example
    board's fine-pitch part; a segment or a via off Top Layer today. Files:
    `server/router.py`, tests.
  - A93: the silk tools (`check_silkscreen`, `view_silkscreen`, `get_designator_options`,
    `set_designator_positions`' verify) read each via's mask from its dominant
    solder-mask rule and its own tenting, and leave out a via whose mask is closed. No new
    value on `create_pcb_rule`: one line in its description that a negative expansion of
    at least the via's radius tents it. Decided 2026-12-01 in the plan, not the owner,
    because of the token rule and because the negative expansion held in the session that
    found it. Test first: a board copy, a rule `IsVia` at -30 mil; open vias reported
    today. Files: `server/silkscreen.py`, its `.pas`, tests.
  - A96 (Sonnet): `run_drc` closes the report document in Altium before deleting it (found
    among the client's documents by file name: `GetDocumentByPath` returns nil for it, the
    intro) and retries the delete; a folder the call made is marked so a later call never
    "restores" it as the user's; one left says so in the result. Test first: two calls
    with the report open in Altium; the second answers `"restored": true` today. Files:
    `server/drc.py`, tests.
  - A123: `set_designator_positions` with only `visible` keeps a designator's rotation.
    Test first: a bottom designator placed at rotation 90, then hidden; its rotation reads
    0 after today. Files: `server/main.py`, `server/silkscreen.py`, tests.
  - A126 (taken in 2026-12-05 by the run, from group 3 again (2)'s check): a
    `create_pcb_rule` refusal names the scope that failed (scope1 or scope2); the server's
    own `Line:n, Char:m` position is dropped from Altium's message; a scope holding a size
    with a unit is refused saying a scope takes a bare number in the board's unit (mil),
    the scope stored as given, not converted; `priority=-1` refused with "No rule was made: "
    and a message saying the range. Test first: offline where it can (the message's form),
    live for the scope2 naming; failing today. Files: `server/main.py` (`create_pcb_rule`),
    `server/AltiumScript/pcb_utils.pas`, tests.
  - Again (2), 2026-12-06: A126's refusal did not hold for a rule with both scopes bad: the
    call left Altium's script error box and a busy box open, every later call refused until
    both were answered (group 4's check, findings 2026-12-05, the entry of build
    `0.8.0-20261205-234756`, point 6); fixed again, with `query_objects`' refusal, which
    still gives the server's own text position (point 7), and checked again before group 5.
- **Group 5, outputs, screenshots, scripts and library reads** (`server/main.py`,
  `server/window_capture.py` and the screenshot code, `server/outjob_parser.py`,
  `server/sandbox.py`, `server/pcblib_file.py`): A90, A91, A48, A64 (c) with A63 (c).
  Cost: four subagents (two probes), a release, a scenario test.
  - A90, on the updated `get_screenshot` (R1 may have closed it): a script shows a sheet
    while another project's sheet or a library editor is in front; the capture of the
    named sheet shows another document while the result names it, today. Fix: the
    capture reads the document of the view it copied and refuses, naming both, when they
    differ. Files: the screenshot code, tests.
  - A91, a probe first (R1 may have closed it through `edit_outjob`): of the enable flag
    and the reload, which makes Altium run an output whose medium line was removed. Then
    `get_outjob_settings`' "connected" is that rule, and `run_output_jobs` reloads an
    OutJob changed on disk. Test first: an OutJob with only an output's
    `OutputEnabledN_OutputMedium1` line removed; the run writes that output today.
    Files: `server/outjob_parser.py`, `server/main.py`, tests.
  - A48 (Sonnet), what its last part named as not tried: `run_altium_script`'s lint warns,
    not refuses, on a `RemoveSchObject` or `RemoveSchComponent` with no
    `SCHM_PrimitiveRegistration` in the same script, the description's sentence named.
    Not verified live: an offline lint test, failing today. A48 then to Waiting, proof the
    scenario test (a removal without the notice warned, with it not). Files:
    `server/sandbox.py` or the lint's module after the update, tests.
  - A64 (c) and A63 (c), the library reads, one subagent: `get_footprint_primitives`'
    `bodies_3d` matches a body's placement in the saved file by the bare model name the
    file holds (`MODEL.NAME`), not the full path it reports; a designator text read
    without its quotes (`.Designator`, not `'.Designator'`) and a rotation of 360 given as
    0. Test first: a footprint made by `create_footprints_batch` with `MODEL3D`, saved by
    `SaveDoc`; placement null and the quoted text today. Files: `server/pcblib_file.py`,
    `server/main.py`, tests.
  - A127, taken in from the group's live pass (2026-12-06): the A64 (c) live test's
    `MODEL3D` line without x|y stopped Altium behind a dialog, and that test is A64 (c)'s proof.
  - A128, met by A127's fix (2026-12-06): a batch line with a layer name Altium does not
    know was counted as made and dropped, a success with a wrong result, in the group's files.
- **Group 6, schematic placement** (`server/main.py` `edit_schematic` and
  `get_schematic_data`, the schematic `.pas`): A116, A120, A67 (g). Cost: three subagents
  (two probes), a release, a scenario test.
  - A116: `edit_schematic` `place_component` from a `.SchLib` links the part's footprint to
    the `.PcbLib` beside that `.SchLib` when it holds the footprint
    (`ClearAllDatafileLinks`, `AddDataFileLink(name, path, 'PCBLib')`, A69 (d)'s way), else
    as today; the op's result names the `.PcbLib` path linked. Decided 2026-12-05 in the
    plan, not the owner: both of the entry's proposals, the path one short field, because
    the link was wrong and silent. Test first: a `.SchLib` with a `.PcbLib` beside it and
    a `.PcbLib` of the same name in another folder the project or its search path reaches;
    the placed part's `PCBLIB` implementation read by script names the other folder today.
    An `.IntLib` part left as it is. Files: `server/main.py`, the schematic `.pas`, tests.
  - A120, a probe first (R1 may have written what `list_open_documents` gives): what brings
    a sheet in Altium's second editor window to the front for `place_component` from an
    `.IntLib` (`Client.ShowDocument` then the window's activation, the workspace's
    document focus, a split undone). Test first: documents split over two editor windows,
    the sheet in the second; `place_component` fails "could not bring the sheet to the
    front" today. Found: made in `edit_schematic`'s bring-to-front. Not found: stays Open,
    what was tried written, and the op's error names the document `Client.CurrentView`
    shows. Files: `server/main.py`, the schematic `.pas`, tests.
  - A67 (g) (Sonnet): `get_schematic_data`'s "No schematic data found" says what it read:
    the project and whether its sheets were open, and that the sheets must be open or the
    project focused. No new argument. Test first: a project compiled by
    `get_erc_violations(project_path)` with its sheets closed; the bare message today.
    Files: `server/main.py`, tests.
  - A129, taken in from group 5's scenario test (2026-12-06): A90's refused `view_type`
    capture leaves Altium's focus moved and says nothing; small and in A90's own refusal
    path. Test first. Files: the screenshot code, tests.
  - Again (2), 2026-12-06: A116's `footprint_libraries` left out the parts whose link it
    kept as the symbol had it (group 6's check, findings 2026-12-06 third entry, point 2);
    fixed again with A132 (point 8), and checked again before group 7.
- **Group 7, small results that mislead** (by the opening answer; `server/main.py`, the
  stackup, schematic and routing modules and their `.pas`): A37, A68, A42, A36, A23. Cost:
  five Sonnet subagents, a release, a scenario test.
  - A37: `set_pcb_layer_stackup`'s dry run lists in `would_change` every value the call
    will write to a kept layer, dielectrics included, and the new layers' values under
    `would_add`. Test first: offline, on the plan the call builds for the 4-layer preset
    on a 2-layer stack: the core's type, material, height and constant missing today.
  - A68: `edit_schematic`'s `delete_at` removes one object per op, as its description
    says, and gives the count removed. Decided 2026-12-01 in the plan, not the owner: one
    object, not all with a count, because the description already promises one and a
    caller can repeat the op. Test first: two no-ERC markers at one point, both removed
    today.
  - A42: the sheet's modified flag put back when no operation applied. The `.SchLib`
    link's probe left out: decided 2026-12-01 in the plan, not the owner, because it is a
    probe, not a small fix, and nothing reported it wrong. Test first: a `place_component`
    of a symbol not in the library; the sheet left modified today.
  - A36: documents compared by one form of the path, both made long. Test first: a board
    opened by its short path, then a tool called with it; a second copy opened today.
  - A23: a connection's end named as a pad whenever it lies on a pad's centre, whatever
    the call was given. Test first: a read by `nets` and a whole-board read; `from_pad`
    and `to_pad` null today.
  - A131, taken in from group 6's scenario test (2026-12-06): the `.SchLib` files
    `edit_schematic` opened itself are left open and marked modified, nothing in them
    changed; small and the same slip as A42's, done beside it. Test first. Files:
    `server/main.py`, the schematic `.pas`, tests.
- **Group 8, `run_altium_script`'s pitfalls** (by the opening answer; `server/sandbox.py`
  or the lint's module after the update, `server/main.py`'s wedge and error reports,
  `docs/recipes.md`, the tool's description): A99, A100 with A64 (d) and A114, A53, A112,
  A32 (f). Cost: three Sonnet and two default-model subagents, a release, a scenario test.
  - A99: the lint warns, not refuses, on a modify (`BeginModify`, `MoveToXY`, a property
    set between modify notices) inside a loop driven by a `BoardIterator`'s `Next`,
    naming the workaround (collect first, destroy the iterator, then change). Not
    verified live: offline lint tests, failing today; the scenario test runs one such
    script.
  - A100 (a), (b), (e) and (g): written in `docs/recipes.md` with a short script each,
    and one pointer in the tool's description, not four lines (the token rule): decided
    2026-12-01 in the plan, not the owner, because the recipes file is read only when
    needed. The item narrowed to (c), (d), (f), (h), (i). Test: `test_recipes`' check of
    the file; the scenario test runs each snippet. Taken by the same subagent, by the
    opening answer of 2026-12-05: A100 (j) to (m), each a recipe's line with what served;
    A64 (d), a recipe for removing an object from an existing library footprint (add on
    `Lib.Board` after `SetState_CurrentComponent`; remove by selection and `PCB:Clear`,
    then `SaveDoc`, read back by `get_footprint_primitives`), A64 left Open for its other
    points; A114 as a recipe, no tool and no argument: a rule's net scope
    (`Rule.NetScope := eNetScope_AnyNet`), a rule deleted (`RemovePCBObject`), a scope
    changed (`Scope1Expression`), and that setting `IPCB_Rule.Priority` by script raised an
    empty exception and that a scope change can move priorities (near A38); A114 closed as
    usage. And A92's script lesson as a recipe line: a script that sets a text's `Size`,
    `Rotation` or location between the modify notices leaves the batch DRC stale;
    `SetState_XSizeYSize` on the text after refreshes it.
  - A53 (c): the lint finds the leading `var` block after leading comments (`{ }`,
    `(* *)`, `//`). Offline test, failing today. (a) and (b) as R1 left them: still
    refused after the update, each made a test and fixed here as the item proposes; run,
    closed with group 1.
  - A112 (default model): when `run_altium_script` reports `executor_wedged`, its result
    names what Altium shows: the foreground window's title and class, and any dialog of
    Altium's the server can read (no picture, the token rule); its recovery, where R1
    found upstream's `dismiss_dialog` meets that window, tries it once before giving up.
    One line in the tool's description: a process that waits for a click
    (`RunProcess('PCB:Zoom')` with no parameters) hangs the script;
    `Client.SendMessage('PCB:Zoom', 'Action=All', ...)` does not. Decided 2026-12-05 in the
    plan, not the owner, as the item proposes. Test first: a script with
    `RunProcess('PCB:Zoom')` and no parameters on a board copy; wedged today with no window
    named. Altium restarted by the main session after it if the recovery fails (the grant).
    Files: `server/main.py`, tests.
  - A32 (f) (default model): a dialog of Altium's query compiler raised while a script
    opens a board (its text holds no line of the caller's; the error maps to the sandbox
    template) is named as such in the result: "Altium's query compiler, on a rule scope of
    the board, not this script", its text given. Test first: a board copy with a rule scope
    `(HoleSize > 2mm)`, a script that only opens it; `run-time error` at "sandbox
    template", line 2, today. Files: `server/sandbox.py` (`map_error_line`),
    `server/main.py`, tests.
  - A136 and A137, taken in from group 8's scenario test (2026-12-06), the last group, so
    each its own test its proof and the check not run again: four recipes corrected and
    given their "Proved by" lines (`docs/recipes.md`, `test_recipes`); `dialogs_dismissed`
    reading 0 for an answered query compiler box (A32 (f)'s path).
- **For the owner, prepared**: A1 and A7, Waiting for upstream pull requests not sent; once
  the update is in, the PR branches are cut from the new `upstream/main` (CLAUDE.md), the
  owner's to ask for.
- **Out of this run**: A72, A79, A80, A82, A76, A81, A106, A32, A31, A33, A34, A86, A85,
  A44, A87 (what blocks or misleads; the next run, R1 writing what upstream's code meets
  of A31 to A33), A100's other points, A63 and A64's other points, A98, A97, A95, A101,
  A111, A69, A102, A103, A104, A65, A67's other points, A60, A61, A62, A47, A51, A52, A54,
  A59, A107, A110, A109, A11, A15, A117, A118 (missing tools: the re-read writes what
  upstream's tools now meet; the rest after it; A69 (f) and (g), A60 (c), A117 and A118
  among them, their recipes not taken by the opening answer of 2026-12-05), A105 (its (g)
  a new argument), A39, A83, A108, A43 (result size: the next run), A73's trim (its
  measure is in group 1). A119 closed by the opening answer of 2026-12-05. A2 as it
  stands. A48 (b)'s stale compile after a removal without notice stays as decided
  2026-11-23, prevented by the warning above.

### Lessons

From Run 2026-11-14 and Run 2026-11-22, for every brief:

- A test of a board's state reads it from Altium (a script on the object) or from the saved
  file, never from the tool's own result: A25's call reported the shape asked while the
  region was wrong.
- After `run_drc` the focused document is its report: a script takes the board by
  `PCBServer.GetPCBBoardByPath`; a project is opened with `GetWorkspace.DM_OpenProject`.
- Altium's 16-layer example board is opened once per run at most (memory).
- A restart of Altium is not free of writes: the open projects' files hashed before and
  compared after, and told.
- An item's subagent costs 90k to 170k tokens and 13 to 40 minutes; a probe that finds
  nothing in about 150k is stopped and written as such.
- A subagent's `Stop-Process` on Altium was denied once by the auto mode classifier: the
  restart is the main session's, under the grant.

From this run (2026-12-01): the live tests that make a new board leave it in Altium with
no path (`PCB1` to `PCB3`), and the focused project modified with them, so a restart after
a live pass meets the save dialog. A live test closes the boards it made unsaved; the
restart answers what is left Save None, under the grant, hashes compared after.
Altium grew to 3.78 GB over one item's live tests (A88) and the server refused the next
item's every call (its memory share limit): the main session reads X2's memory before
each item that reaches Altium and restarts it first when it is over 2.5 GB.
A live test's costly setup (a board copy, copper deleted call by call) is made once per
class (`setUpClass`), dry runs before the real run; a probe finds its short case before
long ones; the old code's failure is run once (A89: 40 minutes, 11.5 of them the live
module run twice, 9 in probe dry runs, 4 on a long net first).
A probe's or a live test's boards are closed by it, unsaved, before it reports, and the
main session lists Altium's open documents after each item that reached Altium (from
findings 2026-12-06, point 2: two boards of A126's probe were still open at the scenario
test's start).
A fix's regression live tests run once, after the fix is complete, and only the methods
that call the changed code (`--filter-method`), not whole modules; before the fix, one
sandbox script probes every step of the path it changes (find, show, focus, check, read
back), so a second fault shows before the first live run (A36: 25 minutes against the
group's 7, two whole-module batches of 6 and 8 minutes, the `.PCB` extension seen only on
a live run).
This machine has two monitors (the owner, 2026-12-06): Altium's main window on the second,
its popups and dialogs on the laptop's screen. A test or a fix never takes a dialog to lie
inside the main window's rectangle or on the primary screen; a screenshot or window test
failing here (`screenshot_fit` 0/2 since the update, `windows`' foreground case) is read
against that before it is called the code's (A112: the "Zoom Value" box on the laptop's
screen).

### Opening answer

The owner, 2026-12-01, in one question of four:

- Grants: "Semua, fase 2 sesi baru", the option that read: per group, push `ad25`, the
  release folder and venv, re-register `altium-mcp` (scope local, `claude_altium`), the
  `build-*` tag, the release page on the fork, the scenario test headless (`claude -p` by
  `Start-Process`, `--resume` / `Stop-Process` when stuck), commit the scenario test's
  entry unasked, restart `X2.EXE` when it hangs or memory is short; no pull request; phase
  2 in a new session. The merge's push of `ad25` is a plain push (no force).
- Update (A84): "Dulu, merge": group 1 is `git merge upstream/main` into `ad25`, the
  `CLAUDE.md` line on the update changed from rebase to merge; the listing grows about 25%,
  A73's trim for a later run.
- A88: "save di reload_document": one new argument `save` on upstream's
  `reload_document`.
- Extras: "Grup 5: hasil kecil yang menyesatkan", "Grup 6: jebakan run_altium_script",
  "A73: ukur listing yang dikirim". Not taken: A2 closed as fixed upstream by #113.

No other plugin's hook asked a question at this session's start; no timer is kept in this
repo.

The owner, 2026-12-05, at the re-plan, in one question of four (the answers of 2026-12-01
stand where these do not change them):

- Grants: "Semua + Save None, fase 2 sesi baru", the option that read: per group, push
  `ad25`, the release folder and venv, re-register `altium-mcp` in every project that
  registers it, the `build-*` tag, the release page on the fork, the scenario test
  headless (`claude -p` by `Start-Process`, `--resume` / `Stop-Process` when stuck), commit
  the scenario test's entry unasked, restart `X2.EXE` when it hangs or memory is short; at
  a restart, Altium's save dialog answered Save None for the documents with no path the
  live tests made, the open projects' files hashed before and after; no pull request;
  phase 2 in a new session.
- Grouping: "Semua yang bisa, 8 grup": A115 into group 2; group 3, rules (A38, A113);
  group 6, schematic placement (A116, A120 with a probe first, A67 (g)); A112 and A32 (f)
  into group 8; A64 (d) and A114 as recipes in `docs/recipes.md`; R1 reading A117, A118,
  A60 (c), A112, A114 and A120 against upstream's tools.
- A113: "Peringatan, rule tetap dibuat": the scope's match count in the result, a warning
  for none or every object with a scope other than `All`, a scope Altium cannot compile
  refused and the rule removed, the description's differential-pair example corrected.
- Extras: "Tutup A119". Not taken: the recipes of A69 (f), (g) and A118.

### Where the run stands

- [x] Phase 1: the opening question asked and answered (2026-12-01)
- [x] A84, the update: committed
  Two subagents (the first stopped at a usage limit and the owner's move of session, about
  22 minutes, its tokens not read; the second 216,827 tokens, 45 minutes, 66 calls).
  `test_16_layer_example` is not settled (Altium at 4.2 GB, the server's limit refused the
  read): group 1's live pass runs it, alone, first after the restart.
  Blocked 2026-12-01, the restart of Altium before that pass: its main window closed by
  WM_CLOSE, Altium asked "Confirm Save Locally for (4) Modified Documents": three boards
  without a path (`PCB1` to `PCB3`, left by the live tests that make a new board) and the
  project in focus since the start (its board not modified; the live tests' new boards
  joining the focused project is the likely cause, not proven). "Save None" was refused by
  the auto mode classifier ("Destructive or Unwanted Actions"); the dialog is left open,
  nothing pressed. The 292 files of the projects open then are unchanged (hashes). The
  owner presses Save None, or adds the permission rule, then the run goes on.
  2026-12-05: Altium not running at the re-plan (how the dialog was closed is not
  recorded); the opening answer of 2026-12-05 grants Save None at a restart. The live pass
  starts on a fresh Altium.
- [x] Re-plan, the owner's word of 2026-12-05 ("gabungkan run yang lama dengan semua item
  yang hari ini anda sort"): the items the sort of 2026-12-05 made or changed taken into
  this run, by `backlog:plan` in a new session, before R1: A112 to A120, new; the new
  parts A32 (f), A60 (c), A64 (d), A67 (g), A69 (f) and (g), A100 (j) to (m), A105 (g);
  the open paragraph's sentence of 2026-12-05 names them. The plan's groups, *Items* and
  this checklist rewritten for them, the steps already ticked kept; the opening question
  asked again for what the new items need decided. The Blocked line above still stands
  (the Save None dialog at the restart).
  Done 2026-12-05: groups 1 to 8 as *Items* now reads, the opening answer of 2026-12-05
  above, A119 closed.
- [x] R1, the re-read (with the items of 2026-12-05): committed
  One subagent, 209,424 tokens, 14 minutes, 102 calls. None to Waiting: sixteen narrowed,
  eight not met, A2 as it stands. For group 2: `reload_document` reports success and keeps
  an open project's sheet edits (A88). For group 8: upstream's lint already passes A53 (a)
  and (c), so (c)'s planned test will not fail; (b) still refused.
- [x] Group 1: tests and release (build: `0.8.0-20261205-114339`, `50dff30`)
  R1 committed in `50dff30`. Altium restarted by the main session (WM_CLOSE, no dialog; the
  four open projects' 228 files unchanged). Tests by one Sonnet subagent, 91,466 tokens, 35
  minutes, 61 calls: offline 888/888, live 24 of 26 modules, two failing as before the merge
  (A84). Release steps 1 to 5 by the main session: pushed, copied, venv built, registered in
  both projects, tag pushed, release page with no files. Step 6, the short check, is the
  scenario test's opening. The listing: 100 tools, 211,618 characters. Committed in `3501c42`.
- [x] Group 1: scenario test (session id: `34399e0c-04c0-4021-ad5c-2c1ae1529778`), its outcome sorted
  1592 MB free, Altium up since the restart (1158 MB, responding). Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-114339.ps1`, its output and errors beside it.
  Started 11:46 as pid 20164. Its watcher (`watch.py`) was ended by Claude Code for low
  memory at 11:53, the check itself still running and writing (1058 MB free); not started
  again, as Claude Code's notice says, until the owner asks: wrong, the run stood two hours
  for nothing (the owner, 2026-12-05); a watcher ended is started again unasked.
  The check ended 11:58, EXIT 0; its entry committed in `d42885d`. To sort, by a fresh
  subagent, decided by the main session: A84 held (closed, `Held 2026-12-05`, point 1, every
  closed item's regression and the twenty tools); point 2 (`render_pcb` paints a non-copper
  board region over all, success) and point 4 (`route_path` takes a ringless via from the
  rule, success) new Open items for the owner; point 3 (`get_altium_windows` lists the
  resident form as a dialog) into A112 for group 8, its recovery to skip that form; point 5
  into A88 for group 2 (`rollback_altium_script(discard_unsaved)` restores an open project's
  sheet, a lead for the reload); point 6 into A96 for group 4 (the report's `PICKATASK`
  document left open); point 7 into A32 (the `dismiss_dialog` workaround held); point 8 into
  A61; point 9's sizes and `ResultText` lesson by `backlog:sort`'s rules. Then the release
  page's "Scenario test: not run yet" replaced (step 7), and group 2 starts.
  Sorted 2026-12-05 by one default-model subagent, 111,509 tokens, 3 minutes, 35 calls, as
  decided: A84 closed; A121 (point 2) and A122 (point 4) new, for the owner; point 9 into
  A100 (n), A105 (h), A67 (h) and A39. The release page's scenario line replaced.
- [x] A73: measured
  One Sonnet subagent beside group 1's scenario test, no Altium: 52,660 tokens, 1 minute, 11
  calls. Deferred: 3,993 tokens a turn for the names, about 2k per tool loaded.
- [x] A88: committed
  One default-model subagent, 159,739 tokens, 17 minutes, 82 calls. Live 6/6 (new
  module), offline 894/894; `reload_document` +201 characters. Sort of group 1 in
  `458ccf7`.
- [x] A25: committed
  One Sonnet subagent in two legs: the first (164,034 tokens, 7 minutes, 69 calls)
  refused by the server's memory limit, Altium at 3.78 GB after A88's live tests, its
  work stashed; Altium restarted by the main session (WM_CLOSE, no dialog, 335 files
  unchanged by hash), the same agent resumed (177,716 tokens, 6 minutes, 12 calls). Live
  `test_live_project_setup` 12/12, offline 900/900; `set_board_shape` +210 characters.
  The new board's case passed on the old code; the saved example board's failed. A88 in
  `7bb6578`.
- [x] A92: committed
  One default-model subagent, 186,179 tokens, 15 minutes, 92 calls, then resumed for the
  item's move. Not reproduced: `run_drc` measured every designator the tool moved, rotated,
  resized or hid at its new place; closed by the run's rule, its script lesson into A100's
  recipes (group 8); A123, new, into group 4. No code changed. A25 in `98638f1`.
- [x] A115: committed
  One default-model subagent, 161,314 tokens, 22 minutes, 80 calls. Cause: `Net` set alone
  is not saved for an object that had none; the tool now adds it to the net too. New live
  test 1/1, `test_live_unrouted` 4/4, offline 900/900; `test_live_drc` cut short by the
  memory limit (Altium at 3.77 GB again), left to group 2's live pass. A92 in `353cae0`.
- [x] Group 2: tests and release (build: `0.8.0-20261205-162656`, `68219d7`)
  Tests by one Sonnet subagent in two legs, Altium restarted by the main session before
  each (WM_CLOSE, no dialog, 611 files unchanged by hash both times; it grows 30 to 300 MB
  a module): 58,548 + 64,990 tokens, 18 + 16 minutes, 40 calls. Offline 900/900, live 26
  of 28 modules, the two failing as on group 1's build. Release steps 1 to 5 by the main
  session: pushed, copied, venv built, registered in both projects, tag pushed, release
  page with no files. The listing: +473 characters (+0.2%). A115 in `68219d7`.
- [x] Group 2: scenario test (session id: `7e14ebcd-7ccb-438e-b23b-417605eb6dba`), its outcome sorted
  Altium restarted (611 files unchanged), 1129 MB; 1825 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-162656.ps1` (`-Resume` for a resume),
  its output and errors beside it. Started 16:29 as pid 9044, its transcript written at
  once; watched by `watch.py` from the main session.
  Ended 16:39, EXIT 0, not resumed (97 turns, 10 minutes, $5.08); its entry committed in
  `64491a6`. Sorted by one default-model subagent (121,866 tokens, 3 minutes, 41 calls), as
  decided: A88 and A115 held and closed; A25 back to Open, its title's symptom
  (`Board.BoardOutline` in the session) failing, taken again below; A124, new, into group
  3; A96 and A121 met again. The release page's scenario line replaced.
- [x] A25 again (2): committed
  One default-model subagent, 214,157 tokens, 18 minutes, 91 calls. Cause: the outline's
  `PointCount` set before its new segments; set again after them. `outline_area` now
  Altium's `AreaSize`, a mismatch fails the call. Live `test_live_project_setup` 14/14,
  offline 902/902; `set_board_shape` +68 characters. The sort in `5f71af0`.
- [x] Group 2 again (2): tests and release (build: `0.8.0-20261205-170140`, `bb636d5`)
  Decided 2026-12-05 by the run, not the owner: this round's pass is the offline set
  (902/902) and the one live module the change touches (`test_live_project_setup` 14/14),
  both run by A25's subagent on this commit, because only `set_board_shape` changed since
  the full live pass on `68219d7`. Release steps 1 to 5 by the main session: pushed,
  copied, venv built, registered in both projects, tag pushed, release page with no
  files. The listing: +69 characters. A25 in `bb636d5`.
- [x] Group 2 again (2): scenario test (session id: `7eb1cdde-3b21-4579-a8d1-43607ed7ae0d`), its outcome sorted
  Altium restarted (624 files unchanged), 1119 MB; 1591 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-170140.ps1` (`-Resume` for a resume).
  Started 17:03 as pid 10940; ended 17:03:23, EXIT 1: "You've hit your 5-hour limit,
  resets 7:30pm (Asia/Makassar)". Nothing tested yet. Resume after the reset: the same
  launcher with `-Resume` (same id, every flag), Altium restarted first; resume 1 of 3.
  The main session stopped at the same limit.
  Resume 1 of 3 at 17:25:57 as pid 12020, after a new login (before the reset): 1300 MB
  free; Altium not restarted, decided 2026-12-05 by the run, not the owner, because it
  had run since 17:02:37 and the check had made no call to it (its first turn refused,
  two turns). Watched by `watch.py`.
  Ended 17:34:43, EXIT 0 (9 minutes); its entry committed in `19d86b2`. Sorted by one
  default-model subagent (75,325 tokens, 2 minutes, 21 calls), as decided: A25 held and
  closed; point 3 (hidden designators counted as placed) a line in A105 (e), out of this
  run. The release page's scenario line replaced. A124 in `944ceb7`, before A38 and A113,
  done offline beside this check.
- [x] A38: committed
  One default-model subagent, 183,460 tokens, 25 minutes, 61 calls, beside the check's sort
  (told not to edit the item files; its text written in by the main session). Found: the
  batch DRC orders by a value `SetState_Priority` sets, not by `Priority`; the plan's
  re-add order replaced by it (its "Decided"). New live test 1/1, rules 5/5, DRC 14/14,
  offline 905/905; no description change. The sort in `05e2a3b`.
- [x] A113: committed
  One default-model subagent, 197,079 tokens, 19 minutes, 60 calls. `Scope1Includes`
  compiles on AD25; a compile error read from Altium's dialog as `query_objects` does. New
  live class 3/3, `test_live_create_pcb_rule` 8/8, rules 1/1, offline 908/908;
  `create_pcb_rule` +147 characters. A38 in `fde31b4`.
- [x] A124: committed
  One default-model subagent beside group 2 again (2)'s check, offline only (Altium in
  use): 79,444 tokens, 3 minutes, 22 calls. Offline 905/905 (4 new); a live refusal test
  added, not run, the scenario test its proof. `reload_document` +34 characters. Taken
  before A38 and A113, decided 2026-12-05 by the run, not the owner, because it needs no
  Altium and the check held it.
- [x] Group 3: tests and release (build: `0.8.0-20261205-194401`, `5465a99`)
  Blocked 2026-12-05 18:40, the restart of Altium before the live pass: WM_CLOSE raised
  "Confirm Save Locally for (7) Modified Documents": two test boards with no path (`PCB1`,
  `PCB2`) and five of the owner's design documents (three boards, a footprint library,
  the focused project), modified in Altium's memory, not on disk (633 files unchanged by
  hash). The design project was open since Altium's start at 17:02 (the scenario test's
  short check read its board at 17:26); its restarts before showed no dialog, so they were
  changed since, by the run's live tests (A38, A113), the scenario test, or the owner by
  hand: not known. Save None would drop what changed, perhaps the owner's work; Save All
  would write tests' changes into the design: the grant covers neither. Cancel pressed,
  Altium left running as it was (1.5 GB). Steps that need no Altium go on: A48, A37, A99,
  A53 and A100's recipes, offline. The owner: look at the five documents in Altium, save
  or close them as wanted (or say "Save None"), then the run goes on from this step.
  By 18:47 those five went (`f683a9a` to `7ad5e77`); every step left needs Altium. The
  live pass is not run on the Altium as it stands either: the live tests that make a new
  board join it to the focused project, here the owner's (A26, A34). The run stops here.
  Went on 2026-12-05 19:05 in a new session: Altium (the same process) held no modified
  document and no project, only its home page and the resident script projects (read by
  script); restarted by the main session at 19:06 (WM_CLOSE, no dialog, no project open
  so nothing to hash). Tests by one Sonnet subagent, 83,161 tokens, 37 minutes, 67 calls,
  Altium 767 to 1674 MB: offline 946/946; live 26 of 28 modules as before (screenshot_fit
  0/2, windows 8/9). Two more, not in group 3's code: `test_live_drc` 13/14 (an outputs
  folder case, passes alone; written into A96 for group 4) and `test_live_multipart` 8/9
  (its focus guard refused with a resident script project focused, as in group 1's pass).
  Decided 2026-12-05 by the run, not the owner: released anyway, because neither touches
  the rules code and both are written where they are taken. Release steps 1 to 5 by the
  main session: pushed, copied, venv built, registered in both projects, tag pushed,
  release page with no files. The listing: +145 characters (+0.07%). Waiting items given
  their commit and this build.
- [x] Group 3: scenario test (session id: `b97cdc4f-518e-4936-8dbf-6d12c6fbe72f`), its outcome sorted
  Altium not restarted: its close after the live pass raised "Unsaved Changes" for the
  server's own resident script project (`MCPResident.PrjScr`), Cancel pressed; 1571 MB
  free, Altium 834 MB, responding, so it runs on as it is (decided 2026-12-05 by the run,
  not the owner, because memory met the 1.5 GB and the grant's Save None covers test
  boards with no path, not that project). Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-194401.ps1` (`-Resume` for a resume).
  Started 19:48 as pid 5444, its transcript written at once; watched by `watch.py`.
  Ended 19:55:34, EXIT 0, not resumed (7 minutes); its entry committed in `acf8d38`.
  Sorted by one default-model subagent (94,410 tokens, 2 minutes, 20 calls), as decided:
  A38 and A124 held and closed; A113 back to Open, its refusal holding only the first
  time a scope is given in a session (point 4), taken again below with point 6; A125,
  new, for the owner (point 5). The release page's scenario line replaced. A113 again (2)
  started beside the sort. The release record in `e143dea`.
- [x] A113 again (2): committed
  One default-model subagent, 145,214 tokens, 16 minutes, 60 calls, Altium 1.31 to 1.68
  GB. Cause: Altium reports a scope's compile error only the first time it compiles that
  text on a board; the temporary query rule now carries a fresh text each call (count,
  `query_objects`, `which_rule`), and a priority or taken name is refused before the
  count. New live test, `test_live_create_pcb_rule` 9/9, `test_live_pcb_rules` 1/1,
  offline 947/947; no description change. Its subagent found `query_objects` passing a
  bad scope on a second call too, against the entry. The sort in `d624786`.
- [x] Group 3 again (2): tests and release (build: `0.8.0-20261205-201347`, `1c1def6`)
  Decided 2026-12-05 by the run, not the owner, as for group 2 again (2): this round's
  pass is the offline set (947/947) and the live modules the change touches
  (`test_live_create_pcb_rule` 9/9, `test_live_pcb_rules` 1/1), run by A113's subagent on
  this commit's content, because only the rule scope's count changed since the full live
  pass on `5465a99`. Release steps 1 to 5 by the main session: pushed, copied, venv built,
  registered in both projects, tag pushed, release page with no files. The listing: no
  description changed. A113 in `1c1def6`.
- [x] Group 3 again (2): scenario test (session id: `665ac328-5c69-4475-b149-7cbeedc77ef1`), its outcome sorted
  Altium restarted by the main session (2244 MB free after; 730 before): only the
  server's resident script project was modified, its flag cleared by script first, so
  WM_CLOSE raised no dialog. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-201347.ps1` (`-Resume` for a resume).
  Started 20:15 as pid 18380, watched by `watch.py`; ended 20:21:25, EXIT 0, not resumed
  (6 minutes); its entry committed in `fe1c6e8`. Sorted by one default-model subagent
  beside A94, as decided: A113 held and closed; points 3 to 6 (the refusals' wording)
  A126, new, into group 4 by the run; A34, A96 and A125 met again. The release page's
  scenario line replaced. The release record in `6a03e14`.
- [x] A94: committed
  One default-model subagent, 139,817 tokens, 16 minutes, 81 calls in all, asked by the main
  session before the commit whether `Board.CleanNet` strips the net from copper touching none of its pads (as
  the GUI's Clean Net does): checked live, it keeps it, a fourth case added. Cause: a moved
  part's connection objects stay at its old pads, `Net.Rebuild` makes them there again;
  `Board.CleanNet` on the moved parts' nets moves them. New live module 4/4, offline
  947/947; no description change. `place_components` fixed too (its "Decided").
- [x] A89: committed
  One default-model subagent, 192,055 tokens, 40 minutes, 98 calls, asked why past twice
  A94's time (a lesson above). Cause: the grid held every signal layer; a via could sit on
  a pad; pad centres off the grid left stubs. New live module 3/3, offline 954/954;
  `route_connections` +5 characters. Its "Decided": a stub kept where the centre would
  break the clearance (1 of 34 ends). A94 in `c6374bd`.
- [x] A93: committed
  One default-model subagent, 170,435 tokens, 9 minutes, 70 calls. Cause: the silk export
  dropped a via's negative mask expansion. New live module 5/5, offline 955/955;
  `create_pcb_rule` +62 characters. Its "Decided": a rule's tenting read too, not proven
  live (a script cannot tent a rule). A89 in `47be2df`.
- [x] A96: committed
  One Sonnet subagent, 179,381 tokens, 24 minutes, 116 calls (seven idle wait loops of its
  own stopped after). Cause: the report's page left open in Altium as a `file:///`
  document, and a folder left was later taken for the user's. A new bridge command closes
  it, the delete retried 6 s, a leftover marked in memory. `test_live_drc` 17/17,
  `test_live_create_pcb_rule` 9/9, offline 961/961; no description change. The live pass's
  failing case not reproduced (written into the item). A93 in `73854dd`.
- [x] A123: committed
  One default-model subagent, 95,306 tokens, 5 minutes, 41 calls. Cause: the readable
  rotation default applied to a placement with only `visible`; such a placement now sends
  only the visibility. New live test 1/1, `test_live_silk_vias` 5/5, offline 962/962;
  `set_designator_positions` +17 characters. A96 in `a52e01c`.
- [x] A126: committed
  One default-model subagent, 167,831 tokens, 12 minutes, 61 calls. New offline class 8/8,
  offline 970/970, live `LiveRuleScopeTest` 6/6; `LiveCreatePcbRuleTest` and
  `LiveRulePriorityDrcTest` cut short by the memory limit (Altium at 3.7 GB), left to
  group 4's live pass. No description change. Its "Decided": the unit named is the one the
  board's query engine reads (mm or mil, the code against the plan's "mil"); scope1 counted
  alone once more after a two-scope refusal; "No rule was made: " leads every refusal made
  before Altium is asked. A123 in `b33d3c7`.
- [x] Group 4: tests and release (build: `0.8.0-20261205-234756`, `fe9d4a5`)
  Altium restarted by the main session before each leg (WM_CLOSE; the second time the
  server's resident script project raised "Unsaved Changes", closed as Cancel, its flag
  cleared by script, the only modified document; 645 files unchanged by hash both times).
  Tests by one Sonnet subagent in two legs (Altium past 2.5 GB after 16 modules): 62,029 +
  69,486 tokens, 24 + 22 minutes, 51 calls. Offline 970/970; live 32 modules, 29 in full,
  `screenshot_fit` 0/2 and `windows` 8/9 as since the update, `multipart` 8/9 (its focus
  guard, the resident project focused). Release steps 1 to 5 by the main session: pushed,
  copied, venv built, registered in both projects, tag pushed, release page with no files.
  The listing: +56 characters (+0.03%). Waiting items given their commit and this build.
  A126 in `fe9d4a5`.
- [x] Group 4: scenario test (session id: `1f311dad-890c-4a8a-bc8f-2599e6c23489`), its outcome sorted
  Altium restarted (645 files unchanged, no dialog), 638 MB; 2373 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-234756.ps1` (`-Resume` for a resume).
  Started 23:50 as pid 20200, watched by `watch.py`; ended 00:00:49, EXIT 0, not resumed (10
  minutes, 110 turns, $4.96); its entry committed in `347ec87`. Sorted by one default-model
  subagent beside A126 again (2) (110,144 tokens, 2 minutes, 27 calls), as decided: A94, A89, A93, A96 and A123 held and closed;
  A126 back to Open (a rule with both scopes bad left Altium's error box open, point 6),
  with point 7 (`query_objects`' position), taken again below; A23 met again (point 8).
  The release page's scenario line replaced. A64 (c) and A63 (c) in `e6cfe4d`.
- [x] A126 again (2): committed
  One default-model subagent beside the sort, in two legs: the first stopped by the 5-hour
  usage limit (its usage not read), the same agent resumed after the reset (150,443
  tokens, 15 minutes, 28 calls). Cause: Cancel on the script error box ends one expression
  only; the count went on to scope2, whose box nobody watched after the abort. The watcher
  now runs on and the script gets 3 s to end. New live test, `test_live_create_pcb_rule`
  11/11, offline 980/980; no description change. Its item text written in by the main
  session. The sort in `bbc24f1`.
- [x] Group 4 again (2): tests and release (build: `0.8.0-20261206-022148`, `ac50e63`)
  Decided 2026-12-06 by the run, not the owner, as for groups 2 and 3 again (2): this
  round's pass is the offline set (980/980) and the live modules that reach the changed
  query path (`_run_query`: `query_objects`, `which_rule`, the scope count):
  `test_live_create_pcb_rule` 11/11 by A126's subagent, `test_live_silk_vias` and
  `test_live_drc` 22/22 by the main session on this commit, because only that path
  changed since the full live pass on `fe9d4a5`. A64 (c) and A63 (c) (`e6cfe4d`) ride in
  this build; their live test runs in group 5's pass. Release steps 1 to 5 by the main
  session: pushed, copied, venv built, registered in both projects, tag pushed, release
  page with no files. The listing: no description changed. A126 in `ac50e63`.
- [x] Group 4 again (2): scenario test (session id: `fa2ab6e0-9497-40ca-942a-1121b875d3e8`), its outcome sorted
  Altium restarted (651 files unchanged, no dialog), 975 MB; 1830 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261206-022148.ps1` (`-Resume` for a resume).
  Started 02:23 as pid 2844; its watcher ended by Claude Code for low memory at 02:25 (1340
  MB free), started again at once; ended 02:26:28, EXIT 0, not resumed (3 minutes, 37 turns,
  $1.06); its entry committed in `4968ba7`. A64 (c) and A63 (c), named in its sentence, not
  run: their proof is group 5's check. Sorted by one default-model subagent beside A90, as
  decided: A126 held and closed; point 2 (a probe's boards left open) a lesson above. The
  release page's scenario line replaced. The release record in `33401f8`.
- [x] A90: committed
  One default-model subagent beside the check's sort (told not to edit the item files; its
  text written in by the main session), 154,967 tokens, 17 minutes, 59 calls. Cause: the
  old form copies the main editor window but named Altium's focused document, which a
  second editor window can hold. It now refuses, naming both. New live test 1/1,
  `test_screenshot_target` 30/30, offline 981/981; no description change. Two unmodified
  probe boards of A126 again (2)'s, open in Altium since, closed by the main session.
  The sort in `ae178d4`.
- [x] A91: committed
  One default-model subagent, 171,558 tokens, 10 minutes, 70 calls. Found: the enable flag,
  not the reload: Altium reads `OutputEnabledN_OutputMediumM`, and `OutputEnabledN` only
  when that line is missing; R1 wrong in part, `edit_outjob` had the same rule. One shared
  rule now. New live test 4/4, `test_live_outjob_writer` 1/1, offline 985/985;
  `get_outjob_settings` +37 characters. A90 in `17c2f68`.
- [x] A48: committed
  One Sonnet subagent, offline only while group 3's restart is blocked: 95,442 tokens, 3
  minutes, 25 calls. Taken before group 3's release and A90, A91, decided 2026-12-05 by the
  run, not the owner, because it needs no Altium. `test_sandbox` 112/112 (11 new), offline
  919/919; no description change; `warnings` in the result.
- [x] A64 (c) and A63 (c): committed
  One default-model subagent beside group 4's scenario test, offline only (Altium in use):
  131,105 tokens, 6 minutes, 51 calls. Taken before A90 and A91, decided 2026-12-05 by the
  run, not the owner, because it needs no Altium. Cause: a body's full path compared with
  the file's bare `MODEL.NAME`. Offline 978/978 (8 new, on a copy of an Altium example
  library); a live test written, unrun, for group 5's live pass. No description change.
- [x] A127: committed
  One default-model subagent, 128,320 tokens, 12 minutes, 57 calls, Altium restarted by the
  main session first (656 files unchanged). Cause: an empty optional x|y reached
  `StrToFloat`; and on an Altium with no PCB server yet, `PreProcess` ran before FPLIB
  opened the library. Live `test_live_footprint_body_placement` 3/3 (A64 (c)'s proof so
  far), `build_footprint` 5/5, `library_reads` 7/7, offline 985/985; no description
  change. Met on the way: a MODEL3D layer name Altium does not know put the body on no
  layer, lost at the save with `models_added` 1: A128, below. A91 in `4eba811`.
- [x] A128: committed
  One default-model subagent, 125,215 tokens, 9 minutes, 46 calls. Cause: every line kind
  of the batch set its layer by an unchecked `String2Layer` (0 for an unknown name); the
  object dropped or, a via, put on Bottom, and counted as made. Such a line is now refused
  and named in `problems`. New live test 4/4, the library modules 15/15, offline 985/985;
  `create_footprints_batch` +61 characters. A127 in `ba7a91c`.
- [x] Group 5: tests and release (build: `0.8.0-20261206-041220`, `9a2d8b6`)
  Tests by one Sonnet subagent in three legs on `4eba811` and `9a2d8b6`, Altium restarted
  by the main session before each (656 files unchanged by hash each time; once the
  resident project's "Unsaved Changes", cancelled and its flag cleared by script first):
  63,348 + 71,219 + 74,738 tokens, 23 + 19 + 9 minutes, 57 calls. Offline 985/985; live
  every module, all in full but `screenshot_fit` 0/2 (A84) and `multipart` 8/9 (its focus
  guard); `windows` 9/9, the first time since the update. The first leg found A64 (c)'s
  live test stopping Altium behind a dialog: A127, then A128, taken in before the release.
  Release steps 1 to 5 by the main session: pushed, copied, venv built, registered in
  both projects, tag pushed, release page with no files. The listing: +79 characters
  (+0.04%). Waiting items given their commit and this build. A128 in `9a2d8b6`.
- [x] Group 5: scenario test (session id: `96bffd3a-01a1-4276-a810-ae01757c8a75`), its outcome sorted
  Altium restarted (656 files unchanged, no dialog), 648 MB; 2258 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261206-041220.ps1` (`-Resume` for a resume).
  Started 04:14 as pid 7192; its watcher ended by Claude Code for low memory at 04:17 (1158
  MB free), started again at once; ended EXIT 0, not resumed (8 minutes, 106 turns,
  $4.80); its entry committed in `b826315`. Sorted by one default-model subagent beside A116,
  as decided: A90, A91, A127, A128 and A48 held and closed, A64 (c) and A63 (c) held; A129,
  new, into group 6 (point 2, A90's refusal leaves the focus moved); A130, new, for the
  owner (point 8); A39 met again. The release page's scenario line replaced. The release
  record in `5f805e9`.
- [x] A116: committed
  One default-model subagent beside the check's sort (its text written in by the main
  session), 183,363 tokens, 14 minutes, 69 calls. Cause: the placed part kept the symbol's
  footprint link as stored, a bare file name or another folder's path. Each footprint the
  `.PcbLib` beside the `.SchLib` holds is now linked to it, the result naming the library.
  New live test 3/3, the place and footprint modules 19/20 (multipart's focus guard, as
  before), offline 990/990 (`test_schlib_file` new); `edit_schematic` +261 characters. Its
  "Decided": `build_schematic`, which places the same way, left as it is. The sort in
  `4bb1398`.
- [x] A120: committed
  One default-model subagent in two legs: the first stopped by the 5-hour usage limit (its
  usage not read), the same agent resumed after the reset (155,970 tokens, 18 minutes, 48
  calls). Found: a sheet in a second editor window comes to the front 5 of 5; only a
  minimized one fails, the item's message. `edit_schematic` now restores that window
  before an `.IntLib` placement, and the error names the document in front. New live test
  1/1, offline 991/991; no description change. A116 in `6b7dd54`.
- [x] A67 (g): committed
  One Sonnet subagent, 137,487 tokens, 10 minutes, 79 calls. The plan's case (sheets
  closed) not reproduced: the call opens them; the bare message came with a library in
  front or sheets with no component. An empty read now names the focused project, its
  sheets and how many were open. New live test 2/2, offline 996/996 (a new module); no
  description change. A120 in `bd8743c`.
- [x] A129: committed
  One default-model subagent, 105,718 tokens, 8 minutes, 45 calls. Cause: bringing the main
  window up focused its sheet. After A90's refusal the server now refocuses the document
  Altium's script reported, or the refusal says where the focus moved. Live module 2/2
  twice, offline 997/997; no description change. A67 (g) in `076aad8`.
- [x] Group 6: tests and release (build: `0.8.0-20261206-083001`, `3b17a5f`)
  Tests by one Sonnet subagent in two legs and the main session in a third, Altium
  restarted by the main session before each (696 files unchanged by hash, the resident
  projects' flags cleared by script first): 67,075 + 73,902 tokens, 26 + 24 minutes, 65
  calls. Offline 997/997; live every module, all in full but `screenshot_fit` 0/2 (A84)
  and `multipart` 8/9 (its focus guard); `windows` 9/9. Release steps 1 to 5 by the main
  session: pushed, copied, venv built, registered in both projects, tag pushed, release
  page with no files. The listing: +236 characters (+0.11%), most of it A116's. Waiting
  items given their commit and this build. A129 in `3b17a5f`.
- [x] Group 6: scenario test (session id: `2d7ba81c-f3ed-478b-83a4-60344986cbf4`), its outcome sorted
  Next session's start (the owner moved the session 2026-12-06 after group 6's release):
  build `0.8.0-20261206-083001` registered in both projects, nothing running. Launchers,
  the brief rules file and helper scripts (`modflag.py`: list or clear the resident
  projects' modified flag before a restart; `opendocs.py`; `listing.py`; `move_item.py`)
  in `%LOCALAPPDATA%\altium-mcp\checks`; `restart_altium.ps1 -Tag <t>` there restarts Altium.
  Altium not restarted: started fresh since (314 MB, its home page only, no document open or
  modified, read by script), 2025 MB free; decided 2026-12-06 by the run, not the owner,
  because nothing of the live tests was left in it. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261206-083001.ps1` (`-Resume` for a resume).
  Started 08:40 as pid 19576, watched by `watch.py`; ended 08:49:46, EXIT 0, not resumed (10
  minutes, 109 turns, $4.25); its entry committed in `6e31833`. Sorted by one default-model
  subagent (118,197 tokens, 3 minutes, 36 calls), as decided: A120 and A129 held and closed, A67 (g) held;
  A116 back to Open (`footprint_libraries` left out the parts whose link it kept, point 2),
  taken again below with A132, new (point 8); A131, new (point 3), into group 7; A133 and
  A134, new, for the owner; A34 met again. The release page's scenario line replaced.
- [x] A116 again (2): committed
  One default-model subagent beside the check's sort (its text written in by the main
  session), 93,250 tokens, 8 minutes, 42 calls. Cause: an entry was added only when the
  library read back was not empty. Every part placed from a `.SchLib` now has one, null when
  its link names none. Live module 4/4, place and footprint modules 19/20 (multipart's focus
  guard, as before), offline 997/997; `edit_schematic` +33 characters. The sort in
  `17ce6d7`.
- [x] A132: committed
  One Sonnet subagent, 72,484 tokens, 4 minutes, 26 calls. The advice now only where the
  focused project has no sheet or none was open; else the message says the sheets read
  hold no component. Offline module 6/6, live module 3/3, offline 998/998; no description
  change. A116 again (2) in `1e36837`.
- [x] Group 6 again (2): tests and release (build: `0.8.0-20261206-090508`, `c50d85b`)
  Decided 2026-12-06 by the run, not the owner, as for the rounds again (2) before: this
  round's pass is the offline set (998/998, by A132's subagent on this commit's content)
  and the live modules the changes touch (`test_live_place_footprint_link` 4/4 and the
  place and footprint modules 19/20 by A116's, `test_live_schematic_data_message` 3/3 by
  A132's), because only those two paths changed since the full live pass on `3b17a5f`.
  Release steps 1 to 5 by the main session: pushed, copied, venv built, registered in both
  projects, tag pushed, release page with no files. The listing: +5 characters. Waiting
  items given their commit and this build. A132 in `c50d85b`.
- [x] Group 6 again (2): scenario test (session id: `4fe90259-f2bd-4006-8094-74c53fc64952`), its outcome sorted
  Altium restarted (726 files unchanged by hash, no dialog, the resident projects' flags
  cleared first), 653 MB; 1378 MB free after the restart, under 1.5 GB, started anyway (*The
  scenario test of a group*, step 1). Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261206-090508.ps1` (`-Resume` for a resume).
  Started 09:07 as pid 7032, watched by `watch.py`; ended 09:11:24, EXIT 0, not resumed (4
  minutes, 47 turns, $1.75); its entry committed in `e51b067`. Sorted by one default-model
  subagent beside A68 (93,129 tokens, 2 minutes, 19 calls), as decided: A116 and A132 held and closed; A131 met again (the
  `.SchLib` files spared were those with a same-name `.PcbLib` beside), still in group 7;
  A61 met again (a read leaves a sheet it opened open). The release page's scenario line
  replaced. The release record in `9d355c1`.
- [x] A37: committed
  One Sonnet subagent, offline only while group 3's restart is blocked: 93,471 tokens, 3
  minutes, 22 calls. Taken before groups 3 to 6, decided 2026-12-05 by the run, not the
  owner, because it needs no Altium. `test_layer_stack` 39/39, offline 921/921; no
  description change. A48 in `f683a9a`.
- [x] A68: committed
  One Sonnet subagent beside the check's sort (its text written in by the main session),
  92,443 tokens, 6 minutes, 40 calls. Cause: `delete_at` removed every match at the point.
  It removes the first and warns how many remain. New live test 1/1 (2 subtests),
  place and spec modules as before, offline 998/998; `edit_schematic` +121 characters. The
  sort in `542086b`.
- [x] A131: committed
  One default-model subagent, 164,521 tokens, 35 minutes, 96 calls. Cause, against the
  item's guess: Altium marks a `.SchLib` modified as it opens it when a copy of it saved by
  Altium is open (new unique ids), not the server's code. `EditSchematic` now closes,
  unsaved, each `.SchLib` it opened itself. New live test 4/4,
  `test_live_place_footprint_link` 4/4, offline 998/998; no description change. Not run on
  the fix: multipart, body_lock, set_footprint, spec_file, delete_at_one; and
  `test_live_libraries` (4 failures, 2 errors, which held in full in group 6's pass) ended
  with Altium's "COM object that has been separated from its underlying RCW" error, two
  error boxes closed by the subagent, Altium then running no script, its main window
  untitled (X2 1530 MB, responding). Whether the fix bears on it is not known (that
  module places from no `.SchLib`, by the subagent): group 7's live pass runs it on a
  fresh Altium first. A68 in `5e59513`.
- [x] A42: committed
  Session of 2026-12-06 10:00: Altium restarted by `restart_altium.ps1 -Tag g7-start`;
  its close met "Unsaved Changes" for `Undo.SchDoc`, `test_live_libraries`' temporary
  sheet, answered Don't Save under the grant, and A131's RCW error box behind it; 753 files
  unchanged by hash; fresh X2 640 MB, 1537 MB free. `test_live_libraries` alone then 5/5:
  its failures after A131 were the wedged Altium, not the fix. One Sonnet subagent, 85,669
  tokens, 7 minutes, 29 calls. Cause: `EditSchematic` marked the sheet modified at the end
  of every call without save. Now only when an operation applied; with none, the flag is
  put back if it was clear. New live test 1 of 4 failing before, 4/4 after; place library
  state 4/4, footprint link 4/4, delete_at_one, set_footprint and body_lock 6/6, offline
  998/998; no description change. Altium's documents after: none left. A131 in `da2cb9f`.
- [x] A36: committed
  One Sonnet subagent, 139,948 tokens, 25 minutes, 81 calls (asked why: a lesson above).
  Cause: Altium names a board opened by its 8.3 path `...\SHORTP~1.PCB`, so the lookup by
  the long path missed it, and `FocusedBoard` refused the `.PCB` extension; the sandbox's
  `SaveDoc` missed a forward-slash spelling the same way (its "Met again"). Documents now
  compared by `PathKey`, the file's short form. New live test 5 of 7 failing before, 7/7
  after; other live tests of the touched code 24/24 and 36/36, offline 1004/1004 (new
  offline module `test_path_key_scripts`); no description change. X2 1820 MB after, no
  document left. A42 in `2ad68c5`.
- [x] A23: committed
  One Sonnet subagent, 112,147 tokens, 12 minutes, 54 calls. Cause: the script sent pads
  only for the named designators, so a read by nets or of the whole board, and
  `route_connections`' failed list built from it, named no end. The script now adds the
  other components' pads on the nets with a connection (`Q` lines), which only name ends;
  the group, its area and filter stay the named pads'. New live class 3 of 5 failing
  before, 6/6 after (a `route_connections` case added); `test_live_unrouted` 10/10,
  `route_layers` 3/3, offline 1005/1005; `get_unrouted_connections` +3 characters. X2
  2199 MB after, no document left. A36 in `a1efde9`.
- [x] Group 7: tests and release (build: `0.8.0-20261206-115024`, `17d6ae5`)
  Tests by one Sonnet subagent in two legs and the main session in a third, Altium
  restarted by the main session before each (753 files unchanged by hash each time, the
  resident projects' flags cleared first); each leg stopped at the 2.5 GB guard (X2 2607
  and 2662 MB): 73,189 tokens, 26 minutes, 69 calls. Offline 1005/1005; live every module,
  all in full but `screenshot_fit` 0/2 (A84) and `multipart` 8/9 (its focus guard), as
  before; `screenshot_view_document` 0/2 at a leg's end, 2/2 on a fresh Altium;
  `windows` 8/9 (Altium in front 0.35 s during a sandbox script), failing the same way on
  `2ad68c5` and on group 6's `3b17a5f`, where it held 9/9, so Altium's state today (it
  restarted with the resident project in front), not this group's code. Release steps 1
  to 5 by the main session: pushed, copied, venv built, registered in both projects, tag
  pushed, release page with no files. The listing: +125 characters (+0.06%). Waiting
  items given their commit and this build. A23 in `17d6ae5`.
- [x] Group 7: scenario test (session id: `7e809126-c6d1-4a6d-a9bf-810d85348a66`), its outcome sorted
  Altium not restarted after the third leg (813 MB, the resident projects and the
  workspace only open, none modified, read by script), 2125 MB free; decided 2026-12-06 by
  the run, not the owner, as for group 6, because nothing of the live tests was left in it.
  Launcher `%LOCALAPPDATA%\altium-mcp\checks\check_20261206-115024.ps1` (`-Resume` for a
  resume). Started 11:52 as pid 2512, watched by `watch.py`; ended 11:58:12, EXIT 0, not
  resumed (6 minutes, 66 turns, $2.63); its entry committed in `426d773`. Sorted by one
  default-model subagent (81,994 tokens, 2 minutes, 24 calls), as decided: A68, A131, A42,
  A36 and A23 held and closed; A135, new (points 5 and 6, two wordings), into group 8
  below. The release page's scenario line replaced. The release record in `cf88d57`.
- [x] A99: committed
  One Sonnet subagent, offline only while group 3's restart is blocked: 93,418 tokens, 4
  minutes, 39 calls. `test_sandbox` 129/129 (20 new), offline 938/938; no description
  change; joins A48's `warnings`. A known limit written into the item by the main session.
  A37 in `c1492b1`.
- [x] A100 (a), (b), (e), (g), (j) to (m), with A64 (d) and A114: committed
  One Sonnet subagent, offline only while group 3's restart is blocked: 169,108 tokens, 7
  minutes, 62 calls. Eight recipes, each script marked "Proved by: not run yet" for group
  8's scenario test; `test_recipes` 6/6 (lints each script, none of the run's three new
  warnings), offline 946/946; no description change. A100 narrowed to (c), (d), (f), (h),
  (i), (n); A114 closed as usage, as planned, its scripts unproved until that test. A53
  in `ad34870`.
- [x] A53: committed
  One Sonnet subagent, offline only while group 3's restart is blocked: 95,853 tokens, 3
  minutes, 28 calls. (a) and (c) met by the update, pinned by tests; (b) a warning when
  `PostProcess` outnumbers `PreProcess`. `test_sandbox` +7, offline 945/945; no
  description change. A99 in `333475b`.
- [x] A112: committed
  One default-model subagent, 155,006 tokens, 19 minutes, 70 calls. Cause, against the
  plan: `RunProcess('PCB:Zoom')` opens a modal "Zoom Value" box (on the laptop's screen),
  which the run's watch does not answer. A failed recovery now closes the modal dialog in
  front once, as `dismiss_dialog` does, and tries again; a stuck run names Altium's
  windows. New live test 1/1, offline 1008/1008; `run_altium_script` +204 characters.
  `test_live_windows`' foreground case fails as on HEAD's code. Its "Decided": a command
  that truly waits for a click shows no dialog, still not freed.
  The owner, 2026-12-06 ("sebelum mulai grup 8, pindah sesi ya"): group 8 starts in a new
  session, after group 7's scenario test is sorted. State at the move: everything committed
  and pushed but this record commit (pushed with it); build `0.8.0-20261206-115024`
  registered in both projects; Altium running (pid 268, about 0.9 GB, nothing of the tests
  open), nothing else running. Brief rules and helpers in `%LOCALAPPDATA%\altium-mcp\checks`
  (its brief rules file names an old scratchpad: each brief gives the new session's).
- [x] A32 (f): committed
  One default-model subagent, 121,372 tokens, 8 minutes, 51 calls. Cause: a rule scope's
  compile box counts its Line and Char in the query, mapped to the template's comment line.
  A position at no code of the run file is now named Altium's query compiler. New live test
  1/1, offline 1009/1009; no description change. A32 stays Open for (a) to (e). Against the
  plan: a scope in mil raised the box too on AD25, and a bad scope added by script raised it
  at the add (the test edits the saved file). A112 in `4e9bcd2`.
- [x] A135: committed
  One Sonnet subagent, 73,240 tokens, 3 minutes, 25 calls, offline (Altium restarted by
  the main session meanwhile for group 8's pass, 771 files unchanged by hash). Two offline
  tests failing before, 30/30 after in their modules, offline 1012/1012; the `.pas`
  warning read from the source, its live test (`delete_at_one`) left to group 8's pass;
  `get_unrouted_connections` 4 characters shorter. A32 (f) in `3930e82`.
- [x] Group 8: tests and release (build: `0.8.0-20261206-133918`, `8c8255f`)
  Tests by one Sonnet subagent in five legs, Altium restarted by the main session before
  three of them (771 files unchanged by hash each time; once "Unsaved Changes" for a board
  with no path a live test left, `PCB1.PcbDoc`, answered Don't Save under the grant): 69,561
  + 76,161 + 78,327 + 85,893 + 105,127 tokens, 17 + 1 + 5 + 12 + 26 minutes, 146 calls. Two
  legs lost: the host's free memory, not Altium's (Claude Code's reaper killed a module run
  moved to the background at 425 MB free), and the subagent's own piped run; after, one
  class per call in the foreground, a stop at host free under 450 MB. Offline 1012/1012;
  live every module, all in full but `screenshot_fit` 0/2 (A84) and `multipart` 8/9 (its
  focus guard); `windows` 9/9. `test_live_resident` leaves a third resident script project
  open. Release steps 1 to 5 by the main session: pushed, copied, venv built, registered
  in both projects, tag pushed, release page with no files. The listing: +186 characters
  (+0.08%), most of it A112's. Waiting items given their commit and this build. A135 in
  `8c8255f`.
- [x] Group 8: scenario test (session id: `cc7adabd-106f-4dfa-8317-4d697e116e51`), its outcome sorted
  Altium restarted (771 files unchanged by hash, no dialog, the resident projects' flags
  cleared first), 646 MB; 1774 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261206-133918.ps1` (`-Resume` for a resume).
  Started 13:42 as pid 3500, its transcript written at once; watched by `watch.py`; ended
  13:55:48, EXIT 0, not resumed (14 minutes, 108 turns, $4.75); its entry committed in
  `d9d0e43`. Sorted by one default-model subagent (126,459 tokens, 4 minutes, 34 calls), as
  decided: A112, A99, A53 and A37 held
  and closed, A32 (f) and A64 (d) held (both items Open for the rest), A114's recipes
  checked; A136 (four recipes) and A137 (`dialogs_dismissed`), new, taken into group 8
  below, their own tests their proof, the check not run again; A138 and A139 (`run_drc`
  and a query compiler box), new, for the next run; A140, new, for the owner. The release
  record in `ffcae13`.
- [x] A136: committed
  One Sonnet subagent, 83,667 tokens, 3 minutes, 32 calls, offline. Six tests failing
  before, `test_recipes` 12/12 after, offline 1018/1018; no description change. Its three
  decisions written into the item by the main session as "Decided" lines. The sort in
  `959d671`.
- [x] A137: committed
  One default-model subagent, 91,770 tokens, 3 minutes, 31 calls, offline. Cause: the
  watch answers a script-error or query compiler box itself and lists its picture, but
  counted only the other boxes it closed. New offline test failing `0 != 1` before, offline
  1019/1019 after; no description change. A136 in `65b38f0`.
- [x] The report
  - Run 2026-12-01 selesai 2026-12-06: delapan grup dan update ke upstream 0.8.0, sebelas
    release, setidaknya tujuh sesi fase 2 (dua kali terhenti batas pemakaian 5 jam, satu
    kali Blocked di dialog simpan Altium, dua kali pindah sesi atas kata owner).
  - Closed, lolos uji skenario: A84 (grup 1); A88, A115, A25 (grup 2, A25 lewat putaran
    kedua); A124, A38, A113 (grup 3, A113 putaran kedua); A94, A89, A93, A96, A123, A126
    (grup 4, A126 putaran kedua); A90, A91, A48, A127, A128 (grup 5); A120, A129, A116,
    A132 (grup 6, A116 putaran kedua); A68, A131, A42, A36, A23, A37 (grup 7); A112, A99,
    A53 (grup 8). A135 ditutup dengan tesnya sendiri (ada di build `0.8.0-20261206-133918`).
    A92 ditutup not reproduced, A114 sebagai usage (resepnya dicek grup 8), A119 ditutup
    saat re-plan.
  - Lolos sebagian, item tetap Open untuk sisanya: A64 (c) dan (d), A63 (c), A67 (g), A32
    (f); resep A100 (a), (b), (e), (g), (j) sampai (m) ditulis, A100 tetap Open untuk (c),
    (d), (f), (h), (i), (n). A73: diukur (3,993 token per giliran untuk nama tool, sekitar
    2k per tool dimuat), Open untuk pemangkasannya di run berikut. R1: tak satu pun
    langsung ke Waiting, enam belas dipersempit.
  - Waiting: A136 (`65b38f0`, empat resep dikoreksi) dan A137 (`68358db`,
    `dialogs_dismissed`), bukti tesnya sendiri, sudah lolos; belum ada di release mana
    pun, ikut build berikutnya. A1, A2, A7 menunggu PR upstream yang belum dikirim.
  - Baru, untuk owner: A121, A122, A125, A130, A133, A134, A140. Baru, untuk run berikut:
    A138, A139 (`run_drc` dan kotak query compiler).
  - Keputusan run (baris "Decided ... by the run" di itemnya): putaran "again (2)" diuji
    offline penuh plus modul live yang menyentuh perubahan saja; grup 3 di-release walau
    `drc` dan `multipart` gagal (bukan kode rules); A124, A48, A37, A99, A100, A53, A64
    (c) dikerjakan offline lebih dulu saat Altium terpakai atau Blocked; Altium tidak
    di-restart sebelum uji skenario grup 2 again, 3, 6, 7 karena bersih; A38 pakai
    `SetState_Priority` alih-alih tambah ulang rule; A89 stub dipertahankan di 1 dari 34
    ujung; A93 tenting rule dibaca tanpa bukti live; A126 satuan menurut engine query
    board; A116 `build_schematic` dibiarkan; A112 "di depan" = jendela Altium paling atas,
    hanya dialog modal ditutup; A32 (f) posisi tanpa kode = query compiler; A136 enam resep
    yang dijalankan uji skenario dikecualikan dari pencocokan skrip tes live.
  - Model dan langkah yang bergeser dari plan: A25 putaran kedua, A116 putaran kedua dan
    A131 di model default; A124 dikerjakan sebelum A38 dan A113; A64 (c) dan A63 (c)
    sebelum A90 dan A91; A127 dan A128 masuk grup 5 dari live pass-nya; A135, A136, A137
    masuk grup 8 dari uji skenarionya.
  - Release dan uji skenario: grup 1 `0.8.0-20261205-114339` (A84 lolos); grup 2
    `...-162656` (A25 gagal) lalu `...-170140`; grup 3 `...-194401` (A113 gagal) lalu
    `...-201347`; grup 4 `...-234756` (A126 gagal) lalu `0.8.0-20261206-022148`; grup 5
    `...-041220`; grup 6 `...-083001` (A116 gagal) lalu `...-090508`; grup 7 `...-115024`;
    grup 8 `...-133918`. Listing tool: 211,618 karakter setelah update, 222,172 di build
    terakhir (+5%, hampir semua dari deskripsi perbaikan run ini).
  - Untuk owner: A1 dan A7 menunggu cabang PR dari `upstream/main` yang baru, atas
    permintaan owner. A136 dan A137 masuk ke sesi hanya setelah release berikutnya (tidak
    ada grant release di luar grup). Item-item baru untuk owner di atas menunggu
    keputusan. Mesin ini dua monitor: dialog Altium muncul di layar laptop;
    `screenshot_fit` 0/2 sejak update belum dicek terhadap itu.
  - Pertanyaan hook yang tidak ditanyakan: hook `core` (pindah sesi) muncul di prompt
    owner tengah run; tidak ditanyakan karena prompt melanjutkan pekerjaan yang sama.

## Run 2026-12-25

Seven items in one group: four that report success with a wrong result or let one through
(A142, A139, A122, A151), the message A139 starts from (A138), and two small ones in A151's
code (A152, A153). Phase 2 unattended after the opening answer, across as many sessions as
it needs, from the first step not ticked below. The rest of `## Open` is out (*Items*).
`upstream/main` has no commit `ad25` lacks (fetched 2026-12-25), so no update is in it.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the
  run's: the option that keeps the server's checks honest and its results true, the smaller
  change when two are equal, written into its item as "Decided <date> by the run, not the
  owner: ..., because ..." and listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument; a
  result made smaller by default, not behind a flag. The listing is measured before and
  after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from `server/` in the venv).
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that
  finds no way, stays Open with what was tried written into it, its partial code in a stash
  named for it (`git stash push -m "run 2026-12-25 <code>" -- <files>`), and the run goes
  on. A permission prompt or a dialog nobody answers is the one thing it cannot pass: it
  writes where it stood below and stops, the steps that need no Altium going on first.
- **One subagent per checklist line**, the main session thin; serial, one at a time in the
  main tree on `ad25`, never beside a live test or the scenario test. Models: Sonnet for
  A142, A122, and A152 with A153; the default model for A138 with A139, for A151 and for
  the check's sort. The tests and the release are the main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-01.md`, read with this run's
  date and section and the new session's scratchpad in place of the old ones it names.
  A figure here that disagrees with the code or Altium: the code and Altium win, and it
  says so.
- **Altium's restart** is the main session's (`restart_altium.ps1` in the same folder,
  which hashes the projects' files before and compares them after): when it hangs, when X2
  is over 2.5 GB, or when the host is under about 450 MB free. Before it, `modflag.py`
  there lists the modified documents: one that no test made is the owner's, and there is no
  restart then. The save dialog is answered Save None only when all it lists are the tests'
  documents.
- **The group**: the offline tests in full (`.github/workflows/tests.yml`), then live, one
  class per call in the foreground, `test_live_schematic_data_message`, `test_live_drc`,
  `test_live_query_compiler_dialog`, `test_live_route_layers`, `test_live_replace_component`
  and `test_live_replace_wires`, with any new module; the release by `CLAUDE.md`, *Release
  and run*, steps 1 to 5, registered in every project that registers it (two on 2026-12-25);
  then the check. At most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at
  the release.

### The check

A headless session in `C:\Users\Ahmad Aziz\Data\Project\claude_altium`, as the backlog
plugin's `skills/run/check.md` runs it. Under 1.5 GB free, Altium is restarted first, as
above; still under it, the check starts anyway, written on its line. Altium is started from
`C:\Program Files\Altium\AD25\X2.EXE` and left to finish loading.

The launcher is `%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after
`check_20261206-133918.ps1` there (its `-Resume` for a resume), started detached by
`Start-Process`, for which a permission rule stands. It runs, from the test project,
`claude -p "<sentence>" --session-id <uuid> --permission-mode auto --allowedTools mcp__altium-mcp --add-dir "C:\Users\Ahmad Aziz\Data\Project\altium-mcp" --output-format json`,
and ends with an `EXIT <code>` line. The last check of Run 2026-12-01 took 14 minutes.

The sentence: `Uji skenario release <v>-<stamp> (A142, A138, A139, A122, A151, A152, A153),
menurut reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status,
get_project_info, get_board_summary). A142: dua project terbuka dengan designator yang sama,
yang kedua di-compile sementara board project pertama di depan; apakah hasil
get_schematic_data menyebut project yang dibaca. A138: run_drc dengan filter rules di salinan
board yang file tersimpannya punya scope rule yang tidak bisa dikompilasi. A139: kotak lain
yang muncul saat run_drc, kalau bisa dibuat, dijawab lewat answer_altium_message; filter, ran
dan report di balasannya, dan file report di folder board. A122: route_path dengan via yang
lubangnya tidak lebih kecil dari diameternya, dari argumen dan dari rule; isi board
sesudahnya. A151: replace_component dengan power port, port, atau net label saja di ujung
wire; netlist sebelum dan sesudah, dan check_schematic. A152: dry run part yang di-mirror.
A153: dua belas part dalam satu panggilan, ukuran balasannya (dulu 29.000 karakter), dan
apakah ada yang hilang yang dibutuhkan pembaca. Mesin ini dua monitor: dialog Altium muncul
di layar laptop. Skenario baru ditulis ke prosedur dengan baseline-nya. Finding ke
findings.md fork, baris hasil dan pemetaan di prosedur; jangan commit. Tutup semua dokumen
uji tanpa simpan di akhir. Akhiri dengan laporan sepuluh baris: tiap item lolos atau gagal,
finding baru.`

What it finds goes four ways: **held**, the item to `closed_items.md` with a `Held` line,
but A151 and A152, which go with A148's upstream PR: a `Checked` line, still Waiting,
`proof: the upstream PR, not sent yet`; **a fix not holding**, back under `## Open`, fixed
and checked again while a round is left; **a new point, small and in these files**, a new
item, its own test its proof; **a new point needing the owner**, a new Open item for the
owner.

### Items

- **A142** (Sonnet). `GetSchematicData` (`schematic_utils.pas`) reads `DM_FocusedProject`:
  its reply gains the project's path, and `get_schematic_data` (`main.py`) gives it as
  `project_path` at the top of the result, components found or not. The description says in
  one line that the focused project is read, and that `focus_document` changes it. Test to
  start from: two projects open that share a designator, the second compiled, the first
  one's board in front; the result names the first. The empty read's message (A67 (g), A132)
  stays. Not done: a `project_path` argument, a change of focus.
- **A138 with A139** (default model). (1) `run_drc` answers the query compiler's box itself:
  a `#32770` window of Altium's whose text ends in "Continue execution?", while its own
  check runs, gets Cancel each time it comes, up to a cap; any other box is left as now.
  The result gives a warning with the box's text: a rule scope did not compile, so that rule
  cannot be taken as checked; the rule is named only if Altium's text or the board tells
  which. `pcb_query.watch_errors` answers the same box already. (2) What `run_drc` does with
  its reply after the bridge (`ran`, the filters, `report`, the report's files and document
  removed) becomes a function of its own, and a `run_drc` left waiting on another message
  has its reply go through it in `answer_altium_message`, both where the button is pressed
  and where the listing finds the reply in. The dialog driver ends with the first call, so
  `ran` is judged again then, never assumed. Test to start from: A138's saved bad scope with
  `rules=` given (`test_live_query_compiler_dialog` makes such a board); offline, a waiting
  `run_drc` reply answered. Files: `main.py`, `drc.py`, `altium_messages.py`.
- **A122** (Sonnet). `route_path` refuses a via whose hole is not smaller than its diameter,
  with both values and where each came from. Both given: refused before Altium, a dry run
  too, as `_route_params` (`main.py`) and `pcb_edit.changes` do for other tools. From the
  board's via style rule, or one of each: `GeoRoute` (`pcb_utils.pas`) knows them only once
  the via is on the board, so the route is taken off again in the same undo step, nothing
  left. Test to start from: a copy board whose rule prefers a hole as large as the via; the
  board's vias counted by script before and after. A dry run does not read the rule: its
  plan says no via size, as now.
- **A151** (default model). A probe first: a power port, a port, and a net label, each alone
  right on a pin's end, compiled; which of them holds the net. Those that do count at the
  stub's far end as a wire or a pin does (`HeldThere`), and the stub is removed; those that
  do not are kept, the reason naming what is there. Found for none: A151 stays Open, what
  was tried written into it. Test to start from: a power port alone at the far end in
  `test_live_replace_wires`, the netlist the same before and after, the saved file with no
  dangling wire. File: `schematic_utils.pas`.
- **A152 with A153** (Sonnet; offline but for one live pass), after A151. In
  `sch_edit.replace_report`: the four wire lists null in a mirrored part's dry run (A152).
  Else an empty list is left out; a pin with the same place, direction and name is only
  counted (`pins_unchanged`); `pin_spacing` gives only the pairs that changed,
  `spacing_changed` staying; `shown_texts` only the texts in `overlapping_texts`. No warning
  goes. The description's lines on them (`main.py`, `edit_schematic`) follow, no longer than
  now. Test to start from: `test_sch_edit`'s cases, and the size of a reply for a part of
  ten pins, one moved, before and after.
- **A154 with A155** (Sonnet), found by the check. (1) `route_path` with `undo_on_violation`
  leaves nothing changed on the net: confirm that `AnalyzeNet` after the route is what splits
  its other tracks, then leave it out when the route was taken off. (2) The refusal of a via
  with no ring names the value asked for, the argument's or the rule's, not the via's after
  Altium raised it, and the board's modified flag is put back as found when nothing was left
  on it. Test to start from: live, on a copy of Altium's larger example board, the net's
  tracks counted by script before and after a route taken off by `undo_on_violation`; and the
  message's values with `via_hole` alone and with `via_size` alone, the flag read before and
  after. Files: `pcb_utils.pas`, `main.py`.
- **A156 with A157** (Sonnet), found by the check. (1) `scope_warning` says "at least one
  rule", and the description's line on it follows, no longer than now. (2) Only a report
  written since the check began is taken as its own, in every call and not only a resumed one.
  Test to start from: offline first (`test_drc`), an earlier report made within 2 s before the
  call and the warning's text; then a live run of `LiveDrcTest` and `DrcCompilerBoxTest`.
  Files: `drc.py`, `main.py`.
- **Out of this run**: every other open item, among them those marked for the next run (A31
  to A34, A39, A43), as the owner agreed to these seven; the upstream PRs of A1, A2, A7,
  A148 and A149, which wait for the owner's word.

### Lessons

- Run 2026-12-01's *Lessons* (`closed_items.md`) hold: read what a tool did from Altium or
  the saved file, not from its result; a costly setup once per class; every document a test
  made closed unsaved, none left without a path; a fix's live tests once, after it is whole.
- This machine has two monitors: Altium's dialogs come up on the laptop's screen.
- A live test past its call's timeout goes on in the background: the next one is started only
  when no `unittest` process is left. Two at once lost a script's reply, and the one left
  waiting cancelled the other's dialogs (`AnswerTest` 0/4 beside it, 4/4 alone).
  `LiveRouteLayersTest` takes over 180 s: one or two of its tests per call.

### Opening answer

The owner, 2026-12-25, in one question of four:

- Grants: "Semua, fase 2 sesi baru", the option that read: "Commit per item, push ad25,
  folder release + venv, daftar ulang altium-mcp di semua project yang memakainya (sekarang
  clove sorter dan claude_altium), tag build-*, halaman release di fork, uji skenario
  headless (claude -p, di-stop/resume kalau macet), commit entry uji skenario tanpa nanya,
  restart X2.EXE kalau hang atau memori kurang (dokumen lo yang belum disimpan: tidak
  di-restart), dialog simpan dijawab Save None hanya untuk dokumen buatan tes. Satu subagent
  per item. Tanpa PR."
- A138, A139: "Cancel otomatis + balasan dirapikan".
- A142: "Sebut project di hasil". Turned down: a `project_path` argument.
- Extras: A153 and A152, both taken.

No other plugin's hook asked a question at this session's start; the run keeps no timer.

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] A142: committed cab306c; 124k tokens, 7 min, 34 calls (Sonnet)
- [x] A138 and A139: committed fc963cc; 222k tokens, 17 min, 42 calls (default model)
- [x] A122: committed 4a0e25e; 127k tokens, 11 min, 34 calls (Sonnet)
- [x] A151: committed d3118f2; 100k tokens, 7 min, 17 calls (default model)
- [x] A152 and A153: committed ea314d4; 99k tokens, 5 min, 18 calls (Sonnet)
- [x] Group 1: tests and release (build: `0.8.1-20261226-004526`, commit 7f43846): offline 1075/1075, live
  53/53 with `AnswerTest` of `test_live_windows` too (A139), one class per call; Altium restarted
  three times, no project file changed; the listing 230,343 to 230,740 characters; registered in
  both projects, tag and release page made
- [x] Group 1: check (session id: dc98a558-f99d-4ffc-8362-be605c6fd74a, launcher
  `check_20261226-004526.ps1`, 1,435 MB free after a restart), its outcome sorted: one run, no
  resume, 11 min, 93 turns, no error; held A142, A138, A122, A151, A152 and A153; A139 not
  covered; new A154 to A157; entry committed f34e8fe
- [x] A154 and A155: committed 3e7aa03; 113k tokens, 7 min, 23 calls (Sonnet); a placed route split them too
- [x] A156 and A157: committed 1190ade; 126k tokens, 12 min, 28 calls (Sonnet)
- [x] Group 1 again (2): tests and release (build: `0.8.1-20261226-013137`, commit d27cfd7): offline 1079/1079,
  live 33/33 on the changed code (`test_live_route_layers` 11, `test_live_drc` 20,
  `test_live_query_compiler_dialog` 2); the listing 230,739 characters; registered in both
  projects, tag and release page made; their own tests the proof, the check not run again
- [x] The report
  - Run 2026-12-25 selesai 2026-12-26, satu sesi fase 2: tujuh item plus empat temuan ujinya,
    dua release, satu uji skenario.
  - Closed, lolos uji skenario: A142, A138, A122, A153. Closed dengan tesnya sendiri (ada di
    `build-20261226-013137`): A154, A155, A156, A157.
  - Waiting: A151 (`d3118f2`) dan A152 (`ea314d4`), lolos uji skenario, menunggu PR upstream
    bersama A148 dan A149; A139 (`fc963cc`), tes live-nya lolos, uji skenario tidak bisa
    memunculkan kotak lain saat `run_drc`, menunggu sesi yang ketemu kotak seperti itu.
  - Baru, untuk owner: A158 (PR upstream untuk `route_path`), A105 (i) (indentasi balasan).
  - Keputusan run (baris "Decided ... by the run" di itemnya): A142 deskripsinya tidak
    menyebut `focus_document`, karena bukan tool; A138 Cancel sejak skrip mulai, paling banyak
    20 kotak, rule tidak disebut; A139 `ran` true hanya kalau ada report baru, dan buktinya
    diganti; A122 tanpa `AnalyzeNet` sesudah tolakan; A151 alasan menyebut apa yang tidak ada;
    A152 dan A153 semua daftar kosong dihilangkan, null tetap; A154 sampai A157 masuk run; A157
    kelonggaran 2 detik tetap; putaran kedua tanpa uji skenario ulang.
  - Model sesuai plan, tidak ada yang pindah. Langkah tambahan: A154 dengan A155, A156 dengan
    A157, dan release putaran kedua.
  - Release: `0.8.1-20261226-004526` (uji skenario: enam lolos, A139 tidak teruji, empat
    temuan baru) lalu `0.8.1-20261226-013137`. Listing tool 230,343 lalu 230,739 karakter.
  - Biaya: subagent item 124k, 222k, 127k, 100k, 99k, 113k dan 126k token (5 sampai 17 menit),
    sort 131k; uji skenario 11 menit, 93 giliran. Altium di-restart lima kali, tidak ada file
    project yang berubah.
  - Tidak dijalankan: kasus `route_path` di `test_live_other_documents_unmodified` sesudah A154
    (dilewati selama dokumen lain terbuka), dan cek singkat di sesi baru untuk build kedua.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.

## Run 2026-12-26

Twenty points in two groups: first the results that are wrong or mislead (A97, A121, A125,
A95 in part, A105 (e), A107 in part, A79, A80, A133, A143 (a), A86), then the replies that
return more than a caller reads (A105 (a), (b), (c), (f), (i), A39, A43). Phase 2 unattended
after the opening answer, across as many sessions as it needs, from the first step not ticked
below. `upstream/main` has no commit `ad25` lacks (fetched 2026-12-26), so no update is in it.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the
  run's: the option that keeps the server's checks honest and its results true, the smaller
  change when two are equal, written into its item as "Decided <date> by the run, not the
  owner: ..., because ..." and listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument; a
  result made smaller by default, not behind a flag. The listing is measured before and
  after each group (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from `server/` in the
  venv).
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that
  finds no way, stays Open with what was tried written into it, its partial code in a stash
  named for it (`git stash push -m "run 2026-12-26 <code>" -- <files>`), and the run goes
  on. A permission prompt or a dialog nobody answers is the one thing it cannot pass: it
  writes where it stood below and stops, the steps that need no Altium going on first.
- **One subagent per checklist line**, the main session thin; serial, one at a time in the
  main tree on `ad25`, never beside a live test or a scenario test. Models: the default model
  for A97, for A133 with A143, for A105 (c) and for each check's sort; Sonnet for the rest.
  The tests and the releases are the main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-25.md`, read with this run's
  date and section and the new session's scratchpad in place of the old ones it names.
  A figure here that disagrees with the code or Altium: the code and Altium win, and it
  says so.
- **Altium's restart** is the main session's (`restart_altium.ps1` in the same folder,
  which hashes the projects' files before and compares them after): when it hangs, when X2
  is over 2.5 GB, or when the host is under about 450 MB free. Before it, `modflag.py`
  there lists the modified documents: one that no test made is the owner's, and there is no
  restart then. The save dialog is answered Save None only when all it lists are the tests'
  documents.
- **Per group**: the offline tests in full (`.github/workflows/tests.yml`), then the group's
  live modules, one class per call in the foreground, with any new module; the release by
  `CLAUDE.md`, *Release and run*, steps 1 to 5, registered in every project that registers
  it; then the check. At most two rounds of these per group. Group 2 starts once group 1's
  check is sorted.
  - Group 1 live: `test_live_drc`, `test_live_designator_visibility`,
    `test_live_symbol_footprint`, `test_live_build_focus`, `test_live_screenshot_fit`,
    `test_live_screenshot_view_document`, `test_live_layout`.
  - Group 2 live: `test_live_drc`, `test_live_layout`, `test_live_unrouted`,
    `test_live_outjob_writer`, `test_live_set_layer_stackup`, `test_live_replace_component`,
    `test_live_region_kind` (A161, added after group 1's check).
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at
  the release. No pull request in this run.

### The check

As in the run of 2026-12-25 (`closed_items.md`, its *The check*): a headless session in the
test project, by the backlog plugin's `skills/run/check.md`. Under 1.5 GB free, Altium is
restarted first, as above; still under it, the check starts anyway, written on its line.
Altium is started from `C:\Program Files\Altium\AD25\X2.EXE` and left to finish loading. The
launcher is `%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after
`check_20261226-004526.ps1` there (its flags, its `-Resume`, its `EXIT <code>` line) with a new
session id, started detached by `Start-Process`, for which a permission rule stands. The last
check took 11 minutes.

**Group 1's sentence**: `Uji skenario release <v>-<stamp> (A97, A121, A125, A95, A105 (e),
A107, A79, A80, A133, A143, A86), menurut reports/uji-skenario.md. Tanpa nanya apa-apa. Cek
singkat dulu (get_server_status, get_project_info, get_board_summary). A97: check_placement di
board yang part-nya rapat: pasangan yang kotaknya tumpang tindih tapi jaraknya cukup, pasangan
yang benar-benar kurang jarak, layer dan jenis objek yang disebut, lalu tanpa designator dan
tanpa seleksi; bandingkan jaraknya dengan ukuran sendiri lewat skrip. A121: render_pcb dan
objects_in_area di board yang punya region bukan tembaga seukuran outline di Multi Layer. A125:
query_objects di board yang punya differential pair. A95: run_drc dengan rules satu rule
clearance di board yang belum di-route sampai batas 500 kena; apakah hasilnya bilang rule itu
belum dicek. A105 (e): auto_place_silkscreen dengan unhide_all false di board yang sebagian
designator-nya tersembunyi; jumlah yang ditempatkan. A107: get_component_property_values untuk
properti yang ada dan yang tidak ada. A79: create_schematic_symbol dengan nama footprint yang
huruf besar kecilnya beda dari library; nama di library tersimpan. A80: build_schematic ke
project yang sedang fokus dan ke project lain. A133: get_screenshot document waktu jendela atau
preview taskbar program lain menutupi area; jangan tampilkan atau simpan isi jendela itu. A143:
get_screenshot document waktu Altium di-minimize. A86: argumen salah ketik di beberapa tool,
juga panggilan yang benar dengan daftar dan angka sebagai teks.` followed by the closing part of
the 2026-12-25 launcher's sentence, from `Mesin ini dua monitor` to its end.

**Group 2's sentence**: `Uji skenario release <v>-<stamp> (A105, A39, A43), menurut
reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status,
get_project_info, get_board_summary). Untuk tiap tool: ukuran balasan dalam karakter di release
sebelumnya (dari record item atau temuan) dan di release ini, dan apakah ada yang hilang yang
dibutuhkan pembaca. A105 (i): balasan beberapa tool tetap JSON yang sah dan isinya sama. A105
(a): place_components dengan puluhan part, dengan designator yang tidak ada, dan dengan part
yang posisi akhirnya beda dari permintaan. A105 (b): get_component_pins untuk part seratus pin.
A105 (c): run_drc di board dengan banyak violation, tanpa filter, dengan rules, dan dengan
max_violations diisi; jumlah per rule cocok dengan report Altium. A105 (f):
get_unrouted_connections dengan max_connections 5. A39: write_outjob dengan preset,
get_outjob_settings, dan set_pcb_layer_stackup yang sama persis dan yang tidak sama dengan
permintaan. A43: search_dblib dengan hasil tepat max_rows dan lebih dari itu.` and the same
closing part.

Group 2's sentence also names A159, A160, A161 and A107 (added 2026-12-26, from group 1's
check), with this text before the closing part: `A160: run_drc dengan rules yang salah ketik
di samping yang benar, di cek yang selesai dan yang berhenti di batas 500; lalu tanpa rules
di board yang berhenti di batas. A161: query_objects All dan differential pair, namanya.
A107: get_component_property_values dengan huruf besar kecil yang beda. A162:
place_components dengan rotasi negatif.`

What a check finds goes four ways: **held**, the item to `closed_items.md` with a `Held` line,
an item with parts left staying Open with the line; **a fix not holding**, back under
`## Open`, fixed and checked again while a round is left; **a new point, small and in these
files**, a new item, its own test its proof; **a new point needing the owner**, a new Open
item for the owner.

### Items

**Group 1, results that are wrong or mislead**

- **A97** (default model). In `CheckPlacement` (`pcb_utils.pas`) a violation is a pair whose
  measured distance is under the clearance, whether the boxes overlap or not. A pair whose
  boxes overlap with enough distance is not dropped, since a part inside another's outline can
  be a real collision: it goes, with its distance, into a short list of its own beside the
  violations, not counted in `violation_count`. Each violation names the layer and kind of the
  two nearest primitives, which `ComponentMinDistance` already finds. No designators and
  nothing selected checks the whole board, where it now answers an error; first measured on
  Altium's larger example board against the 120 s reply limit, and where it does not fit, the
  error stays and says to name the parts. Test to start from: a copy board with one pair boxed
  over each other at more than the clearance and one pair under it, the distances measured by
  a script. Files: `pcb_utils.pas`, `main.py`.
- **A121 with A125** (Sonnet). The area record (`GeoObjectRecord`'s region line,
  `pcb_utils.pas`) carries the region's `Kind`; `objects_in_area` names it only when it is not
  copper, and `render_pcb` leaves such a region out of the picture and of `drawn`.
  `QueryKindName` names a differential pair, and the 3D body that A118 met as "object 12".
  Test to start from: a copy board given a region of kind 3 the size of its outline, the
  picture's colours counted with and without it. Files: `pcb_utils.pas`, `pcb_geometry.py`,
  `render.py`.
- **A95 in part, with A105 (e)** (Sonnet). (1) `run_drc` with `rules`, its report `stopped`:
  a rule asked for that has no line in the report is named as not reached, and its count not
  given as a result. (2) `auto_place_silkscreen` with `unhide_all` false leaves hidden
  designators out of `placed_count` and gives them as a count. Test to start from: offline, a
  stopped report with no block for the rule asked for (`test_drc`); live, a board with some
  designators hidden. Files: `drc.py`, `main.py`, `silk_autoplacer.pas`. A95 stays Open for
  its other parts.
- **A107 in part, with A79 and A80** (Sonnet). (1) `get_component_property_values`, when no
  part has the property, answers that it read the board and which properties the board's parts
  have, not `[]`. (2) `symbol_footprint.py`'s `locate` gives back the name as the library
  spells it, and both fills write it. (3) No `detached_from` when it is the target project.
  Test to start from: offline for (1) and (2), a library holding the name in another case;
  live for (3), `test_live_build_focus`. Files: `main.py`, `symbol_footprint.py`,
  `pcblib_file.py`. A107 stays Open for `get_schematic_data`.
- **A133 with A143 (a)** (default model). The guard is there already
  (`screenshot_target.covering`, before and after the copy) and was in the build that let the
  picture through, so a probe first: whether a taskbar preview is missing from
  `_windows_above`'s walk (`GetWindow` upwards from Altium's frame) or came between the two
  looks, with a window of the test's own first. Found: the capture is refused as for any other
  window. Not found: A133 stays Open, what was tried written into it. A minimized Altium is
  named so by the `document:` target, `get_altium_windows` and `dismiss_dialog`, not "No Altium
  window found". No picture of another program's window is kept. Files: `main.py`,
  `screenshot_target.py`. A143 stays Open for (b).
- **A86** (Sonnet). Set in `_tool` (`main.py`), once for every tool: the argument model
  refuses a name it does not have, the message naming it and the tool's own arguments. Tried
  2026-12-26 on a toy server with the pinned `mcp` 1.30.0: `extra` "forbid" with
  `model_rebuild(force=True)` refuses, takes a right call as before, and leaves the tool's
  schema unchanged. Test to start from: offline, a misspelt argument to a registered tool, and
  the listing's size before and after.

**Group 2, replies smaller by default**

- **A105 (i)** (Sonnet). `_tool` registers a wrapper that sends a JSON text reply without
  indentation; the 118 `indent=2` stay as they are, so an upstream merge stays easy, and a
  call from one tool's function to another is not wrapped. A reply that is not JSON, and the
  picture in a mixed reply, go through untouched. Test to start from: offline, a tool's reply
  through `call_tool`, equal in content and smaller. File: `main.py`.
- **A105 (a), (b), (f)** (Sonnet), after (i). (a) `place_components` gives the count, the
  designators missing, and only the parts whose place, rotation or side differs from what was
  asked. (f) `get_unrouted_connections` gives the ten nets with most connections and how many
  nets there are. (b) `get_component_pins` measured again after (i) on a part of about a
  hundred pins, and changed only where fields repeat on every pin; the figures written into
  the item either way. Files: `main.py`, `pcb_utils.pas` if (b) needs it.
- **A105 (c)** (default model). `run_drc` without a filter lists at most three violations a
  rule, `listed_by_rule` and the report giving the counts; with `rules`, `nets`, `area`, or
  `max_violations` given, the list is as now. `max_violations`' default becomes "not given",
  no new argument, and the description's lines on it follow, no longer than now. Test to start
  from: offline, a reply of many violations of two rules. Files: `drc.py`, `main.py`.
- **A39 with A43** (Sonnet). A run of plotted layers is written as a range (Mid Layer 1 to 30),
  nothing lost, in `write_outjob` and `get_outjob_settings`; `set_pcb_layer_stackup` gives
  `stack` only where it differs from `requested`. `search_dblib` reads one row more than
  `max_rows`, gives `max_rows`, and says more exist only when that row was there; `tables`
  stays out of a search's reply. Test to start from: offline, the preset's reply size and a
  table with exactly `max_rows` matches. Files: `outjob_parser.py`, `outjob_writer.py`,
  `dblib_search.py`, `main.py`.
- **A160 with A163** (default model), after A105 (c), which changes the same code; A160 from
  group 1's check, A163 (a value in both units) seen in A105 (c)'s step. (a) A name in `rules` that matches no rule on the board, by kind or by name, is
  named in the reply as such, finished check or stopped, not in `rules_not_reached`, and its
  count is not given as a result. (b) A stopped check without `rules` names the board's
  enabled rules that have no line in the report, or gives their count if that is long. Files:
  `drc.py`, `main.py`.
- **A159 (the description) with A161 and A107 (the property's case)** (Sonnet), from group
  1's check. `check_placement`'s description says what is measured (objects on one layer, and
  a through-hole pad with copper) and names `check_silkscreen`, for designators only (A159's
  last paragraph); no longer than now. `query_objects` gives a differential pair's name, and
  "object 0" is probed, then named or left out of `by_kind`, whichever is true.
  `get_component_property_values` matches the property's name without regard to case. Files:
  `main.py`, `pcb_utils.pas`. A159 stays Open for measuring across layers, A107 for
  `get_schematic_data`.
  **A162** goes with them, found by the step of A105 (a): a negative rotation taken modulo 360.
  First of all the live tests' `new_board()` (`tests/live_altium.py`), a commit of its own: the
  board is taken out of the project it landed in and that project's modified flag put back as
  found (*Lessons*), tried with a project of the test's own in focus.
- **A165, A166 and A167** (Sonnet), from group 2's check; test first, no new argument.
  A165: `place_components` names a designator given twice, compares the last entry's values
  and counts the part once; the call is not refused. A166: `get_component_pins`' `every_pin`
  holds the value most pins have, a pin that differs keeps its own field, and the reply or the
  description says that a pin's own field wins. A167: `run_drc` gives each rule's count and
  says the list is cut whenever it leaves violations out, and takes the mils Altium wrote where
  both units are there. Test to start from: offline, a designator in two entries, a part with
  two pads of another size, a list cut by `max_violations` alone, and a violation in both
  units. Files: `main.py`, `drc.py`.

**Out of this run**: every other open item, among them those that stall or confuse a session
(A31 to A34, A61, A81, A106), which the plan offered as a third group and did not recommend.

### Lessons

- The *Lessons* of the runs of 2026-12-01 and 2026-12-25 (`closed_items.md`) hold: read what a
  tool did from Altium or the saved file, not from its result; a costly setup once per class;
  every document a test made closed unsaved; two monitors, Altium's dialogs on the laptop's
  screen; the next live test only when no `unittest` process is left.

- A live test's `new_board()` puts its board into whatever project has the focus, and closing the
  board leaves the entry there: one of the owner's projects open in Altium was left marked
  modified, with two test boards in its list, nothing on disk changed (seen 2026-12-26 13:13,
  after the step of A105 (a)). It is left as it is, Altium not restarted while it is marked, and
  the helper is fixed in the step of A159. Until then no test that calls it runs. The modified
  flags are read after every step, not only before a restart.

- Altium's own process is not all it holds: 69 `CefSharp.BrowserSubprocess` of its children held
  4 GB after an hour of live tests, X2 itself 2.3 GB, so the host ran out (449 MB free) while X2
  was under its limit. Only a restart gives it back. The host's free memory is read before each
  live call, with the count of those children.

- An offline try-out that fakes `execute_command` alone still reaches Altium: `run_altium_script`
  starts it by itself. Four helper calls ran that way in the step of A159, which was to call
  nothing. A check of a live test's code without Altium loads the module, never calls it.

### Opening answer

The owner, 2026-12-26, on the written plan, which held five questions with a recommendation for
each: "Start the plan", the plan not changed. So each recommendation is taken:

- Scope: groups 1 and 2. Not taken: group 1 alone, or a third group (A33, A32 (c) and (d),
  A106, A81, A61).
- Grants, "sama seperti run 2026-12-25, untuk semua grup": "commit per langkah, push `ad25`,
  folder release dan venv, daftar ulang di semua project yang memakai `altium-mcp`, tag
  `build-*`, halaman release di fork, uji skenario headless (boleh di-stop dan di-resume),
  commit entry ujinya, restart Altium kalau hang atau memori kurang, kecuali ada dokumen lo
  yang belum disimpan. Save None hanya untuk dokumen buatan tes." One subagent per step. No
  pull request.
- A97 and A105 (c) change their results' default shape: both.
- Closed with no code: A51, A76, A130. A11 parked until upstream's PR #97 is settled.
- Phase 2 in a new session.

The run keeps no timer.

### Where the run stands

Not blocked. The stops of 2026-12-26 14:00 and 18:17 were one: Altium was over its memory limit
and a project of the owner's was marked modified. The owner saved that project and closed Altium
(18:33). It was started again and the live classes left were run. For the report: the saved
project still lists one of the two test boards, a file that is not on disk. It is the owner's
project, so the run leaves it.

- [x] Phase 1: the opening question asked and answered
- [x] A97: committed 344d67c; 176k tokens, 14 min, 42 calls (default model)
- [x] A121 and A125: committed 104fe93; 174k tokens, 17 min, 41 calls (Sonnet), a short second round for the other kinds in it
- [x] A95 (the rules not reached) and A105 (e): committed c288fb2; 158k tokens, 15 min, 35 calls (Sonnet); the plan's "a rule with no line" was not enough, a 0 is unknown too
- [x] A107 (the property values), A79 and A80: committed 2b4d8dd; 125k tokens, 9 min, 34 calls (Sonnet)
- [x] A133 and A143 (a): committed 154c5b2; 182k tokens, 15 min, 51 calls (default model); `test_live_screenshot_fit` 0/2 on the old code too, as since the update
- [x] A86: committed ff708e4; 99k tokens, 3 min, 17 calls (Sonnet)
- [x] Group 1: tests and release (build: `0.8.1-20261226-124120`, commit 50a33d0):
  offline 1093/1093 in three parts; live 63/63, one class per call (`test_live_drc` 21,
  `test_live_symbol_footprint` 11, `test_live_build_focus` 5, `test_live_check_placement` 5,
  `test_live_silk_vias` 5, `test_live_region_kind` 4, `test_live_screenshot_covered` 4,
  `test_live_designator_visibility`, `test_live_layout`, `test_live_screenshot_view_document` and
  `test_live_query_compiler_dialog` 2 each), and `test_live_screenshot_fit` 0/2 as since the
  update; the listing 230,739 to 231,177 characters;
  registered in both projects, tag and release page made
- [x] Group 1: check (session id: 2f2eaf7e-458e-4e70-9e24-7f8b33fdc23e, launcher
  `check_20261226-124120.ps1` in `%LOCALAPPDATA%\altium-mcp\checks`), its outcome sorted;
  one run, no resume, 12 min, 136 turns, 1,209 MB free after a restart; held all eleven (A95,
  A105, A107 and A143 in the parts built); new A159 to A161 and a part of A107, into group 2;
  entry committed 6c6fdd9, sort 133k tokens, 2 min
- [x] A105 (i): committed 1f45b2e; 99k tokens, 3 min, 20 calls (Sonnet)
- [x] A105 (a), (b) and (f): committed 6f260f1; 156k tokens, 9 min, 33 calls (Sonnet)
- [x] A105 (c): committed e4f16a5; 151k tokens, 14 min, 39 calls (default model)
- [x] A39 and A43: committed e0b611d; 160k tokens, 6 min, 32 calls (Sonnet); offline only, its two live modules with the group's
- [x] A160 and A163: committed e2913fc; 225k tokens, 12 min, 39 calls, and a short second round (default model); live 2/3, the third's test corrected, rerun with the group's
- [x] A159 (the description), A161, A107 (the property's case) and A162: committed 08e4334; 192k tokens, 6 min, 33 calls (Sonnet); offline only, its live tests with the group's; the helper a commit before it
- [x] Group 2: tests and release (build: `0.8.1-20261226-185127`, commit a1a174e):
  offline 1129/1129; live 69/69, one leg per call (`test_live_drc` 25, `test_live_replace_wires`
  14, `test_live_unrouted` 11, `test_live_region_kind`, `test_live_replace_component` and
  `test_live_set_layer_stackup` 4 each, `test_live_layout` 3, `test_live_layer_stackup` 2,
  `test_live_new_board` and `test_live_outjob_writer` 1 each), no document marked modified by the legs after the restart;
  the listing 231,177 to 230,889 characters; `test_live_new_board`'s setUp repaired first
  (be9ec8d; 92k tokens, 3 min, 19 calls, Sonnet), failing on the old helper;
  registered in both projects, tag and release page made
- [x] Group 2: check (session id: d47773de-870f-4fc9-a32e-fc8bd633d3bc, launcher
  `check_20261226-185127.ps1` in `%LOCALAPPDATA%\altium-mcp\checks`), its outcome sorted;
  started 2026-12-26 18:53, pid 21328, output `check_20261226-185127.out.txt` there;
  Altium restarted before it, 1,616 MB free; A159 and A163 added to its sentence;
  one run, no resume, 11 min, 107 turns, 1,616 MB free after a restart; held A39, A43, A160 to
  A163, A105 (i), (a), (c) and (f), A107 (the property's case) and A159 (the description),
  A105 (b) in part; new A165 to A167, into group 2; entry committed c6d9f08, sort 133k tokens, 3 min
- [x] A165, A166 and A167: committed e04a1b2; 151k tokens, 10 min, 34 calls (Sonnet); offline 1137/1137, live 16/16; their own tests the proof, the check not run again, released in the second round
- [x] Group 2 again (2): tests and release (build: `0.8.1-20261226-192029`, commit 76e2fd3); the round the plan leaves, as in the run of
  2026-12-25: offline 1137/1137, live 16/16 on the changed code (`LiveDrcTest` 12,
  `test_live_layout` 4); the listing 230,880 characters; registered in both
  projects, tag and release page made; their own tests the proof, the check not run again
- [x] The report
  - Run 2026-12-26 selesai hari itu juga, tiga sesi fase 2 (dua kali berhenti karena Altium
    kehabisan memori dan tidak boleh di-restart): dua puluh poin plus temuan ujinya, tiga
    release, dua uji skenario.
  - Closed, lolos uji skenario: A97, A121, A125, A79, A80, A133, A86 (grup 1); A39, A43, A160,
    A161, A162, A163 (grup 2). Closed dengan tesnya sendiri, ada di `build-20261226-192029`:
    A165, A166, A167. Closed di plan, tanpa kode: A51, A76, A130.
  - Tetap Open, bagian yang dikerjakan lolos: A95 (rule yang tidak sempat dicek), A105 ((a),
    (b), (c), (e), (f), (i); sisa (d), (g), (h)), A107 (nilai properti dan huruf besar
    kecilnya), A143 (a), A159 (deskripsinya).
  - Waiting dari run ini: tidak ada.
  - Baru, untuk owner: A159, apakah `check_placement` perlu mengukur antar-layer, karena itu
    mengubah apa yang dihitung pelanggaran; A164, `run_drc` memberi 0 untuk jenis rule yang
    tidak dicek batch DRC, belum dites.
  - Untuk owner: satu project milik owner menyimpan satu board tes di daftarnya (file-nya tidak
    ada di disk), dari helper tes yang sudah diperbaiki (`5414b65`). Run tidak mengubahnya.
  - Keputusan run (baris "Decided ... by the run" di itemnya): A95 angka 0 di cek yang
    berhenti berarti tidak diketahui; A105 (e) jumlah saja, nama hanya untuk designator yang
    ditanya; A105 (c) tiga terburuk per rule, plus `found_by_rule`; A39 ID layer dihilangkan,
    `stack` "as requested" kalau sama; A160 jenis rule batch DRC dibaca dari file board; A161
    "object 0" dihitung sebagai "no object kind", apa isinya belum diketahui; A162 rotasi
    negatif dihitung modulo 360; A166 "most pins" berarti lebih dari separuh; A159 sampai A163,
    bagian baru A107, dan A165 sampai A167 masuk grup 2.
  - Model sesuai plan. Langkah tambahan: A160 dengan A163, A159 dengan A161, A107 dan A162,
    A165 sampai A167, dan release putaran kedua grup 2 tanpa uji skenario ulang.
  - Release: `0.8.1-20261226-124120` (uji: semua lolos, temuan A159 sampai A161 dan bagian baru
    A107), `0.8.1-20261226-185127` (uji: semua lolos, A105 (b) sebagian, temuan A165 sampai
    A167), `0.8.1-20261226-192029`. Listing tool 230,739 menjadi 230,880 karakter.
  - Tes yang gagal: `test_live_screenshot_fit` 0/2 di grup 1, juga di kode sebelum run ini.
  - Biaya: ada di baris tiap langkah; subagent item 99k sampai 225k token, sort 133k dan 133k,
    uji skenario 12 dan 11 menit.
  - Tidak dijalankan: cek singkat di sesi baru untuk build terakhir.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.

## Run 2026-12-26, messages and focus

Six items in one group: results that mislead, and an Altium that hangs or does not answer
(A164, A33, A32 (a) to (e), A106, A81, A61). Phase 2 unattended after the opening answer,
across as many sessions as it needs, from the first step not ticked below. `upstream/main` has
no commit `ad25` lacks (fetched 2026-12-26), so no update is in it. Not the run of the same date
in `closed_items.md`, which is done.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the
  run's: the option that keeps the server's checks honest and its results true, the smaller
  change when two are equal, written into its item as "Decided <date> by the run, not the
  owner: ..., because ..." and listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument. The
  listing is measured before and after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from
  `server/` in the venv).
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that
  finds no way, stays Open with what was tried written into it, its partial code in a stash
  named for it (`git stash push -m "run messages-and-focus <code>" -- <files>`), and the run
  goes on. A permission prompt or a dialog nobody answers is the one thing it cannot pass: it
  writes where it stood below and stops, the steps that need no Altium going on first.
- **One subagent per checklist line**, the main session thin; serial, one at a time in the
  main tree on `ad25`, never beside a live test or a scenario test. Models: Sonnet for A164
  and for A106 with A81; the default model for the rest and for the check's sort. The tests
  and the release are the main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-26.md`, read with this run's
  section and the new session's scratchpad in place of the old ones it names. A figure here
  that disagrees with the code or Altium: the code and Altium win, and it says so.
- **Altium's restart** is the main session's (`restart_altium.ps1` in the same folder, which
  hashes the projects' files before and compares them after): when it hangs, when X2 is over
  2.5 GB, or when the host is under about 450 MB free. Before it, `modflag.py` there lists the
  modified documents: one that no test made is the owner's, and there is no restart then. The
  save dialog is answered Save None only when all it lists are the tests' documents.
- **The group**: the offline tests in full (`.github/workflows/tests.yml`), then the live
  modules, one class per call in the foreground: `test_live_drc`, `test_live_windows`,
  `test_live_script_wedge`, `test_live_query_compiler_dialog`, `test_live_resident`,
  `test_live_build_focus`, `test_live_edit_nothing_applied`, `test_live_open_schlib`,
  `test_live_schematic_data_message`, and the new ones; the release by `CLAUDE.md`, *Release
  and run*, steps 1 to 5, registered in every project that registers it; then the check. At
  most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at
  the release. No pull request in this run.

### The check

As in the runs of 2026-12-25 and 2026-12-26 (`closed_items.md`, *The check*): a headless
session in the test project, by the backlog plugin's `skills/run/check.md`. Under 1.5 GB free,
Altium is restarted first, as above; still under it, the check starts anyway, written on its
line. Altium is started from `C:\Program Files\Altium\AD25\X2.EXE` and left to finish loading.
The launcher is `%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after
`check_20261226-185127.ps1` there (its flags, its `-Resume`, its `EXIT <code>` line) with a new
session id, started detached by `Start-Process`, for which a permission rule stands. The last
check took 11 minutes.

**The sentence**: `Uji skenario release <v>-<stamp> (A164, A33, A32, A106, A81, A61), menurut
reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status,
get_project_info, get_board_summary). A164: run_drc dengan rules yang menyebut jenis rule yang
aktif tapi tidak dicek batch DRC board itu (hole size di salinan board contoh yang file-nya
tidak mencantumkan jenis itu), lalu jenis yang dicek dan bersih, lalu tanpa rules. A33: pesan
OK saja sudah terbuka (dari skrip) sebelum get_board_summary; apa yang disebut, apakah kotaknya
hilang, dan apakah call kedua jalan. A32: run_altium_script dengan MessageDlg Yes/No: (a) apakah
pesannya dibiarkan terbuka dan disebut, (b) call lain selama pesan itu terbuka, (c)
timeout_seconds pendek, (d) answer_altium_message lalu hasil skripnya; juga ShowMessage OK saja,
dan (e) skrip yang mati karena access violation, berapa lama call-nya. A106: get_server_status
waktu Altium sibuk dan waktu bebas. A81: list_open_documents, dan teks penolakan batas memori
kalau tercapai (jangan sengaja menghabiskan memori). A61: edit_schematic place_component dari
.SchLib yang sudah terbuka dan yang belum, move_component, build_schematic waktu dokumen project
lain di depan, dan get_schematic_data dengan satu sheet tertutup; dokumen yang di depan, seleksi,
dan daftar dokumen terbuka sebelum dan sesudah.` followed by the closing part of
`check_20261226-185127.ps1`'s sentence, from `Mesin ini dua monitor` to its end.

What the check finds goes four ways: **held**, the item to `closed_items.md` with a `Held`
line, an item with parts left staying Open with the line; **a fix not holding**, back under
`## Open`, fixed and checked again while a round is left; **a new point, small and in these
files**, a new item, its own test its proof; **a new point needing the owner**, a new Open item
for the owner.

### Items

**Group 1**, in this order:

- **A164** (Sonnet). On a finished check with `rules`, a name whose rules are enabled on the
  board but have no line in Altium's report is named as not checked by this DRC, and
  `matching_count` is null when nothing else was asked for or found. Without `rules` the
  result stays as it is: many enabled rules (routing via style, priorities) are of kinds a DRC
  never reports. The report's lines decide, not the file's kind numbers. Test to start from: a
  copy of the Mini PC WiFi example, whose Hole Size rule is enabled (read from the file
  2026-12-26) and whose batch set stops at kind 21, the rule given a limit the board fails; if
  its report does hold a hole size line, another kind of its enabled rules (the mask sliver).
  Files: `drc.py`, `main.py`.
- **A33** (default model). Before a command is sent, an open message with a lone OK or Close is
  pressed, the topmost box first (the busy "Information" box lies over the first), each with
  its picture; the command is not run, and the error names what was closed and says to call
  again. A message with choices is refused as now. Test to start from: an OK message left open
  by a script, then `get_board_summary`. Files: `main.py`, `altium_messages.py`.
- **A32 (a) to (d)** (default model). `run_altium_script` follows A24's rule. (a) A message
  with choices that has been up for the watch's grace is left open, and the call ends at once
  naming it, its picture and buttons, `success` false, saying the script waits on it. (b) A
  call made while one is open is not launched, refused as the bridge refuses. (c) At the
  timeout an open message is looked for before anything is stopped, and named; the debugger is
  not stopped then. (d) The run is kept as the call that waits, so `answer_altium_message`
  names it and gives the script's own result or error. A lone OK is closed and counted as now;
  a script-error box and "Select Item To Run" stay as now. The server's own scripts
  (`run_quick`) are not changed. Test to start from: a script's `MessageDlg` with Yes and No,
  answered Yes, its result read back; the same with `timeout_seconds=4`; a second call while
  it is open. Files: `main.py`, `altium_messages.py`, `sandbox.py`.
- **A32 (e)** (default model), a probe first: with the script of A100 (i) (a mask expansion
  mode set on a pad not yet added), whether "Altium answers, shows no dialog, and the step log
  has not grown for 10 s after a box was answered" tells a dead script from one still running
  (a long `for`, a long Altium call, both of which hold Altium's window thread). It does: the
  call ends then, as a script that stopped, and recovers as for a script error. It does not:
  (e) stays Open, what was tried written into it. Files: `main.py`, `sandbox.py`.
- **A106 and A81** (Sonnet). A106: `ALTIUM_HUNG_ERROR` names a start-up as one cause (it can
  take two minutes; call again), and `get_server_status` gives `altium_responding`: true,
  false, or null when Altium is not running, by the same reading the calls use
  (`sandbox.altium_hung`). A81: `list_open_documents` runs over the memory limit, and the
  memory refusal says that it lists what is unsaved; the window handle limit refuses every
  call as now. Test to start from: offline, the limits and the hung reading faked; live,
  `list_open_documents` with the share limit lowered in the test, and `altium_responding` read
  while a script of the test's holds Altium. Files: `main.py`.
- **A61** (default model). `edit_schematic` and `build_schematic` show again at their end the
  document that was in front when the call began, while it is still open, also where the call
  failed; what the call moved is not left selected. `get_schematic_data` closes again, unsaved,
  the sheets it opened itself and only those, one marked modified by the opening too, and shows
  the front document again. Every other call that opens a sheet by the same code
  (`schematic_utils.pas`) is read for the same fault, fixed if it is the same line.
  `search_library_symbol` is not changed: showing the symbol is its purpose. Test to start
  from: `edit_schematic` placing from a `.SchLib` already open, and `build_schematic` with
  another project's board in front, the front document read by script before and after. Files:
  `schematic_utils.pas`, `main.py`.

**Added by the check** (2026-12-26): A168 (a name in `rules` whose rules are all disabled), A169
(a waiting script's result lost to a command that never ran) and A170 (a `.SchLib` that
`build_schematic` opened left marked modified), small and in these files. Decided 2026-12-26 by
the run, not the owner: they go out in the second round without a check, their own tests the
proof.

**Out of this run**: every other open item; the pull requests open upstream (#133 to #136).

### Lessons

- The *Lessons* of the runs of 2026-12-01, 2026-12-25 and 2026-12-26 (`closed_items.md`) hold:
  read what a tool did from Altium or the saved file, not from its result; a costly setup once
  per class; every document a test made closed unsaved; two monitors, Altium's dialogs on the
  laptop's screen; the next live test only when no `unittest` process is left; the modified
  flags read after every step; the host's free memory and the count of
  `CefSharp.BrowserSubprocess` read before each live call; an offline try-out that fakes
  `execute_command` alone still reaches Altium through `run_altium_script`.

- A test that leaves a message open on purpose closes it in its own teardown, by Win32 and not
  by the tool it tests: left open, it holds Altium for every test after it.

### Opening answer

The owner, 2026-12-26, on the written plan, which held six questions with a recommendation for
each: "Start the plan", the plan not changed. So each recommendation is taken, the grants as
the plan words them:

- A32: a message with choices is left open until it is answered, as for the other tools. Known
  cost: a script that got through because its message was closed by itself now stops there. Not
  taken: closed by itself, the call reported as failed.
- A33: the OK-only box is closed, named, and the call asked for again. Not taken: refused with
  the box left open.
- A61: the sheets `get_schematic_data` opened are closed again. Known cost: a repeated read can
  be slower. Not taken: left open and named in the result.
- Grants, "sama seperti run sebelumnya": "Commit per langkah, push `ad25`, folder release dan
  venv, daftar ulang di semua project yang memakai `altium-mcp`, tag `build-*`, halaman release
  di fork, uji headless (boleh di-stop dan di-resume), commit entry ujinya, dan restart Altium
  kecuali ada dokumen lo yang belum disimpan. Save None hanya untuk dokumen buatan tes. Tidak
  ada PR, tidak ada timer." One subagent per step.
- The changes left uncommitted (A159's closing, this run's choice) in a commit of their own
  before the plan.
- Phase 2 in a new session.

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] A164: committed `69a615e` (started 2026-12-26 19:44; 138k tokens, 11 min, 33 calls)
- [x] A33: committed `326ed2a` (started 2026-12-26 19:55; 190k tokens, 8 min, 36 calls)
- [x] A32 (a) to (d): committed `7d2c9c3` (started 2026-12-26 20:04; 241k tokens, 19 min, 50 calls)
- [x] A32 (e): the probe held, committed `6c2e991` (started 2026-12-26 20:23; 204k tokens, 27 min, 52 calls, Altium restarted once)
- [x] A106 and A81: committed `64b8386` (started 2026-12-26 20:51; 141k tokens, 6 min, 26 calls)
- [x] A61: committed `ac32cb6` (started 2026-12-26 20:58; 218k tokens, 18 min, 46 calls, Altium restarted once)
- [x] Group 1: tests and release (build: 20261226-220559, commit `900a337`; started 2026-12-26 21:22, 46 min;
  offline 1167/1167, live 95 of 97, `ForegroundTest` failing the same on the last release's code; Altium
  restarted three times, once after live legs of the main session's ran beside each other)
- [x] Group 1: check (session id: 0ed914bd-a50d-4a2b-866f-7471deecd7d9; started 2026-12-26 22:10, 1.7 GB free, pid 18592;
  launcher and output `%LOCALAPPDATA%\altium-mcp\checks\check_20261226-220559.ps1`, `.out.txt`),
  its outcome sorted (`cd363bb`; 128k tokens, 2 min); ended by itself in 8 min, 117 turns: six held, three new points
- [x] A168: committed `2b3848c` (started 2026-12-26 22:20; 161k tokens, 18 min, 44 calls; A171 filed)
- [x] A169: committed `57954a4` (started 2026-12-26 22:39; 217k tokens, 24 min, 45 calls, Altium restarted after)
- [x] A170: committed `858cf8b` (started 2026-12-26 23:05; 164k tokens, 14 min, 30 calls)
- [x] Group 1 again (2): tests and release (build: 20261226-234745, commit `3dc8de4`; started 2026-12-26
  23:19, 30 min; offline 1178/1178, live 103/103 without `ForegroundTest` (A31); Altium restarted once),
  no check: their own tests are the proof
- [x] The report
  - Run 2026-12-26, messages and focus, selesai hari itu juga dalam satu sesi fase 2: enam item plus tiga
    temuan ujinya, dua release, satu uji skenario.
  - Closed, lolos uji skenario `build-20261226-220559`: A164, A33, A32 (semua bagian), A106, A81, A61.
    Closed dengan tesnya sendiri, ada di `build-20261226-234745`: A168, A169, A170.
  - Waiting dari run ini: tidak ada.
  - Baru: A171, `get_pcb_rules` dan skrip lain membaca rule yang dimatikan sebagai aktif, belum
    dikerjakan. A31 ketemu lagi: Altium sempat ke depan waktu call jalan, juga di kode sebelum run ini.
  - Tidak teruji di uji skenario: kotak sibuk di atas pesan OK (A33) dan penolakan batas memori (A81),
    keduanya lolos di tes live; start-up sungguhan dan nilai null (A106), hanya di tes offline.
  - Keputusan run (baris "Decided ... by the run" di itemnya): A164 pelanggaran di bawah nama yang tidak
    dicek tetap dihitung; A33 kalau ada pesan berpilihan, tidak ada yang ditekan; A32 pesan OK yang masih
    terbuka saat timeout dibiarkan dan disebut, skrip mati dikenali dari 10 detik Altium bebas dan log
    diam, kecuali skrip yang memakai ProcessMessages atau selama ada dialog; A61 `get_schematic_pins` ikut
    menutup sheet yang dibukanya; A168 nama rule yang semuanya dimatikan disebut tidak dicek; A169 skrip
    atau permintaan yang tidak diambil Altium ditarik kembali; A170 `get_symbol_primitives` ikut menutup
    library yang dibukanya; A168 sampai A170 masuk run, putaran kedua tanpa uji skenario.
  - Biaya yang diketahui: skrip yang dulu lolos karena pesannya ditutup sendiri sekarang berhenti sampai
    dijawab; baca sheet atau library yang tertutup berulang kali lebih lambat; library yang dibuka
    `get_symbol_primitives` sendiri tidak lagi di depan untuk call berikutnya.
  - Model sesuai plan. Langkah tambahan: A168 (Sonnet), A169 dan A170 (model default), putaran kedua.
  - Listing tool 230,880 lalu 231,027 karakter; tidak ada tool atau argumen baru.
  - Biaya: subagent item 138k sampai 241k token, 6 sampai 27 menit; sort 128k, 2 menit; uji skenario 8
    menit, 117 giliran. Altium di-restart delapan kali, tidak ada file project yang berubah.
  - Kesalahan sesi utama: empat kelompok tes live sempat jalan bersamaan di satu Altium; dihentikan,
    Altium di-restart, semua diulang, dan `live_leg.ps1` sekarang menolak mulai di samping tes lain.
  - Tidak dijalankan: cek singkat di sesi baru untuk build terakhir.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.

## Run 2026-12-27

Eight items in one group: reads that give a wrong or partial answer (A171, A145, A140, A143 (b)),
Altium in front while a call runs (A31), a project opened by script (A141), and what the live
tests leave behind (A44, A134). Phase 2 unattended after the opening answer, across as many
sessions as it needs, from the first step not ticked below. `upstream/main` has no commit `ad25`
lacks (fetched 2026-12-27); the four pull requests (#133 to #136) are open, with no review or
comment.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the
  run's: the option that keeps the server's checks honest and its results true, the smaller
  change when two are equal, written into its item as "Decided <date> by the run, not the
  owner: ..., because ..." and listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument. The
  listing is measured before and after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from
  `server/` in the venv).
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that
  finds no way, stays Open with what was tried written into it, its partial code in a stash
  named for it (`git stash push -m "run 2026-12-27 <code>" -- <files>`), and the run goes on.
  A permission prompt or a dialog nobody answers is the one thing it cannot pass: it writes
  where it stood below and stops, the steps that need no Altium going on first.
- **One subagent per checklist line**, the main session thin; serial, one at a time in the
  main tree on `ad25`, never beside a live test or a scenario test. Models: Sonnet for A145,
  A140 and A143 (b); the default model for the rest and for the check's sort. The tests and
  the release are the main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-26-messages-focus.md`, read with
  this run's section and the new session's scratchpad in place of the old ones it names. A
  figure here that disagrees with the code or Altium: the code and Altium win, and it says so.
- **Altium's restart** is the main session's (`restart_altium.ps1` in the same folder, which
  hashes the projects' files before and compares them after): when it hangs, when X2 is over
  2.5 GB, or when the host is under about 450 MB free. Before it, `modflag.py` there lists the
  modified documents: one that no test made is the owner's, and there is no restart then. The
  save dialog is answered Save None only when all it lists are the tests' documents.
- **The group**: the offline tests in full, split over three processes (`offline.py 3` in the
  same folder); then the live modules by `live_leg.ps1`, one class per call, one call per
  message, never split, as there is one Altium: `test_live_pcb_rules`,
  `test_live_create_pcb_rule`, `test_live_drc`, `test_live_silk_vias`, `test_live_windows`,
  `test_live_resident`, `test_live_script_message`, `test_live_screenshot_fit`,
  `test_live_screenshot_view_document`, `test_live_screenshot_covered`,
  `test_live_set_layer_stackup`, `test_live_libraries`, `test_live_multipart`, and the new
  ones; the release by `CLAUDE.md`, *Release and run*, steps 1 to 5, registered in every
  project that registers it; then the check. At most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at
  the release. No pull request in this run.

### The check

As in the runs of 2026-12-25 and 2026-12-26 (`closed_items.md`, *The check*): a headless
session in the test project, by the backlog plugin's `skills/run/check.md`. Under 1.5 GB free,
Altium is restarted first, as above; still under it, the check starts anyway, written on its
line. Altium is started from `C:\Program Files\Altium\AD25\X2.EXE` and left to finish loading.
The launcher is `%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after
`check_20261226-220559.ps1` there (its flags, its `-Resume`, its `EXIT <code>` line) with a new
session id, started detached by `Start-Process`, for which a permission rule stands, the
script's path quoted inside one argument string (its folder has a space). The last check took
8 minutes.

**The sentence**: `Uji skenario release <v>-<stamp> (A171, A145, A140, A143 (b), A31, A141),
menurut reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status,
get_project_info, get_board_summary). A171: di salinan board, matikan rule clearance dan rule
lebar lewat skrip (DRCEnabled), lalu get_pcb_rules, which_rule, pemeriksaan clearance objek
sebelum ditempatkan, dan check_silkscreen; bandingkan dengan run_drc di board yang sama,
termasuk waktu rule berprioritas di bawahnya masih aktif. A145: run_altium_script yang
merangkai path (awalan di variabel + nama file; teks + teks), lalu rollback_altium_script; dan
satu path yang tidak bisa dibaca dari teks skrip, apa yang disebut. A140: set_pcb_layer_stackup
preset 4 layer di board 2 layer, dry_run lalu sungguhan; jumlah nilai dan tempat tiap layer
baru. A143 (b): get_screenshot target "document:<sheet>" untuk sheet yang view-nya digeser ke
daerah kosong, sheet tertutup dengan open_if_closed, dan board (zoom board tidak boleh berubah).
A31: fg_watch.py di depan (prosedur bagian I): baca lewat resident, run_altium_script biasa, dan
skrip yang menutup satu project lalu membuka yang lain; berapa lama Altium di depan menurut
polling. A141: project uji yang belum terbuka, get_erc_violations(project_path=...) dulu lalu
skrip yang hanya membaca DM_DocumentFlattened.` followed by the closing part of
`check_20261226-220559.ps1`'s sentence, from `Mesin ini dua monitor` to its end.

What the check finds goes four ways: **held**, the item to `closed_items.md` with a `Held`
line, an item with parts left staying Open with the line; **a fix not holding**, back under
`## Open`, fixed and checked again while a round is left; **a new point, small and in these
files**, a new item, its own test its proof; **a new point needing the owner**, a new Open item
for the owner.

### Items

**Group 1**, in this order:

- **A44 and A134** (default model). First, as the later steps' tests use its helper. One helper
  in `live_altium.py` closes in Altium, unsaved, every document open from a test's folder, then
  removes the folder, tries again for a few seconds, and says a removal that fails, naming the
  files left; a board with no path that a test made is closed too. The live modules take it in
  place of `shutil.rmtree(..., ignore_errors=True)`. Test to start from: the class behind the
  most leftovers (`intlib_live_`, 28 of the folders in `%TEMP%` on 2026-12-27) run once, the
  folders and Altium's open documents listed before and after. The folders already there are not
  the run's to delete: the report names them. Files: `tests/` only. Proof: its own tests and the
  group's live pass, the folders and open documents counted before and after it.
- **A171** (default model). `DRCEnabled` in place of `Enabled` at the places the item names and
  at one more found by the plan, the largest silk clearances that the silkscreen tools read
  (`Prim.Enabled`, `pcb_utils.pas`). The temporary query rule is left as it is. A probe first:
  with a disabled rule of higher priority over an enabled one, which rule
  `FindDominantRuleForObject` and `FindDominantRuleForObjectPair` give, and which one Altium's
  DRC applies. If they give the disabled one, the object check goes on to the next enabled rule
  rather than skip the object, or says the object was not checked; a skipped object never reads
  as clean. Test to start from: a copy of an example board, a rule of each kind unticked by
  `DRCEnabled`, read back by script. Files: `pcb_utils.pas`, `silk_autoplacer.pas`,
  `pcb_query.py`.
- **A145** (Sonnet). `doc_paths` also resolves a path joined from literals, and from a variable
  given one value in the whole script, itself a literal or a join of literals; a variable set
  twice, or in a loop, is not resolved. Only files that exist are copied, as now. A literal
  that ends in a document's extension, is no full path and was not resolved is named in the
  result, also when other documents were copied: not snapshotted, pass `snapshot=[paths]`. The
  note for no document says a path built from parts may not be seen. Test to start from:
  offline, `P := '<folder>\'; ... P + 'x.SchDoc'`, two literals joined, a variable set twice;
  live, such a script changes a sheet's copy, then the rollback, the file's hash before and
  after. Files: `sandbox.py`, `main.py`.
- **A140** (Sonnet). In Python alone. The dry run's `above` names the next copper below in the
  final stack: a kept layer by its name, a new one by its name or, with none, as the n-th new
  layer; the spec sent to Altium keeps its own anchor. The real call gives beside `changed` how
  many of the values the dry run lists were already so (`already_set`, the listed less the
  written, left out at 0). By the preset worked offline on 2026-12-27: 5 values per new layer
  (its copper's thickness, its dielectric's 4). Test to start from: `test_layer_stack` for
  `above`; live, the 4-layer preset on a copy of the 2-layer example, dry run then real,
  listed = `changed` + `already_set`. Files: `layer_stack.py`, `main.py`.
- **A143 (b)** (Sonnet). `focus_document` with a name fits a sheet whole when it is the one in
  front, by the call `get_screenshot(view_type="sch")` uses
  (`Client.SendMessage('SCH:Zoom', 'Action=Document', 255, Client.CurrentView)`), not a library
  and not a board; not when the call only puts the earlier document back. `document` and
  `current` stay as they are. The result says the sheet was fitted; the description's line for
  `document:<name>` gains at most a few words. Test to start from: a sheet's copy panned to an
  empty area by script, the capture blank (`screenshot_target.is_blank`) or without the sheet's
  closed border, read as in `test_live_screenshot_fit`; a board's view the same before and
  after. Files: `Altium_API.pas`, `main.py`, `screenshot_target.py`.
- **A31** (default model), a probe first: why `ForegroundTest` had Altium in front for 1.6 to
  2.8 s on 2026-12-26 though its watch, by the same events the guard hears, saw it (the
  give-back refused, late, or taken back again), each give-back and the foreground after it
  logged. Then: a poll beside the events while a call runs, about every 20 ms, that gives the
  foreground back again while Altium still has it; the last window that was not Altium's kept
  from the call before, for a call that starts with no window in front, and none kept when that
  call found Altium in front; one more give-back after a box the server closed. A window of the
  user's that is gone, hidden or minimized is not brought up. A user who clicks Altium while a
  call runs is sent back, as now; a capture that wants Altium in front is not touched. Test to
  start from: `ForegroundTest`, its watch given a poll as well, run at least three times; a call
  started with no window in front (faked offline, live where it can be made); a script that
  closes one project and opens another. Files: `foreground.py`, `main.py`,
  `tests/test_live_windows.py`.
- **A141** (default model), last, as its probe may hang Altium; the main session restarts it.
  The probe, on a copy of an example project, not open: two sheets saved by `edit_schematic`, a
  library saved by `SaveDoc`, then a script with `DM_OpenProject` alone, and one with
  `DM_Compile` after it, `SandboxLog` between the two. At most six tries, or two hangs. A cause
  found and small: fixed in the server. Either way the usage is written: the recipe A62 in
  `docs/recipes.md` and the intro's line here say that a project not yet open is opened and
  compiled by `get_erc_violations(project_path=...)` first, and that a script then only reads.
  Not reproduced: the item goes to Waiting on that usage, what was tried written into it.
  Files: `docs/recipes.md`, this file; `sandbox.py` or `main.py` only with a cause.

**Found by the check** (2026-12-27), decided by the run, small and in these files or of the
group's kind; each one's proof is its own test, the check not run again:

- **A173**: taken. A report row's lead compared with its rule so that silk to silk and silk to
  solder mask match, every kind's lead checked. Files, likely: `drc.py`, `test_drc.py`,
  `test_live_drc.py`.
- **A174**: taken, a probe first of what gives the DRC's figure; none found, no figure given as the
  distance. Files, likely: `pcb_utils.pas`, `main.py`, a live silkscreen test.
- **A175**: taken. One lock around the whole capture, the bringing back included. Files, likely:
  `main.py`, the live screenshot tests.
- **A176**: taken, with A175. The refusal names a taskbar preview and how it is closed. Files,
  likely: `screenshot_target.py`, `main.py`, `test_live_screenshot_covered.py`.

**Closed at the plan**: A146, on the owner's word: the lint was right.

**Out of this run**: every other open item, A11 parked among them; the pull requests open
upstream; A139, which waits for a session that meets another box during `run_drc`.

### Lessons

- The *Lessons* of the runs of 2026-12-01, 2026-12-25 and 2026-12-26 (`closed_items.md`) hold:
  read what a tool did from Altium or the saved file, not from its result; a costly setup once
  per class; every document a test made closed unsaved; two monitors, Altium's dialogs on the
  laptop's screen; the next live test only when no `unittest` process is left; the modified
  flags read after every step; the host's free memory and the count of
  `CefSharp.BrowserSubprocess` read before each live call; an offline try-out that fakes
  `execute_command` alone still reaches Altium through `run_altium_script`; a message a test
  leaves open is closed in its own teardown, by Win32.
- `ForegroundTest` means something only while nobody types or clicks: a failure is run again
  once before it is read as the server's.

### Opening answer

The owner, 2026-12-27, in one question of four, each choice in the option's own words:

- Grants: "Semua, sama seperti run lalu": "Commit per langkah, push ad25, folder release + venv,
  daftar ulang di semua project yang memakai altium-mcp, tag build-*, halaman release di fork,
  uji headless (boleh di-stop dan di-resume), commit entry ujinya, restart Altium kecuali ada
  dokumen lo yang belum disimpan (Save None cuma untuk dokumen buatan tes). Tidak ada PR, tidak
  ada timer. Fase 2 di sesi baru." For one group, one release, one headless scenario test, at
  most two rounds.
- A143 (b): "Selalu fit satu sheet penuh". Known cost: the sheet's zoom in Altium changes too.
  Not taken: fitted only when the capture is blank; left as it is.
- A145: "Baca rangkaian sederhana + catatan". Not taken: the note alone.
- Extras, all three taken: "Tutup A146 tanpa perubahan"; "A44 + A134: sisa tes live"; "A141:
  coba ulang freeze-nya".

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] A44 and A134: committed (started 2026-12-27 00:20; 181k tokens, 21 min, 57 calls; c025ea9)
- [x] A171: committed (started 2026-12-27 00:42; 222k tokens, 33 min, 60 calls; 293202a)
- [x] A145: committed (started 2026-12-27 01:16; Sonnet, 123k tokens, 9 min, 33 calls; 3e2b10b)
- [x] A140: committed (started 2026-12-27 01:24; Sonnet, 113k tokens, 5 min, 19 calls; 4244521)
- [x] A143 (b): committed (started 2026-12-27 01:30; Altium restarted at 2.5 GB, no file changed; Sonnet, 128k and, resumed, 147k tokens, 13 min, 53 calls; 655732c)
- [x] A31: committed (started 2026-12-27 01:45; 208k tokens, 31 min, 53 calls; 3587dac)
- [x] A141: probed, committed (started 2026-12-27 02:17; not reproduced in six tries, no hang; 168k tokens, 9 min, 35 calls; 9a9a633)
- [x] Group 1: tests and release (started 2026-12-27 02:25, 46 min; build: 20261227-030900, commit `0951a28`;
  offline 1210 of 1210 in 63 modules; live 121 of 122, 1 skipped, as a window was in front both
  times: a call that starts with no window in front; Altium restarted twice, no file changed)
- [x] Group 1: check (session id: 6eafc46d-3e8e-4c50-86ff-db9d17dae616; started 2026-12-27 03:11,
  1.47 GB free after a restart of Altium, pid 14580; launcher and output `check_20261227-030900.ps1`
  and `.out.txt` in `%LOCALAPPDATA%\altium-mcp\checks`; ended 03:22, 11 min, 150 turns, EXIT 0), its
  outcome sorted: A171, A145, A140, A143, A31, A141 held; A173 to A176 new, taken
- [x] A173: committed (started 2026-12-27 03:26; Sonnet, 149k tokens, 19 min, 47 calls, Altium restarted after; 6ce4b87)
- [x] A174: committed (started 2026-12-27 03:47; 234k tokens, 14 min, 46 calls; A177 filed; 64b5a37)
- [x] A175 and A176: committed (started 2026-12-27 04:01; 187k tokens, 12 min, 39 calls; cfae683)
- [x] Group 1 again (2): tests and release (started 2026-12-27 04:14, 46 min; build: 20261227-045854, commit `3700e7c`;
  offline 1224 of 1224 in 64 modules; live 128 of 129, 1 skipped as in the first round; one test of
  two boxes failed 3 of 3 in one Altium session, on the first round's code too, and passed after a
  restart: A178; Altium restarted twice, no file changed)
- [x] The report
  - Run 2026-12-27 selesai hari itu juga dalam satu sesi fase 2: delapan item plus empat temuan ujinya,
    dua release, satu uji skenario.
  - Closed, lolos uji skenario `build-20261227-030900`: A171, A145, A140, A143 (sekarang utuh), A31,
    A141 (cara pakainya saja). Closed dengan tes live run ini: A44, A134. Closed dengan tesnya sendiri,
    ada di `build-20261227-045854`: A173, A174, A175, A176.
  - A141 bukan perbaikan: freeze-nya tidak muncul lagi dalam enam percobaan dan sebabnya belum
    diketahui. Kalau muncul lagi, itemnya dibuka lagi.
  - Waiting dari run ini: tidak ada.
  - Baru, belum dikerjakan: A172 (`query_objects` ikut memberi arc overlay tanpa net), A177
    (`check_silkscreen` hanya melihat 30 mil di sekitar teks), A178 (urutan dua kotak Altium yang
    terbalik belum dites).
  - Tidak teruji: call yang mulai tanpa jendela di depan (A31) dilewati di kedua putaran dan tidak
    dicakup uji skenario; tes live-nya lolos dua kali waktu dibuat. Tidak ada uji skenario untuk
    build terakhir.
  - Keputusan run (baris "Decided ... by the run" di itemnya): A134 folder yang gagal dihapus hanya
    disebut, dokumen yang masih terbuka menggagalkan tes; A171 jenis tanpa rule aktif disebut tidak
    dicek; A145 variabel yang meragukan tidak ditebak, namanya disebut; A140 `already_set` tidak
    diberikan kalau call gagal atau ada layer yang dihapus; A31 paling banyak 10 kali berturut-turut
    mengembalikan foreground, dan berhenti begitu ada capture; A173 rule yang diminta dengan namanya
    tetap memberi baris jenisnya; A174 teks di atau di luar tepi board tidak diberi angka, dan
    `which_rule` memberi `distance_to_text_box_mils` untuk pasangan silk yang lolos; A175 tool lain
    menunggu capture yang sedang jalan; A173 sampai A176 masuk run, putaran kedua tanpa uji skenario.
  - Biaya yang diketahui: capture `document:<sheet>` mengubah zoom sheet itu di Altium.
  - Model sesuai plan. Langkah tambahan: A173 (Sonnet), A174, A175 dengan A176 (model default), putaran
    kedua.
  - Listing tool 231,027 menjadi 231,295 karakter; tidak ada tool atau argumen baru.
  - Tes: offline 1224 lolos di 64 modul; live 128 dari 129, 1 dilewati. Satu tes dua kotak gagal di satu
    sesi Altium, juga di kode putaran pertama, dan lolos sesudah restart (A178).
  - Biaya: subagent item 113k sampai 234k token (A143 (b) 128k dan 147k), 5 sampai 33 menit; sort 169k,
    2 menit; uji skenario 11 menit, 150 giliran. Altium di-restart tujuh kali, tidak ada file project
    yang berubah.
  - Untuk owner: 41 folder lama `*_live_*` di `%TEMP%` tidak dihapus: `intlib` 28, `multipart` 4,
    `drc_prj` 2, `drc_repour` 2, `unrouted` 2, `footprint` 1, `route_via` 1, `sch_second_window` 1.
  - Tidak dijalankan: cek singkat di sesi baru untuk build terakhir.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.

## Run 2026-12-27, placement and small reads

Six items in one group: two reads that can give a wrong answer (A177, A172), three that placement
sessions did by script (A111, A98, A101), and a live test that depends on the order of two boxes
(A178); beside them the old test folders in `%TEMP%`. Phase 2 unattended after the opening answer,
across as many sessions as it needs, from the first step not ticked below. `upstream/main` has no
commit `ad25` lacks (fetched 2026-12-27); the four pull requests (#133 to #136) are open, with no
review or comment.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the run's: the
  option that keeps the server's checks honest and its results true, the smaller change when two are
  equal, written into its item as "Decided <date> by the run, not the owner: ..., because ..." and
  listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument. The listing is
  measured before and after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from `server/` in the
  venv): 100 tools, 231,295 characters on 2026-12-27.
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that finds no
  way, stays Open with what was tried written into it, its partial code in a stash named for it
  (`git stash push -m "run 2026-12-27-2 <code>" -- <files>`), and the run goes on. A permission
  prompt or a dialog nobody answers is the one thing it cannot pass: it writes where it stood below
  and stops, the steps that need no Altium going on first.
- **One subagent per item's line**, the main session thin; serial, one at a time in the main tree on
  `ad25`, never beside a live test or a scenario test. Models: the default model for A172 and for the
  check's sort, Sonnet for the rest. The folders, the tests and the release are the main session's
  own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-27.md`, read with this run's section, the
  new session's scratchpad and Altium's state at the start in place of the old ones it names. A
  figure here that disagrees with the code or Altium: the code and Altium win, and it says so.
- **Altium** was not running at the plan. The main session starts it (`C:\Program
  Files\Altium\AD25\X2.EXE`), lets it finish loading, and alone restarts it, as in the first run of
  2026-12-27 (`closed_items.md`, *How it runs*): `restart_altium.ps1`, when it hangs, when X2 is over
  2.5 GB or when the host is under about 450 MB free, `modflag.py` read before; no restart over a
  modified document that no test made.
- **The group**: the offline tests in full, split over three processes (`offline.py 3` in the same
  folder); then the live modules by `live_leg.ps1`, one class per call, one call per message:
  `test_live_silk_distance`, `test_live_silk_vias`, `test_live_disabled_rules`, `test_live_layout`,
  `test_live_designator_visibility`, `test_live_check_placement`, `test_live_pcb_rules`,
  `test_live_query_compiler_dialog`, `test_live_windows`, and the new ones; the release by
  `CLAUDE.md`, *Release and run*, steps 1 to 5, registered in every project that registers it; then
  the check. At most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at the
  release. No pull request in this run, and no timer.

### The check

As in the first run of 2026-12-27 (`closed_items.md`, *The check*): a headless session in the test
project, by the backlog plugin's `skills/run/check.md`. Under 1.5 GB free, Altium is restarted first;
still under it, the check starts anyway, written on its line. The launcher is
`%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after `check_20261227-030900.ps1` there
(its flags, its `-Resume`, its `EXIT <code>` line) with a new session id, started detached by
`Start-Process`, for which a permission rule stands, the script's path quoted inside one argument
string (its folder has a space). The last check took 11 minutes.

**The sentence**: `Uji skenario release <v>-<stamp> (A177, A172, A111, A98, A101), menurut
reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status, get_project_info,
get_board_summary). A177: di salinan board, rule silk ke silk 100 mil, lalu check_silkscreen dan
run_drc; bandingkan jumlah dan pasangannya, lalu ulangi dengan limit di bawah 30 mil. A172:
query_objects "IsTrack And InNet('<net>')" dengan semua rule aktif dan dengan semua rule dimatikan
(DRCEnabled); apakah hasilnya sama dan hanya berisi track di net itu, dibaca balik lewat skrip. A111:
place_components dengan placements berupa path file JSON berisi sedikitnya 50 part (dibaca balik lewat
get_layout), path yang tidak ada, isi yang bukan daftar, dan designator_text {"visible": false} saja,
yang tidak boleh mengubah posisi, tinggi, atau autoposition teksnya. A98: box dari get_component_data
untuk part yang diputar dan part di sisi bawah, dibandingkan dengan BoundingRectangleNoNameComment
lewat skrip. A101: resep free pad di docs/recipes.md, dijalankan apa adanya: taruh, geser, baca balik,
lalu simpan salinannya dan buka lagi.` followed by the closing part of `check_20261227-030900.ps1`'s
sentence, from `Mesin ini dua monitor` to its end. If A172 stays Open, its part is left out.

What the check finds goes four ways: **held**, the item to `closed_items.md` with a `Held` line; **a
fix not holding**, back under `## Open`, fixed and checked again while a round is left; **a new point,
small and in these files**, a new item, its own test its proof; **a new point needing the owner**, a
new Open item for the owner.

### Items

**Group 1**, in this order:

- **A177** (Sonnet). The reach in `CheckSilkscreen` and `SilkGraphicViolations` (`MilsToCoord(30)` in
  each) becomes the largest enabled silk-to-silk or silk-to-solder-mask limit, read by `DRCEnabled` as
  the silkscreen tools' export reads it, or 30 mil when that is larger; read once per call, not once
  per label. Test to start from: `test_live_silk_distance`, whose `test_5_a_limit_of_100_mil` has such
  a limit: a pair between 30 and 100 mil apart, listed by `run_drc` and not by `check_silkscreen`.
  Files: `pcb_utils.pas`, `tests/`.
- **A172** (default model), a probe first, on a copy of the WiFi example: the same expression with
  every rule on, with every rule off by `DRCEnabled`, and on again; for the arc, its kind, layer, net
  and address read by script, `IsTrack` and `InNet` each asked alone, and `CheckUnaryScope` asked
  twice. A cause in the server's way of asking (the temporary rule, its scope, the list of objects) is
  fixed, the test the expression with the rules off. The engine's own answer, the same however it is
  asked: no filter is written over it; the item says so and goes to the owner as usage. Not
  reproduced on two example boards: stays Open, what was tried written into it. Files:
  `pcb_utils.pas`, `pcb_query.py`, `tests/`.
- **A111** (Sonnet). (a) `text_spec` takes `visible` alone (true or false, not another type), and
  `PlaceComponentText` then sets `NameOn` or `CommentOn` and nothing else: position, size, rotation
  and autoposition as before. (b) `placements` also takes a string, the full path of a JSON file
  holding the list, read as `spec_args` reads its file (a full path, UTF-8 or UTF-16); a file missing,
  not JSON or not a list is refused, nothing placed. The description gains about one sentence. Tests
  to start from: offline, `test_text_spec` with `visible` alone, now refused, and a path given for
  `placements`; live, in `test_live_layout`, a designator hidden and the rest of its text read by
  script before and after, and a list from a file. Files: `main.py`, `pcb_layout.py`,
  `pcb_utils.pas`, `spec_args.py` if its reader is shared, `tests/`.
- **A98** (Sonnet). `box` in `get_component_data`, as its item says; another tool that shares its
  export gives no more than now. The description gains a few words. Test to start from: live, a
  rotated part and one on the bottom side, `box` against the rectangle read by script, and its width
  and height against those given. Files: `pcb_utils.pas`, `main.py`, `tests/`.
- **A101** (Sonnet). One section in `docs/recipes.md` with three scripts: a free pad placed (plated or
  not, round, hole and size in mils from the board origin, a net or none), free pads moved, and free
  pads listed. From the calls the item and the findings record; the pads collected first and changed
  after the iterator is done, as a loop that changed `X` gave the same pads again; the notice by
  `Brd.DispatchMessage` (A147). Test to start from: a new live module that runs the recipe's text with
  its placeholders filled in, on a copy of an example board, read back by `get_layout(include_pads)`
  and by script, then saved, closed and opened again. Its *Proved by* line names that test. No tool
  and no description changes. Files: `docs/recipes.md`, `tests/`.
- **A178** (Sonnet). `test_the_busy_box_over_it_is_closed_first` becomes two cases, the busy box over
  the message and the message over the busy box, each order made by the test through Win32 and read
  back before the call; in both, the two boxes closed and named, the topmost first, and the next call
  run. Files: `tests/test_live_windows.py`; `altium_messages.py` or `main.py` only if the server fails
  in one order.

**The old test folders** (the main session, no subagent): the 41 folders `*_live_*` in `%TEMP%`,
counted at the plan (20 MB; `intlib` 28, `multipart` 4, `drc_prj` 2, `drc_repour` 2, `unrouted` 2,
`footprint` 1, `route_via` 1, `sch_second_window` 1), named one by one in
`%LOCALAPPDATA%\altium-mcp\checks\temp_leftovers_run-2026-12-27-2.txt`. Only those, each read against
Altium's open documents (`opendocs.py`) first: one with a document open is left and named. A folder
not in the list is not touched.

**Found by the check** (2026-12-27), decided by the run, small and in these files; each one's proof is
its own test, the check not run again. Each direction is to be probed, not settled:

- **A181** (Sonnet). Likely: the rotation read before the side is changed, and put back after it when
  none was asked for; to be probed, at 0, 90, 180, 270 and an odd angle, both ways, against what
  `Rotation` reads after the flip. Files, likely: `server/AltiumScript/pcb_utils.pas`,
  `server/main.py`, `server/tests/`.
- **A180** (default model), a probe first: a way to bring the ratsnest to a moved part's pads that
  splits no track, counted on a routed board; `test_live_move_ratsnest` (A94) must still pass.
  `Net.Rebuild` served in A154, but by A94's probe not after a move. Perhaps only fewer nets: a part
  that did not move needs none. None found: the result says so. All three tools that call
  `CleanMovedNets`. Files, likely: the same.
- **A179** (default model), a probe first: `ActualCheck` of the mask rule on a track and a poured
  region under a text, against the DRC's list, with the rule's second scope `All` and scoped to pads.
  If it agrees, they are asked too, in both places; if not, the result says what was not asked.
  Files, likely: the same.

**Out of this run**: every other open item, A11 parked among them; the pull requests open upstream;
A139, which waits for a session that meets another box during `run_drc`.

### Lessons

- The *Lessons* of the runs of 2026-12-01, 2026-12-25, 2026-12-26 and the first of 2026-12-27
  (`closed_items.md`) hold.
- A new live test is run with its whole class in one process before it counts: one that passed beside
  a part of its class failed in the whole, as a test before it had changed the board.

### Opening answer

The owner, 2026-12-27, in one question of four, each choice in the option's own words:

- Grants: "Semua, fase 2 di sesi baru", for one group, one release, one scenario test, at most two
  rounds: "commit per langkah, push ad25, folder release + venv, daftar ulang di semua project yang
  memakai altium-mcp" (two at the plan, named to the owner), "tag build-*, halaman release di fork,
  uji headless (boleh di-stop dan di-resume), commit entry ujinya, start/restart Altium kecuali ada
  dokumen lo yang belum disimpan. Tidak ada PR, tidak ada timer." "Jalan tanpa nanya sampai laporan."
- A101: "Resep di docs/recipes.md". Not taken: a `pads` argument in `place_copper`.
- A111 (b): "placements boleh berisi path file". Not taken: a `spec_file` argument; (a) alone.
- Extras, both taken: "A98: kotak part terhadap origin"; "Hapus 41 folder tes lama di %TEMP%":
  "Hanya 41 folder yang ada sekarang, setelah dicek tidak ada isinya yang terbuka di Altium."

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] A177: committed (started 2026-12-27 09:03; Sonnet, 122k tokens, 13 min, 33 calls; ba58a21)
- [x] A172: probed, committed (started 2026-12-27 09:15; 141k tokens, 13 min, 31 calls; ac618d8)
- [x] A111: committed (started 2026-12-27 09:29; Sonnet, 112k tokens, 7 min, 23 calls; 2087b0d)
- [x] A98: committed (started 2026-12-27 09:36; Sonnet, 98k tokens, 4 min, 20 calls; c6b6f77)
- [x] A101: committed (started 2026-12-27 09:40; Sonnet, 155k tokens, 10 min, 34 calls; 3fc6aae)
- [x] A178: committed (started 2026-12-27 09:51; Sonnet, 83k tokens, 3 min, 11 calls; 01b876c)
- [x] The 41 old test folders: removed (started 2026-12-27 09:01, out of turn, as nothing of them
  was open: 40 removed; `intlib_live_89jw36kt` left, also after a restart of Altium: its
  `Parts.IntLib` is among the libraries Altium has installed, and taking it out changes the owner's
  Altium, which no grant covers)
- [x] Group 1: tests and release (started 2026-12-27 09:54; build: 20261227-101910; offline 1230 of 1230 in 64
  modules; live 66 of 67, 1 skipped, as a window was in front: a call that starts with no window in
  front; A172's own test failed once with the class run whole, as a test before it adds a track to
  the net: the test corrected, 160k tokens, 11 min, 12 calls, 38ee54e; the listing 231,541
  characters, 100 tools; Altium not restarted)
- [x] Group 1: check (session id: 75ed5ae1-e95a-460c-89c1-25c95006125c; started 2026-12-27 10:22,
  1.14 GB free after a restart of Altium, pid 7096; launcher, pid 19700, and output
  `check_20261227-101910.ps1` and `.out.txt` in `%LOCALAPPDATA%\altium-mcp\checks`; ended 10:30,
  9 min, 117 turns, EXIT 0), its outcome sorted: A177, A172, A111, A98, A101 held; A179, A180, A181
  new, taken; A182 new, for the owner
- [x] A181: committed (started 2026-12-27 10:33; Sonnet, 100k tokens, 5 min, 15 calls; d029973)
- [x] A180: committed (started 2026-12-27 10:39; 143k tokens, 19 min, 27 calls, Altium restarted after; 4813ac5)
- [x] A179: committed (started 2026-12-27 10:59; 219k tokens, 20 min, 45 calls; 3638c11)
- [x] Group 1 again (2): tests and release (started 2026-12-27 11:20; build: 20261227-114039;
  offline 1230 of 1230 in 64 modules; live 69 of 70, 1 skipped as in the first round; Altium
  restarted once, at 506 MB free, no file changed)
- [x] The report
  - Run kedua 2026-12-27 selesai hari itu juga dalam satu sesi fase 2: enam item dan tiga temuan
    ujinya, dua release, satu uji skenario.
  - Closed, lolos uji skenario `build-20261227-101910`: A177, A172, A111, A98, A101. Closed dengan tes
    live-nya sendiri: A178 (tes saja, servernya benar di kedua urutan), dan A179, A180, A181 di
    `build-20261227-114039`.
  - Waiting dari run ini: tidak ada.
  - Baru, untuk owner: A182, library `Parts.IntLib` dari sebuah tes live masih terpasang di Altium,
    jadi folder `intlib_live_89jw36kt` di `%TEMP%` tidak bisa dihapus. 40 folder lain sudah dihapus.
  - Keputusan run (baris "Decided ... by the run" di itemnya): A172 satu pertanyaan pembuka ke rule baru
    cukup, tidak diulang sampai dua jawaban sama; A179 baris barunya tanpa jarak, seperti baris pad, dan
    auto placer tidak diubah; A180 `Net.Rebuild` tetap dipanggil sesudah part dipindah; A179 sampai A181
    masuk run, putaran kedua tanpa uji skenario.
  - Tes A172 gagal satu kali waktu kelasnya dijalankan utuh: tes sebelumnya menambah track di net yang
    sama. Tesnya yang dibetulkan, perbaikannya tetap.
  - Model sesuai plan. Langkah tambahan: A181 (Sonnet), A180 dan A179 (model default), putaran kedua.
  - Listing tool 231,295 menjadi 231,537 karakter; tidak ada tool atau argumen baru.
  - Tes: offline 1230 lolos di 64 modul di kedua putaran; live 66 dari 67, lalu 69 dari 70. Yang
    dilewati di keduanya: call yang mulai tanpa jendela di depan.
  - Biaya: subagent item 83k sampai 219k token (A172 141k dan, dilanjutkan, 160k), 3 sampai 20 menit;
    sort 130k, 2 menit; uji skenario 9 menit, 117 giliran. Altium dinyalakan satu kali dan di-restart
    tiga kali, tidak ada file project yang berubah.
  - Tidak dijalankan: uji skenario dan cek singkat di sesi baru untuk build terakhir.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.

## Run 2026-12-27, schematic reads and builds

Seven items in one group: a build or an edit that can take another session's spec (A85), reads that
return too much or too little (A83, A107), a check that calls a sheet clean when it is not (A72),
three description lines (A67 (a), (b), (d)), and two of the tests' own faults (A182, A87). Phase 2
unattended after the opening answer, across as many sessions as it needs, from the first step not
ticked below. `upstream/main` has no commit `ad25` lacks (fetched 2026-12-27); the four pull requests
(#133 to #136) are open, with no comment.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the run's: the
  option that keeps the server's checks honest and its results true, the smaller change when two are
  equal, written into its item as "Decided <date> by the run, not the owner: ..., because ..." and
  listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument. The listing is
  measured before and after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from `server/` in the
  venv): 100 tools, 231,537 characters on 2026-12-27.
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that finds no
  way, stays Open with what was tried written into it, its partial code in a stash named for it
  (`git stash push -m "run 2026-12-27-3 <code>" -- <files>`), and the run goes on. A permission
  prompt or a dialog nobody answers is the one thing it cannot pass: it writes where it stood below
  and stops, the steps that need no Altium going on first.
- **One subagent per item's line**, the main session thin; serial, one at a time in the main tree on
  `ad25`, never beside a live test or a scenario test. Models: the default model for A107, A72 and
  the check's sort, Sonnet for the rest. The library taken out, the tests and the release are the
  main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-27-2.md`, read with this run's section, the
  new session's scratchpad and Altium's state at the start in place of the old ones it names. A
  figure here that disagrees with the code or Altium: the code and Altium win, and it says so.
- **Altium** was running at the plan (started 11:33, 409 MB; 1.5 GB of the host free). The main
  session alone starts and restarts it, as in the first run of 2026-12-27 (`closed_items.md`, *How it
  runs*): `restart_altium.ps1`, when it hangs, when X2 is over 2.5 GB or when the host is under about
  450 MB free, `modflag.py` read before; no restart over a modified document that no test made.
- **The group**: the offline tests in full, split over three processes (`offline.py 3` in the same
  folder); then the live modules by `live_leg.ps1`, one class per call, one call per message:
  `test_live_libraries`, `test_live_symbol_footprint`, `test_live_multipart`, `test_live_pin_map`,
  `test_live_spec_file`, `test_live_project_setup`, `test_live_schematic_data_message`,
  `test_live_build_focus`, `test_live_open_schlib`, `test_live_place_library_state`,
  `test_live_edit_nothing_applied`, `test_live_delete_at_one`, `test_live_set_footprint`,
  `test_live_replace_component`, `test_live_replace_wires`, and the new ones; the release by
  `CLAUDE.md`, *Release and run*, steps 1 to 5, registered in every project that registers it; then
  the check. At most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at the
  release. No pull request in this run, and no timer.

### The check

As in the second run of 2026-12-27 (`closed_items.md`, *The check*): a headless session in the test
project, by the backlog plugin's `skills/run/check.md`. Under 1.5 GB free, Altium is restarted first;
still under it, the check starts anyway, written on its line. The launcher is
`%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after `check_20261227-101910.ps1` there
(its flags, its `-Resume`, its `EXIT <code>` line) with a new session id, started detached by
`Start-Process`, for which a permission rule stands, the script's path quoted inside one argument
string (its folder has a space). The last check took 9 minutes.

**The sentence**: `Uji skenario release <v>-<stamp> (A85, A107, A83, A72, A67), menurut
reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status, get_project_info,
get_board_summary). A85: build_schematic dengan satu part yang tidak ada di library (apakah sheet,
missing_parts dan warnings jadi field sendiri), dengan designator yang sama dua kali (harus ditolak,
tidak ada sheet baru), dengan dua R? (harus jadi), dan simbol multi-part dengan bagian A dan B; lalu
build_schematic dan edit_schematic biasa, dibaca balik lewat get_schematic_pins. A107:
get_schematic_data untuk part yang parameternya baru diisi lewat edit_schematic dan part dari contoh
Altium: parameter, deskripsi, simbol, library dan footprint dibandingkan dengan yang dibaca lewat
skrip. A83: get_project_components di salinan contoh yang part-nya banyak: jumlah designator sama
dengan component_count, tidak ada yang hilang atau dobel, juga dengan offset, limit, designators dan
parameter_names; catat ukurannya. A72: check_schematic di sheet uji dengan simbol yang nama pin-nya
bertabrakan dan dengan dua power port yang bertumpuk, lalu di beberapa sheet contoh Altium; tiap
pin_name_overlap dan tumpukan port dicocokkan dengan gambar, yang di gambar bersih dicatat sebagai
salah lapor. A67: place_component dengan rotation 90 dan mirror, apakah hasilnya sesuai kalimat
deskripsinya.` followed by the closing part of `check_20261227-101910.ps1`'s sentence, from `Mesin ini
dua monitor` to its end. An item that stays Open is left out. A182 and A87 are tests: their own run is
their proof.

What the check finds goes four ways: **held**, the item to `closed_items.md` with a `Held` line; **a
fix not holding**, back under `## Open`, fixed and checked again while a round is left; **a new point,
small and in these files**, a new item, its own test its proof; **a new point needing the owner**, a
new Open item for the owner.

### Items

**Group 1**, in this order:

- **A182, the library** (the main session, no subagent). The libraries Altium has installed are read
  (`installed()` of `test_live_libraries`); the one under `%TEMP%\intlib_live_89jw36kt` alone is
  uninstalled, by the path as Altium lists it; the list is read again, the others still there. Then
  the folder is removed: it holds one file, `Project Outputs for Parts\Parts.IntLib` (122,880 bytes,
  2026-12-06), read at the plan. Anything else in it by then: it is left, and the report says so.
- **A182, the test** (Sonnet). `compile_intlib` (`test_live_libraries.py`, the one test module that
  compiles a library) registers its uninstall only after the compile returned, and `uninstall` does
  not read back what it did: a compile that raises, or a library Altium lists after the uninstall
  ran, stays installed. The cleanup is registered before the compile, takes out every installed
  library under the test's folder, reads the list back and fails by name on one still there; the same
  helper serves `test_live_symbol_footprint`. Test to start from: a compile made to raise after
  Altium installed the library, the list read after the class. Files: `tests/` only.
- **A85** (Sonnet), points (b) with (e), (a) and (c); (d) is not taken.
  - (b), (e): `circuit_spec.txt` and `sch_edit_spec.txt` are written under one fixed name before the
    exchange lock is held, and `pin_map.txt` is read after it is released. Each call writes its spec
    under a name of its own, passed to the script, as `place_copper` does its `copper_spec_`, and
    removed after; the script writes the pin map to a name the call gives. Test to start from,
    offline: two `build_schematic` calls at once, and two `edit_schematic`, over a faked bridge that
    waits and then reads the spec it was sent: today both read the second call's.
  - (a): a build with parts missing answers as fields: `success` false, `error`, `sheet`,
    `missing_parts`, `warnings`, the counts; no pin map. `_lift_failed_result` keeps `result` in the
    response, so `build_schematic` can take it from there; that function is not changed. The tests
    that read the error text (`test_live_libraries`, others by grep) follow.
  - (c): a designator given twice with the same part (letter or number, A when none is given) is
    refused before Altium is called, every such designator named; one that ends in `?` may repeat.
  - Files: `main.py`, `Altium_API.pas`, `schematic_utils.pas`, `tests/`.
- **A107** (default model), a probe first. The code already lists every parameter the component's
  iterator gives (`GetSchematicData`), and did in the build of the entry that found two only. On
  copies of the SpiritLevel-SL1 example: the parameters `get_schematic_data` gives against the saved
  sheet's records and a script, for parts as they come, for one whose parameter `edit_schematic` just
  added unsaved, and for one `build_schematic` placed. All there: that point is closed with the
  evidence, nothing changed. Some missing: found and fixed. Then, for each part asked for,
  `description`, `symbol`, `library` and `footprints` (`[{name, current, library}]`, by the script's
  own `FootprintLibrary`), an empty value left out; the description gains a few words. Test to start
  from: live, those fields against the saved sheet's records. Files: `schematic_utils.pas`,
  `main.py`, `tests/`.
- **A183** (Sonnet), found in A107's step and taken by the run, not the owner: `set_parameter` in
  `edit_schematic` takes a part's own parameter only, as `GetSchematicData` now lists them
  (`IsOwnParameter`); a part without one of that name gets it, as before. The other actions of
  `edit_schematic` and `build_schematic` that find a parameter by its name are read for the same.
  Test to start from: live, "Value" set on a part whose simulation model alone has a `VALUE`, the
  saved sheet's records read. Its own test is its proof. Files: `schematic_utils.pas`, `tests/`.
- **A83** (Sonnet). Parts alike in every field returned are one entry, `designators` a list in the
  project's order, the fields as now; with parameters, alike in those returned too. `offset`,
  `limit`, `returned` and `next_offset` count entries; `component_count` and `matched` count parts.
  The filters go before the grouping. An entry too long for a reply by its designators alone still
  comes whole. The description says it in the words it has, no longer than now. Computed at the plan
  from Altium's examples' sheets, a placeholder for the footprint: 1,319 parts 178,907 to 61,991
  characters, 119 parts 14,927 to 7,707, 61 parts 9,082 to 4,931. Test to start from: offline,
  `test_project_components`, equal parts in one entry and each part once over all the pages. Files:
  `project_components.py`, `main.py`, `README.md` where it says the form, `tests/`.
- **A72** (default model), the two parts in one step.
  - `pin_name_overlap`: each shown pin's name, placed as `render.py` places it (it already reads
    which are shown), against the other pins' names of the same part; one issue per library symbol,
    not per placed part, with its designators, the first pairs and their count, and the symbol named
    as the place to fix. A name with a place of its own (a custom position) is compared only if its
    place can be read, else left out and said so in the item.
  - Power ports: a port's symbol against the other ports' symbols and shown names and the parts'
    bodies. Now `check_text` drops every hit named `port ...` for a port's text, its own and all the
    others'; its own is known by its index, not its name.
  - Test to start from: offline, a synthetic sheet of each case, clean today. Then the 84 example
    sheets, which today give 678 `text_overlap` and 1,152 other issues: the new ones counted, and at
    least 15 of each kind read against a picture (`render_sheet`, or `get_screenshot`). One the
    picture shows clear is a wrong report: the box is corrected and the count run again. A kind that
    cannot be made right is left out, and its part stays Open.
  - Files: `schematic_check.py`, `render.py` where the geometry is shared, `main.py` (the
    description's list of kinds), `tests/`.
- **A67 (a), (b), (d)** (Sonnet). `get_component_data` says it reads the board; `add_power_port` in
  `edit_schematic` says the net name shows unless `show_net_name` is false; `place_component` and
  `move_component`, and `build_schematic`'s `orientation` and `mirror`, say the part is rotated first,
  then mirrored in x. About 250 characters in all, a sentence written shorter where the text around it
  allows. Each is checked against Altium before it is written, the last by a three-pin part's pins
  read back. A67 stays Open for (e), (f) and (h). Files: `main.py`, `tests/` where a test reads
  the descriptions.
- **A184** (Sonnet, A67's subagent), found in A67's step and taken by the run, not the owner: a ground
  port placed by `build_schematic` with `show_net_name` false and with true, each ground style, read
  back and captured; then the description's line and the script's comment say what Altium does. The
  geometry `port_overlap` and `render_sheet` give such a port (A72) is held against the same capture.
  Files: `main.py`, `schematic_utils.pas` (a comment), `schematic_check.py` or `render.py` only if
  wrong, `tests/`.
- **A186** and **A187** (default model, one subagent), found by the check and taken by the run's rule
  for a new point, small and in these files; each one's own test is its proof, the check not run again.
  - A186: `get_schematic_data` gives every placed part of a designator asked for, not the first match
    alone: each part of a multi-part symbol, saying which part it is, and each part that shares a
    designator (`R?`). `schematic_height` is not negative, and a mirrored part says so. Test to start
    from: live, a symbol of several parts placed on one sheet, asked for by its designator. Files:
    `main.py`, `schematic_utils.pas`, `tests/`.
  - A187: `get_project_components` names each of `parameter_names` that no matched part has. Test to
    start from: offline, `test_project_components`. Files: `project_components.py`, `main.py` only if
    its description needs it, `tests/`.
- **A87** (Sonnet). The offline tests get a scratch exchange folder and data folder by default, from
  the tests' side; `ServerStatusTest` fakes the process and window lookups. The live tests
  (`ALTIUM_LIVE=1`) keep the real folders. The server's files are not changed; if it cannot be done
  without them, the smallest change there, one that nothing but a test can switch on. The tests that
  start and stop processes of their own stay as they are, a line in each saying so. Test to start
  from: the real exchange and data folders listed (name, size, time) before and after the offline
  list, today changed. The command in `tests.yml` stays as it is. Files: `tests/`.

**Out of this run**: every other open item, A11 parked among them; A67 (e), (f) and (h); the pull
requests open upstream; A139, which waits for a session that meets another box during `run_drc`.

### Lessons

- The *Lessons* of the runs of 2026-12-01, 2026-12-25, 2026-12-26 and the first two of 2026-12-27
  (`closed_items.md`) hold.
- A proof asked on example files is counted on them at the plan: the example sheets held none of A72's
  two overlaps, so the step made its own sheets, printed them from Altium and measured the ink, three
  times the time of the run's other steps.
- What the server draws by itself is held against Altium's own print before a check is built on it:
  `render.py` had pin names 50 mil off and the power ports' symbols wrong (A72).

### Opening answer

The owner, 2026-12-27. Before the question, on the plan's proposal: "gas, bikin rencananya, library
sisa tes boleh dihapus" (the proposal named it: `Parts.IntLib` uninstalled from Altium and the folder
`intlib_live_89jw36kt` in `%TEMP%` removed). Then in one question of four, each choice in the option's
own words:

- Grants: "Semua, fase 2 di sesi baru", for one group, one release, one scenario test, at most two
  rounds: "Commit per langkah, push ad25, folder release + venv, daftar ulang di semua project yang
  memakai altium-mcp" (two at the plan, named to the owner), "tag build-*, halaman release di fork,
  uji headless (boleh di-stop dan di-resume), commit entry ujinya, start/restart Altium kecuali ada
  dokumen lo yang belum disimpan. Tidak ada PR, tidak ada timer. Jalan tanpa nanya sampai laporan."
- A83: "Part kembar digabung". Not taken: columns and rows; no change.
- A85 (c): "Ditolak sebelum menggambar", "Designator yang belum dinomori (R?, C?) tetap boleh
  berulang". Not taken: placed with a warning.
- Extras, all three taken: "A87: tes offline pakai folder sendiri"; "A85 (d) ditutup tanpa fix";
  "A67 (a), (b), (d): kalimat deskripsi".

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] A182: the library uninstalled, the folder removed (started 2026-12-27 14:38; the list read back:
  the other two libraries still installed; Altium let the file go some seconds after)
- [x] A182, the test: committed (started 2026-12-27 14:40; Sonnet, 117k tokens, 11 min, 40 calls; 97bb334)
- [x] A85 (a), (b), (c), (e): committed (started 2026-12-27 14:52; Sonnet, 190k tokens, 21 min, 58 calls; 6afd76a)
- [x] A107: probed, committed (started 2026-12-27 15:15; 191k tokens, 14 min, 39 calls; A183 filed; 39728de)
- [x] A183: committed (started 2026-12-27 15:31; Sonnet, 125k tokens, 7 min, 24 calls; 9162639)
- [x] A83: committed (started 2026-12-27 15:37; Sonnet, 117k tokens, 9 min, 27 calls; 130e335)
- [x] A72: committed (started 2026-12-27 15:47; 311k tokens, 37 min, 85 calls; c6a13c8)
- [x] A67 (a), (b), (d): committed (started 2026-12-27 16:24; Sonnet, 114k tokens, 6 min, 16 calls; A184 filed; 7d276e3)
- [x] A184: committed (started 2026-12-27 16:31; Sonnet, resumed, 152k tokens, 5 min, 16 calls; bc23007)
- [x] A87: committed (started 2026-12-27 16:36; Sonnet, 135k tokens, 9 min, 35 calls; A185 filed; af64855)
- [x] Group 1: tests and release (started 2026-12-27 16:46; build: 20261227-171738; offline 1257 of 1257 in 64
  modules; live 106 of 106 in 19 modules, 2 of them expected failures, by `live_all.ps1` in the checks
  folder, one after another, 27 min; the listing 232,270 characters, 100 tools; Altium restarted twice,
  at 714 and 860 MB free, no file changed)
- [x] Group 1: check (session id: a27d65d3-7e39-442b-82aa-12809b6adba1; started 2026-12-27 17:20,
  0.97 GB free after a restart of Altium, pid 4748; launcher, pid 224, and output
  `check_20261227-171738.ps1` and `.out.txt` in `%LOCALAPPDATA%\altium-mcp\checks`), its outcome sorted
  - Stopped after 9 s by the usage limit (`EXIT 1`, 17:20), nothing tested; resumed once, 19:46, pid 1688,
    1.3 GB free; ended 19:57, 12 min, 112 turns, EXIT 0: A85, A107, A83, A72, A67 (a), (b), (d) held;
    A186 and A187 new, taken; its entry 135a1e5, sorted by a subagent, 112k tokens, 2 min, 15 calls
- [x] A186: committed (started 2026-12-27 20:09, with A187 in one subagent; its first live leg refused at
  418 MB free, Altium restarted, 672 MB, the same subagent going on: 172k tokens, 9 min, 14 calls)
- [x] A187: committed (started 2026-12-27 20:09; 145k tokens, 3 min, 16 calls, with A186's tests)
- [x] Group 1 again (2): tests and release (started 2026-12-27 20:14; build: 20261227-204323; offline 1262 of
  1262 in 64 modules; live 111 of 111 in 19 modules, 2 of them expected failures, by `live_all.ps1`, 26
  min; the listing 232,270 characters, 100 tools; Altium not restarted)
- [x] The report
  - Run ketiga 2026-12-27 selesai hari itu juga, dalam dua sesi fase 2 karena limit pemakaian: tujuh item,
    dua yang ketemu di tengah jalan dan dua temuan ujinya, dua release, satu uji skenario.
  - Closed, lolos uji skenario `build-20261227-171738`: A85, A107, A83, A72. Closed dengan tesnya sendiri:
    A182, A87 (tes saja), A183, A184 di build yang sama, dan A186, A187 di `build-20261227-204323`.
  - A67 (a), (b), (d) lolos uji skenario; itemnya tetap Open untuk (e), (f) dan (h). A85 (d) tidak
    diambil, sesuai jawaban pembuka.
  - Waiting dari run ini: tidak ada.
  - Baru, untuk owner: A185, folder snapshot yang berisi file read-only tidak pernah terhapus.
  - Tidak diuji di Altium: dua sesi memanggil `build_schematic` atau `edit_schematic` bersamaan (A85 (b),
    (e)), hanya tes offline. Kenapa entry 2026-11-25 di A107 cuma menemukan dua parameter tetap tidak diketahui.
  - Keputusan run (baris "Decided ... by the run" di itemnya): A85 `r1` dan `R1` dianggap satu part; A107
    parameter milik model simulasi tidak ikut, `library` berupa nama, `current` selalu ada; A83 urutan
    parameter tidak membedakan part; A72 port punya jenis laporan sendiri, nama pin yang bertumpuk 12 mil
    atau kurang tidak dilaporkan, `render_sheet` ikut geometri Altium; A184 `dev/SCHEMATIC_CONVENTIONS.md`
    ikut dibetulkan; A186 field `schematic_mirrored`, urutan bagian ikut project; A187 tidak ada nama yang
    disebut kalau tidak ada part yang cocok; A183, A184, A186 dan A187 masuk run, putaran kedua tanpa uji
    skenario.
  - Model sesuai plan. Langkah tambahan: A183 dan A184 (Sonnet), A186 dan A187 (model default), putaran
    kedua.
  - Listing tool 231,537 menjadi 232,270 karakter; tidak ada tool atau argumen baru.
  - Tes: offline 1257 lalu 1262 lolos di 64 modul; live 106 lalu 111 di 19 modul, dua di antaranya memang
    diharapkan gagal.
  - Biaya: subagent item 114k sampai 311k token, 3 sampai 37 menit; sort 112k, 2 menit; uji skenario 12
    menit, 112 giliran, berhenti sekali karena limit pemakaian. Altium di-restart lima kali, tidak ada
    file project yang berubah.
  - Tidak dijalankan: uji skenario dan cek singkat di sesi baru untuk build terakhir.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.

## Run 2026-12-28

Seven items in one group: three small faults (A185, A82, A144) and four recipes the owner decided on
2026-11-22 and no run has proved (A54, A47, A62, A52). Phase 2 unattended after the opening answer,
across as many sessions as it needs, from the first step not ticked below. `upstream/main` has no
commit `ad25` lacks (fetched 2026-12-28); the four pull requests (#133 to #136) are open, with no
review.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the run's: the
  option that keeps the server's checks honest and its results true, the smaller change when two are
  equal, written into its item as "Decided <date> by the run, not the owner: ..., because ..." and
  listed in the report.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument. The listing is
  measured before and after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from `server/` in the
  venv): 100 tools, 232,270 characters at `build-20261227-204323`.
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that finds no
  way, stays Open with what was tried written into it, its partial code in a stash named for it
  (`git stash push -m "run 2026-12-28 <code>" -- <files>`), and the run goes on. A permission prompt
  or a dialog nobody answers is the one thing it cannot pass: it writes where it stood below and
  stops, the steps that need no Altium going on first.
- **One subagent per item's line**, the main session thin; serial, one at a time in the main tree on
  `ad25`, never beside a live test or a scenario test. Models: the default model for A144, A62 and
  the check's sort, Sonnet for the rest. The tests and the release are the main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-27-3.md`, read with this run's section, the
  new session's scratchpad and Altium's state at the start in place of the old ones it names. A
  figure here that disagrees with the code or Altium: the code and Altium win, and it says so.
- **Altium** was not running at the plan (968 MB of the host free). The main session alone starts and
  restarts it, as in the first run of 2026-12-27 (`closed_items.md`, *How it runs*):
  `restart_altium.ps1` (`-StartOnly` for the first start), when it hangs, when X2 is over 2.5 GB or
  when the host is under about 450 MB free, `modflag.py` read before; no restart over a modified
  document that no test made.
- **The group**: the offline tests in full, split over three processes (`offline.py 3` in the same
  folder); then the live modules by `live_all.ps1`, one after another: `body_lock`,
  `compile_refresh`, `project_setup`, `snapshot_paths`, `screenshot_fit`, `symbol_footprint`,
  `libraries`, and the new ones; the release by `CLAUDE.md`, *Release and run*, steps 1 to 5,
  registered in every project that registers it; then the check. At most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at the
  release. No pull request in this run, and no timer.

**A recipe's step**, the same for each: the script is written into `docs/recipes.md` in the form that
file's top gives, and a live test reads it out of the file, fills it in and runs it by
`run_altium_script` (`FROM_FILE` of `test_recipes.py`, as `test_live_free_pads` does for A101), on
copies of Altium's examples in a temporary folder. What it did is read back from the saved file or by
another call, never from its own result. Its section says what it does not cover, its line under *No
proved script* goes, and new placeholders go into the file's list and the test's `VALUES`. Test to
start from: the section asked for by its key, missing today.

### The check

As in the third run of 2026-12-27 (`closed_items.md`, *The check*): a headless session in the test
project, by the backlog plugin's `skills/run/check.md`. Under 1.5 GB free, Altium is restarted first;
still under it, the check starts anyway, written on its line. The launcher is
`%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after `check_20261227-171738.ps1` there
(its flags, its `-Resume`, its `EXIT <code>` line) with a new session id, started detached by
`Start-Process`, for which a permission rule stands, the script's path quoted inside one argument
string (its folder has a space). The last check took 12 minutes.

**The sentence**: `Uji skenario release <v>-<stamp> (A82, A144, A54, A47, A62, A52), menurut
reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status, get_project_info,
get_board_summary). A82: check_schematic di salinan sheet yang body part-nya tidak terkunci
(IsNotAccesible di file tersimpan) harus melaporkannya, di beberapa sheet contoh Altium tidak; lalu
ikuti saran perbaikannya dan cek ulang. A144: render_sheet di sheet dengan parameter set dan blanket,
dibandingkan dengan get_screenshot dokumennya: letak, arah dan teksnya. Resep di docs/recipes.md dari
folder release, dijalankan persis seperti tertulis di salinan contoh: A54 netlist hasil compile
(jumlah pin dan net dicocokkan dengan compare_netlist, nama pin dengan get_schematic_pins), A47 ukuran
sheet, title block dan parameter (dibaca balik dari file tersimpan), A62 satu opsi project diubah
(dibaca balik setelah project dibuka lagi, dan apa yang terjadi kalau ada dokumen belum disimpan), A52
sheet dikosongkan dan sheet dikeluarkan dari project (file .PrjPcb dan compile sesudahnya).`
followed by the closing part of `check_20261227-171738.ps1`'s sentence, from `Mesin ini dua monitor` to
its end. An item that stays Open is left out. A185 is proved by its own test.

What the check finds goes four ways: **held**, the item to `closed_items.md` with a `Held` line; **a
fix not holding**, back under `## Open`, fixed and checked again while a round is left; **a new point,
small and in these files**, a new item, its own test its proof; **a new point needing the owner**, a
new Open item for the owner.

### Items

**Group 1**, in this order:

- **A185** (Sonnet). `Sandbox.prune` takes the read-only mark off before it removes a folder, for the
  old `*_snapshot` folders beside the runs too, and a folder still there is named in the log. Counted
  at the plan: 47 folders, 27 past the newest 20, a read-only file in each of the 27. Test to start
  from: offline, `test_sandbox`, an old snapshot holding a read-only file, still there today. The
  owner's real folder is not pruned by a test: the released server does it at its next script run.
  Files: `sandbox.py`, `tests/`.
- **A82** (Sonnet). `check_schematic` reports a placed part with a body graphic that lacks
  `IsNotAccesible=T` in the saved sheet: one issue per library symbol, its designators, the fix named
  (the toggle of `PinsMoveable`, A71). What counts as a body graphic is `GRAPHICS` of
  `test_live_body_lock.py`; pins, designators and parameters never carry the flag. Counted at the
  plan on Altium's 84 example sheets: 1,581 parts, every body graphic of every one has it, so the
  check must report none there. The toggle goes into `docs/recipes.md` as a recipe. Test to start
  from: offline, a synthetic sheet with one such part, clean today; live, a copied sheet whose flags
  are taken off in the file, reported, the recipe run, the sheet saved and clean. Files:
  `schematic_check.py`, `main.py` (one line in the list of kinds), `docs/recipes.md`, `tests/`.
- **A144** (default model): both are drawn. A parameter set (RECORD 43) as
  Altium draws it, with its name, turned as it is placed, and a blanket as its outline without hiding
  what is under it; the blanket's record number is read from a saved sheet first. Counted at the
  plan on the example sheets: 488 records 43, no blanket found, so the blanket is made by script as
  findings 2026-12-06 ("net class directives by blanket", 1) tells. What is drawn is held against
  Altium's own capture before the test is written. Test to start from: offline, `test_render`, a
  synthetic sheet of each, nothing drawn today. Files: `render.py`, `main.py` (the docstring's list),
  `tests/`.
- **A54** (Sonnet), a recipe. The project is compiled first by `get_erc_violations(project_path=...)`;
  the script then only reads `DM_DocumentFlattened`: net, designator, pin number and pin name, one
  line a pin, saved to a file (the intro on A141: no open and no compile in the script).
  `other_utils.pas` walks `DM_Pins` for `get_eco_source`: a start. Read back: the pins and nets
  against `compare_netlist`'s snapshot of the same project, the pin names against
  `get_schematic_pins`, a multi-part component among them.
- **A47** (Sonnet), a recipe: a sheet's size (`SheetStyle`), title block on or off, and document
  parameters set, one added where the sheet has none of that name, then saved. Names and values by
  two lists read by index (the item's record). Read back from the saved file by `read_schdoc`; an
  object on the sheet is where it was.
- **A62** (default model), a probe first, then a recipe. Tried in this order, on a copy
  of an example project with only the test's documents touched: the option set through the project's
  own API and saved, the project left open; else the project closed, its `.PrjPcb` edited (LF only)
  and opened again. A close goes only when `DM_FocusedProject` is the wanted project and none of its
  documents is modified, both read by the script itself, which stops and says so otherwise
  (`WorkspaceManager:CloseObject` acts on the focused project whatever `FileName` it is given). Held:
  an option changed (`AllowSheetEntryNetNames`), read from the file and seen in the next compile's
  nets. Not found, or Altium hangs twice: A62 stays Open, what was tried written into it.
- **A52** (Sonnet), two recipes. One clears a sheet, its parameters and free text notes kept, a
  notice sent for each object removed (A48 b), read back from the saved file and the next compile.
  The other takes a sheet out of its project and saves the project (`DM_RemoveSourceDocument`), read
  back in the `.PrjPcb`: no `[DocumentN]` section left for it, none doubled for another; the file is
  deleted only by a line of its own, the last, that can be left out.

**Group 1 again (2)**, the second round and the last the plan allows. One fix did not hold: A62's option is
changed and saved, but with no sheet of the project open the recipe's next step,
`get_erc_violations(project_path=...)`, still gives the old net names as a success, because nothing tells
the compile of the change. With it the check's new points, in this order:

- **A62 again (2)** and **A188** (default model, one subagent: the class is one). A compile after a project
  option was changed uses it, with no sheet of the project open and with some, by `get_erc_violations` and
  by `compare_netlist`; what makes `DM_Compile` drop its last result with no sheet open is probed first.
  Every caller of `DM_Compile` is held to it, `GetEcoSource` for `preview_eco` too. Test to start from:
  live, on a copy of an example, two nets named by their port alone, the option changed, each of the two
  calls the first after it: the old names today. Files: `other_utils.pas`, `docs/recipes.md`, `tests/`. Its
  proof: the scenario test.
- **A189** (Sonnet). `compare_netlist` takes `?` as no net, and recipe A54 says what `?` is. Test to start
  from: offline, `test_netlist_diff`, pins on `?`, a net today. Files: `netlist_diff.py`, `docs/recipes.md`,
  `tests/`. Its proof: its own test.
- **A190** (default model). A low blanket's collapsed box is where Altium has it, and a `DifferentialPair`
  parameter is never drawn; the rule for the height, and whether it covers the cut corner, is read from
  Altium's captures first. Test to start from: offline, `test_render`; live, `test_live_render_directives`.
  Files: `render.py`, `tests/`. Its proof: its own test.
- **A191** (Sonnet). A list cut by `max_issues_per_sheet` still shows `body_not_locked`, with no new argument
  (the token rule). Test to start from: offline, `test_schematic_check`, more issues than the cap, none of
  that kind listed today. Files: `schematic_check.py`, `main.py`, `tests/`. Its proof: its own test.
- **A192** (Sonnet), text only. Files: `docs/recipes.md`. Its proof: `test_recipes` and a reading of the
  text.

**Out of this run**: every other open item, A11 parked among them; the pull requests open upstream;
A139, which waits for a session that meets another box during `run_drc`.

### Lessons

- The *Lessons* of the runs of 2026-12-01, 2026-12-25, 2026-12-26 and 2026-12-27 (`closed_items.md`)
  hold.
- `if D.Modified then` reads False in a script whatever the flag is; `BoolToStr(D.Modified, True) = 'True'`
  reads it right. The run's own `modflag.py` had the first form, so every "modified:" line of
  `live_leg.ps1`, and the read before a restart, said nothing, in this run and those before; corrected
  2026-12-28 02:42 and tried on a sheet marked modified.
- An item past twice the others' median (A62, 19 min against 7): six probes, four of them for an option
  with no effect on the nets of any example. An option is read for its effect on one case made for it
  first; if there is none, the next option is tried, not the same one another way.
- A62 again and A188, 58 min against 9: 44 of them live legs, 15 to 20 avoidable. Before any cure is tried,
  the first probe shows one case that gives the right result and one that gives the wrong one, by the item's
  own steps, and every later trial starts from that same reset state. A cure is judged on all the tool
  returns (here net names and violation counts), over about 20 repeats, before it goes into the server.

### Opening answer

The owner, 2026-12-28. Before the question, "yap" to the plan's proposal: a run of A185, A82, A144, A54,
A47, A62 and A52, and A73 closed. Then in one question of four, each choice in the option's own words:

- Grants: "Semua, fase 2 di sesi baru", for one group, one release, one scenario test, at most two
  rounds: "Commit per langkah, push ad25, folder release + venv, daftar ulang di semua project yang
  memakai altium-mcp, tag build-*, halaman release di fork, uji headless (boleh di-stop dan
  di-resume), commit entry ujinya, start/restart Altium kecuali ada dokumen lo yang belum disimpan.
  Tidak ada PR, tidak ada timer. Jalan tanpa nanya sampai laporan."
- A144: "Gambar dua-duanya". Not taken: a sentence in the description alone.
- A62: "Coba dua cara": "Pertama lewat API project tanpa menutupnya. Kalau tidak bisa,
  tutup-edit-buka, dan skripnya berhenti sendiri kalau project yang aktif salah atau ada dokumen belum
  disimpan. Dites di salinan contoh. Risikonya Altium macet dan harus di-restart." Not taken: only the
  way without a close; closed as usage.
- Extras, none taken: A108 and A110 closed without a fix, recipes for A69 (a), (f) and for A63 (a),
  (d). The four stay Open as they were.

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] A185: committed (d5f9a6f; started 2026-12-28 01:38; 84k tokens, 3 min, 18 calls)
- [x] A82: committed (61560f3; started 2026-12-28 01:43; 162k tokens, 7 min, 34 calls)
- [x] A144: committed (aa11c73; started 2026-12-28 01:50; 249k tokens, 16 min, 59 calls)
- [x] A54: committed (fcbea39; started 2026-12-28 02:06; 159k tokens, 7 min, 34 calls)
- [x] A47: committed (bf645a2; started 2026-12-28 02:13; 169k tokens, 7 min, 41 calls)
- [x] A62: probed, committed (dbca63d; started 2026-12-28 02:21; 177k tokens, 19 min, 42 calls); by the project's API, no close
- [x] A52: both recipes, committed (2467d18; started 2026-12-28 02:41; 178k tokens, 10 min, 40 calls)
- [x] Group 1: tests and release (started 2026-12-28 02:52; build: 20261228-031400; offline 1274 of 1274 in 64
  modules; live 62 of 62 in 12 modules, 2 of them expected failures, by `live_wait.ps1` beside
  `live_all.ps1`, 17 min; the guard refused the first start at 421 MB free, so each leg waits for 520 MB;
  the listing 232,456 characters, 100 tools; Altium restarted once before, 1165 project files the same)
- [x] Group 1: check (session id: 7c5e3455-9ad8-40a9-be7c-708a55c75bc8; started 2026-12-28 03:16, pid
  4348, Altium restarted before it, 775 MB free; `check_20261228-031400.ps1` and `.out.txt` in
  `%LOCALAPPDATA%\altium-mcp\checks`), its outcome sorted
  - 03:16 to 03:30, 14 min, 155 turns, EXIT 0, not stopped: A82, A144, A54, A47 and A52 held; A62 held in
    part, the compile after the change stale with no sheet open, taken again; A188 to A192 new, taken; its
    entry 5f1d8de; A193 to A195, the run's own leftovers, filed for the owner
- [x] A62 again (2) and A188: committed (0e601c9; started 2026-12-28 03:34; 263k tokens, 58 min, 86 calls); its last
  four live modules left to the group's tests, X2 being over 2.5 GB; Altium restarted 04:33, 1252 files the same
- [x] A189: committed (38732cf; started 2026-12-28 04:35; one subagent for A189, A191 and A192: 145k tokens, 5 min,
  31 calls)
- [x] A190: committed (02ecfe4; started 2026-12-28 04:40; 201k tokens, 18 min, 51 calls)
- [x] A191: committed (9cdb2b8; started 2026-12-28 04:35)
- [x] A192: committed (8bfb0a6; started 2026-12-28 04:35)
- [x] Group 1 again (2): tests and release (started 2026-12-28 04:58; build: 20261228-051320; offline 1284 of 1284 in 64
  modules; live 52 of 52 in 12 modules, 2 of them expected failures, by `live_wait.ps1`, 13 min, no
  document left modified; the listing 232,480 characters, 100 tools)
- [x] Group 1 again (2): check (session id: 23eed217-3908-4f4e-9f05-04560a85940f; started 2026-12-28 05:15, pid 5660,
  Altium restarted before it, 1252 project files the same, 1153 MB free; `check_20261228-051320.ps1` and
  `.out.txt` in `%LOCALAPPDATA%\altium-mcp\checks`), its outcome sorted
  - 05:15 to 05:31, 16 min, 202 turns, EXIT 0, not stopped: A62 and A188 held, closed; A189 to A192 held
    again; its entry eb1b094; A196 to A198 new, for the owner, none brought by this build
- [x] The report (started 2026-12-28 05:34)
  - Run 2026-12-28 selesai hari itu juga dalam satu sesi fase 2: tujuh item, satu perbaikan yang diulang
    dan lima temuan ujinya, dua release, dua uji skenario, dua ronde (batas plan).
  - Closed, lolos uji skenario `build-20261228-031400`: A82, A144, A54, A47, A52. Lolos uji skenario
    `build-20261228-051320`: A62 (ronde pertama hanya sebagian) dan A188. Closed dengan tesnya sendiri:
    A185 di build pertama; A189, A190, A191, A192 di build kedua, dan lolos juga di uji skenarionya.
  - Waiting dari run ini: tidak ada.
  - Baru, untuk owner, belum diputuskan: A193 (tinggi teks, bold dan harness di `render_sheet`), A194
    (tanda modified board dibaca salah di `query_objects`, dari kode saja), A195 (`add_project_document`
    tidak menyimpan project lain, dari kode saja), A196 (sheet yang ditutup tanpa simpan tetap di-compile
    dengan editan yang dibuang, `reload_document` bisa tidak membuangnya, dua-duanya dilaporkan sukses),
    A197 (`preview_eco`, part multi-bagian di daftar buang dan tambah sekaligus), A198 (satu kalimat di
    resep A52). A196 yang paling penting: hasilnya salah tapi dilaporkan sukses.
  - Tidak diuji: `get_erc_violations` sebagai panggilan pertama setelah opsi diubah dengan semua sheet
    terbuka dan tidak ada yang diedit; dua opsi project lain tidak mengubah nama net di contoh mana pun.
  - Keputusan run (baris "Decided ... by the run" di itemnya): A82 resepnya mengunci semua part di sheet
    dan tidak menyimpan; A144 blanket tanpa isian dan tanpa segitiga; A54 netlist keluar sebagai teks,
    bukan file; A47 parameter baru disembunyikan; A62 opsi diubah lewat API project, cara
    tutup-edit-buka tidak ditulis; A52 bagian `[DocumentN]` yang basi dihapus sesi, file sheet juga;
    A62 dan A188 satu sheet yang tertutup dibaca dari file di setiap compile, tidak dibuka; A189 skrip
    A54 tetap menulis `?`, artinya dijelaskan di resep; A190 parameter milik sheet tidak digambar; A191
    tiap jenis masalah bergiliran sampai batasnya; A188 sampai A192 masuk run.
  - Diubah dari plan: kalimat uji A54 (project beberapa sheet), A62 (`AllowPortNetNames`) dan A52 (langkah
    sesudah skrip). Model sesuai plan; A189, A191 dan A192 satu subagent.
  - Listing tool 232,270 menjadi 232,480 karakter; tidak ada tool atau argumen baru.
  - Tes: offline 1274 lalu 1284 lolos di 64 modul; live 62 lalu 52 di 12 modul, dua di antaranya memang
    diharapkan gagal.
  - Biaya: subagent item 84k sampai 263k token, 3 sampai 58 menit (yang terlama A62 lagi, sebabnya di
    *Lessons*); sort 168k dan 159k, 3 dan 2 menit; uji skenario 14 dan 16 menit, 155 dan 202 giliran, tidak
    ada yang berhenti. Altium di-restart empat kali, tidak ada file project yang berubah.
  - PR upstream #133 sampai #136: masih terbuka, belum ada review atau komentar.
  - Pertanyaan hook yang tidak ditanyakan: tidak ada.
