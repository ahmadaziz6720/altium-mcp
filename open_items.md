# Open Items

What sessions found in this fork's server and what was decided about each, A-numbered.
The raw entries are in [`findings.md`](findings.md); this file holds the items. Each item
names where it goes: **upstream** (an issue or PR at `coffeenmusic/altium-mcp`), **local**
(a fix on `ad25`, sent upstream as a PR when it is general), **usage** (a note for the
sessions that use the server), or **not taken**.

Two sections: **Open**, not yet fixed; **Waiting**, fixed and not yet settled (a PR not
merged, a fix not yet run in a session), its status naming who proves it. An item merged
upstream, run and held, or decided against moves with its record to
[`closed_items.md`](closed_items.md), and so does a run's section once every step of it is
ticked. The layout is the `backlog` plugin's `format.md` (v0.1, since 2026-11-15).

**Open: A11, A15, A34, A59, A60, A63 to A65, A67, A69, A95, A100, A102 to A105, A108 to A110, A117, A118, A200 to A205.**
Sorted 2026-12-31, the entry of 2026-12-30 (the probe of a hidden desktop): A199, new, built the same day
on the owner's word, before the run of 2026-12-30 goes on; A200, new; A201, new, measured in that run.
Sorted 2026-12-30, no entry in it: the four pull requests upstream, #133 to #136, were merged that
day, so A1, A2, A148, A149, A151, A152 and A158 are closed; only A139 is left under Waiting.
The run of 2026-12-28 is done the same day: its section, every step ticked and its report the last step's
lines, is at the end of `closed_items.md`. A82, A144, A54, A47, A52, A62 and A188 held in its two scenario
tests and closed, A185 and A189 to A192 closed on their own tests; left for the owner: A193 to A198, A196
first, as its results are wrong and reported as success. `build-20261228-051320` is the release registered.
A73 closed the same day on the owner's word.
The run of 2026-12-30 is planned, its section below: the update to `upstream/main`, then A196, A194,
A198, A197, A195 and A193.
Sorted 2026-12-28, the second entry of 2026-12-28 (the scenario test of `build-20261228-051320`): A62 and
A188 held and closed; A189 to A192 held again, closed as they were; A196, new (a sheet closed without
saving is still compiled with its dropped edits, and `reload_document` can keep them, both reported as
success), A197, new (`preview_eco` lists a component both to remove and to add), and A198, new (a
sentence for recipe A52), all three for the owner.
Sorted 2026-12-28, the entry of 2026-12-28 (the scenario test of `build-20261228-031400`): A82, A144,
A54, A47 and A52 held and closed; A62 back to Open, held but for its next compile, which keeps the old
nets when no sheet of the project is open; A188, new (`compare_netlist` compares a stale compile),
A189, new (a pin with no net listed under the net `?`), A190, new (`render_sheet`'s low blankets and a
shown `DifferentialPair`), A191, new (`body_not_locked` cut off first), and A192, new (what the
recipes' sections leave out), all five taken into the run with A62; A193, A194 and A195, new, left by
the run, for the owner.
Sorted 2026-12-27, the third entry of 2026-12-27 (the scenario test of `build-20261227-171738`):
A85, A107, A83 and A72 held and closed; A67 (a), (b) and (d) held, open for its other parts; A186, new
(`get_schematic_data` gives only the first placed part of a designator), and A187, new
(`get_project_components` does not say that a parameter name is on no part), both taken into the run and closed the
same day (`build-20261227-204323`);
A60 met again, a line in it.
Sorted 2026-12-27, the second entry of 2026-12-27 (the scenario test of `build-20261227-101910`):
A177, A172, A111, A98 and A101 held and closed; A179, new (`check_silkscreen` does not ask the mask
rule about tracks and pours), A180, new (`place_components` splits the tracks of the nets it
touches), and A181, new (`place_components` turns a part it changes side by 180 degrees), all three
taken into the run; A182, new, from the run's step on the old test folders (a live test's library
left installed in Altium), for the owner; point 9's lesson on comparing with the DRC into the usage
prose below.
Sorted 2026-12-27, the entry of 2026-12-27 (the scenario test of `build-20261227-030900`): A171,
A145, A140, A143, A31 and A141 held and closed; A173, new (`run_drc` with `rules` leaves a
silk-to-silk rule's report rows out), A174, new (`check_silkscreen`'s distance is not the DRC's),
A175, new (two `get_screenshot` calls at once run over each other), and A176, new (a taskbar
preview named only as explorer.exe), all four taken into the run; point 12's lesson on a sheet's
view into the usage prose below.
Sorted 2026-12-26, the fourth entry of 2026-12-26 (the scenario test of
`build-20261226-220559`): A164, A33, A32, A106, A81 and A61 held and closed; A168, new (a name in
`run_drc`'s `rules` whose rules are all disabled reads as clean), A169, new (a waiting script's
result lost to a command that never ran), and A170, new (`build_schematic` leaves a `.SchLib` it
opened marked modified), all three taken into the run and closed the same day
(`build-20261226-234745`); point 10's lesson on the front document
into the usage prose below.
Sorted 2026-12-26, the third entry of 2026-12-26 (the scenario test of
`build-20261226-185127`): A39, A43 and A160 to A163 held and closed; A105 (i), (a), (c) and (f)
held and (b) in part, A107 (the property's case) and A159 (the description) held, the three
open for their other parts; A165, new (`place_components` does not name a designator given
twice), A166, new (two odd pads keep their fields on every pin), and A167, new (`run_drc`'s
list cut by `max_violations` does not say so, and mils from rounded millimetres), all taken
into group 2 of the run and closed the same day (`build-20261226-192029`); a line in A164; point 14's lesson on the DRC report's tab into the
usage prose below.
Sorted 2026-12-26, the second entry of 2026-12-26 (the scenario test of
`build-20261226-124120`): A97, A121, A125, A79, A80, A133 and A86 held and closed; A95 (the
rules not reached), A105 (e), A107 (the property values) and A143 (a) held, the four open for
their other parts; A159, new (`check_placement` measures nothing across two layers), A160,
new (a name in `run_drc`'s `rules` that matches no rule reads as clean), A161, new (a
differential pair without its name, "object 0"), and a new part of A107 (the property's
case), all taken into group 2 of the run, the measuring across layers for the owner.
Sorted 2026-12-26,
the entry of 2026-12-26 (the scenario test of `build-20261226-004526`): A142, A138, A122 and
A153 held and closed; A151 and A152 held, waiting for their upstream PR; A139 not covered,
waiting for a session that meets another box during `run_drc`; A154, new (a route taken off
by `undo_on_violation` leaves the net's other tracks split, reported as taken off), A155, new
(the via refusal's wrong diameter and the board left marked modified), A156, new
(`scope_warning` speaks of one rule), and A157, new (an earlier report taken as the check's
own), all four fixed in the run and closed; part (i) of A105 (the reply's indentation), for the
owner. A158, new, left by the run, for the owner.
Sorted 2026-12-25, the second entry of 2026-12-25 (the scenario test of
`build-20261225-223905`): A147 held and closed; A148 and A149 held, waiting for their upstream PR;
A151, new (a stub kept where only a power port is at its far end), A152, new (empty wire
lists in a mirrored part's dry run), A153, new (the reply's size for a batch), all three for
the owner. A150 not taken by the owner, closed.
Sorted 2026-12-25, the entry of 2026-12-25 (the scenario test of the build that merges
upstream 0.8.1, `build-20261225-115647`): A136 and A137 held and closed; A147, new (two
recipes mark every open PCB document modified), A148, new (`replace_component` calls a
connected net open and leaves a wire stub), A149, new (its `details` name a workspace not
used), A150, new (`render_sheet` draws a CJK character as a box), all for the owner; A145
met again; `replace_component` from a workspace, or on a mirrored or multi-part component,
not covered. Sorted 2026-12-12, the five design sessions' entries of 2026-12-06 (seventh to eleventh, on `build-20261206-133918`): A141, new (a script opening and compiling a project froze Altium, no dialog), A142, new (`get_schematic_data` read the focused project's parts, not the compiled one's, reported as success), A143, new (`get_screenshot`'s `document:` target says no Altium window when it is minimized), A144, new (`render_sheet` draws no parameter set or blanket), A145, new (the automatic snapshot misses a path built from parts), A146, new (the iterator lint warned on a script with no such loop), all for the owner; A63, A65, A69 (a, d, f), A11 and A118 met again, a line in A69 (b) (`set_parameter` sets a Comment); A56's recipe held, closed as it was. The run of
2026-12-01 is done (2026-12-06), its section moved to `closed_items.md`. Sorted
2026-12-06, the sixth entry of 2026-12-06 (the scenario test of group 8's build,
`build-20261206-133918`): A112, A99, A53 and A37 held and closed, a dialog holding a sandbox
script closed and named, the iterator and PreProcess/PostProcess lint as built and the
stack-up dry run listing the existing dielectric's values; A32 (f) and A64 (d) held, both
items open for their other parts; A114's recipes checked, closed as it was; A136, new (four
recipes corrected, each given its "Proved by" line), and A137, new (`dialogs_dismissed` 0
for the query compiler's box answered), taken into group 8; A138, new (`run_drc` names the
query compiler's box only as a message), and A139, new (the raw DRC reply after a box
answered, reported as success), for the next run; A140, new (the stack-up dry run's count
and `above`), for the owner. Sorted
2026-12-06, the fifth entry of 2026-12-06 (the scenario test of group 7's build,
`build-20261206-115024`): A68, A131, A42, A36 and A23 held and closed, `delete_at` removing
one object per op, the `.SchLib` files a call opened closed, a sheet's flag kept when
nothing applied, a board found under its 8.3 path and a connection's ends named whatever
the read; A135, new (the `designators` description narrower than the pad naming, and the
`delete_at` warning plural for one object), taken into group 8. Sorted
2026-12-06, the fourth entry of 2026-12-06 (the scenario test of group 6 again (2)'s build,
`build-20261206-090508`): A116 and A132 held and closed, `footprint_libraries` naming every
part placed from a `.SchLib` (null where its link names no library) and the empty read's
advice gone where the sheets were read; A131 met again, the `.SchLib` files it spared being
those with a same-name `.PcbLib` beside, not one opened before the call, still in group 7;
A61 met again (an empty schematic read leaves a sheet it opened open, unsaid). Sorted
2026-12-06, the third entry of 2026-12-06 (the scenario test of group 6's build,
`build-20261206-083001`): A120 and A129 held and closed; A67 (g) held, A67 open for its
other parts; A116 back to Open, its relinking holding and its `footprint_libraries`
leaving out the parts whose link it kept, taken again into the run as A116 again (2) with
A132, new (A67 (g)'s empty read advises focusing a project already focused), into group 6
again (2); A131, new (`edit_schematic` leaves the `.SchLib` files it opened marked
modified), taken into group 7 beside A42; A133, new (a capture takes in another program's
window over the area), and A134, new (live tests' folders left in `%TEMP%`), for the owner;
A34 met again (the message tool cannot see Altium's WPF "Unsaved Changes" box). Sorted
2026-12-06, the second entry of 2026-12-06 (the scenario test of group 5's build,
`build-20261206-041220`): A90, A91, A127, A128 and A48 held and closed; A64 (c) and A63 (c)
held, both items open for their other parts; A129, new (A90's refused capture leaves the
focus moved), taken into group 6; A130, new (the batch's `VIA` record not in its
description), for the owner; A39 met again. Sorted
2026-12-06, the entry of 2026-12-06 (the scenario test of group 4 again (2)'s build,
`build-20261206-022148`): A126 held and closed; a probe's boards left open in Altium, a
lesson in the run's section. Sorted
2026-12-06, the sixth entry of 2026-12-05 (the scenario test of group 4's build,
`build-20261205-234756`): A94, A89, A93, A96 and A123 held and closed; A126 back to Open,
its refusal holding for one bad scope and not for two, taken again into the run as A126
again (2) with `query_objects`' position (point 7); A23 met again. Sorted
2026-12-05, the fifth entry of 2026-12-05 (the scenario test of group 3 again (2)'s build,
`build-20261205-201347`): A113 held and closed; A126, new, its refusals' wording, taken
into group 4; A34, A96 and A125 met again. Sorted 2026-12-05, the fourth entry of 2026-12-05 (the scenario test of group 3's build,
`build-20261205-194401`): A38 and A124 held and closed; A113 back to Open, its refusal
holding only once per scope in a session, taken again into the run; A125, new, for the
owner. Sorted 2026-12-05, the third entry of 2026-12-05 (the scenario test of group 2 again (2)'s build,
`build-20261205-170140`): A25 held and closed; its hidden designators counted as placed by
`auto_place_silkscreen`, a line in A105 (e). Sorted 2026-12-05, the second entry of 2026-12-05 (the scenario test of group 2's build,
`build-20261205-162656`): A88 and A115 held and closed; A25 back to Open, its region set
but `Board.BoardOutline` still wrong in the session, taken again into the run as group 2
again (2); A124, new (the refusal and the save's result of `reload_document`), taken into
group 3; A96 and A121 met again; point 5's lesson on `area` into the usage prose below.
Sorted 2026-12-05, the entry of 2026-12-05 (the scenario test of `build-20261205-114339`, the update
to upstream 0.8.0): A84 held and closed; A121 (`render_pcb` paints a non-copper region over
the board, reported success) and A122 (`route_path` placed a via with no ring), new, for the
owner; a line in A112 (the resident's form listed as a dialog); A32, A39, A61, A88 and A96
met again; parts (h) of A67 and A105, (n) of A100. A119
closed 2026-12-05 at the re-plan of the run of 2026-12-01, its cause fixed in `CLAUDE.md`. Sorted
2026-12-05, the eighteen entries of 2026-12-01 and 2026-12-02 (design sessions: a second
board and its library, outlines and mounting holes, footprint bodies and courtyards, rule
scopes, free silk, sheet edits, an audit, an Update PCB read back), all on
`build-20261115-172812`, older than every fix since and than the update: A112 to A120, new,
for the owner, of which A113 (a rule scope that matches every object or none, reported
success), A115 (a via's net lost at a reopen) and A116 (a footprint linked to the wrong
library) report success with a wrong result; parts (c) of A60, (d) of A64, (g) of A67, (f)
and (g) of A69, (f) of A32, (j) to (m) of A100 and (g) of A105; A25 met again in four
entries, and lines in A11, A34, A36, A47, A53, A54, A59, A61 to A65, A88, A90, A92, A95 to
A99, A101 to A103, A107 and A111; A48, A50 and A60 (a) met on a build before their fixes.
A119: the sessions that wrote these entries ran a registration four releases behind the newest. Sorted
2026-12-01, the 32 entries of 2026-11-23 to 2026-11-30 (placement, routing, silkscreen,
library, BOM, fabrication and panel sessions, all on `build-20261115-172812`, older than
the run of 2026-11-22's builds): A88 to A111, new, for the owner; A25 met again in seven
entries and wider than its title, its stale region leaving a Gerber outline open; lines or
parts in A11, A23, A32, A34, A37 to A39, A47, A51, A53, A54, A60, A62 to A65, A67, A69 and
A81; A48, A49, A56, A57, A60 (a) and A70 met on a build before their fixes. Those that
report success with a wrong result or lost work: A88 (a scripted save wrote nothing and
the session's edits were lost), A89 to A94 and A96. No run was in progress, so on the
owner's word (2026-12-01) the items under `## Open` were put in order of importance: wrong
results and lost work first, then what blocks or misleads a session, then missing tools by
how often they were met, then result size, then the update (A84). The run
of 2026-11-22 is done (2026-11-23): its section, every step ticked and its report the last
step's lines, moved to `closed_items.md`; its open leftovers filed as A82 to A87. Sorted
2026-11-23, the fourth entry of 2026-11-23 (the scenario test of group 3's build,
`build-20261123-140004`): A57, A66, A41, A70, A28, A77 and A78 held and closed; A60 (a)
held, A60 open for (b); A79, A80 and A81, new, out of the run, for the owner. Sorted
2026-11-23, the third entry of 2026-11-23 (the scenario test of group 2's build,
`build-20261123-103915`): A46, A58, A45, A26, A27, A71, A56 and A75 held and closed, A55
closed as usage; A77 and A78, new, taken into group 3; A61, met again; A34 and A52,
checked. Sorted 2026-11-23, the second entry of 2026-11-23 (the scenario test of group
1's second build, `build-20261123-031122`): A74 held and closed; A48 (b) checked, the part built held and the
rest still open; A76, new, not taken into the run; A34, met again. Sorted
2026-11-23, the entry of 2026-11-23 (the scenario test of group 1's build,
`build-20261123-001227`): A49 and A50 held and closed; A48 back to Open, held for edits and
not for objects a script removed, taken again as A48 (b); A74 and A75, new; A26, A34 and
A44, met again. Sorted 2026-11-22, the entry of 2026-11-22 (token cost of seventeen design sessions): A49, A46, A58
and A57, met again, the four where the server's results weigh most. Sorted
2026-11-22, the eighteen entries of 2026-11-18 to 2026-11-20 (schematic and library work on
`build-20261115-172812`): A45 to A72, new; A34 (f), a new part; A26 and A28, met again. Most
of the new items are tools missing for schematic and library work; those that report success
with a wrong result are A45, A48, A50, A66 and A71, and A63 (c) and A64 (a) lost work
silently.

The third run of 2026-12-27, on schematic reads and builds, is done (2026-12-27): A182, A85, A107, A83,
A72, A87 and A67 (a), (b) and (d), A183 and A184 found on the way, and the two its scenario test found
(A186, A187), two releases; its section, its report the last step's lines, moved to `closed_items.md`.
What it left: A185, new, for the owner, and A67 open for (e), (f) and (h).

The run of 2026-12-26 is done (2026-12-26): twenty points in two groups and what their scenario
tests found, three releases; its section, its report the last step's lines, moved to
`closed_items.md`. Closed at its plan: A51 and A76 as usage, A130 decided against; A11 parked. What
it left: A164 for the next run, since held and closed, and the parts of A95, A105, A107 and A143 (the last two since held and closed) still open. A159 closed
after it, on the owner's word: no measuring across layers.

The second run of 2026-12-27, on placement and small reads, is done (2026-12-27): A177, A172, A111,
A98, A101 and A178, and the three its scenario test found (A179 to A181), two releases; its section,
its report the last step's lines, moved to `closed_items.md`. What it left: A182, new, for the owner.

The run of 2026-12-27 is done (2026-12-27): A44, A134, A171, A145, A140, A143, A31 and A141, and the
four its scenario test found (A173 to A176), two releases; its section, its report the last step's
lines, moved to `closed_items.md`. Closed at its plan: A146. What it left: A172, A177 and A178, new,
all since held and closed.
A141's freeze was not reproduced, its cause unknown: the usage alone is written.

The second run of 2026-12-26, on messages and focus, is done (2026-12-26): A164, A33, A32, A106,
A81 and A61, and the three its scenario test found (A168 to A170), two releases; its section, its
report the last step's lines, moved to `closed_items.md`. What it left: A171, new, and a line in
A31, both since held and closed.

The run of 2026-12-25 is done (2026-12-26): seven items and the four its scenario test found, two
releases; its section, its report the last step's lines, moved to `closed_items.md`. What it left:
A151 and A152 for the upstream PR, A139 for a session that meets another box during `run_drc`,
A158 and part (i) of A105 for the owner.

The run of 2026-12-01 is done (2026-12-06): the update to upstream 0.8.0 and eight groups, eleven releases; its section, every step ticked and its report the last step's lines, moved to `closed_items.md`. What it left is filed: A136 and A137, since held and closed, A138 and A139 for the next run, A121, A122, A125, A130, A133, A134 and A140 for the owner, and the parts of A32 (since held and closed), A63, A64, A67, A73 and A100 still open.

The owner, 2026-11-22, on the items above: "gw gamau bikin fitur tapi terus2an dan konsumsi
token tambah gede" (no stream of features that keeps growing token use). Every tool and
argument is sent in every turn of every session that loads the server, so a new one costs
for good, used or not. Proposed in that session, not decided: first the items that report
success with a wrong result or lose work (A45, A48, A50, A66, A71, A63 (c), A64 (a)) and
those that shrink a result (A49, A46, A57); most "no tool for X" items (A47, A59, A62 to
A65, A69 and the like) to usage notes on how the script does it, or not taken, a few at
most as ops on an existing tool. For `get_erc_violations` (A49, A50), no new argument: the
result grouped by type with a count and two or three details each, the full list left in
the file it already writes, and the suppressed ones counted apart (`suppressed: n`).
Upstream's `get_erc_violations` is the same code as `ad25`'s: both faults are upstream's.

A2, A7, A4 and A6 went out together in `build-20261112-120520` (owner, 2026-11-12), so one
scenario test covers them; A3 and A8 were not waited for. That test ran and held for
all four (findings 2026-11-12, third entry). A live test uses the helpers in
`server/tests/live_altium.py` (`ALTIUM_LIVE=1`, the server's own tools, its own boards
closed unsaved). A board a test saves and reopens is a copy of an existing one: a new
document saved by script writes no file, and a net a script creates is gone after a save.
Altium's 16-layer example board is opened once per run at most: three opens filled its
memory (findings 2026-11-12, second entry, 3 to 5).
After `run_drc` the focused document is its report: a script takes the board by
`PCBServer.GetPCBBoardByPath`, not `GetCurrentPCBBoard` (findings 2026-11-14, 1).
A project not yet open is opened and compiled by `get_erc_violations(project_path=...)`
first, and a script then only reads it (its `DM_DocumentFlattened`): a script that opened and
compiled one froze Altium once, cause unknown (A141). A script that must open a project itself
does so with `GetWorkspace.DM_OpenProject(<path>, True)`
before its board: `Client.OpenDocument('PrjPcb', <path>)` put the board under Free
Documents. The DRC report is open under a `file:///` name, and
`Client.GetDocumentByPath` on its path returns nil (findings 2026-11-14, second entry, 5).
With `keep_report` that tab stays open in Altium: it is closed by looking for the report's file
name among the documents of each server module (findings 2026-12-26, the scenario test of
`build-20261226-185127`, 14).
After a script that closes documents, the front document is read, and shown again if need be, in
a call of its own: a script that closed eleven and then showed the home page read it as in front,
and the next call found another document there (findings 2026-12-26, the scenario test of
`build-20261226-220559`, 10).
`SCH:Jump` did not move a sheet's view, `SCH:Zoom` with `Action=ZoomIn` zooms about the mouse
pointer, and showing the home page after a script that closes may need doing twice (findings
2026-12-27, 12).
`check_silkscreen` is compared with the DRC only on a board whose DRC checks the silk kinds, which
neither example board's does: `run_drc` with `rules` says so (`rules_not_checked`), without `rules`
it gives 0 violations and no note (findings 2026-12-27, the scenario test of
`build-20261227-101910`, 9).
Closing Altium is not free of writes: a restart with nothing modified wrote a generated
`.PrjPcbStructure` again and touched other generated files, so a restart hashes the open
projects' files before and compares them after (Run 2026-11-22).
`modify_pcb_objects` and `delete_pcb_objects` with `area` take only objects wholly inside it,
a via's whole diameter: a 24 mil via with its centre 10 mil inside the box's edge matched
nothing (the result's warning "No object matched the filters.", `success` true), a larger box
took it (findings 2026-12-05, second entry, point 5).
Two compiles are compared by `errors` and their groups, not by `total`: Altium's component
revision warnings come and go between compiles of the same sheets (A76, closed).
This machine has two monitors (the owner, 2026-12-06): Altium's main window on the second,
its popups and dialogs on the laptop's screen, so a dialog is never sought inside the main
window's rectangle (A112's "Zoom Value" box), and a screenshot test failing here
(`screenshot_fit` 0/2 since the update) is read against that first. A live pass is limited
by the host's free memory as much as by Altium's: a module run past about 180 s was moved to
the background and killed by Claude Code at 425 MB free; one test class per call, in the
foreground, and a restart of Altium before the host falls under about 450 MB (Run
2026-12-01, group 8). A live test is started only when no `unittest` process is left: one moved to
the background goes on, and two at once lose a script's reply and cancel each other's dialogs
(Run 2026-12-25). A live test can leave a board with no path (`PCB1.PcbDoc`) that only
Altium's close shows, as "Unsaved Changes": it is answered Don't Save, the projects' hashes
compared after.

A17 and A18 went out together in `build-20261114-145312` (owner, 2026-11-14): one scenario
test covers both. That test ran and held for both (findings 2026-11-14, second entry).
A29 and A30 went out together in `build-20261115-114630` (owner, 2026-11-15): one scenario
test covers both. It ran, the second time from the start, and held for both (findings
2026-11-15, first entry); what it left is A31, A32 and A34.
A35, A13, A14 and A12 (group 4 of the run) went out together in `build-20261115-143551`
(the run, 2026-11-15): one scenario test covers them. It ran (stopped once by the usage limit
and resumed) and held for A35, A13 and A12, and for A14 but its priority (findings
2026-11-15, second entry); what it left is A37 to A39.
A40 and A8 (group 5 of the run) went out together in `build-20261115-172812` (the run,
2026-11-15): one scenario test covers them. It ran once, not stopped, and held for both
(findings 2026-11-15, third entry); what it left is A41 to A44, and A26 met again.

A10 to A16 come from a review of the tools against a whole design flow (schematic and
missing library parts, ERC; a board with its rules and layer stack; placement; routing,
DRC; fabrication outputs for an assembly service), not from a session's entry: what the
flow needs that no tool does (2026-11-12). They are features, not faults.

## Run 2026-12-30

The update to `upstream/main` first, then six items in one group, in the owner's order: A196, A194, A198,
A197, A195, A193. Phase 2 unattended after the opening answer, across as many sessions as it needs, from
the first step not ticked below. The other open items were not read for this plan.

### How it runs

- **Unattended.** After the opening answer nothing is asked. A decision met mid-run is the run's: the
  option that keeps the server's checks honest and its results true, the smaller change when two are
  equal, written into its item as "Decided <date> by the run, not the owner: ..., because ..." and
  listed in the report.
- **Altium on the hidden desktop** (A199, the owner's word 2026-12-31): from here on every command of
  this run that reaches Altium, a subagent's too, is started with
  `python server/hidden_desktop.py run ...`: `restart_altium.ps1`, `live_wait.ps1` and the check's
  launcher as `... run pwsh -NoProfile -File <script>`, a probe or one test as its own command. Altium
  is started by `hidden_desktop.py start` and closed by `close`. In a session on
  another account (`CLAUDE_CONFIG_DIR` set), `claude mcp` is run with it unset and the check's launcher
  calls that account's command (`claude-b`) in place of `claude` (`CLAUDE.md`, *Release and run*, step 4).
  A canvas is not captured there, only drawn by the render tools: A193's comparison, which checks that
  drawing, is made on the owner's desktop, last, and the check's sentence says so. The sentence names A199
  as well.
- **The token rule** (the owner, 2026-11-22, the intro): no new tool, no new argument. The listing is
  measured before and after (`%LOCALAPPDATA%\altium-mcp\checks\listing.py`, from `server/` in the
  venv): 100 tools, 232,480 characters at `ca37bac`.
- **Never stop on one item.** A fix that does not hold after a fair try, or a probe that finds no
  way, stays Open with what was tried written into it, its partial code in a stash named for it
  (`git stash push -m "run 2026-12-30 <code>" -- <files>`), and the run goes on. A permission prompt
  or a dialog nobody answers is the one thing it cannot pass: it writes where it stood below and
  stops, the steps that need no Altium going on first.
- **One subagent per item's line**, the main session thin; serial, one at a time in the main tree on
  `ad25`, never beside a live test or a scenario test. Models: Sonnet for A194 and A198, the default
  model for the rest and for the check's sort. The merge, the branches, the tests and the release are
  the main session's own.
- **A subagent's brief**: its item, its lines below, the lessons below, and the rules in
  `%LOCALAPPDATA%\altium-mcp\checks\brief_rules_run-2026-12-28.md`, read with this run's section, the
  new session's scratchpad, the installed `backlog` version's folder and Altium's state at the start in
  place of the old ones it names. A figure here that disagrees with the code or Altium: the code and
  Altium win, and it says so.
- **Altium** was not running at the plan (2.6 GB of the host free). The main session alone starts and
  restarts it, as in the first run of 2026-12-27 (`closed_items.md`, *How it runs*):
  `restart_altium.ps1` (`-StartOnly` for the first start), when it hangs, when X2 is over 2.5 GB or
  when the host is under about 450 MB free, and after A197's check; `modflag.py` read before; no
  restart over a modified document that no test made.
- **The group**: the offline tests in full, split over three processes (`offline.py 3` in the same
  folder; 1284 in 64 modules at the last release); then the live modules by `live_wait.ps1`, one after
  another: `layout`, `layer_stackup`, `set_layer_stackup`, `replace_wires`, `route_layers` (the merge),
  `compile_option`, `compile_refresh`, `reload_document`, `project_components`, `erc`,
  `project_option_recipe`, `sheet_clear_recipe` (A196), `create_pcb_rule`, `disabled_rules` (A194),
  `project_setup` (A195), `render_directives` (A193), and the new ones; the release by `CLAUDE.md`,
  *Release and run*, steps 1 to 5, registered in every project that registers it; then the check. At
  most two rounds of these.
- **Commits**: one per checklist line, as `git-workflow:pr` gives a commit here; pushed at the
  release. No pull request in this run, and no timer.

### The check

As in the run of 2026-12-28 (`closed_items.md`, *The check*): a headless session in the test project, by
the backlog plugin's `skills/run/check.md`. Under 1.5 GB free, Altium is restarted first; still under
it, the check starts anyway, written on its line. The launcher is
`%LOCALAPPDATA%\altium-mcp\checks\check_<stamp>.ps1`, written after `check_20261228-051320.ps1` there
(its flags, its `-Resume`, its `EXIT <code>` line) with a new session id, started detached by
`Start-Process`, for which a permission rule stands, the script's path quoted inside one argument
string (its folder has a space). The last two checks took 14 and 16 minutes.

**The sentence**: `Uji skenario release <v>-<stamp> (merge upstream #137, A196, A194, A198, A197, A195,
A193), menurut reports/uji-skenario.md. Tanpa nanya apa-apa. Cek singkat dulu (get_server_status,
get_project_info, get_board_summary). Merge: place_copper dan place_polygon_pour di salinan board, simpan
tanpa dibuka lagi (Altium menutup outline-nya sendiri waktu file dibuka): di Altium dan di file, outline pour
tertutup tanpa titik di (0,0) dan luasnya benar; get_pcb_layer_stackup tetap
mendaftar tiap dielectric. A196: di salinan project beberapa sheet, hapus satu part tanpa simpan, compile,
tutup sheet tanpa simpan lewat skrip, lalu get_project_components, compare_netlist, get_erc_violations dan
preview_eco masing-masing jadi panggilan pertama: part-nya harus ada lagi, sama dengan file; ulangi untuk
sheet pertama dan sheet lain di project, dan dengan dua sheet; lalu buka lagi sheet itu,
reload_document(discard_changes=true) harus memberi isi file; editan belum disimpan di sheet yang masih
terbuka harus tetap ikut di-compile. A194: query_objects dan aturan yang scope-nya dihitung, di board yang
belum dan yang sudah modified: tanda modified sesudahnya sama seperti sebelumnya. A198: resep A52 di
docs/recipes.md dari folder release, bagian sheet symbol yang tertinggal, dicocokkan dengan ERC. A197:
preview_eco dengan satu bagian part multi-bagian dihapus (yang unique id-nya dipakai board). A195:
add_project_document dokumen baru sewaktu project lain yang fokus: file .PrjPcb project lain itu tidak
berubah. A193: render_sheet dibandingkan dengan get_screenshot dokumennya: tinggi teks menurut jangkarnya,
bold, harness connector, entry, tipe dan signal harness.` followed by the closing part of
`check_20261228-051320.ps1`'s sentence, from `Host kekurangan memori` to its end. An item that stays Open
is left out, and the sentence says what was built where that differs.

What the check finds goes four ways: **held**, the item to `closed_items.md` with a `Held` line; **a
fix not holding**, back under `## Open`, fixed and checked again while a round is left; **a new point,
small and in these files**, a new item, its own test its proof; **a new point needing the owner**, a
new Open item for the owner.

### Items

**Group 1**, in this order:

- **The merge** (the main session): `git merge upstream/main` on `ad25`, nine commits. Eight are this
  fork's own four pull requests (#133 to #136), whose fixes `ad25` has already; new is `a9bcfc1` (#137, a
  pour's outline closed at its first vertex). Conflicts, by a trial merge at the plan, in six files;
  `ad25`'s side is kept in each:
  - `tests.yml`: one list of modules, `ad25`'s with upstream's `tests.test_server_status` added.
  - `README.md` and `main.py`'s descriptions: `ad25`'s text.
  - `pcb_utils.pas`: `ad25`'s layer stack-up, which lists each dielectric as an entry of its own;
    `StackupPliesJSON` and what only it uses go, and so does upstream's
    `test_each_of_several_dielectrics_is_listed`, which reads the source for them.
  - `main.py`: `build_info` stays, `_server_version` goes; `test_server_status.py` is set to
    `build_info`'s functions, its cases kept.
  - `sch_edit.py` and its test: `ad25`'s smaller reply (empty lists left out, `pins_unchanged`).

  #137's two hunks merge by themselves; `ad25` has no third place that writes a pour's outline. Test:
  upstream's `PourOutlineSourceTest`, and a live one, a pour placed on a copied board, saved and opened
  again, its closing vertex read back: absolute (0,0) before the merge. (Run: Altium closes the outline
  itself when it opens the file, so the test reads it in Altium after the placing and in the saved file.) The offline tests in full before
  the commit.
- **The four merged branches** (the main session): `fix-route-path-net-tracks`,
  `fix-replace-component-wires`, `fix-layer-stackup-dielectrics`, `fix-server-status-version`. For each,
  first read again that it is an ancestor of `upstream/main` and its worktree clean, then
  `git worktree remove`, `git branch -d`, and the branch deleted on `origin` alone (the owner's
  word below stands over `git-workflow`'s "Never delete the working branch": each was one fix's, merged). Their names leave `.claude/git-workflow.json`, `ad25` staying. One
  refused is left, the run goes on and the report names it.
- **A196, the compile (a)** (default model), a probe first. One case that comes out right (the edit, no
  compile, the close) and one wrong (the edit, a compile, the close), by the item's own steps, every
  trial from that reset state. Then, in this order: `CompileProject` loads the closed sheet in question
  by `SchServer.LoadSchDocumentByPath`; it loads every closed sheet of the project, not the first alone.
  Held: the part is back in the result of every tool that goes through `CompileProject`, the sheets that
  are open keep their unsaved edits, no document is opened, shown or marked, A62's and A188's tests still
  pass, and the same over about 20 repeats. The compile's time is measured before and after on the example
  project with the most sheets and written into the item. If neither holds: the server moves the file's
  time (`os.utime`, its content untouched) after a `run_altium_script` run that left a snapshotted sheet
  closed, unsaved before and its file unchanged, and the item says what that leaves out. Test to start
  from: live, on a copied example, the part missing from `get_project_components` after the close, today.
  Files: `other_utils.pas`, `main.py`, `tests/`.
- **A196, the reload (b) and the texts** (default model, the same subagent). `reload_document` moves the
  file's time whenever `discard_changes` was asked for, whatever the mark says. The three texts the item
  names are put right as the compile then is, a few words each. The other places that close a document
  (`CloseDocument` in `Altium_API.pas` and `other_utils.pas`) are read for the same fault, one found said
  in the item. Test to start from: live, `test_live_reload_document`, the sheet opened again unmarked with
  its dropped edits, still there after a reload, today.
- **A194** (Sonnet). `QueryModifiedFlag` and `QueryPutModifiedFlag` read the flag through
  `DocumentModified`, both in one change: with one alone the flag would be put wrong. Test to start from:
  live, `query_objects`, a scope counted for a rule, and a route taken off, on a board not modified before
  the call and on one that was; the flag after the call is the flag before it. If no case fails today, the
  two are still put right, as code that would mislead, and the item is closed as not reproduced. Files:
  `pcb_utils.pas`, `tests/`.
- **A198** (Sonnet), text only: one sentence in recipe A52's paragraph on the sheet symbol left behind,
  that with it deleted and the sheet saved those errors go, and that sheet entries of other symbols once
  wired to it then give "Unconnected Sheet Entry" warnings. Files: `docs/recipes.md`. Its proof:
  `test_recipes` and a reading.
- **A197** (default model), a probe first: what Altium's own Update PCB lists when the part whose unique
  id the board's component carries is deleted, its other parts placed. On a copy of an example, the ECO
  dialog opened, its list read, closed without Execute, tried once; `server/eco.py` in the stash
  `c15f30f0de547aae02d4999c19f14170b2da3340` (A11) shows how it was driven, read by `git show`, never
  applied. Altium is restarted after it, whatever came of it, before the next live leg. It lists remove
  and add: the two entries name each other and the reason says that the part with this id is gone and
  other parts are placed. It keeps the component: the match is made by its other parts too, and its pins
  compared. Not read: the text alone, as in the first case, and the item says that Altium's own list was
  not seen. Test to start from: offline, `test_eco_preview`, such a component, today in both lists with
  "not in the schematic". Files: `eco_preview.py`, `tests/`, `main.py` only if its description says
  otherwise.
- **A195** (default model), a probe first: whether the other project's file, focused and saved, ever lists
  the new document: its bytes before and after the call, and its documents after it was closed and opened
  again, for a new document (`create`) and for `build_schematic`'s sheet. The live test
  `test_new_document_stays_out_of_the_focused_project` reads Altium's memory and not that. Never listed:
  closed as not reproduced, the test kept with the file's bytes in it. Listed: the reply names that
  project's file and what to do. Files: `other_utils.pas`, `main.py`, `tests/`.
- **A193, the texts** (default model): height by the anchor, and bold. Read from Altium's captures first,
  at several font sizes and turns, every kind `text()` draws (pin names and numbers, ports and power ports
  too, not net labels and parameters alone). Only the drawing changes: the boxes `check_schematic` and
  `sch_edit` work with (`text_box`) stay as they are, and if they are off by the same amount that is a new
  item. A parameter set corrects its two texts itself (`below`): not twice. Counted at the plan on
  Altium's 84 example sheets: 9,241 shown texts anchored at the bottom, 52 at the middle, 61 at the top;
  668 in a bold font, which 79 of the sheets define. Test to start from: offline, `test_render`; live, the
  way `test_live_render_directives` compares. Files: `render.py`, `tests/`.
- **A193, the harnesses** (default model, the same subagent if its context allows): harness connectors
  (record 215), their entries (216), their type (217) and signal harnesses (218), drawn as Altium has
  them. They are in the file's second stream, as the blankets are. Counted at the plan: 105, 912, 105 and
  203, on 39 of the 84 sheets. What each field means is read from Altium's captures before the test is
  written. Test to start from: offline, a synthetic sheet of each, nothing drawn today; live, one example
  sheet against its capture. Files: `render.py`, `main.py` (the docstring's list), `README.md`, `tests/`.

**Proof**: the scenario test for A196, A194, A197 and A193; A198's and A195's as said above, looked at
there too.

**Out of this run**: every other open item, A11 parked among them; A139, which waits for a session that
meets another box during `run_drc`; the pull requests of others open upstream.

### Lessons

- The *Lessons* of the runs of 2026-12-01 to 2026-12-28 (`closed_items.md`) hold, the last run's above
  all: one right and one wrong case before any cure, every trial from the same reset state, a cure judged
  on all the tool returns over about 20 repeats; `D.Modified` read through `BoolToStr` only.

### Opening answer

The owner, 2026-12-30. The items, their order and "merge upstream/main ke ad25 dulu" came with the request;
the rest in one question of four, each choice in the option's own words:

- Grants: "Semua, fase 2 di sesi baru": "Merge upstream/main ke ad25, commit per langkah, push ad25, folder
  release + venv, daftar ulang di semua project yang memakai altium-mcp, tag build-*, halaman release di
  fork, uji headless (boleh di-stop dan di-resume), commit entry ujinya, start/restart Altium kecuali ada
  dokumen lo yang belum disimpan. Tidak ada PR, tidak ada timer." For one group, one release and one
  scenario test, at most two rounds, without a question until the report.
- A196: "Compile baca file, cadangan ubah waktu": "Dicoba dulu: setiap compile memuat ulang semua sheet
  yang tertutup dari file. [...] Kalau tidak berhasil: waktu file digeser (isinya tetap) sesudah skrip
  menutup sheet tanpa simpan." Not taken: the compile's way alone; the file's time alone.
- A197: "Cek sekali, tanpa Execute": "Dialog ECO dibuka di salinan contoh, daftarnya dibaca, lalu ditutup
  tanpa dieksekusi; Altium di-restart sesudahnya. Hasilnya menentukan yang salah pencocokannya atau hanya
  teksnya. Kalau dialognya tidak terbaca, turun ke pilihan kedua" (the text alone). Not taken: no check;
  the owner's own check.
- Extras, both taken: "Gambar harness di render_sheet", and "Hapus 4 branch PR yang sudah merged":
  "worktree, branch lokal dan branch di fork dihapus, namanya keluar dari git-workflow.json."

### Where the run stands

- [x] Phase 1: the opening question asked and answered
- [x] The merge of `upstream/main`: committed 218a8dc (the main session, 21:46 to 22:03; 1287 offline tests in 65
  modules; the live pour test failed before the merge, held after; listing unchanged)
- [x] The four merged branches: removed, the config committed (the main session, worktree, local and fork)
- [x] A199, the hidden desktop: built and committed 2026-12-31, on the owner's word, ahead of the rest
- [x] A199, `get_screenshot` there: committed (the item's *Decided 2026-12-31*; 2026-12-31, 04:01 to 04:24;
  274k tokens, 21 min, 69 calls; 1313 offline tests in 66 modules; 32addff)
- [x] A196 (a), the compile: probed, committed (2026-12-30 22:04 to 22:18, cut off by the usage limit; a fresh
  subagent 2026-12-31, 04:26 to 05:14, Altium restarted once: 197k tokens, 51 min, 63 calls; 1314 offline tests
  in 66 modules). The plan's fallback alone, the file's time moved after the run; A202 found;
  92fefb3
- [x] A196 (b), the reload and the texts: committed (the same subagent, 2026-12-31, 05:18 to 05:27; 252k tokens,
  32 calls; 1314 offline tests in 66 modules; 4b1280c)
- [x] A194: committed (Sonnet, 2026-12-31, 05:30 to 05:49; 172k tokens, 20 min, 54 calls; 1314 offline tests
  in 66 modules). The mark was cleared on a board with unsaved changes, not set on one without; e88afdb
- [x] A198: committed (Sonnet, text, 2026-12-31, 05:51 to 05:52; 82k tokens, 14 calls; `test_recipes` 14; b6e611b)
- [x] A197: probed, committed; Altium restarted after the probe (2026-12-31, 05:54 to 06:11; 240k tokens, 17 min,
  59 calls; 1318 offline tests in 66 modules). Altium keeps the component; A203 found; 46d4f80
- [x] A195: probed, committed (2026-12-31, 06:12 to 06:25; 155k tokens, 14 min, 34 calls; `test_live_project_setup` 14).
  Not reproduced, closed; its live test made to look at the file; c9bf62c
- [x] A193, the texts: committed (2026-12-31, 06:29 to 07:18; 293k and 189k tokens, 45 min, 127 calls; 1323 offline
  tests in 66 modules). Altium's captures taken once on the owner's desktop by the main session, 06:51 to 07:00,
  the display asleep at first; kept in `%LOCALAPPDATA%\altium-mcp\checks\A193`. A204, A205 found; 97c5e28
- [x] A193, the harnesses: committed (the same subagent, 2026-12-31, 07:20 to 07:35; 342k tokens; 1330 offline
  tests in 66 modules; 430def8)
- [ ] Group 1: tests and release (started 2026-12-31 07:36; build: 20261231-083626; offline 1330 of 1330 in 66
  modules, listing 233,127 characters, 100 tools; live 154 in 25 modules, 152 passed and 2 expected failures: 21 on
  the hidden desktop, 07:38 to 08:28, Altium restarted by the runner between legs; the four that need the screen on
  the owner's desktop, 08:28 to 08:36). `screenshot_view_document` failed 0/2 after another module, its set-up not
  splitting the sheets over two windows, and held 2/2 alone on a fresh Altium, as in an earlier run
- [ ] Group 1: check (session id: ), its outcome sorted
- [ ] The report

## Open

### A64 - No tool edits an existing footprint's primitives, pads or 3D body - OPEN 2026-11-22

`create_footprints_batch` `EDITFOOTPRINT` takes only `MODEL3D`. Met:
(a) 2026-11-19 (ninth), point 4, failed silently: a track added to an existing footprint by
`Comp.AddPCBObject(T)` (with or without `PCBM_BoardRegisteration` to the component) was
counted in the same script, saved, and gone from the file; four runs lost. Held:
`Board.AddPCBObject(T)` on the library's board after `SetBoardToComponentByName`, offset by
the board's origin.
(b) a body's rotation and offset: (seventh), point 4 (`IPCB_Model.GetState` returned 3 in
every var parameter through late binding; `RotateAroundXY` held); (tenth), point 6
(`Model.SetState`, `Body.SetState_FromModel`, `MoveByXY`, held; a pad's `Mode` and
`TopShape` set, held).
(c) reading it back: `get_footprint_primitives` reads the placement from the saved file
only, and on a footprint just made with `MODEL3D` gives the rotations and z offset as null,
"not in the saved library file", whether they were applied not seen ((twelfth), point 4). A
STEP's up axis had to be read outside Altium ((seventh), point 6).

Proposed: local; `EDITFOOTPRINT` records to add, move and delete primitives, set a pad's
stack and a body's rotation and offset; `bodies_3d` read live, with the body's extent. Not
decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Not written 2026-11-23, still Open: the record holds no script a session proved, only
calls, and (a)'s wrong way reports success. Missing: the script adding a primitive through
`Board.AddPCBObject` after `SetBoardToComponentByName`, and the one setting a body's
rotation and offset and a pad's stack, each read back from the saved file.

(c) met again 2026-11-25 to 2026-11-30, build `0.7.0-20261115-172812`, in four entries, each
after the library was saved by `SaveDoc` (findings 2026-11-25 (third), point 3; (eleventh),
point 6; 2026-11-30, "a footprint drawn with an adapted 3D body", point 1; "BOM comments",
point 3): `bodies_3d` gave `model_file` as the full path the STEP was read from and
`placement` "not in the saved library file", rotations and z offset null, though the saved
file holds the body (`MODEL.NAME` the bare file name, `MODEL.3D.ROTX` and the others, read
with `olefile`). So the save is not what the read waits for: the lookup seems keyed on the
name it reports, the full path. The extents it gave were right.

Met again 2026-11-25 (findings 2026-11-25 (eleventh), point 9): a courtyard drawn from
another footprint's figures could be fixed only by making the footprint again, so it was
left 3.5 mil wider each side.

(b) met again 2026-12-01 (findings 2026-12-01, "a vendor's footprint copied", point 2), build `0.7.0-20261115-172812`:
`IPCB_Model.SetState(rx, ry, rz, dz)` with `SetModel` on an existing body succeeded and changed
nothing read back; the body was made anew by `create_footprints_batch` `EDITFOOTPRINT` with
`MODEL3D`.

(c) met again 2026-12-01 and 2026-12-02 (findings 2026-12-01, "a library footprint's 3D body checked", point
1; findings 2026-12-02, "a borrowed footprint", point 4), build `0.7.0-20261115-172812`: rotations and z offset null, "not in the saved
library file", `model_file` the full path, while the file holds `MODEL.NAME` with the bare name
and `MODEL.3D.ROTX` to `MODEL.3D.DZ` (read by a regex over the file's bytes, `olefile` not
installed). Its fix is planned in the run of 2026-12-01 (group 4).

(a) met again 2026-12-01 (findings 2026-12-01, "a footprint's courtyard region replaced", points 1 and 2),
build `0.7.0-20261115-172812`: tracks added by `Fp.AddPCBObject` to a footprint taken by `GetComponentByName` or from a
`LibraryIterator_Create`, counted in the script and saved, were gone in the next read. The
script (a) lacked, held: `Lib.SetState_CurrentComponent(Fp)`, then `Lib.Board.AddPCBObject(T)`
with `PCBM_BoardRegisteration` to the board, coordinates in board units (the library origin
included, as a region's `MainContour` reads), `SaveDoc`, read back by
`get_footprint_primitives`; held first time on a second library.

(d) An object removed from an existing library footprint by script comes back: findings 2026-12-01 ("a
vendor's footprint copied", point 1; "a footprint's courtyard region replaced", points 1 and
3), build `0.7.0-20261115-172812`. A 3D body removed by `Fp.RemovePCBObject` with `PCBM_BoardRegisteration` inside
`PreProcess`/`PostProcess` counted 0 in a fresh `GroupIterator` and was back after the save;
with the footprint shown in the editor the count never dropped, by `Lib.Board.RemovePCBObject`
and after `SetBoardToComponentByName` too. A region (Mechanical 15) the same:
`Lib.Board.RemovePCBObject` left it on the board's iterator; `Fp.RemovePCBObject` after
`SetState_CurrentComponent` dropped it across scripts and `SaveDoc` saved, and
`get_footprint_primitives` read it back. Every script reported success. Held:
`Bd.SelectedObjects_Clear; Reg.Selected := True; ResetParameters; RunProcess('PCB:Clear')`,
then `SaveDoc`, read back (regions 2 to 1), first time on a second library. The bodies were
deleted by hand, or the whole footprint removed (`Lib.RemoveComponent`) and made again by
`create_footprints_batch`. A candidate for this item's recipe, by the entry: add on
`Lib.Board` after `SetState_CurrentComponent`, remove by selection and `PCB:Clear`.
Decided 2026-12-05 by the owner (Run 2026-12-01, group 8): that recipe written in
`docs/recipes.md`.
Written 2026-12-05 (Run 2026-12-01, group 8): "A64 (d) - an object removed from an existing
library footprint" in `docs/recipes.md`, with the add's calls beside it, marked "Proved by:
not run yet"; the scenario test runs it. (d) is a recipe now; A64 stays Open for its other
points. Only `eRegionObject` is named, the one kind removed so; a 3D body by selection and
`PCB:Clear` was not tried.

(c) BUILT 2026-12-05, proof: the scenario test (Run 2026-12-01, group 5, with A63 (c)).
Fixed in `e6cfe4d`, released in `build-20261206-022148`.
Cause: `merge_placements` (`server/pcblib_file.py`) took a saved body record for a body only
when the record's `MODEL.NAME` equalled the body's `model_file` whole, and Altium reports
`model_file` as the path the STEP was read from while the file holds the bare file name: so
every body made by `MODEL3D` from a path read "not in the saved library file", saved or not.
Fix: the two compared by their file names (either slash, any case); `model_file` still
reported as Altium gives it; a rotation of 360 or more read from the file given as the angle
it comes to (the example library below holds `MODEL.3D.ROTZ=360`). No new tool or argument;
the tool's description unchanged.
Decided 2026-12-05 by the run, not the owner: the fix in Python on the result, not in the
DelphiScript, because the file is read there and it is the smaller change, testable offline.
Test before (`tests/test_pcblib_file.py`, offline, Altium in use by a scenario test): on a copy
of Altium's example library `Harness Demo MB\Libs\PCB2.PcbLib` (saved by Altium, embedded
bodies), two bodies named by full paths, `test_bodies_named_by_full_paths_take_the_saved_placement`
failed: "AssertionError: 'not in the saved library file' != 'saved library file'", rotations
null; with the synthetic library's cases, 4 of 4 new placement tests failed. After: those 4
pass, `tests.test_pcblib_file` and `tests.test_library_reads` 23/23, offline 978/978. Live,
written and not run (Altium was in use): `tests/test_live_footprint_body_placement.py`, a
footprint made by `create_footprints_batch` with `MODEL3D` (the STEP taken out of that
example's embedded models) and saved by `SaveDoc`, the saved file read for the placement
and `bodies_3d` compared with it; it runs in group 5's live pass. The offline test is (c)'s
proof so far. Not done: a STEP's up axis ((seventh), point 6). Fixed in the commit that
writes this paragraph. A64 stays Open for (a), (b) and (d).
Run live 2026-12-06 (group 5, after A127): 3/3; the saved file held `RESC3116X06M.step`,
embedded, rotations 90, 0, 270 and z offset 10 as given, and `bodies_3d` the same, its
`placement` "saved library file", on "Mechanical Layer 13", `model_x`, `model_y` 0, 0.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 6: (c) held: bodies made by `create_footprints_batch` `MODEL3D`, saved by
`SaveDoc`, read back by `get_footprint_primitives` with `placement` "saved library file",
rotations and z offset as given and as the saved file's records hold them, `model_file` the
full path. A64 stays Open for (a), (b) and (d).

Held 2026-12-06: build 0.8.0-20261206-133918, findings 2026-12-06 (the entry of that build),
point 8 (d): (d)'s recipe, "A64 (d) - an object removed from an existing library footprint"
in `docs/recipes.md`, run once as written on a copy: a new footprint with two regions on
Mechanical 15, saved; the recipe gave `removed`, and after `reload_document`
`get_footprint_primitives` read one region from the saved file. (d) is done as usage; its
recipe's "Proved by" line is A136's. A64 stays Open for (a) and (b).

### A63 - No tool copies, deletes or extracts library parts - OPEN 2026-11-22

Met in seven sessions, all done by `run_altium_script`, build `0.7.0-20261115-172812`:
(a) an `.IntLib`'s sources extracted (`IntegratedLibraryManager.ExtractSources(path)`):
2026-11-19 (fifth), point 4; or its footprint read without Altium (its `PCBLib/0.pcblib`
stream, zlib, inflates to a whole `.PcbLib`): (ninth), point 2.
(b) a symbol copied between `.SchLib`s: `ISch_Component.Replicate` copies the parameters,
Comment, Designator and footprint model but none of its lines and pins; the script succeeded
and the copy was saved with 0 primitives, seen only in the inventory. Its children
replicated one by one held: (fifth), point 2; (seventh), point 6.
(c) a footprint copied between `.PcbLib`s with its embedded 3D body: held with
`CreatePCBLibComp`, `RegisterComponent` and each primitive `Replicate`d, moved by minus the
source's `Board.XOrigin`/`YOrigin`: (fifth), point 3; (seventh), point 5; (eighth), point 3;
(ninth), point 3. But in (twelfth), point 3 such a copy showed its primitives before the
save and none after, both runs reporting success; `create_footprints_batch` from the
source's dump, the STEP taken out of the source's embedded models, made it right.
(d) a symbol or footprint deleted (`RemoveSchComponent`, `RemoveComponent`, then `SaveDoc`):
(eighth), point 3; (tenth), point 5; (twelfth), point 2.
Bears on A15 (b) (a vendor's part imported) and A28 (a library made); neither covers these.

Proposed: local; tools to extract an `.IntLib`, copy a symbol or footprint (3D body
included) between libraries and delete one, and `get_footprint_primitives` taking an
`.IntLib` path. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Not written 2026-11-23, still Open: none of (a) to (d) has a script a session proved in the
record, only calls. Missing: (a) a run of `ExtractSources` with its folder read back, (b)
the script copying a symbol and its children, (c) the footprint copy, with why it was lost
at the save in one of five sessions, (d) the two removals, each saved and read back, with
what notice a library's removal needs (A48 b's was proved on sheets only).

(c) met again 2026-11-23 to 2026-11-30, build `0.7.0-20261115-172812`: a footprint copied by
`get_footprint_primitives`, a spec written off its dump and `create_footprints_batch` with
the STEP (findings 2026-11-23, "two sheets drawn", point 3; 2026-11-25 (third), point 2;
2026-11-30, "a footprint copied between two project libraries", point 3); the saved body
read back equal to the source's. A dump fed back as it reads would carry a wrong text:
`get_footprint_primitives` gave a designator text as `"'.Designator'"`, quotes included, and
`rotation` 360, written by hand as `.Designator`, 0 (2026-11-30, "BOM comments", point 2).
Reported success.

(d) proved 2026-11-23 (findings 2026-11-23, "a second board's project library", point 1):
ten symbols removed by `RemoveSchComponent` and five footprints by `RemoveComponent`, each
in a bounded `for` with a fresh iterator per pass finding the next name in a drop list, the
footprint library made current with `Client.OpenDocument('PCBLIB', path)` and
`Client.ShowDocument` and checked by `PCBServer.GetCurrentPCBLibrary.Board.FileName` before
any removal, then `SaveDoc`; the listing after showed what was kept and the files shrank.
`DatafileLink(0).Location` set on each kept symbol, held. Not done: a read-back from disk in
a later session. A footprint removed by `RemoveComponent` in two more sessions (2026-11-23,
"two sheets drawn", point 3; 2026-11-30, "a footprint copied", point 3).

(e) A footprint's embedded 3D model taken out as a STEP file, which no tool does and
`MODEL3D` needs on disk: five sessions, each outside Altium with `olefile` (findings
2026-11-23, "two sheets drawn", point 3; 2026-11-25 (third), point 2; (eleventh), point 7;
2026-11-30, "a footprint drawn with an adapted 3D body", point 2; "a footprint copied",
point 3), build `0.7.0-20261115-172812`. The stream `Library/Models/<n>`, zlib-compressed;
`Library/Models/Data` holds length-prefixed records naming each model (`NAME=`) and its
rotations. A trap met twice: the names do not index the streams by counting (one record is
not a file name), and two names one letter apart belonged to two footprints, so the first
model taken was another part's, found only by its extent. Match a model by its record's own
index or its size. Proposed by the entries: a read that writes a footprint's model to a
file. Not decided.

(a) proved 2026-12-01 (findings 2026-12-01, "a vendor's footprint copied", point 4), build `0.7.0-20261115-172812`:
`IntegratedLibraryManager.ExtractSources(path)` extracted an `.IntLib` beside it, the folder
read back with its `.PcbLib` and `.SchLib`, and `get_footprint_primitives` read the extracted
library: the run its record lacked. The script itself is not in the entry.

(c) BUILT 2026-12-05, proof: the scenario test (Run 2026-12-01, group 5, with A64 (c)), fixed
in `e6cfe4d`, released in `build-20261206-022148`, for
the dump fed back: `get_footprint_primitives` gives a text that is one special string in
quotes without them (`.Designator`, not `'.Designator'`) and a primitive's `rotation` of 360
or more as the angle it comes to (0), as `create_footprints_batch` takes them; a body's
placement read from the saved file as A64 (c) now does. Cause: the dump gave each text's
`Text` and `Rotation` as Altium holds them. Fix: `pcblib_file.tidy_dump`, called by the tool
on every dump (an inventory has no primitives and is left alone). No new tool or argument;
the description unchanged.
Decided 2026-12-05 by the run, not the owner: every text that is wholly one special string in
quotes (`'.Comment'` too), not the designator alone, because it is the same form, and a
quoted text that is not a special string kept as it is; every primitive's `rotation`, not the
text's alone, because a pad or fill given 360 is the same angle to the batch.
Test before (offline): `tests.test_library_reads`
`test_footprint_dump_reads_as_create_footprints_batch_takes_it` failed: `AssertionError:
Tuples differ: ("'.Designator'", 360) != ('.Designator', 0)`, and the three new
`tests.test_pcblib_file` `DumpTextTests` errored (no `tidy_dump`). After: 4/4, offline
978/978. Live, written and not run (Altium was in use): in
`tests/test_live_footprint_body_placement.py` a `TEXT` of `'.Designator'` at 360 made, saved
and read back; whether Altium keeps the quotes and the 360 as given is that test's to show,
in group 5's live pass. The copy between libraries itself (with its loss at a save in one of
five sessions) is not done. Fixed in the commit that writes this paragraph. A63 stays Open
for (a), (b), (d), (e) and the rest of (c).
Run live 2026-12-06 (group 5, after A127): 1/1, a `TEXT` given as `'.Designator'` at 360,
saved, read back by `get_footprint_primitives` as `.Designator` at 0, as the batch takes it.

Held 2026-12-06: build 0.8.0-20261206-041220, findings 2026-12-06 (the scenario test of that
build), point 6: (c) held, the dump fed back: a text given as `'.Designator'` at 360 read
back as `.Designator` at 0, and the bodies' placement read from the saved file as A64 (c)'s.
A63 stays Open for (a), (b), (d), (e) and the rest of (c).

Met again 2026-12-06, build `0.8.0-20261206-133918`, two sessions, (c) and (e) (findings 2026-12-06, "a
footprint copied between two project libraries", point 2; "audit follow-up on a
seven-sheet schematic", point 2): a footprint with an embedded STEP copied between two
projects' libraries by `get_footprint_primitives`, a spec written off its dump and
`create_footprints_batch`, the STEP taken out of the source `.PcbLib` offline with
`olefile`; read back after the save, model, offset, rotations, pads and tracks equal to the
source's. The match (e)'s trap needs, the same in both: the footprint's `Data` stream's
`MODELID` matched to the record order (`|ID=`) in `Library/Models/Data`, then
`Library/Models/<n>` zlib-inflated; the STEP's own header names the part, a check. A recipe
candidate for (c) and (e); neither entry gives the script.

### A100 - `run_altium_script`: pitfalls of DelphiScript on AD25 that its description does not name - OPEN 2026-12-01

Sorted out of nine entries of 2026-11-25 to 2026-11-30, build `0.7.0-20261115-172812`, each
a script that failed or misled once:
(a) the locale: `FloatToStr` writes a decimal comma (`11566,496`) and
`StrToFloat('-130.73')` raises EConvertError; integers in internal units or hundredths serve
(2026-11-25 (sixth), point 5; 2026-11-30, "a four-layer board routed", point 7; "about 300
parts", point 3 (a); "two fabrication panels", point 6).
(b) `MilsToCoord(XC) / 100` with XC an integer above 214748 overflows the 32-bit coordinate
with no error: parts landed at x 325 where 4620 was asked, the script reporting success;
`MilsToCoord(XC / 100)` is right ("about 300 parts", point 3 (b)).
(c) an `array[0..3] of Double` in `var` fails to compile ("; expected at Line:214, Char:14",
`location` line 4, char 6: the first the wrapper's line, the second the caller's, the tool
not saying which) (2026-11-25 (eleventh), point 5).
(d) a variable named `Near` fails ("Error in declaration block") ("two panel boards
emptied", point 2).
(e) after `run_drc`, `PCBServer.GetCurrentPCBBoard` is nil (the report has the focus):
"Undeclared identifier: BoardIterator_Create"; `GetPCBBoardByPath` serves. This file's intro
says it; the description does not ("silkscreen of a dense four-layer board", point 6;
"silkscreen and design rules", point 6).
(f) a `BoardIterator` on `AllObjects` also returns classes (ObjectId 15) and rules (16);
`IPCB_Board` has no `IsModified`; a PCB closes unsaved with the server document's `Modified
:= False` then `Client.CloseDocument` ("two panel boards emptied", point 4).
(g) a zero-length track (`X1 = X2`, `Y1 = Y2`) added by script never reaches the board, the
script reporting its count; a full-circle arc stands in ("two panel boards emptied", point
1).
(h) a via's `IsTenting`, `IsTenting_Top`, `IsTenting_Bottom` set by script read back False
at once ("silkscreen of a dense four-layer board", point 1).
(i) `SolderMaskExpansionMode := eMaskExpansionMode_Manual` on a pad not yet added stops the
script with an access violation in `ScriptingSystem.DLL`, twice ("two fabrication panels",
point 1; the wait after it is A32 (e), the board left unsaveable A88). Corrected 2026-12-26 by a
probe: the mode is set without a fault; the value, `SolderMaskExpansion := ...`, is what stops it.

Proposed: usage; the ones a caller cannot guess, (a), (b), (e) and (g) first, as lines in
the description or `docs/recipes.md`; (c) the compile error giving the caller's line only.
Not decided.

Decided 2026-12-01 in the plan, not the owner: (a), (b), (e) and (g) written in `docs/recipes.md` with a short script each and one pointer in the tool's description, not four lines, because the recipes file is read only when needed; the item then narrowed to (c), (d), (f), (h), (i).

(d) met again 2026-12-02 (findings 2026-12-02, "a borrowed footprint", point 6): a `var` block with
`T : String` and `Near : Boolean` failed "Error in declaration block", compiled once renamed.
(a) met again (findings 2026-12-02, "four boards of one project group read", point 8).

(j) `It.AddFilter_LayerSet(MkSet(eMultiLayer))` with `MkSet(ePadObject, eRegionObject)`
returned nothing on a board whose free pads and region read `Layer = 74`;
`AddFilter_LayerSet(AllLayers)` and `not P.InComponent` found all five. The first script ran
its undo group on nothing and reported success with an empty result (findings 2026-12-01, "a board's outline
cut", point 2).
(k) A `String` variable used in `s := s + ...` before any assignment stops the script with
"Could not convert variant of type (OleStr) into type (Double)" (unassigned, it is a variant
and `+` goes numeric); the step log points at the line only when `SandboxLog` calls bracket
it, four calls bisecting it (findings 2026-12-01, "an existing four-layer board of about 260 parts", point 1).
The same message, not isolated, from `Comp.Rotation := StrToInt(F[3])` with
`SendMessageToRobots(... PCBM_BeginModify ...)` inside a placement loop; with the fields in
`Integer` variables first and `Comp.BeginModify`/`EndModify` it moved 258 parts. Two such
calls stopped between `PreProcess` and `PostProcess`, and neither result named
`undo_groups_closed`, which the description says it reports; whether the undo history was
left open was not checked (same entry, point 2). A47's lesson (two lists by index, not
`Names` and `ValueFromIndex`) gave the same message.
(l) Names undeclared on AD25, and what served: `Brd.BoardModified`, `Client.Documents`,
`IPCB_ObjectClass.MemberCount` (`IsMember` over an iterator), `DM_SourceDocument` on a compiled
component (findings 2026-12-02, "four boards of one project group read", point 8);
`IPCB_ObjectClass.RemoveMemberByName` (`RemoveMember`), `FontManager.GetFontName`, and
`PCBObjectFactory(eClassObject, ...)` returning nil (`PCBClassFactoryByClassMember`), with
`AddMemberByName` adding a member already in the class a second time ("a board's nets named",
points 8 and 11); `ComponentLocked` (`PinsMoveable := False` is the Lock Primitives box; "a
jumper put in series", point 4); `eImplementationPCBModel`, `c_BroadcastID` (`c_BroadCast`),
and `REPLACEALL`, `StringReplace`'s flag, not a function ("a borrowed footprint", point 6);
`IPCB_Component.ParameterCount` ("a board updated from its schematic", point 3).
(m) The regions of a poured polygon come back from a board iterator with `Net = nil`; read by
polygon instead (`O.Net`, then its `GroupIterator` regions and their `Holes[]`) (findings 2026-12-02, "four
boards of one project group read", point 8).
(j) to (m) on build `0.7.0-20261115-172812`. Not decided.
(n) The sandbox's `ResultText` starts as `{"sandbox": "no result set"}`, so `ResultText :=
ResultText + …` keeps that text in front of the script's own result; assign it first (findings
2026-12-05, point 9, the scenario test of build `0.8.0-20261205-114339`). Not decided.

Checked 2026-12-05 after the update (R1), code: (a) met by upstream's sandbox helpers
`FmtNum`, `FmtMM`, `ParseNum` and `ParseMM` and the description's "Numbers" line (the decimal
separator named); (c) in part: a compile error inside the var block is now given at the
caller's line (`"where": "var block"`), the array's compile error itself not looked at; (b),
(d) (`Near` is not among the lint's reserved words) and (e) to (m) are named neither in the
description nor by the lint.

Narrowed 2026-12-05 (Run 2026-12-01, group 8), BUILT in the commit that writes them, proof:
the scenario test runs each snippet. Now recipes in `docs/recipes.md`: (a) and (b), "A100
(a), (b) - numbers: no decimal text, no wide MilsToCoord", a script; (e), "A100 (e) - a board
by its path, after `run_drc`", a script; (g), "A100 (g) - a dot, as a full-circle arc", a
script; (j) to (m), "A100 (j) to (m) - what served where the first call did not", lines with
no script. The tool's description already points to the file (one line, "Recipes for jobs no
tool does"), so it is unchanged. Left: (c), (d), (f), (h), (i) and (n).

Decided 2026-12-05 by the run, not the owner: a script composed from the calls and results
an item records, and not yet run as a whole, is written in the recipes file with "Proved by:
not run yet", and `test_recipes` does not ask for its live proof (it still asks that each
script passes the sandbox's checks and raises none of its warnings), because the file's
intro said every script had been run, and the plan has the scenario test run these.

Decided 2026-12-05 by the run, not the owner: (a) and (b) share one script that shows the
integer form, not two, because both are the same coordinate arithmetic; (g)'s stand-in is a
10 mil dot, an arc of radius 2.5 mil and width 5 mil, its size the recipe's arithmetic and
not a measured result, because the item names the full-circle arc and no size.

### A34 - Small points left by the resident bridge and the message tool - OPEN 2026-11-15

From A30's work
and the scenario test of `build-20261115-114630` (2026-11-15, first entry, 2, 3 and 5).
(a) Moved to Waiting (2026-11-15, the run): the resident's tag hashed from the text after
the CRLF step; it is item A35 there.
(b) Calls the resident served still brought Altium in front briefly, each given back by
A22's guard: the first `get_board_summary` after the start, 25 ms (the same call again:
never; a guess, the board brought to view the first time a tool uses it), and after
`answer_altium_message` pressed a button, the resident form then the main window, about
10 ms (closing the modal hands activation to Altium's next window, the form first).
(c) `answer_altium_message`'s picture of a `MessageDlg` cuts its buttons at the bottom.
(d) `run_altium_script` is not served by the resident, each call still a launch (its
description still says `RunScriptFile`); A30 did not say whether that is meant: to
decide, with A31 and A32.
(e) A resident project of an earlier build (another tag, no live form) stays listed in
Altium's Projects panel (2026-11-15, second entry, 1): closing a resident could close its
project too. Local. For the next run.
(e) met again (2026-11-15, third entry, 8): two resident script projects of different tags
open in one Altium.
(f) No tool stops the resident bridge on purpose, so the owner can use Altium (a library
search, a vendor's library loader) between sessions. Sorted 2026-11-22 out of five entries
on build `0.7.0-20261115-172812`: 2026-11-19, sixth entry, point 1; seventh, point 7;
eighth, point 6; ninth, point 1; 2026-11-20, point 7. Each time the session wrote the `stop`
file by hand into `resident\<tag>\`, as the README describes for a resident of another
build; an `EnumWindows` search for a window titled `altium-mcp resident` found none 3 s
later. The `stop` file stays in the folder, and the next call started the resident again
without a problem. Local: a `stop_resident` tool (or a `get_server_status` option) that
closes it and reports it gone, or at least a line in `get_server_status`'s description
saying how. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`), for (f) only: no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.
Met again 2026-11-23 (findings 2026-11-23, point 7), build `0.7.0-20261123-001227`, (e): at
the start of its scenario test the Projects panel held two `MCPResident.PrjScr`, this
build's and an earlier tag's.
Met again 2026-11-23 (findings 2026-11-23, second entry, point 6), build
`0.7.0-20261123-031122`, a small point beside (e): after the test's projects were closed by
script, the focus was left on the resident's own `MCPResident.PrjScr` (Free Documents at
the start, the resident not yet started), which a call without `project_path` would take.
Seen in a workspace read, no tool called so.

(f) written 2026-11-23 in `docs/recipes.md`, marked *No script*: the `stop` file in each
resident's folder, as the sessions did by hand and as `test_live_resident`'s
`stop_all_residents` does. Not run today.
Decided 2026-11-23 by the run, not the owner: (f) written as that file step, not as a
DelphiScript, because no session ran a script for it and the step needs none. A34 stays
Open for its other parts; what is left of (f) is the scenario test of that step.

Checked 2026-11-23 by the run's check: its recipe in docs/recipes.md ran as written in the scenario test of build 0.7.0-20261123-103915 (findings 2026-11-23, the group 2 entry, point 10): A34 (f): the stop file closed the form within about 7 s and the next call started it again.

(f) met again 2026-11-25 (findings 2026-11-25 (second), point 6), build
`0.7.0-20261115-172812`: the resident stopped by its `stop` file so a library could be read
without Altium (A109); the window gone in about 3 s; the file left in place was deleted by
hand before the next call, which then ran normally.

(f) met again 2026-12-01 and 2026-12-02 (findings 2026-12-01, "a vendor's footprint copied", point 4;
findings 2026-12-02, "a borrowed footprint", point 2, twice), build `0.7.0-20261115-172812`: the resident stopped by its `stop` file for
the owner's library loader; the next call started it again with no trouble.

Met again 2026-12-05 (findings 2026-12-05, fifth entry, point 7), build
`0.8.0-20261205-201347`, (e): two resident script projects open at the start of the
scenario test and the focus on one of them, no design project open.

Met again 2026-12-06 (findings 2026-12-06, third entry, point 9), build
`0.8.0-20261206-083001`, the message tool: a modal "Unsaved Changes" box of Altium's (WPF,
class `HwndWrapper[DefaultDomain;;...]`; Save / Don't Save / Cancel), put up when a second
editor window was closed with a modified sheet in it, was listed by `get_altium_windows` as
a modal dialog; `list_open_documents` failed "Altium did not start the command", and
`answer_altium_message` answered "No Altium message is open". The tool meant for such a
question cannot see it, and "Don't Save" cannot be pressed through the server. Workaround:
`dismiss_dialog` (its close box, Cancel), then the sheet's flag cleared by script and the
window closed again. Near A29.

### A95 - `run_drc` cannot check placement or silkscreen on an unrouted board - OPEN 2026-12-01

Sorted out of the entries of 2026-11-23 ("placing about 270 parts", point 1) and 2026-11-30
("silkscreen and design rules of a four-layer board", point 1), build
`0.7.0-20261115-172812`. On a placed, unrouted board the Un-Routed Net violations fill
Altium's 500 limit first (`complete: false`, said plainly), so the Clearance, Component
Clearance and silk rules never come out, with or without `rules` (`listed_by_rule: {}`,
`matching_count: 0`; or 3 of an unknown number). As the description says (the whole check
runs), but the tool cannot check placement or silk before routing. Workaround:
`check_placement` and `check_silkscreen`, and a script for free silk (A102).

Proposed by the entries: an option to leave rule kinds out of the run, or to raise Altium's
limit for the call. Not decided.

Met again 2026-12-01 (findings 2026-12-01, "a rule's scope tested", point 3), build `0.7.0-20261115-172812`: `run_drc` with `rules`
one clearance rule on an unrouted board gave `matching_count` 0, `stopped` true, the per-rule
list empty, `success` true: Altium stopped at its 500 Un-Routed Net before any clearance rule,
and nothing in the result says the rule asked for was never reached (`complete` false says
only that more may exist). Workaround: the Un-Routed Net rule's `DRCEnabled := False` by
script, saved, the board reopened (A38): 2 violations of the rule, as expected. `Enabled :=
False` set the same way read True after the reopen; `DRCEnabled` was saved. Proposed by the
entry: a line saying the rules asked for were not reached before the limit.

Checked 2026-12-05 after the update (R1): upstream's `check_objects_drc` checks the copper
rules (width, hole size, clearance, short circuit, hole to hole) on chosen objects or a box
without the batch DRC, so the Un-Routed Net limit cannot hide them: on a copy of Altium's
SpiritLevel-SL1 example, a box over the whole board, 300 objects (its default limit,
`truncated`) and 3533 pairs checked in 22.5 s. `which_rule` checks a component clearance,
silk-to-silk or silk-to-mask rule for one pair (code). Not met: component clearance and the
silk rules over a whole unrouted board, and `run_drc`'s line that the rules asked for were not
reached.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): `run_drc` names a rule asked
for that was not reached before Altium's limit. The rest of A95 is not in that run.

Built 2026-12-26 (the rules not reached only; the item stays open for the rest). Cause:
`run_drc` gave `matching_count` 0 and the report's counts as they were, and Altium's stopped
report does not say which rules it checked: a rule it never reached is left out of it or listed
with `Rule Violations :0` (probed on a copy of Altium's WiFi example, limit 30: 31 unrouted
connections, a width rule filling the limit, `Un-Routed Net` listed with 0; in other runs the
clearance rules had no line at all), and the report's order is not the check's. So the plan's
"a rule with no line" was not enough. Fix (`drc.py`, `main.py`): in a stopped report, a rule
asked for with no violation in the report or among those fetched is named in
`rules_not_reached`, `matching_count` is null when nothing matched, and every 0 count in the
report's rules is null. Before: offline `test_drc`, `rules_not_reached` None for three of five
cases; live `test_live_drc`, "0 is not None : 0 reads as clean". After: offline 1082 tests OK
in two parts; live `test_live_drc` (`LiveDrcTest` 7, `LiveDrcProjectTest` 8,
`LiveDrcRepourTest` 4) OK. Proof: the scenario test of
`build-20261226-124120`.
Decided 2026-12-26 by the run, not the owner: a 0 or missing line in a stopped report counts
as not reached, with or without `rules` for the counts, because Altium writes 0 for rules it
did not check. A rule checked and clean before the limit is named too, as unknown.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
4): the rules not reached only; the item stays open for its other parts. An unrouted board
stopped at 500 Un-Routed Net with one real clearance violation on it: `rules=["Clearance"]`
gave `matching_count` null and named the rule in `rules_not_reached`. Without `rules`, 24
rules had a null count, but the clearance and silk rules had no line and were not named: A160
(b).

### A69 - `edit_schematic` has no op for notes, a part's Comment, a block moved or a part swapped in place - OPEN 2026-11-22

Each done by `run_altium_script` or many ops:
(a) a free text note added or changed: 2026-11-19 (eighth), point 3; (thirteenth), point 3,
where notes had to be kept through a rebuild for want of one; (fifteenth), point 3.
`delete_at` kind `note` held.
(b) a placed part's Comment (`Comp.Comment.Text`): (third), point 9; a parameter removed
(`Remove_Parameter`): (eighth), point 3.
(c) a block of a sheet moved with its wires: (fifteenth), point 2: `move_component` moves the
part only; one `edit_schematic` of 51 operations (23 `delete_at`, 3 `move_component`, 25
adds) did it, the netlist unchanged.
(d) placed parts moved onto another library symbol, keeping their place and text: (eighth),
point 5, 21 parts by setting `LibReference`, `DesignItemId`, `SourceLibraryName`,
`LibraryPath` and `ComponentDescription`, held; (tenth), point 2: `delete_component`,
`place_component` and `move_text` in one call serve a swap, a swap op still missing.

Proposed: local; ops for a note (add and edit), a part's Comment, a parameter removed,
`move_component` with `drag: true` or a `move_region`, and a swap. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Written in part 2026-11-23, still Open: (d) in `docs/recipes.md`, marked *No script*, the
swap by one `edit_schematic` call that held. Missing, with no script a session proved in
the record: (a) a note added or changed, (b) the Comment set and a parameter removed, (c) a
block moved (done by 51 ops only), (d) the swap in place by `LibReference` and the fields
beside it.

(b) a script proved 2026-11-30 (findings 2026-11-30, "BOM comments", point 5), build
`0.7.0-20261115-172812`: `Comment.Text` set on placed parts with `SCHM_BeginModify` /
`SCHM_EndModify` sent on the Comment object, inside one `PreProcess`/`PostProcess` per
sheet, then `SaveDoc`, reached the BOM output run right after, no project reopen.

(d) proved again 2026-11-25, same build (findings 2026-11-25, point 4; (third), point 4): a
placed part moved onto another symbol and footprint keeping its `UniqueId` (so an Update PCB
changes it in place), by `LibReference`, `DesignItemId`, `SourceLibraryName`, `LibraryPath`,
`ComponentDescription`, then the current `PCBLIB` implementation's `ModelName`,
`ClearAllDatafileLinks` and `AddDataFileLink(name, path, 'PCBLIB')`, between
`SCHM_BeginModify` and `SCHM_EndModify`; five parts, compile and netlist unchanged, the
saved file read back. The instance's body graphic does not follow the library: a round
rectangle was replaced by an `ISch_Rectangle`.

(e) A placed part's parameters set, added or removed over a whole project: findings
2026-11-25 ("BOM export", point 4; (second), points 1 and 2), same build. Four, then seven
hidden parameters on 540 parts over 18 sheets, ten other names and 2801 old copies removed,
by one script run per project: parameters found by an iterator on the component, changed
between the component's `SCHM_BeginModify` / `SCHM_EndModify`; new ones from
`SchObjectFactory(eParameter)` with `IsHidden`, `AddSchObject` and
`SCHM_PrimitiveRegistration`; one removed by `Comp.RemoveSchObject(Par)` and
`SCHM_PrimitiveRegistration` sent to the component's address, one per pass of a bounded
loop; each sheet in `PreProcess` / `PostProcess`, then `SaveDoc`; values by
`TStringList.LoadFromFile` and `Values[designator]`. Proved: every part read back, the BOM
output, the compiled netlist byte-identical and the ERC unchanged; A48's stale compile not
met. A lesson: a component's parameters iterate in the order added, but `Comment` always
last, so a set in a fixed order is made by removing the old copies and adding all anew.
Proposed by the entries: an `edit_schematic` op `set_parameters` {designator: {name:
value}}, hidden by default, over every sheet of a project. Not decided.

Met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`: (a) free text notes added, moved and retexted by
script (findings 2026-12-01, "a second board's project made from the first's library", point 4); and seven
pins of a placed part moved by script on the placed instance as on its library symbol
(`Pin.Location` between `SCHM_BeginModify` and `SCHM_EndModify`), `check_schematic` clean and
the netlist right (findings 2026-12-02, "two input channels", point 2; A65).

(f) Schematic directives, a parameter set carrying a net class or a differential pair: findings 2026-12-02
("a board's nets named", point 7), build `0.7.0-20261115-172812`. No op places one. Proved by script and read back from
the saved file (RECORD 43 with its RECORD 41 children): `SchObjectFactory(eParameterSet)`,
`Name`, `Orientation`, a child `eParameter` (`ClassName` set to the class, or
`DifferentialPair` to `True`) added by `AddSchObject`, `RegisterSchObjectInContainer`,
`SCHM_PrimitiveRegistration`; the child's `Location` set to the set's (and hidden), or a
dashed line runs to the sheet's origin. Proposed by the entry: an `add_directive` op. Not
decided.

(g) A net label's font: `add_net_label` takes none (findings 2026-12-02, "a board's nets named", point 8),
build `0.7.0-20261115-172812`. By script: `SchServer.FontManager.GetFontSpec` to read, `GetFontID(size, 0, ...)` for a
new one, `FontId` set. Not decided.

Met again 2026-12-06, build `0.8.0-20261206-133918`, four sessions:
(d) a part swapped for a wider sibling by `delete_component` then `place_component` at the
old origin in one `edit_schematic` call, the pins on their old points and the netlist equal;
the library part carried only `MPN` and the footprint, so seven BOM parameters, read from
the old part by script first, were set again by `set_parameter` (findings 2026-12-06, "a
footprint copied between two project libraries", point 3). Proposed by the entry: a swap op
that keeps the old part's parameters.
(a) a free text note's wording changed by script (an `eLabel` iterator, `Text` set inside
BeginModify/EndModify) ("audit follow-up on a four-sheet schematic", point 2); two notes
added (`SchObjectFactory(eLabel)`, `RegisterSchObjectInContainer`, font and colour copied
from a note already on the sheet) and two rewritten, and three placed parts'
`ComponentDescription` set the same way ("audit follow-up on a seven-sheet schematic",
point 3).
(b) a placed part's Comment set by `edit_schematic`'s `set_parameter` with name `Comment`,
read back by `get_project_components` ("audit follow-up on a four-sheet schematic", point
2): the Comment needs no script.
(f) a net class directive drawn as a blanket by script (`SchObjectFactory(eBlanket)`, four
vertices, `RegisterSchObjectInContainer`, `SCHM_PrimitiveRegistration`, a `ClassName`
parameter on its edge) ("net class directives by blanket", point 1; the entry named A103,
but a directive on a sheet is this part's). A blanket crossing the wires only partway, both
wire ends outside it, gave no net class at compile (`preview_eco` and
`DM_DocumentFlattened.DM_NetClasses` alike); drawn to enclose the wires wholly, every
wire's net was in the class. Reported success both times. A new blanket is drawn solid
black over the labels (`IsSolid` true by default); readable with `IsSolid := False`,
`Transparent := True`, `AreaColor := $FFFFFF`, `LineStyle := eLineStyleDashed`. Proposed by
the entry: an `add_blanket` op with these defaults.

### A102 - No tool places free silkscreen text and lines, nor checks them all at once - OPEN 2026-12-01

Sorted out of the entries of 2026-11-30 ("silkscreen of a dense four-layer board", point 5;
"silkscreen and design rules", point 2), build `0.7.0-20261115-172812`. A board name,
connector and terminal labels, polarity and pin-1 marks, a dashed barrier line (32 texts and
38 tracks; 43 texts and 6 lines) went through `run_altium_script` (`eTextObject`,
`UseTTFonts := False`, Size, Width, XLocation and YLocation at the text's lower left);
`check_silkscreen` covers designators only. Checked by script: for each free overlay object
a spatial iterator over its box, `Board.FindDominantRuleForObjectPair` for
`eRule_SilkToSilkClearance` and `eRule_SilkToSolderMaskClearance`, then `Rule.ActualCheck`;
it found 8 real clashes. A stroke-font character advances about 0.95 x its height.

Proposed by the entries: a tool for free silk text and lines with a dry run against the silk
rules, and `check_silkscreen` taking free silk. Not decided.

Met again 2026-12-01 (findings 2026-12-01, "free silkscreen labels", points 1 and 2), build `0.7.0-20261115-172812`: labels placed
by script, their clearance worked out by hand from coordinates (the measured one stale, A92);
a rotated stroke text's extent found by screenshot (at rotation 90 its body lies left of
`XLocation`). And `view_silkscreen` draws a rotated free text unrotated beside a rotated box,
so its place cannot be read from the image; `get_screenshot` showed it right.

Checked 2026-12-05 after the update (R1), code: upstream's `which_rule` with `rule_kind`
`silk_to_silk` or `silk_to_mask` gives the dominant rule and Altium's `ActualCheck` for one
pair, the entries' script check made one pair at a time (each object a query, narrowed by
`area_a` / `area_b`); `check_objects_drc` leaves overlay out. Not met: placing free silk, and
a check of all free silk at once.

### A103 - No tool lists or makes net classes, differential pairs or rooms - OPEN 2026-12-01

Sorted out of the entries of 2026-11-25 (fourth), point 2; 2026-11-30 ("a placement of 138
parts", point 2; "silkscreen and design rules", points 7 and 8), build
`0.7.0-20261115-172812`.
(a) Nothing lists a board's net classes (`get_pcb_rules` gives the rules and one class's
members), so a plan that must know them left it unread.
(b) No tool makes differential pair objects, which `create_pcb_rule`'s `differential_pair`
scope needs when the schematic has none; made by script (`eDifferentialPairObject`, Name,
PositiveNet and NegativeNet set to the `IPCB_Net`s, `AddPCBObject`, registered).
(c) No tool lists or removes a room: one an Update PCB made put every part of its sheet in
violation; removed by script (the rule object of kind 22, `RemovePCBObject`).
(d) No way to see what a scope matches: `IPCB_Rule.Scope1Includes(P)` stops with "Undeclared
identifier: InPad".

Proposed by the entries: the classes in a read, and a read of the objects a query expression
matches. Not decided.

(d) 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`, two sessions that disagree. In one (findings 2026-12-01, "a rule's
scope tested", point 2) `Scope1Includes(Pad)` returned False for every pad, a valid rule's
too, `FindDominantRuleForObjectPair` gave the default rule or nil, and
`Client.SendMessage('PCB:RunQuery', ...)` from the sandbox raised "Another script executing
now"; a test via near each object and `run_drc` filtered to the rule worked. In the other
(findings 2026-12-02, "a board's nets named", point 4) `Scope1Includes(obj)` worked (a known scope matched its
two pads), and "Undeclared identifier: InPad" was the query engine refusing a keyword AD25
does not have, not the method; worse, an unknown keyword (`InPad('X')`, `PadName Like`,
`Designator Like`, `IsFreePrimitive`) once matched every pad of the board silently and once
raised. `IsComponentPad` and `HoleSize > n` work. So (d)'s line above is corrected: the method
exists, and the risk is a scope that silently matches everything (A113). Upstream's
`query_objects` and `which_rule` are merged in `ad25`, not released: R1 says what they meet.

(a) met again 2026-12-02 (findings 2026-12-02, "four boards of one project group read", point 2): net
classes, component classes and differential pairs read by a script over `eClassObject`
(`MemberName[i]`; `MemberCount` undeclared, `IsMember(net)` over a net iterator serves). The
finding that mattered, classes and pairs emptied by an earlier board update and every width
rule matching nothing, was visible only so.

Checked 2026-12-05 after the update (R1): (d) met by upstream's `query_objects`, which runs a
query expression through a temporary disabled rule carrying it as its scope and lists what it
matches. On a copy of Altium's SpiritLevel-SL1 example, `IsPad` matched 642;
`IsPad And InPad('X')` and `IsPad And IsFreePrimitive` were refused with Altium's message
("Undeclared identifier: InPad at Line:2, Char:59."), not matched to every pad. (a) to (c)
not met: nothing lists net classes (`create_net_class` makes one), makes a differential pair
or removes a room (`query_objects` with `IsRoom` ran, the board having none).

### A104 - `write_outjob` writes every output of its preset, with a BOM column fixed by name - OPEN 2026-12-01

Sorted out of the entries of 2026-11-25 ("BOM export", point 1) and 2026-11-30 ("fabrication
outputs (Gerber", point 1), build `0.7.0-20261115-172812`. A new file comes only from a
preset, and the one preset (`fab_jlcpcb`) writes Gerber, NC Drill, Pick Place and a BOM, all
connected: a BOM-only OutJob, or a fab OutJob without a BOM (a project keeping its BOM
elsewhere), took a hand edit of the file. The preset's `LCSC Part #` column is not the
parameter the project carries (`LCSC`), so every row was empty, though the description says
a parameter's name gives its column. Reported success. The hand edit then met A91.

Proposed by the entries: an `outputs` list (which of the preset's to write), and the column
named from the project's parameters. Not decided.

Checked 2026-12-05 after the update (R1), code: upstream's `create_outjob` (a copy of an
existing OutJob) and `edit_outjob` (`remove_output`, `set_output` with `containers`) make a
BOM-only OutJob, or a fab OutJob without a BOM, with no hand edit. Not met: the BOM column
named from the project's parameter (`set_output_setting` changes only a key already in the
output's configuration).

### A65 - The symbol tools cannot set colours, Comment, parameters or text positions, nor move a pin - OPEN 2026-11-22

2026-11-19 (tenth), point 1: `create_symbols_batch`'s GRAPHIC `rectangle` takes no line or
fill colour, and no record places the Designator or Comment (`ISch_Rectangle.Color` and
`AreaColor`, `Designator.Location`, `Comment.Location` by script, held). (thirteenth), point
2: `EDITSYMBOL` leaves pins and graphics alone; a pin moved and the body resized by script
(`MoveByXY`, the rectangle's `Corner`), held. 2026-11-20, point 2: `create_schematic_symbol`
cannot set the Comment or add a parameter: the symbols came out with Comment `*`, no
designator prefix and no part number.

Proposed: local; a colour on the rectangle and polygon records,
`DESIGNATOR|x|y|justification` and `COMMENT` with x|y, `MOVEPIN|<number>|x|y` and a rectangle
resize in `EDITSYMBOL`; `comment` and `parameters` on `create_schematic_symbol`. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Not written 2026-11-23, still Open: the record holds no script a session proved, only
properties and calls. Missing: the scripts setting a rectangle's colours and the text
positions, the Comment, and a pin's move with the body's corner, each saved and read back
from the library; a parameter added to a library symbol was never done by script (the
description says never to register objects into a library).

Scripts proved 2026-11-25 (findings 2026-11-25, point 4), build `0.7.0-20261115-172812`,
saved and read back: in a `.SchLib`, a symbol's `Comment.Text`, `ComponentDescription`,
`Designator.Text`, and its rectangle's `Color`, `AreaColor`, `IsSolid`, `LineWidth` set on
the component found by `SchLibIterator_Create`, then `SaveDoc`; `get_symbol_primitives` read
the new comment and description back.

Met again 2026-12-02 (findings 2026-12-02, "two input channels", point 2), build `0.7.0-20261115-172812`, with the pin move this
item's record lacked: seven pins of an MCU symbol moved on the library symbol and on the
placed instance alike (`Pin.Location` between `SCHM_BeginModify` and `SCHM_EndModify`,
`SaveDoc`), so a later update from the library changes nothing; `check_schematic` clean, the
netlist right. Not read back from the saved library in the entry.

Met again 2026-12-06 (findings 2026-12-06, "audit follow-up on a seven-sheet schematic",
point 1), build `0.8.0-20261206-133918`: `create_symbols_batch` with `GRAPHIC|rectangle|1|1|1|...` drew the
body's line blue (`Color` 16711680) where every symbol made earlier in the same library has
Altium's dark red (128) on the light yellow fill (11599871). Reported success; seen only by a
script reading `ISch_Rectangle.Color`, fixed by script (`Color := 128`, the library saved).
Beside the missing colour field, the default the record draws with is not Altium's.

### A67 - Tool descriptions leave out what a caller needs - OPEN 2026-11-22

(a) `get_component_data` reads the board only ("No component data found" for schematic
designators), which its description does not say: 2026-11-19 (third), point 4; (tenth),
point 3. The schematic reads are `get_project_components` and `get_schematic_data`.
(b) `edit_schematic` `add_power_port` shows the net name by default; on a sheet whose ports
hide it the new port read differently and was redone with `show_net_name: false` (2026-11-19
(eighth), point 2).
(c) `run_altium_script`'s notes: objects kept in a `TStringList` with `AddObject` cannot be
called back (`Undeclared identifier: I_ObjectAddress`); keep `IDispatch` variables (same
entry, point 4).

Proposed: usage; a line in each of the three descriptions. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Written in part 2026-11-23, still Open: in `docs/recipes.md`, (c) by A52's proved script,
which keeps the object in an `IDispatch` variable; (a) and (b) marked *No script*, the tool
calls the sessions used. Missing for (a) and (b): nothing a script can prove; a decision
that the notes are enough to close them as usage. The description's own line on lists is
A75's.

(d) 2026-11-23 (findings 2026-11-23, "two sheets drawn onto existing sheets", point 1),
build `0.7.0-20261115-172812`: `edit_schematic`'s `place_component` and `move_component` do
not say in which order `rotation` and `mirror` apply, nor `build_schematic`'s `orientation`
and `mirror`. Altium rotates first, then mirrors in x: a three-pin part at `rotation` 90
with `mirror` true had the pins a layout expected below its origin land above it (a pin at
symbol (400, 300) ends at (300, 400), not (-300, -400)). Reported success; `check_schematic`
found it as 8 dangling wire ends and 8 wires through bodies; fixed by `rotation` 270.
Proposed: the sentence in both descriptions; `edit_schematic` returns no pin offsets to
check before the sheet check.
(e) 2026-11-25 (findings 2026-11-25 (fourth), point 4): the tools with no `board_path`
(`get_board_summary`, `get_pcb_rules`, `get_pcb_layer_stackup`, `get_all_designators`,
`check_placement`, `get_screenshot`) act on the focused board; a cheap
`get_layout(area=[0,0,10,10], board_path=...)` first focuses the right one, held on three
boards of one project group.
(f) 2026-11-30 (findings 2026-11-30, "a four-layer board routed", point 6):
`delete_pcb_objects` with `area` matches only objects whose extent, width included, lies in
the area (a 15 mil track's centreline enclosed by 5 mil matched 0); a line saying the width
counts.

(e) met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`, with tools its line does not name:
`get_layout(board_path=<board A>)`, read to copy offsets, made board A the target, and the next
`get_component_pins` (no `board_path`) read board A's parts while board B was being placed, its
result naming no board; the wrong pads were seen only by their nets, reported success (findings 2026-12-01,
"a second board of a project group placed", point 1). `get_component_pins` again, and a second
board read by `GetPCBBoardByPath`, nil until opened, the project opened by
`get_erc_violations(project_path)` as no tool opens one without compiling (findings 2026-12-02, "four boards
of one project group read", point 4); `create_net_class` with two boards open ("a board's nets
named", point 12). Proposed by the entries: `get_component_pins` and `get_net_connections`
name the board they read, or take `board_path`, and (e)'s list gains them.

(g) `get_schematic_data` answered `{"error": "No schematic data found"}` for placed designators,
once with only a library focused and once right after `get_erc_violations(project_path)` had
compiled the project with its sheets closed; the message does not say the sheets must be open
or the project focused, so it reads as "no such designators" (findings 2026-12-02, "a jumper put in series",
point 1), build `0.7.0-20261115-172812`. Worked around by reading the sheet file offline and by script. Decided 2026-12-05
in the plan, not the owner (Run 2026-12-01, group 6): the message says the project it read
and whether its sheets were open, and that they must be open or the project focused; no new
argument.

(g) BUILT 2026-12-06, proof: the scenario test (Run 2026-12-01, group 6). Fixed in `076aad8`,
released in `build-20261206-083001`.
Cause: `get_schematic_data` reads the sheets of the focused project (`GetSchematicData`,
`schematic_utils.pas`), and the focus step before it (`EnsureDocumentFocused`) is satisfied by
any schematic document in front, a `.SchLib` included; with a library in front the focused
project is "Free Documents", which has no sheet, the script returned an empty array and the
tool turned it into a bare "No schematic data found". The plan's scenario, a project compiled
by `get_erc_violations(project_path)` with its sheets closed, then the call, did not fail:
the compiled project is the focused one, the call opens its sheets itself and returned the
sheet's parts (a figure of the plan that disagrees with Altium: Altium wins). The entry's
first case, a library in front, did, and a project whose sheets hold no component answered
the same bare text.
Fix: when no component is found `GetSchematicData` returns an object (`project_path`,
`schematic_sheets`, `sheets_open`, the open count taken before the loop opens each sheet),
not the empty array, and `get_schematic_data` makes the message from it
(`no_schematic_data_message`, `server/main.py`): "No schematic data found: the focused
project is <project>, with <n> schematic sheets, <m> of them open, and none gave a component"
(or "with 0 schematic sheets: a library or a document outside a project in front is such a
project"), then "The sheets read are the focused project's (opened by the call when closed):
focus the project, or open one of its sheets, and call again." A result with components, and
a script that returns the empty array, answer as before. No new tool or argument; the tool's
description unchanged.
Decided 2026-12-06 by the run, not the owner: the message says the sheets read are the focused
project's and are opened by the call when closed, not that they "must be open", because the
code opens them (read in Altium: a compiled project's closed sheets were read) and only the
focus decides; the open count is the one at the read, which the focus step may already have
made (a project with no schematic in front: its first sheet is opened to focus it, so a
project of one sheet reads "1 of them open"), because that is what the read saw. Upstream's
interactive `test_altium_script.test_02_get_schematic_data` expects a list from the script;
it gets one whenever there is a component, an object only in the empty case.
Test before (`tests/test_live_schematic_data_message.py`, new, Altium 25: a copy of an example
sheet and library, a project compiled by `get_erc_violations`, state read by script), 2 of 2
failed: with a library in front, `AssertionError: 'Free Documents' not found in 'No schematic
data found' : the message does not name the project it read (Free Documents): No schematic
data found`; a project of one sheet with no component (a top sheet of sheet symbols), the same
bare message for its project path. After: 2/2, twice; the library case then shows the advice
holds (the project's sheet shown, its project focused, the designator read);
`tests.test_schematic_data_message` (new, bridge faked, 5 tests, added to `tests.yml`) 5/5;
offline 996/996. Nothing of Altium's left open by the tests. A67 stays Open for its other
parts.

Held 2026-12-06: build 0.8.0-20261206-083001, findings 2026-12-06 (third entry), point 7:
(g) held: with a `.SchLib` in front the empty read named the focused project, Free
Documents, with 0 schematic sheets, and said to focus the project or open one of its sheets;
following it (the project's sheet in front) the same call gave both parts, and an unknown
designator under `missing_designators`; a new project with two empty sheets, one open, read
"with 2 schematic sheets, 1 of them open, and none gave a component". The advice in that last
case does not apply (point 8): A132. A67 stays Open for its other parts.

(h) `query_objects` gives a via's box with its mask expansion (a 24 mil via, bounds 32 mil
across) where `objects_in_area` gives its size, 24; neither description says which (findings
2026-12-05, point 9, the scenario test of build `0.8.0-20261205-114339`; both tools upstream's,
new in the update). Not decided.

Decided 2026-12-27 by the owner (the opening answer of the run of 2026-12-27 on schematic reads and
builds): the lines of (a), (b) and (d) are written into the descriptions, about 250 characters; (e),
(f) and (h) are not in that run.

Built 2026-12-27, (a), (b) and (d), proof: the scenario test (Run 2026-12-27, schematic reads and
builds). Descriptions only (`server/main.py`), test: "text"; 267 characters on the listing (232,025
to 232,292). Fixed in
`7d276e3`, released in `build-20261227-171738`.
(a) `get_component_data`: the components of the current PCB board; a schematic's parts by
`get_schematic_data`. In Altium: with a sheet in front and focused, a part on that sheet came back
under `missing_designators`, the script reading the board (`GetCurrentPCBBoard`).
(b) `add_power_port`: the net name shows unless `show_net_name` is false. In Altium, four ports
added by `edit_schematic`, bar and power ground, each without the argument and with false: the
property read True and False, and the capture of the sheet showed the two names only where it was
not given.
(d) `place_component`, `move_component` and `build_schematic`'s `mirror`: rotated first, then
mirrored in x. In Altium, a three-pin symbol's pins read back by script: rotation 90 and 270 with
mirror, by each of the three, each pin at (y, x) and (-y, -x) of its place in the symbol; the same
for a part already mirrored and given a rotation alone or with `mirror`. The two tools do not differ.
Probed with a `.SchLib` symbol only; the `.IntLib` branches apply rotation and mirror in the same
order in the code.
Seen beside (b), not changed, a point of its own: `build_schematic`'s description (and a comment in
`schematic_utils.pas`) says a ground port's "GND" label is always drawn and `show_net_name` cannot
hide it; the power ground port added by `edit_schematic` with false drew no name. Not tried on a
port `build_schematic` places. A67 stays Open for (e), (f) and (h).

Held 2026-12-27: the scenario test of build 0.8.1-20261227-171738 (findings 2026-12-27, the third
entry, point 9): (a), (b) and (d). `place_component`
with `rotation` 90 and `mirror` put every pin where "rotated first, then mirrored in x" says, for a
three-pin `.SchLib` symbol and for a part from an `.IntLib`, which the build's own probe had left out;
the same by `build_schematic`, and by `move_component` with 270. A ground port built with
`show_net_name` false showed no name. (a) was read in the description only. A67 stays Open for (e),
(f) and (h).

### A60 - `get_screenshot` cannot fit or zoom a schematic, nor show a library footprint - OPEN 2026-11-22

(a) `zoom_to` is for PCB only, and a sheet is captured at its current zoom, the bottom of an
A3 sheet cut: 2026-11-19 (second), point 6 (`Sch:ZoomFit` by script fitted it, `Sch:Zoom`
with `Action=Document` did not); (thirteenth), point 4 (`Client.SendMessage('SCH:Zoom',
'Action=Document', ...)` fitted it); (fourteenth), point 7; (fifteenth), point 5;
2026-11-20, point 3 (for parts: `Action=Selected` left the view where it was).
(b) 2026-11-19 (ninth), point 5: `view_type "pcb"` captured the project's `.PcbDoc` while a
`.PcbLib` was focused: no way to look at a library footprint.

Proposed: local; `fit` and `zoom_to` designators for `sch`, and a view of a `.PcbLib`
footprint by name. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): (a) taken, a `sch` capture fitted to the sheet, no new argument (the run's plan: by default). (b) not in that run.

(a) BUILT 2026-11-23, proof: the scenario test. Cause, two: the capture kept the sheet's
zoom, and the capture itself was cut. Altium is system DPI aware (120 DPI, the main
monitor's); on a 96 DPI monitor its window is drawn at 125% and scaled down by Windows,
while `get_screenshot` measured the window per monitor and copied that many pixels: the
top-left 80% of the window, its bottom and right cut at any zoom. Probed on an A3 sheet:
`Client.SendMessage('SCH:Zoom', 'Action=Document', ...)`, `RunProcess('Sch:Zoom')` with
`Action=Document` and `RunProcess('Sch:ZoomFit')` all fitted the view alike, and the capture
still lost the sheet's bottom quarter; the whole window copied, the fitted sheet was whole.
That fits the sessions that found a fit by script did not help.
Fix: `TakeViewScreenshot` (`other_utils.pas`) fits a sheet in front (kind `SCH`) with
`Client.SendMessage('SCH:Zoom', 'Action=Document', 255, Client.CurrentView)` before the
capture; `get_screenshot` sends no designators for `sch` and answers `zoom_to` there with
`warnings: ["zoom_to is for PCB only; the sheet was fitted whole"]`; the capture measures
the window in its own DPI context (`GetWindowDpiAwarenessContext`), the size its pixels are
drawn at (2418 x 1308 here, was 1934 x 1046). No new tool or argument; the description and
the README's entry say the sheet is fitted whole. The tool listing 159,770 to 159,813
characters (+0.03%).
Decided 2026-11-23 by the run, not the owner:
- the capture measured in the window's own DPI context as well, not the fit alone, because with the fit alone the sheet stayed cut on this display and the result would not be true;
- the image returned at the size Altium draws it, not scaled to the monitor's, because it is the smaller change and keeps Altium's own pixels;
- the fit only for a sheet, not for a library in front, because the server refuses a `sch` capture of a library (A61's case).
Test before (`tests/test_live_screenshot_fit.py`, new: an example sheet copied, set to A3,
zoomed in twice by `SCH:Zoom` `Action=ZoomIn`; the whole sheet read from the image as its
black border closed on four sides in A3's proportion), 2 of 2 failed:
`test_a_sheet_zoomed_in_is_captured_whole`: "AssertionError: unexpectedly None : the
1934x1046 capture shows no closed sheet border: the sheet is cut";
`test_zoom_to_on_a_sheet_is_answered_with_a_warning`: no `warnings` in the result. After:
2/2, twice; `test_live_unrouted` 4/4 (the PCB capture, its view read from the image);
offline 608/608. (a) fixed in the commit that writes this paragraph. A60 stays Open for (b),
out of the run.

(a) built in build `0.7.0-20261123-140004` (tag `build-20261123-140004`), commit `4eef324`.

Held 2026-11-23: the scenario test of build 0.7.0-20261123-140004 (findings 2026-11-23, the group 3 entry, point 6): (a) held: a sheet zoomed in three times by `SCH:Zoom` `Action=ZoomIn`, then `get_screenshot(view_type="sch", zoom_to=[<a part>])`, gave the whole A4 sheet, its border and title block, in a 2418 x 1308 image of the whole window, the panels on the right not cut, and `warnings: ["zoom_to is for PCB only; the sheet was fitted whole"]`. A60 stays Open for (b).

(b) met again 2026-11-23 (findings 2026-11-23, "two sheets drawn onto existing sheets",
point 2), build `0.7.0-20261115-172812`: `get_screenshot(view_type='pcb')` with a footprint
library in front answered "Failed to focus the correct document type: No PCB document found
in any open project"; the new body's size was read from its STEP file instead.

(b) met again 2026-12-01 (findings 2026-12-01, "a vendor's footprint copied", point 3; "a library
footprint's 3D body checked", point 2), build `0.7.0-20261115-172812`: no way to see a library footprint in 3D. A script
that showed the library (`Client.OpenDocument('PCBLIB', ..)`, `ShowDocument`,
`SetState_CurrentComponent`, `Client.SendMessage('PCB:Zoom', 'Action=All', ..)`) ran, and
`get_screenshot(view_type='pcb')` captured another project's open board, `captured_document`
naming it, reported success; a script with `RunProcess('PCB:ChangeViewMode')` (3D) then
`RunProcess('PCB:Zoom')` with no parameters hung Altium (A112).

(c) A sheet zoomed to an area or to parts for a screenshot: findings 2026-12-02 ("a board's nets named",
point 9; "a jumper put in series", point 2; "a borrowed footprint", point 3), build `0.7.0-20261115-172812`. By script,
`Sch:Zoom` with `Action=Selected` or `Selection` after selecting, `RunProcess('Sch:Zoom')` with
`Action=Rectangle` and `Location1/2`, and `Client.SendMessage('SCH:Zoom', 'Action=Rect|...')`:
each ran, and the next `get_screenshot(view_type='sch')` showed the whole sheet, small parts a
few pixels wide. On a build before (a)'s fix, but that fix fits a sheet whole and answers
`zoom_to` on a sheet with a warning, so a zoom to an area stays missing. Proposed by the
entries: a zoom target for `sch`. Not decided.

Checked 2026-12-05 after the update (R1): (b) in part, by code: upstream's
`get_screenshot(target="document:<library>.PcbLib")` captures a footprint library's editing
area as Altium shows it; not a footprint chosen by name, nor in 3D. (c) in part: upstream's
`render_sheet(sheet_path, bbox)` draws an area of a sheet from the saved file, Altium not
touched; on a copy of Altium's SpiritLevel-SL1 example an area of 3500 x 1050 mil gave a
525 x 158 picture at 150 dpi, its parts, pins and labels readable. Not met for (c): a zoom to
parts by designator, and edits not yet saved (the file is drawn).

Met again 2026-12-27 (findings 2026-12-27, the third entry, point 10), build
`0.8.1-20261227-171738`, (c): `SCH:Zoom` with `Action=Selected` still leaves the view. Worked around: the
case put on a sheet of its own, made small by script (`UseCustomSheet`, `CustomX`, `CustomY`,
`UpdateDocumentProperties`), and the fitted `document:<name>` capture taken.

### A59 - No tool places sheet symbols, sheet entries, harness connectors or signal harnesses - OPEN 2026-11-22

2026-11-19 (second), point 1, and (fourteenth), point 3: making a schematic hierarchical
(sheet symbols with entries, ports, harness connectors with entries, signal harnesses) went
wholly through `run_altium_script`, a data file per sheet read by one interpreter script (8
connectors, 14 harnesses, 14 ports, 9 sheet symbols in one session; 146 lines for three
sheets in another). `edit_schematic` has no op for any of them.
2026-11-19 (second), point 3: a signal harness from `SchObjectFactory(eSignalHarness,
eCreate_Default)` gets the smallest width; between two sheet entries the compile gave 7
fatal "Missing Harness Type on Signal Harness", every entry carrying every harness's
members; `LineWidth := eMedium` cured it there (but see A48 (c)). The scripts reported
success. API notes from the same entry, point 2: `ISch_HarnessConnector` has no `Side`
property; `Mirror` after registration sets the side, and the type label then needs
`IsMirrored := False`, `Justification := 0` and its `Location` set again.

Proposed: local; `edit_schematic` ops (or a tool) for these objects, the harness width set as
Altium's default. Not decided.

Decided 2026-11-22 by the owner (the opening answer of `## Run 2026-11-22`): no tool; written as a recipe in `docs/recipes.md` (a DelphiScript a session proved, with its `run_altium_script` call), pointed to by one line of `run_altium_script`'s description, and closed as usage once the scenario test held for the file. A record with no proven script leaves the item Open.

Not written 2026-11-23, still Open: the record holds no script a session proved, only the
calls and API notes (the interpreter scripts and their data files are not in it). Missing:
one script per object (sheet symbol with entries, port, harness connector with entries,
signal harness with `LineWidth := eMedium`), each run and its compile read after the
project was reopened (A48 c).

Met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`: a sheet symbol renamed by script
(`SheetName.Text`; findings 2026-12-01, "a second board's project made from the first's library", point 4);
two harness entries added to an existing harness connector on each of two sheets, its size
and primary connection changed, by script (`SchObjectFactory(eHarnessEntry)`,
`HC.AddSchObject`, `SCHM_PrimitiveRegistration`; findings 2026-12-02, "two input channels", point 3); no op
adds, moves or resizes a harness entry or connector. Upstream's `edit_schematic` ops for sheet
symbols and entries are merged in `ad25`, not released: R1 says what they meet.

Checked 2026-12-05 after the update (R1), code: upstream's `edit_schematic` ops `add_port`
(a port placed), `edit_sheet_symbol` (an existing sheet symbol moved, resized, recoloured, its
texts placed) and `edit_sheet_entry` (an existing entry moved, renamed or retyped) meet ports
and the edits of existing sheet symbols and entries. Not met: placing a sheet symbol or a
sheet entry, harness connectors and their entries, and signal harnesses.

### A110 - `place_copper` checks no clearance before placing - OPEN 2026-12-01

Sorted out of the entry of 2026-11-30 ("a four-layer board routed", point 7), build
`0.7.0-20261115-172812`. The session dumped every pad by script (designator, pin, net,
centre, size, rotation, layer, shape) and checked its planned tracks, vias and fills offline
against them and each other: 0 clearance, short or angle violations in the DRC afterwards
for about 650 objects.

Proposed by the entry: `place_copper`'s `dry_run` reports clearance against the board's
copper by its rules. Not decided.

Checked 2026-12-05 after the update (R1), code: upstream's `check_objects_drc` checks copper
just placed (refs from `objects_in_area`, or a box) against the board's clearance,
short-circuit, hole-to-hole and width rules by Altium's own check. Not met: a check before
placing (`place_copper` has no dry run against the copper already there).

### A109 - A library's footprints cannot be read while the owner uses Altium - OPEN 2026-12-01

Sorted out of the entry of 2026-11-25 (second), point 6, build `0.7.0-20261115-172812`.
Every read goes through the bridge, so with Altium in the owner's use the resident was
stopped by its `stop` file (A34 (f)) and the pads read from the `.PcbLib` on disk with
`olefile`: the footprint's `Data` stream, pad records (type 2, six length-prefixed blocks;
designator in block 0; in block 4 x, y at offset 13, top size at 21, hole at 45, shape at
49, rotation double at 52, in 1e-4 mil), matched against the datasheets.
`server/pcblib_file.py` already reads `.PcbLib` files for A56 and A66.

Proposed by the entry: an offline mode of `get_footprint_primitives` that reads the file.
Not decided.

### A11 - No tool to update the board from the schematic - OPEN 2026-11-12, parked: upstream PR #97 (`update_pcb`) settled

No Update PCB Document (ECO):
parts and nets reach a board only through Altium's menu, and so does a schematic change
made after layout. Local: find a way that works from a script (the process with its
parameters, or the ECO through the API; A8 found a process call that returned success and
did nothing), then a tool that returns what was added, changed and removed, and what could
not be (a footprint not found).
Probe 2026-11-14 by the run, in AD25, on a project made by the tools (copies of the
SpiritLevel-SL1 example's libraries, three parts on a sheet, a new board): no script call
and no process parameter runs the ECO without its dialog. `WorkspaceManager:Compare` with
`ObjectKind=Project|Action=UpdateOther|Index=1` (the schematic in front) or
`ObjectKind=Project|Action=UpdateMe` (the board in front, Import Changes; the menus' own
parameters, read from `advsch.rcs` and `AdvPcb.rcs`) opens the modal Engineering Change
Order dialog (`TChangeManagementForm`) and `RunProcess` returns once it is closed; with
nothing to change a `TMessageForm` "Comparator Results (No Differences)" comes instead.
`Silent`, `NoDialog`, `SilentCompareMode`, `SilentMode` and `Execute` set to True changed
nothing. `IProject.DM_ExecuteChanges`, `DM_GetDocumentForECO` and
`IWorkspace.DM_ExecuteChanges` (names in `WorkspaceManager.dll`) are undeclared in
DelphiScript. The dialog's list is a `TdxTreeList`, not readable from outside. What
works: its buttons (`TXPBitBtn`) take a posted click, as A21's: Validate Changes or Execute
Changes, then Report Changes opens a `TReportPreviewForm` whose Export... gives a Save
dialog (`#32770`, Excel first of eight types; choosing another type by message did not
take), and the `.XLS` written is Altium's list (Action, Object, Change Document, Status
with Altium's message, e.g. "Footprint Not Found NO_SUCH_FP", empty when good), the same
after Validate as after Execute. Executing writes `Project Logs for <project>\<project>
PCB ECO <date>.LOG` beside the project. A tool on this (`update_pcb_from_schematic`,
`dry_run` default true, the board read before and after) was written with offline tests
(17 in `tests/test_eco.py`) and a live test (`tests/test_live_eco.py`, failing before the
tool: "AttributeError: module 'main' has no attribute 'update_pcb_from_schematic'"), not
committed. Stopped: Altium then fell into a loop of `TShowException` "COM object that has
been separated from its underlying RCW cannot be used" (closed about 280 times, back
within 0.6 s each; Altium left so, not restarted), first met when a new project was made
while another project the ECO dialog had worked on was still open; the same error had come
once before at that point and gone.
Whether the dialog driven by script causes it is not known yet: next, with Altium
restarted, the live test alone, then whether the ECO done by hand does the same.
Second try, 2026-11-14, Altium restarted by the owner. Two faults found and fixed in the
tool: run from the bridge, the process answered a `TMessageForm` "Error" "No top level
document to compare with" instead of the dialog, because the board focused by
`DM_OpenAndFocusDocument` does not focus its project (`GetWorkspace.DM_OpenProject(<path>,
True)` first, then the project compiled, cured it); and the Save dialog's file name box,
set before the dialog had put its own name in it, was overwritten once (the report not
written), so Save is now pressed only when the box reads the path back (`WM_GETTEXT`). A
third: after a validation that met a footprint not found, Altium answers the first board
then added to a project (`add_project_document` with `create`) with a `TMessageForm`
"Information" "File Not Open" (one OK), which held that call until the bridge gave up
(120 s) and stayed open. It came as well with only Validate and Close pressed (no report,
no export), so it is Altium's own after a validation; a later board did not get it, and a
real run with no validation before did not cause it. `add_project_document` was given a
watcher that presses OK on such a message and lists it. With these the live test passed
3/3 twice in a row in one Altium (dry run, real run read back, no differences, a part
removed and a net renamed, a footprint not found and the next board's message answered,
refused calls), and 19 offline tests in `tests/test_eco.py`. Then
`test_live_project_setup` was started for the tools touched (`other_utils.pas`,
`add_project_document`); it was stopped by Claude Code for low memory after a first
failure, and the RCW error form came back on the owner's screen ("COM object that has been
separated from its underlying RCW cannot be used", "Send and Close", over a schematic
sheet), the second time after ECO runs, as the first time when new projects were then
made; Altium needed a restart again.
Decided 2026-11-14 by the run, not the owner: A11 left Open after two tries, because the
RCW error came back after the ECO both times and Altium needed a restart each time; its
code is kept in the stash named below, not committed.
Stash: "A11 ECO tool, not working (RCW error after ECO)",
`c15f30f0de547aae02d4999c19f14170b2da3340` (`server/eco.py`, `server/tests/test_eco.py`, `server/tests/test_live_eco.py`, and the
changes to `server/main.py`, `server/AltiumScript/other_utils.pas`,
`server/AltiumScript/Altium_API.pas`, `.github/workflows/tests.yml`). Next: whether the
ECO done by hand (Import Changes, Validate, Execute, Close), then new projects made, brings
the RCW error too; if it does, it is Altium's, and the tool may go in with a usage note.
Run 2026-11-22 left this check to the owner (its *For the owner, prepared*): it is done by
hand at Altium, not by a run's step.

Met again 2026-11-23 (findings 2026-11-23, "setting up an existing empty board", point 3),
build `0.7.0-20261115-172812`: the parts put onto the board by hand.

Met again 2026-12-01 and 2026-12-02, build `0.7.0-20261115-172812`, three sessions: an Update run by hand on the
wrong project, undone by script (findings 2026-12-01, "a library footprint's 3D body checked", point 3; A88);
an ECO's content (39 net renames, three net classes, two differential pairs) put on a board by
script, each renamed net's pads read against the compiled netlist first (findings 2026-12-02, "a board's nets
named", point 2); and an Update PCB by hand that left a new part's pad on no net where the
compiled netlist puts it on an existing net, a second Update answering "No differences
detected", found only by comparing every pad's net with the compiled netlist and fixed by
`Net.AddPCBObject(Pad)` ("a board updated from its schematic", point 1). Altium's, not the
server's; proposed by the entry: a tool for this item ends with that pad-against-netlist
comparison, not the ECO's own marks.

Checked 2026-12-05 after the update (R1): upstream's `preview_eco` meets the read of what an
Update PCB would change, as data, nothing saved: on a copy of Altium's SpiritLevel-SL1 example
it listed 3 parts to add, a comment change, a net to add and 4 renames in 1.5 s. Not met:
running the update, and the pad-against-netlist comparison after it.

Met again 2026-12-06 (findings 2026-12-06, "net class directives by blanket", point 4),
build `0.8.0-20261206-133918`: an Update PCB of 20 net renames done by script on the board's `IPCB_Net.Name`;
`preview_eco` clean after.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): parked until upstream's PR #97
(`update_pcb`: Import Changes validated and executed from outside) is settled; read 2026-12-26,
open, its last review asking for three small gaps to be closed.

### A15 - Parts come from local `.SchLib` and `.PcbLib` files only - OPEN 2026-11-12

`build_schematic` and
`edit_schematic`'s `place_component` need a `.SchLib` path (`.IntLib` is not supported); a
`.DbLib` can be searched only through `dev/db_search.py`, not a tool; nothing searches
Altium's Manufacturer Part Search, a content vault or a supplier's catalogue (LCSC and
others), so no supplier part number is filled in. A missing part is drawn from its
datasheet with the symbol and footprint tools, unchecked against a vendor's model. Local:
`.IntLib` parts in `build_schematic`, the DbLib search as a tool, a supplier lookup that
fills the part number parameters, and an import of a vendor's downloaded symbol and
footprint worth a look.
Split 2026-11-15 by the run: `.IntLib` parts in `build_schematic` and `place_component`
and the DbLib search as a tool are done, as A40 (A15 (a)) in Waiting. What stays Open here
is A15 (b): the supplier lookup that fills the part number parameters (Altium's
Manufacturer Part Search, a content vault, a supplier's catalogue such as LCSC's) and the
import of a vendor's downloaded symbol and footprint. Not in the run of 2026-11-14 by its
plan: an outside service and its terms are the owner's call.

Checked 2026-12-05 after the update (R1), code: not met; upstream adds no supplier search and
no vendor import.

### A105 - Results that return far more than a caller reads - OPEN 2026-12-01

Sorted out of eleven entries of 2026-11-23 to 2026-11-30, build `0.7.0-20261115-172812`, by
the owner's token rule (the intro):
(a) `place_components` returns every placed part with x, y, rotation, layer and locked,
repeating the request: about 45k characters for three calls of 90 parts; 12k for 81
(2026-11-23, "placing about 270 parts", point 5; 2026-11-30, "a placement of 138 parts",
point 3). A count and the parts not placed as asked would do.
(b) `get_component_pins`: 20k tokens for ten parts, 12k for 13, about 30k characters for a
100-pin part and a six-pin one, 28k again (2026-11-25 (sixth), point 4; (seventh), point 2;
2026-11-30, "a board made smaller", point 5; "a placement of 138 parts", point 3), where
`get_layout(include_pads, out_file)` gave every pad of a board for one short result. An
`out_file`, a compact form (pin, net, x, y) or a filter by net.
(c) `run_drc`: 76k characters for 100 violations (about 750 each), 54k and 93k, cut by the
client; 87k of a session's 260k (2026-11-30, "a four-layer board routed", point 5;
"silkscreen of a dense four-layer board", point 8). A summary by rule and by the kinds of
the two primitives would have answered.
(d) `run_altium_script` returns every `SandboxLog` line in `steps`: 297 lines, about 7k
characters (2026-11-23, "a second board's project library", point 4).
(e) `auto_place_silkscreen` and `check_silkscreen` list every hidden designator by name,
twice: 214 names, about 2k characters a call (2026-11-30, "silkscreen and design rules",
point 3). With `unhide_all` false, `auto_place_silkscreen` also counts a hidden designator
as placed without trying it: `placed_count` 16 and `failed` [] with 13 of 16 hidden, and one
hidden label left lying across a new board edge (findings 2026-12-05 (third), point 3, build
`0.8.0-20261205-170140`). Proposed by the entry: hidden ones out of `placed_count`, given as
a count. Not decided.
(f) `get_unrouted_connections` with `max_connections: 5` still lists every net in `by_net`,
about 8k characters for "is the board routed" (2026-11-30, "fabrication outputs of two
unrouted", point 1).

Proposed: local; a count or summary by default where the entries name one, each the smaller
change. Not decided.

(d) met again 2026-12-01 (findings 2026-12-01, "a second board's project made from the first's library",
point 5): a script logging once per line returned 221 steps; the caller's choice, as the
earlier lesson says, but the result carries every line.

(g) `get_footprint_primitives` with a footprint name has no layer or type filter: a 40-pad
footprint's dump is about 25k characters, read three times to see one region, 71k over seven
calls (findings 2026-12-01, "a footprint's courtyard region replaced", point 4), build `0.7.0-20261115-172812`. A57's fix (closed)
shrank the inventory, not a dump. Proposed by the entry: a `layers` or `types` filter, or
counts per layer in the inventory. Not decided.

(h) `list_open_documents` (upstream's, new in the update) lists every project, script project
and document open across Altium: about 5.4k characters with four other projects open
(findings 2026-12-05, point 9, the scenario test of build `0.8.0-20261205-114339`). Not
decided.

(i) `replace_component`'s reply, made smaller by A153 (closed), is still about 22,400
characters for twelve parts, of which about 10,000 are indentation (the tool sends its JSON
with `indent=2`) and 5,400 the overlapping texts with their boxes (findings 2026-12-26, point
9, the scenario test of build `0.8.1-20261226-004526`). Proposed by the sort: the reply without
indentation. Not decided; for the owner.

Decided 2026-12-26 by the owner (the opening answer of the run of 2026-12-26): (a), (b), (c), (e), (f) and
(i) taken, as its *Items* say; (d), (g) and (h) are not in that run.

Built 2026-12-26, (e) only. Cause: `APS_PlaceSilkscreen` answers True for a hidden text, so
the first pass counted it as placed; `auto_hidden` and `check_silkscreen`'s `hidden` named
every hidden designator. Fix (`silk_autoplacer.pas`, `main.py`): a hidden designator is not
tried and is counted in `hidden_count`; `auto_hidden` is `auto_hidden_count`;
`check_silkscreen` gives `hidden_count`, and the names in `hidden` only when `designators` are
given. Before: live `test_live_designator_visibility`, "6 != 2" (`placed_count` 6 with 4 of 6
hidden). After: that module and `test_live_silk_vias`, 7 tests OK; offline 1082 OK. Proof: the
scenario test of `build-20261226-124120`.
Decided 2026-12-26 by the run, not the owner: counts by default and names only for the
designators asked about, because the whole board's names were the waste, `auto_hide`'s prefixes
already say what a call hid, and `objects_in_area` with `include_hidden` lists the hidden ones.
`hidden_count` includes the ones the same call auto-hid.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-124120 (findings 2026-12-26, point
6): (e) only; the item stays open for its other parts. Placed and hidden add up to the parts
on two boards (27 and 1; 3 and 13), and with `auto_hide` too (2 and 14, `auto_hidden_count`
1).

Built 2026-12-26, (i): cause, the tools return `json.dumps` with `indent=1` or `indent=2` and
the text was sent as it was. Fix (`main.py`): `_tool` registers a wrapper (`_compact_reply`)
that takes the blanks outside strings out of a JSON object or list, also in the text parts of a
mixed reply; other text and the pictures go through, the `indent` arguments stay, and `_tool`
still returns the plain function, so a call between tools is not wrapped. Before: offline
`test_compact_reply`, 5 tests, failing ("'\n' unexpectedly found in '[\n  "NET_0",..."; every
tool's registered function the plain one). After: 5 OK; offline 1098 OK (319, 306, 473); the
listing 231,177 characters before and after. Read from Altium through `call_tool`, equal in
content, before and after in characters: `get_project_info` 396 and 330, `get_board_summary`
3,706 and 2,323, `get_all_nets` 799 and 594, `get_pcb_layers` 3,749 and 2,589. Proof: the
scenario test of `build-20261226-185127`.
Decided 2026-12-26 by the run, not the owner: the blanks are cut from the text itself rather
than the JSON parsed and written again, because every key, number and escape then stays as
written; and the JSON text of a mixed reply is made compact too, its pictures untouched,
because it is the same indented text.

Built 2026-12-26, (a), (b) and (f): cause, `place_components` sent back every placed part,
`get_unrouted_connections` every net in `by_net`, and `get_component_pins` the same pad fields
on every pin. Fix (`main.py`): (a) `placed_count`, `missing_designators`, `not_as_asked` (the
parts Altium reads back not as asked, their values and `differs`: x and y within 0.001 mil,
rotation modulo 360 within 0.001 degree, side, lock; a rotation, side or lock not asked for is
not compared) and `locked`, the locked parts the call did not ask to lock, when there are any.
The old reply's only warning was each part's `locked`; it said nothing of the texts. (f)
`by_net` is the ten nets with most connections, `net_count` all of them, and `by_net_note`
says "the first 10 of n" when there are more. (b) `rotation`, `layer`, `width`, `height` and
`shape` that are the same on all of a part's pins are given once, in `every_pin`. Before:
offline `test_small_replies`, 8 tests, 7 failing ("None != {'layer': 'Top Layer', ...", "'pla...
'components': ..." != "... 'not_as_asked': []", KeyError `net_count`); live
`test_live_layout`, "'components' unexpectedly found", and `test_live_unrouted`, "27 != 10 :
1728 characters, 27 nets listed". After: offline 8 OK, all 1106 OK (455, 384, 267); live
`test_live_layout`, `test_live_unrouted`, `test_live_short_path_board` and the
`place_components` case of `test_live_move_ratsnest` OK (16 tests). Sizes through
`call_tool`, before and after in characters, on copies of Altium's SODIMM example: 90 parts
placed where they are, 8,712 and 88; 893 connections of 229 nets with `max_connections` 5,
3,316 and 1,322; a 78-pin part (the examples' nearest to a hundred tried), 12,457 and 6,080,
its five fields each the same on all 78 pins and about half of the reply. Descriptions:
`place_components` 2,120 to 2,076 characters, `get_component_pins` 938 to 754,
`get_unrouted_connections` 1,796 to 1,793. Proof: the scenario test of `build-20261226-185127`.
Decided 2026-12-26 by the run, not the owner: the pad fields are lifted only when alike on
every pin and only for these five, because a name, net or position read off a pin must stay on
it; and a locked part is named only when the call did not ask to lock it, because that is the
one the caller may not know of.
Seen while testing: the script keeps a part's rotation when asked for a negative one other than
-1 (`Rotation >= 0`), and said nothing; such a part is now listed in `not_as_asked`.

Built 2026-12-26, (c): cause, `run_drc` listed up to 200 violations whole, about 430 characters
each, whoever asked. Fix (`drc.py`, `main.py`): `max_violations` is not given by default; then,
with no `rules`, `nets` or `area`, at most three violations of a rule are listed, the reply
gives `found_by_rule` (each rule's count, by its own name) beside `listed_by_rule`, and
`list_note` says that not all are listed and that `rules=[<its name>]` lists a rule's, up to
`max_violations` (200 if not given). Nothing left out: neither field, the list as before. With a
filter or `max_violations` the list is as before. It is in `_drc_result`, so a check finished
through `answer_altium_message` is cut the same. Before: offline `test_drc`, 5 new tests, 3
failing ("{'Gap': 40, 'Fat': 30, 'Open': 2} != {'Gap': 3, 'Fat': 3, 'Open': 2}"); live
`test_live_drc`, "{'LiveFat': 16, 'LiveViaGap': 8} != {'LiveFat': 3, 'LiveViaGap': 3} : 12315
characters". After: offline 1111 OK (601, 510); live `LiveDrcTest` 8, `LiveDrcProjectTest` 8 and
`test_live_query_compiler_dialog` 2 OK, the counts read from the board by script. Sizes through
`call_tool`, before and after in characters, on a copy of Altium's WiFi example: 99 violations
of one rule, 42,884 and 2,560; 24 of two rules, 12,298 and 4,292. Description: 3,940 to 3,939
characters. Proof: the scenario test of `build-20261226-185127`.
Decided 2026-12-26 by the run, not the owner: the three are those furthest past the rule's
limit, the worst first (objects that touch before any distance, one Altium gives no numbers for
last, Altium's order between equals), because the values are read for every violation anyway and
the worst say most; all the board's violations are fetched for it (up to 5,000, as with a
filter), the check no slower on 99. And `found_by_rule` is added, because the report counts by
kind and settings, not by the name `rules` takes, and is missing when Altium writes none.
Seen while testing: the violation limit is kept in the board file (30 on the WiFi example, 500
on the others), so the description now says "unless the board sets another"; and a violation
close to its limit is written "(0.3043mm (11.9808mil) < 0.3048mm (12mil))", which
`drc.measurement` does not read, so it has no `actual_mils` and counts as one with no numbers.

Held 2026-12-26: the scenario test of build 0.8.1-20261226-185127 (findings 2026-12-26, points
1 to 5): (i), (a), (c) and (f), and (b) in part; the item stays open for (d), (g) and (h),
what is left of (b) being A166's. Sizes in characters.
(i) Every JSON reply valid and without indentation, a picture reply's text part too; the same
calls on the release before and on this one, equal in content: `get_project_info` 1,069 and
901, `get_board_summary` 1,757 and 1,193; `list_open_documents`, of (h), 5,552 and 4,532.
(a) 44 placements, one designator not on the board: 7,413 (the old form computed) and 116;
the places, rotations and side read back by script, the one locked part named; a part asked
for beyond Altium's coordinate range came back in `not_as_asked`. A designator given twice is
not mentioned: A165.
(b) A two-pin and a six-pin part: 2,544 (computed) and 1,072. A part of 210 pads: 60,709
(computed) and 30,455, nearly all of it the indentation, since two pads of another size keep
three fields on every pin: A166.
(c) 209 violations of five rules: 12,437 unfiltered, 14 listed, `found_by_rule` equal to the
lines of Altium's own report; `rules` lists all 23 of two rules. With `max_violations` alone
nothing says what is left out: A167 (a). Not covered: a check finished through
`answer_altium_message`.
(f) 575 connections of 125 nets with `max_connections` 5: 1,372, ten nets in `by_net`,
`net_count` 125 and the note.

### A108 - `run_altium_script` takes the script's body only, not a file - OPEN 2026-12-01

Sorted out of the entries of 2026-11-25 ("BOM export", point 5, and (second), point 3),
build `0.7.0-20261115-172812`: the same 110- and 120-line bodies sent three times each (dry
run, one sheet, all), about 2.5k tokens each, changed in two or three strings.

Proposed by the entries: a `script_path` with `defines` to substitute. Not decided; a new
argument, by the owner's token rule.

### A117 - No DRC read of every rule that writes nothing into the project folder - OPEN 2026-12-05

Sorted out of the entry of 2026-12-02 ("four boards of one project group read", point 5), build `0.7.0-20261115-172812`.
`run_drc` writes (and deletes) a report in the project folder, so a session under a rule not
to write in the design cannot use it. Workaround: the board's saved violation markers and
connection lines read by iterating `eViolationObject` and `eConnectionObject`. Near A95 and
A96; upstream's `check_objects_drc`, merged in `ad25` and not released, may meet it: R1's to
say.

Not decided.

Checked 2026-12-05 after the update (R1): upstream's `check_objects_drc` is such a read for the
copper rules (width, hole size, clearance, short circuit, hole to hole): on a copy of Altium's
SpiritLevel-SL1 example, a box over the whole board, 300 objects checked (its default limit),
no violation, and the copy's folder, listed with each file's size and time before and after,
unchanged. Not met: the other rules (component clearance, silk, un-routed; the connection
lines are read by `get_unrouted_connections`), the board's saved violation markers, and a
board of more than 300 copper objects in one call without a higher `limit`.

### A118 - No read gives a pad's paste or mask override, nor a placed 3D body's model - OPEN 2026-12-05

Sorted out of the entry of 2026-12-02 ("four boards of one project group read", point 6),
build `0.7.0-20261115-172812`. A pad set to the paste rule at 0 mil, where a solder jumper wants none, was found only by
script; a placed body's `Identifier` read blank by script, so its model name was not found.

Not decided.

Checked 2026-12-05 after the update (R1): not met. Upstream's `query_objects` gives kind,
name, net, layer and bounds only: on a copy of Altium's SpiritLevel-SL1 example a pad came
with no paste or mask value, and a 3D body as `object 12` on "3D Body Top" with no model name.

Met again 2026-12-06 (findings 2026-12-06, "net class directives by blanket", point 4),
build `0.8.0-20261206-133918`: the paste of a solder jumper's pads read by script (`PasteMaskExpansionMode` 1,
the rule).

### A200 - `run_drc` does not find Altium's report when the board's name holds a dot - OPEN 2026-12-31

Findings 2026-12-30 (the hidden desktop), point 5. On a board named `<name> 1.02.PcbDoc`, `run_drc` gave
`success` true, no per-rule counts and `report_note` "Altium wrote no report of this check". Altium had
written it, `.drc` and `.html`, its name cut at that dot (`Design Rule Check - <name> 1.drc`):
`find_report` (`drc.py`) looks for the full stem. The report files stay behind.

Proposed: local, and upstream if it has the same lookup: look for the stem cut at its last dot too, taking
only a file written since the check began. Not decided.

### A201 - On the user's desktop Altium sometimes keeps the foreground for 0.1 to 1.3 s - OPEN 2026-12-31

Measured 2026-12-30 on `ad25` at `491057e`, the foreground read during two spans of 55 s while live tests
sent a script about every 2 s: 15 and 6 times in front for 11 to 23 ms, as A31's guard means it, but also 4
times for 434, 549, 663 and 1298 ms and 3 times for 134, 490 and 580 ms. Cause not known; two guesses:
Altium's UI thread is busy (a compile), or a call begins while Altium is still in front from the call
before, where the guard takes it that the user is working in it and does nothing. An Altium being started is
not guarded at all. A199 avoids it for a server on the hidden desktop; this is what is left for one on the
user's.

### A202 - A closed sheet whose file another program wrote can still be compiled from its old copy - OPEN 2026-12-31

The result is wrong and reported as success. Steps, on a project of several sheets, A the first in its list and
B the next:
1. Open A in Altium, B closed, and call `get_project_components`.
2. Close A, nothing edited.
3. Have another program write B's file, here a copy of B with one part deleted.
4. `get_project_components` still has the part, and so has the next call.

Seen 2026-12-31 at `32addff`, by a probe (two calls, both the old file) and by a live test
(`'S3' not found in [] : the compile has the sheet from before its file was written`), which is not kept. A196
(a) does not change the compile, so it does not cure this; it was not run again on that code. With no sheet open
at step 1, the first call after the write has the new file.

Cause, as seen: `CompileProject` (`other_utils.pas`) loads the first sheet of the list that is closed
(`LoadSchDocumentByPath`, A62), B at step 1 and A at step 4. A sheet loaded so once is read from its file again
only when it is loaded again. A sheet closed with its edits dropped and loaded so before its file's time moved
does the same. Every tool that goes through `CompileProject` is concerned; only `get_project_components` was
tried.

Not tried: the other tools; B opened and closed again in Altium; the project closed and opened again; a file
written by git or by one of the server's own tools.

Meanwhile: a script that compiles the project, calls `SchServer.LoadSchDocumentByPath` for each closed sheet and
compiles twice more had the new file in the compile it read. What the tools give after it was not looked at.

Proposed, local: load, besides the first closed sheet, only the closed sheets whose file's time is not the one of
the last compile, the times kept by the server. Not every closed sheet: that cured this in 6 orders of the steps,
24 calls of 24, but made `get_erc_violations` wrong again (A196 (a)), so any fix is measured on that tool too, on
a project just opened. Not decided.

Found by the run of 2026-12-30 while fixing A196.

### A203 - `preview_eco` lists parts with no footprint to add and net renames that differ only in case, Altium's ECO neither - OPEN 2026-12-31

On a copy of Altium's SpiritLevel-SL1 example, its board as shipped, `preview_eco` lists three parts in
`add_components` (JS1 to JS3, `footprint` empty) and four nets in `rename_nets` whose names differ only in case
(`XOUT` to `Xout`, `YOUT` to `Yout`, `XOUT_ALT` to `Xout_Alt`, `YOUT_ALT` to `Yout_Alt`). Altium's own Engineering
Change Order, read to its end on such a copy (one part of U1 deleted, Import Changes, the dialog closed without
Execute; A197), lists none of the seven. The preview of that board is so never empty, and names changes
an Update PCB does not make.

Steps: a copy of the example, its project opened, `preview_eco`; then Design > Update PCB on the copy, its list
read and closed without Execute.

Cause not read: for the parts, whether Altium leaves them out for their empty footprint or for their component
type; for the nets, whether its comparator compares names without case or a project option does it. Nor whether a
real rename or a real part with no footprint is treated otherwise.

Proposed: local; read the parts' type and the project's options first, then leave out of the two lists what
Altium leaves out, counted apart with the reason, so that nothing is dropped unsaid.

Found by the run of 2026-12-30 while probing A197.

### A204 - `render_sheet` draws ports, colours and lines its own way, and leaves out sheet entries, text frames and notes - OPEN 2026-12-31

Seen against Altium's own captures and print while A193's texts were measured; the counts are on the 84 sheets of
Altium's examples:

- **Not drawn at all**: sheet entries (record 16, 418 on 8 sheets), text frames (28, 62 on 15), notes
  (209, 2 on 2). A block diagram's sheet symbols come out as empty boxes. Measured for them: an entry's name starts
  200 mil in from its side, anchored at its middle, and reads upwards on the top and bottom sides, in TEXTCOLOR; its
  arrow has a port's shapes. A frame's text starts at its left edge, a line each 1.107 em, cut at the frame; a note's
  starts 50 mil in.
- **Ports** (284): a plain box with a black outline and a black name. Altium cuts the ends to points by STYLE and
  IOTYPE and takes the outline from COLOR (black on 30) and the name from TEXTCOLOR (black on 48). A port with a
  harness (109) has a shadow and is filled light blue, whatever its AREACOLOR, on the two sheets looked at.
- **Net labels, power ports, sheet and file names** are drawn in one colour each; Altium takes the record's COLOR. Net
  labels are drawn dark red: wrong on 144 of 3,094. Power ports are drawn black: wrong on 849 of 951. Sheet and file
  names are drawn black: wrong on 98 of 138.
- **Lines**: every outline is one width; Altium draws a rectangle, a port or a sheet symbol whose LINEWIDTH is left
  out one pixel thin (1,032 rectangles of 1,113). The sheet's own colour is not taken either (grey on 51 sheets).
- **Pins with a place and font of their own** for the number (51): the number is drawn at the usual place.

Beside it, in `schematic_check.py`, so `check_schematic` and the texts `sch_edit` places: `text_box` too takes a line
for one em, 0.107 em (9.7 mil at 10 pt) less than Altium's. The box is short by that at the top of a text anchored at
its bottom, by half of it at both ends at the middle, and at the bottom of one anchored at its top, whose descenders
then hang out of the box. `power_port_text_box` has an upright port's name 20 mil further out than Altium, and a power
ground's 10 mil nearer when level. Not changed with A193, as it moves what those tools report.

Proposed: local. First what is not drawn, then the ports and the colours (the description names what is left out since
A193). `text_box` in a step of its own, with `check_schematic`'s results on the examples before and after.

Found by the run of 2026-12-30 while measuring A193.

### A205 - `get_screenshot` returns a black canvas as a success while the display is asleep - OPEN 2026-12-31

Seen 2026-12-31 on the user's desktop with the display asleep: 21 pictures of 21, all of sheets, came back as a
success with Altium's toolbar and tabs drawn but the canvas black, and nothing in the reply said so. With the display
on, the same script gave 21 right of 21. The display was woken there by one pixel of mouse movement and held by
`SetThreadExecutionState`; which of the two woke it was not looked at.

Cause, read in the code, not measured: `blank` is `screenshot_target.is_blank`, true only when the whole picture is
one colour. The toolbar over the canvas is enough to make it false, so there is no warning, and the wait of up to 5 s
for an unpainted view does not start either. Why the canvas alone is black was not looked at.

Proposed: local. Keep the display on during the capture (`SetThreadExecutionState`; whether it also wakes one already
asleep is to be tried), and warn when the canvas, not the whole picture, is all one black.

Found by the run of 2026-12-30 while measuring A193.

## Waiting

### A199 - Altium takes the foreground and the keyboard at every script launch: run it on a desktop that is not on the screen - BUILT 2026-12-31, build 20261231-083626, proof: the scenario test

Findings 2026-12-30 (the hidden desktop), points 1 to 4, and upstream issue #138. The guard (A22, A31) gives
the foreground back after the fact, and keys typed in between go to Altium. Asked for by the owner
2026-12-31, before the run of 2026-12-30 goes on.

Built: `server/hidden_desktop.py` (standard library only). `ALTIUM_MCP_HIDDEN_DESKTOP=1` in the server's
environment makes `start_server.py` start it, and so its Altium, on the desktop `altium-mcp`; off by
default. From a terminal `run`, `start`, `close` and `status`. A server counts only the Altium on its own
desktop (`altium_pids`), and on a hidden one has an exchange folder of its own, its path written into the
merged scripts (`script_bundle.exchange_folder`): in a shared one the resident of the other Altium could
take its request, both having the same tag. No file dialog is opened there, and `get_server_status` gives
`desktop` and `hidden_desktop`.

Probed 2026-12-31: an `X2.EXE` started on another desktop is a second Altium of its own; it does not hand
over to the one that runs, so the user can open Altium meanwhile (tried between two hidden desktops, not
with the user's). A desktop goes with its last handle or process: a starter that let go of it before
Altium was up had Altium end at once. Altium's window is up some 15 s before its projects are loaded, and
calls until then were slow or refused, so `start` waits until its processor time is quiet.

Tests of that part: `tests/test_hidden_desktop.py`, 16 offline, some on a real desktop; live,
`tests/test_live_hidden_desktop.py`, through `start_server.py`: Altium's start, a project and a board
opened, reads by the resident, a message closed; no Altium of that desktop in front in a look every 4 ms, and
nothing written to the user's exchange folder. By `run` there: `via_net`, `project_components` and
`resident` held; `drc`, 14 tests held and then cut off by a time limit, the rest not run. A headless
`claude -p` started by `run` reached that Altium through the server.

`get_screenshot` there, decided 2026-12-31 by the owner: on a hidden desktop alone, it gives the window, a
panel and a dialog by `PrintWindow` (flag 2), and a document's canvas by the render tools. Its reply says the
canvas was drawn from the data, not captured, and what that leaves out: 3D, highlights, the selection, DRC
marks, and on a sheet the edits not saved. No new tool or argument; on the user's desktop nothing changes.
Not taken: showing that desktop for the capture (the screen flickers, the keyboard is lost), and turning
DirectX off (a preference the user's own Altium shares).

Probed 2026-12-31, on a copied example. `PrintWindow` (flags 0 to 3) and `BitBlt` of the window's own DC, on
the frame and on each child window down to `View_Graphical` and `SchView`, give the menus, tabs, toolbars and
panels as they are (flag 2 the most complete), the canvas of a board and of a sheet black each time;
`WM_PRINTCLIENT` gives nothing (`%LOCALAPPDATA%\altium-mcp\checks\probe_hidden_shots.py`). A dialog of
Altium's and a Windows message box come out whole by flag 2, but in the size the window draws itself: on a
monitor of another scale than the system's a bitmap of the window's rectangle holds only a part. The area
shown can be read: `Client.CurrentView.GetViewState` gives a board's `Lx`, `Hx`, `Ly`, `Hy` (1/10000 mil,
absolute), `Is3D` and `BoardFlipped`, and a sheet's `Left`, `Right`, `Top`, `Bottom` (10 mil), in the
proportions of the canvas window. Only the focused document's state is sure: another board's came back empty.

Built: `_hidden_desktop_capture` in `server/main.py`. The main window or the dialog draws itself, cut and
scaled to its rectangle; `focus_document` also returns `view_state`; the canvas is drawn by `render_pcb` (the
layers Altium has displayed, mirrored when the board is flipped) or `render_sheet`, at the area Altium shows.
The reply's `canvas` has the document, the tool, the area, the layers and the note, which also names the
sheet's border and title block, not drawn by `render_sheet`, and that the top layer lies over the bottom one.
`zoom_to`, `open_if_closed` and `view_type` work as before; `hide_hud` is answered with a warning that it did
nothing; a floating panel over the area is said not to be in the picture. A dialog over the area refuses the
capture as before, and so does a modal one elsewhere when a canvas is to be drawn: Altium answers nothing
then.

Decided 2026-12-31 by the run, not the owner:
- the drawn canvas is put into the window's picture at its own place and size, under Altium's toolbar there,
  for `document` too, because one way then serves every target, and `rect` and a region's pixels mean what they
  mean on the user's desktop;
- the layers drawn are the ones displayed, not `render_pcb`'s default, because `set_pcb_layer_visibility` is
  used to choose what a screenshot shows;
- a canvas that cannot be drawn (a library, a second document in a split window) refuses a `document` or
  `view_type` capture and is a warning in `current` and `region`, because an all-black picture given as a
  document would be a false success.

Tests of `get_screenshot` there. Live, `ScreenshotThereTest` in `tests/test_live_hidden_desktop.py`, by `run`,
the pads, wires and view read from Altium by script. Before, 8 of 8 failed: "get_screenshot gave no picture:
... Nothing was captured: this server and its Altium run on a hidden desktop" (two of them on faults of the
test itself, since put right). After, 8 of 8 in one process, 131 s; the pictures were also looked at. Offline:
11 new cases in `test_hidden_desktop`, `test_screenshot_target` and `test_pcb_layers`; the whole set 1313
tests in 66 modules, none failed. `HiddenDesktopTest`, whose line on `get_screenshot` changed, held after it (108
s, that Altium started by the test). The screenshot tests that need the screen, the choice of the window now
being shared code (`_target_window`), held on the user's desktop at the release (12). The tool's description grew by 132 characters. Fixed in the commit that
says so in its title.

Left: the user cannot look at that desktop (`SwitchDesktop`, not built); that Altium stays open until
`close`; a board Altium shows in 3D is drawn flat and said so, tried offline only (a script could not turn 3D
on).

### A139 - After `answer_altium_message` answers a box raised during `run_drc`, the reply is the bridge's raw result, reported as success - BUILT 2026-12-25, proof: a session that meets another box during `run_drc`

Sorted out of the entry of 2026-12-06 (sixth, the scenario test of build
`0.8.0-20261206-133918`), point 4, near A96 and A5. Once A138's box was answered
(`Cancel`), the `run_drc` reply that `answer_altium_message` returned was the bridge's raw
result, not the tool's: the call made with `rules=["Hole Size"]`, it listed 4 solder mask
sliver violations (the filter not applied), with no `ran` and no `report`; the report's
`.drc` and `.html` were left beside the board, and the `.html` open in Altium as a document
(`list_open_documents` kind `PICKATASK`). Reported as success; 4.2k characters. A plain
`run_drc` on another board in the same session deleted its report as A5 and A96 have it.

Proposed: local; the reply of a call resumed by `answer_altium_message` goes through the
tool's own handling (the filter, `ran`, `report`, the report's files removed and its
document closed). Not decided; for the next run.

Decided 2026-12-25 by the owner: a `run_drc` reply that comes after
`answer_altium_message` goes through the tool's own handling, as proposed. Taken into
the run of 2026-12-25, with A138.

Decided 2026-12-25 by the run, not the owner:
- In a reply read after a message, `ran` is true only when Altium wrote a report of the check
  since the call began, because the answer may have cancelled the check after the Run press
  was sent. With no report `ran` and `success` are false, and the error says the check is not
  known to have run (the report may be turned off in the dialog).
- A query compiler's box the caller answered itself gives A138's `scope_warning` too, and
  the repour message answered Run DRC its `repour_note`, so the result does not depend on who
  pressed.

Cause: `answer_altium_message` gave back what the bridge had written; the tool's handling
ran only in the call that had ended. Fix: that handling is `_drc_result` (`main.py`), and
`execute_command` takes a `finish` kept with the waiting command (`_waiting`), which makes the
tool's result of a late reply, where the button is pressed and where the listing finds the
reply in, once the locks are released. Other tools give no `finish`: their late reply is the
bridge's, as before.

Limit: the dialog driver still ends with the first call. A message met before the Design
Rule Checker dialog comes, once answered, leaves that dialog up for someone to press Run;
the reply is then read by `answer_altium_message` with no button.

Test before, two in `LiveDrcRepourTest` (`tests/test_live_drc.py`), AD25, the repour message
hidden from the driver so that it is left open: answered Run DRC, "None is not True" for
`ran`, 3 violations of another rule listed; answered Cancel, "None is not False", the reply
`success` true with no violation, as a clean board. After: the class 4/4 and `LiveDrcTest` 5/5,
the folder as before and no report open in Altium. Offline 1072/1072. Not run after the
change (the host was under 450 MB free): `LiveDrcProjectTest`, and `AnswerTest` in
`test_live_windows`. Fixed in `fc963cc`,
released in `build-20261226-004526`.

Checked 2026-12-26 by the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26,
point 3): not covered. No other box could be raised during `run_drc` from the caller's side
(tried: 22 rule scopes that do not compile, read-only report files, a pour's `Poured` set
false by script, a new track and via over a pour), so no late reply was read there. What
shows the fix in Altium is its own live tests alone: `LiveDrcRepourTest`, Altium's own
repour message hidden from the dialog driver, 4/4 at the build's commit.

Decided 2026-12-26 by the run, not the owner: the proof is now a session that meets another
box during `run_drc`, because the scenario test cannot raise one.

### A196 - A sheet closed without saving is still compiled with its dropped edits, and `reload_document` can keep them - BUILT 2026-12-31, build 20261231-083626, proof: the scenario test

Sorted out of the entry of 2026-12-28 (second, the scenario test of build `0.8.1-20261228-051320`), points 3
and 4. Both results are wrong and reported as success. The class: Altium keeps a closed sheet of an open
project in memory, edits and all, and the next compile or open uses that copy, not the file.

- (a) The compile. A part deleted on a sheet of an open project (`edit_schematic`, not saved), the project
  compiled, the sheet closed by script (`SetModified(False)`, `CloseDocument`): `get_project_components`,
  `compare_netlist` and `get_erc_violations` after it still lacked the part, which the file has, with
  `unsaved_in_altium` empty. One plain `DM_Compile` before the close is enough; without a compile before it the
  edit goes.
- (b) The reload. That sheet opened again has the edits and is not marked modified.
  `reload_document(discard_changes=true)`, twice, answered `success` with the file's size and unchanged time, and
  the part was still gone. A save there would write the loss to the file.

This release did not bring it: a plain `DM_Compile` before the close is enough. (b) is A88's fault (closed) in
another form: its fix moves the file's time only when there were changes to drop, and it was proved on sheets
marked modified. A88 stays closed.

Meanwhile, for a session, for the cases left out below: move the file's time while the sheet is closed (its
content untouched), and the next compile reads the file; or open the sheet and call
`reload_document(discard_changes=true)`. An empty `unsaved_in_altium` does not show that the compile read the
files.

Cause, read in the code as it was:
- (b) `ExecuteReloadDocument` (`Altium_API.pas`) sets `dropped_changes` from the document's modified mark alone,
  and `reload_document` (`main.py`) moves the time (`os.utime`) only when that is true. With the mark off the
  sheet is closed and opened with nothing moved, so Altium opens its own copy.
- (a) `CompileProject` (`other_utils.pas`) announces the open sheets again and loads the first sheet that is not
  open (`LoadSchDocumentByPath`), to make the compile take in an option (A62). It does nothing about the other
  closed sheets, and whether the one here was the one loaded was not seen. `AddProjectSheetStatus` lists a sheet
  in `unsaved_in_altium` only when it is open and marked modified, so a closed one never is.
- Three texts say otherwise or lead here. `get_erc_violations`' description: a sheet is read from disk unless
  it is open with unsaved changes, and to close it unsaved makes the file count. The comment above
  `RefreshOpenSheets`: a sheet not open is compiled from its file. `run_altium_script`'s description: to close a
  document, save it or set `D.Modified := False` first, then `Client.CloseDocument(D)`; it does not say that a
  sheet of an open project keeps its edits in memory after that.

Not tried: a close by hand with "don't save"; a board or a library closed the same way.

Found by the run of 2026-12-28's last check.

Decided 2026-12-30 by the owner: for (a), tried first that every compile loads the project's closed sheets
from their files; if that does not hold, the file's time moved after a script run that closed a sheet
unsaved. Taken into the run of 2026-12-30, with (b) and the texts as proposed.

(a) fixed 2026-12-31, in `92fefb3`.
- Cause, seen in Altium: a closed sheet of an open project stays in memory with its dropped edits, with or
  without a compile before the close, and `LoadSchDocumentByPath` gives that copy too, not the file. Closing the
  project and opening it again in the same folder kept the copy. The file is read again once its time has moved.
- Fix: `run_altium_script`, at the end of a run, moves the time (`os.utime`, the content untouched) of the file
  of each snapshotted `.SchDoc` that was open before the run and closed after it, the file unchanged by it. If
  the time cannot be moved, "warnings" says so. The compile is as it was, only its comment put right.
- Tried first and dropped: every compile loading the closed sheet, or every closed sheet, does not help while the
  time is as it was. With the time moved as well it does, but the violations go wrong again, as A62 had them:
  called after three other compile tools on a project just opened, `get_erc_violations` was wrong in 2 of 4
  tries (0 where there are 2, and once a reply with no total), where the compile as it is gave the 2 in 111 of
  111. It is slower too: on the example with 46 sheets, all closed, `get_project_components` took 7.1 s in place
  of 5.5 s (medians of 6 calls). `DM_UpdateDateModified`, `DM_LoadDocument`, `DM_ScrapCompile` and
  `DM_SmartLoad` do not help either.
- Test before: live, `test_live_compile_closed_sheet`, each of the four compile tools the first call after the
  close: `Lists differ: ['C1'] != [] : parts in the file, missing from the compile`; two sheets closed in one
  script: `111 != 117`. After: its 3 tests pass (the project's first sheet, two others, two at once, one
  not marked modified, a sheet still open keeping its edit, the open documents and their marks as they were). 24
  repeats over three sheets and the four tools: each whole reply as before any edit. Also `compile_refresh` 7,
  `compile_option` 4, `project_components` 1, `erc` 3, `snapshot_paths` 1 and `script_message` 17 live tests,
  and offline 1314 tests in 66 modules, one of them new.
- Left out, the dropped edit then still compiled: a sheet closed before the run that the script itself opens,
  edits and closes (seen); a sheet closed by a run that took no snapshot of it, as when the script names no path
  (seen); a run that ends without logging the documents' state, as when an error box stops it (read in the
  code); a close by hand, which the server is not told of (not tried). Moving the file's time by hand put the two
  seen right.
- Decided 2026-12-31 by the run, not the owner: a sheet open and not marked modified before the run counts too,
  because an edit does not always set the mark and the run itself may make it; the cost is a moved time on a
  close that dropped nothing. A sheet closed before the run does not, because every script that opens a sheet
  only to read it would then move its file's time.

(b) fixed in the commit that moves it here, 2026-12-31, with the texts.
- Fix: `reload_document(discard_changes=true)` moves the file's time between the close and the open every time,
  whatever the modified mark says. If the time cannot be moved (a read-only file), the reply is a failure that
  says Altium may have opened its own copy, now also when nothing was marked. `dropped_changes`, which only the
  server read and which said no for such a sheet, is gone from the script's answer.
- Test before: live, `test_live_reload_document`, a sheet edited, closed by a run with no snapshot of it, opened
  again with the edit and unmarked, then reloaded: `'R13=A88TEST' != 'R13=120R' : the discarded edit is still
  there`. After: the class whole, 8 tests; `test_live_compile_closed_sheet` 3 and `test_live_erc` 3; offline
  1314 tests in 66 modules.
- The texts: `get_erc_violations` says to save the sheet or call `reload_document(discard_changes=true)` for the
  file to count (90 characters more), `run_altium_script` that Altium keeps a closed sheet of an open project
  and when its file is read again (182 more), and the comment above `RefreshOpenSheets` that a closed sheet may
  be compiled from the copy.
- Left out: `reload_document` without `discard_changes` on such a sheet answers success, the edits still there
  (seen), as nothing marks them.
- The other places that close a document (`Altium_API.pas`, `other_utils.pas`), read for the same fault: none.
  They close a document the call opened or made itself, or one not marked modified. `rollback_altium_script`,
  which closes with changes dropped, was tried on a sheet the run had left unsaved and on one it had saved:
  the file's content both times.

### A194 - `query_objects` may leave a board's modified mark wrong, as it reads `Doc.Modified` in a condition - BUILT 2026-12-31, build 20261231-083626, proof: the scenario test

Left by the run of 2026-12-28, read in the code, not tried in Altium: `QueryModifiedFlag` and
`QueryPutModifiedFlag` (`pcb_utils.pas`) read `Doc.Modified` in a condition, which reads False in a script
whatever the flag is (A62), while `BoolToStr(Doc.Modified, True) = 'True'` (`DocumentModified`,
`other_utils.pas`) reads it right. So the flag kept before a query would always be `False`, and
`query_objects` may leave a board marked modified though nothing in it changed. The two also serve
`CountRuleScopes`, `QueryRestore` and `GeoRoute` (a route taken off).

Proposed by the run: local; both read through `DocumentModified`, a live test first, on a board that was
modified before the call and on one that was not.

Decided 2026-12-30 by the owner: taken into the run of 2026-12-30, as proposed.

Cause, seen in Altium 2026-12-31: it went the other way than read above. On a modified document
`Doc.Modified` in a condition read False, but `Doc.Modified <> False` read True. So the flag kept was always
`'False'`, and putting it back cleared it: `query_objects`, a rule's scope count and a route taken off left
a board that had unsaved changes marked unmodified. A board not modified before the call stayed so.
`which_rule` goes through the same two (not tested on its own).

- Fix: `QueryModifiedFlag` and `QueryPutModifiedFlag` both read through `DocumentModified`. With the first
  alone, a board the query marked would stay marked; with the second alone, the mark would still be cleared.
- Test before: live, `test_live_query_modified_flag` (a copy of the WiFi example; the flag set and read by
  the test's scripts), all three of its tests, on the board modified before the call: `False != True : the
  mark after the call`. The unmodified case passed.
- After: that class whole, 3 tests; `test_live_create_pcb_rule` 11, `test_live_disabled_rules` 8,
  `test_live_region_kind` 4, `LiveRouteTakenOffTest` of `test_live_route_layers` 5; offline 1314 tests in
  66 modules.
- No other place in `pcb_utils.pas`, nor in the other units, reads `Modified` directly.

Fixed in the commit that moves it here.

### A198 - Recipe A52 does not say what the ERC gives after the sheet symbol left behind is deleted - BUILT 2026-12-31, build 20261231-083626, proof: the scenario test

Sorted out of the entry of 2026-12-28 (second, the scenario test of build `0.8.1-20261228-051320`), point 9.
Small, text only, in `docs/recipes.md`. The A52 section says to delete the sheet symbol that a sheet taken out
leaves on the sheet above, to save that sheet and to compile again; it does not claim that this was run, and
A192 (closed) says it was not. It now was: with the symbol deleted (by script) and the sheet saved, "Missing
child sheet for sheet symbol" and the errors of its entries are gone. What the section leaves out: sheet entries
of other symbols that were wired to the deleted one then give "Unconnected Sheet Entry" warnings.

Proposed: local; one sentence in that section, that the errors go and that those warnings come, which are about
the other symbols' entries.

Found by the run of 2026-12-28's last check.

Decided 2026-12-30 by the owner: taken into the run of 2026-12-30, as proposed.

Built 2026-12-31, text only, no script changed. Recipe A52's paragraph on the sheet symbol left behind
(`docs/recipes.md`) gains one sentence: "With the symbol deleted and that sheet saved, those errors go, and
sheet entries of other symbols that were wired to it then give "Unconnected Sheet Entry" warnings."
`test_recipes` passed, 14 tests. Proof: the scenario test reading it.

Fixed in the commit that moves it here.

### A197 - `preview_eco` lists a component both to remove and to add when one of its parts was deleted - BUILT 2026-12-31, build 20261231-083626, proof: the scenario test

Sorted out of the entry of 2026-12-28 (second, the scenario test of build `0.8.1-20261228-051320`), point 6.
Minor. Of a multi-part component, the part was deleted whose unique id the board's component carries, its other
two parts still placed. The component is then in `remove_components`, with the reason "not in the schematic",
and in `add_components` as well, and the changes of its pins are not listed. The match by unique id is as
documented; the reason is not true, and nothing ties the two entries together.

Cause, read in `eco_preview.py` (`compare`): a board component is matched only by the unique id it carries, and
the rule that a multi-part component's other parts are no addition holds only for a designator one of whose
parts matched. With that one part gone none does, so the parts left are added, once, under their designator;
the board's component, its id not among the schematic's, goes to `remove_components`, where the reason is one
fixed text for every entry; and the pins are compared only for matched components.

Not checked: what Altium's own Update PCB does then, so whether remove and add is what it would list. That
comes first: it decides whether the match or only the text is wrong.

Proposed: local; after that check, either the two entries tied together by the designator and the reason made
true (the part with this unique id is gone, other parts of the component are still placed), or, if Altium keeps
the component, the match made by its other parts too and its pins compared.

Found by the run of 2026-12-28's last check.

Decided 2026-12-30 by the owner: Altium's own list is read once in its ECO dialog, on a copy, closed without
Execute, and decides between the two; if it cannot be read, the entries are tied together and the reason
made true. Taken into the run of 2026-12-30.

Altium's own list, read once 2026-12-31 (AD25, on the hidden desktop, a copy of the SpiritLevel-SL1 example: U1,
one component of three parts; the board's U1 carries part 3's unique id; part 3 deleted, the sheet saved). Import
Changes was run on the copy's board (`WorkspaceManager:Compare`, `ObjectKind=Project`, `Action=UpdateMe`). A box
"Component Links" came first: "Failed to match 1 of 114 Components using Unique identifiers. Do you want to try
and match the remaining components using their designators?", with Automatically Create Component Links, Manual
Component Links and Cancel. Automatically was pressed; an Information box, "Component Links Modified in [...]",
"114 Links Modified", was answered OK (read back, only U1's id had changed, to the one the compile now gives).
The Engineering Change Order dialog then listed "Remove Pins From Nets(52)", all of them U1's (part 3 has 52
pins), and "Add Rules(4)" (Supply Nets). No component to remove or to add: **Altium keeps the component.** Closed
by Close; Validate, Execute and Report were not pressed, the copy closed unsaved.

Cause: a multi-part component is compiled as one, under the unique id of one of its parts. With that part
deleted the compile gives it another part's id, so the id the board carries is in no component of the schematic,
and `compare` matched by the id alone.

Fixed, in `eco_preview.py` (`_relinked`): a component no id matches is matched by its designator when footprint
and comment agree too, and its pins are compared, the deleted part's leaving their nets. It is listed in
`relink_components` (its designators, counted in the summary), and `relink_note` says once that Update PCB asks
first and that the preview takes the answer as yes. A thin match is refused: another footprint or comment, a
designator that two unmatched components of the board share, or two in the schematic that differ, or one whose
component is matched by id. The component is then in both lists as before, each entry naming the other list and
the reason true (its unique id is not in the schematic, the one of that designator there has another). An
alternate's footprint and comment count as its original's; a part not annotated ("?") is never matched so. The
sheet a part is on does not matter. `preview_eco`'s description names the key (112 characters more), `README.md`
too.

Decided 2026-12-31 by the run, not the owner: the match asks for footprint and comment besides the designator,
though Altium's box speaks of designators alone, because a designator alone can be another component's, and both
lists with a true reason mislead less than a wrong match.
Decided 2026-12-31 by the run, not the owner: the rule holds for a component of one part too (deleted and placed
anew under its designator), because Altium's box speaks of components, not of parts, and what
the server reads of the compile does not say which components have several.

Not seen in Altium: what it lists for a component of one part placed anew, when footprint or comment differ, and
when the box is answered otherwise.

Tests: offline, `test_eco_preview`, such a component, before: "AssertionError: Lists differ: ['R5', 'U1'] !=
['R5']" (`add_components`); after, 32 OK, with the thin cases and a designator whose component is matched by id;
all offline 1318 in 66 modules, 0 failed. Live, `test_live_eco_preview` (new, the example's copy, the pins read
from the sheet's file), before: "AssertionError: Lists differ", U1 the additional element in `add_components`;
after, 1 OK, the 52 pins of part 3 and no component added or removed. `test_live_compile_closed_sheet` 3 OK and
`test_live_compile_option` 4 OK, both of which call `preview_eco`.

Fixed in the commit that moves it here.

### A193 - `render_sheet` draws texts lower than Altium, without bold, and no harnesses - BUILT 2026-12-31, build 20261231-083626, proof: the scenario test

Left by the run of 2026-12-28, seen in A144's step (`closed_items.md`, A144, *Seen beside it*), not met by
a session: a text anchored at its bottom (net labels, parameters) is drawn 10 mil lower than Altium does,
and one anchored at its middle 5 mil, as `render_sheet` takes a line's height for one em; bold is left
out; harness connectors and signal harnesses are not drawn.

Proposed by the run: local; the texts' height and bold put right against Altium's capture, the harnesses
drawn or named in the description as left out.

Decided 2026-12-30 by the owner: the texts' height and bold put right, and the harnesses drawn. Taken
into the run of 2026-12-30.

**The texts**, fixed 2026-12-31 in 97c5e28. Cause: `text()` in `render.py` took a line for one em, with the letters
at its top; Altium's line is the font's ascent and descent (1.107 em in Times New Roman, 1.117 in Arial, 1.133 in
Courier New), and the letters stand on the descent. The font's bold and italic were not read from the sheet's
header, Courier New was drawn as Arial, a text at 180 was drawn upright, a pin's number 5 mil off its pin and
centred on it, and a port's name 20 mil in from its left end whatever its alignment, level on an upright port too.

Fix, local: `text()` puts the letters where Altium does at every anchor and turn, in the font's own face; a text
centred or set to the right counts up to where its ink ends. A pin's number stands on the pin, starting 80 mil off
the body (on a pin to the left or down it ends there). A port's name is in the middle, or 100 mil off the end
ALIGNMENT names, off the left or the lower end on an autosized port, and reads upwards on an upright port. An upright
power port's name starts at the symbol's end, no longer 20 mil past it, and the power ground's is 10 mil further out.
The correction the parameter sets had for their own two texts is gone: `text()` does it now. No tool, argument or
description changed.

Measured on sheets made for it, against Altium's own print of them (PDF, the rules read from it) and captures of
Altium's screen: how far the middle of a text's ink is from Altium's, across the text, in mils, before and now
(minus is too low):

| Text | Before | Now |
|---|---|---|
| net label, anchored at the bottom | -8.2 | +0.7 |
| net label, anchored at the middle | -4.3 | +0.7 |
| net label at 180, label at 180 | +23.0, +19.3 | 0.0, -1.1 |
| label anchored at the bottom, 8 to 20 pt | -6.7 to -15.8 | -0.7 to +1.6 |
| parameter, designator, comment | -8.3, -13.6, -11.1 | 0.0, 0.0, 0.0 |
| sheet name, file name | -13.3, -11.9 | +0.1, -1.5 |
| pin name, pin number | -3.5, -5.9 | +1.5, +1.0 |
| port name, level | -5.5 | 0.0 |
| power port name, level, upright | -6.2, -20.2 to +7.3 | +0.1, -1.4 to +1.2 |

A pixel of those captures is 1.1 to 1.5 mil. Bold labels had 0.65 of Altium's ink, now 0.98. An upright port's name,
drawn level before, is 3.3 mil to the left of Altium's on the screen, and in its place in the print. The 84 sheets of
Altium's examples are drawn without an error, 49 s for all (47 before).

Decided 2026-12-31 by the run, not the owner: the pin numbers' place along the pin, the port names' alignment and the
ink's end are in this commit, because they are the same few lines and the comparison showed them wrong.

Not seen: a pin number on a pin that is not 200 mil long, or of more than two digits. Left as it is: the renderer's
library kerns and Altium does not, about 3 mil on "11".

Tests: five in `test_render` (the anchor at 9 justifications, 4 turns, 3 fonts and 2 sizes; 180; the ink's end; the 12
faces; pin numbers, port and power port names), all five failing on the old code. `test_live_render_directives`
compares with a capture and needs the screen: 4 of 4 on the user's desktop at the release. `ScreenshotThereTest`, whose
canvas `render_sheet` draws: 8 of 8. Offline 1323 tests, none failed.

**The harnesses**, fixed 2026-12-31 in the commit that moves this here. Cause: they are in the file's second stream,
from which `render_sheet` took only the blankets.

Now drawn, local, from the records (a colour or a width left out is black, or 0): a connector's fill, half
see-through, and its bracket, with the tip on the side HARNESSCONNECTORSIDE names and its arcs half the shorter part
beside the tip, at most 100 mil; its entries, a dot on their side and the name 50 mil in, upwards on the top and the
bottom; its type where the file has it, not when hidden; a signal harness, a band 20, 30, 50 or 70 mil wide by
LINEWIDTH in a lighter colour, with a line and slanted ticks in its own, all half see-through. They come in the
sheet's order (INDEXINSHEET counts through both streams), so a harness lies over an older wire and under a newer
one. No argument changed; the description and `README.md` name the harnesses, and what is left out (119 and 102
characters more).

Measured on three sheets of harnesses made for it, in Altium's own print, and on eight captures of its screen (four
of those sheets, four areas of Altium's examples). Where the two differ the screen counts: the fill is 0.49 opaque
there, 0.32 in the print. How far ours is from the captures, in mils (a pixel is 1.2 to 1.5):

| Part | Measured | Worst | Mean |
|---|---|---|---|
| bracket, the edges of its box | 6 | 3.0 | 1.8 |
| entry's dot | 33 | 3.4 | 1.2 |
| entry's name | 29 | 4.9 | 2.0 |
| type | 6 | 7.8 | 4.2 |
| signal harness, its line and ticks | 12 | 1.4 | 1.3 |

The names 3.5 to 4.9 off are the upright ones: like an upright port's, they are in their place in the print and a
little to the left on the screen. The types are off because of kerning ("Ty"), as said above for "11". Across the
harnesses of the examples it is 3.5 mil at most, but for two that cross a wire or a sheet symbol, where the measure
takes that in (seen on the overlay to agree). The eight overlays were looked at.

Seen in the print only, not on the screen: a connector whose tip is off the middle at the top or bottom, one with
LINEWIDTH 0, arcs under 50 mil, how the ticks run on a harness drawn to the left or upwards, and the lighter colour
of most colours (90 more in each of red, green and blue up to a mean of 90, 30 more from 100; between the two not
seen, taken at 95). Not seen at all: an entry whose TEXTSTYLE is not Full, drawn as if it were.

Tests: seven in `test_render` (the four sides; radius, width and default colour of a bracket; entries; the type,
turned and hidden; a signal harness by width and colour; its ticks in eight directions; order and bounds), all seven
failing before ("nothing is drawn"). Offline 1330 tests, none failed; the 84 sheets of Altium's examples drawn without
an error, 55 s (51 before). Live, `LiveRenderHarnessTest` in `test_live_render_directives`: an example's harness area
against Altium's capture of it. It needs the screen, and held on the user's desktop at the release. Its comparison passes on
the capture stored from the user's desktop, and fails there on the old code; its steps in Altium ran on the hidden
desktop.
