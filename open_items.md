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

**Open: A11, A15, A31 to A34, A44, A47, A52, A54, A59 to A65, A67, A69, A72, A73, A81 to A83, A85, A87, A95, A98, A100 to A111, A117, A118, A134, A140, A141, A143 to A146, A159, A164.**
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

A run is planned, of 2026-12-26: twenty points in two groups, its section below, phase 2 not
started. Closed at its plan: A51 and A76 as usage, A130 decided against; A11 parked.

The run of 2026-12-25 is done (2026-12-26): seven items and the four its scenario test found, two
releases; its section, its report the last step's lines, moved to `closed_items.md`. What it left:
A151 and A152 for the upstream PR, A139 for a session that meets another box during `run_drc`,
A158 and part (i) of A105 for the owner.

The run of 2026-12-01 is done (2026-12-06): the update to upstream 0.8.0 and eight groups, eleven releases; its section, every step ticked and its report the last step's lines, moved to `closed_items.md`. What it left is filed: A136 and A137, since held and closed, A138 and A139 for the next run, A121, A122, A125, A130, A133, A134 and A140 for the owner, and the parts of A32, A63, A64, A67, A73 and A100 still open.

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
A script that opens a project does so with `GetWorkspace.DM_OpenProject(<path>, True)`
before its board: `Client.OpenDocument('PrjPcb', <path>)` put the board under Free
Documents. The DRC report is open under a `file:///` name, and
`Client.GetDocumentByPath` on its path returns nil (findings 2026-11-14, second entry, 5).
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

Blocked 2026-12-26 18:17, inside "Group 2: tests and release": Altium's X2 is at 2.7 GB, over
the 2.5 GB at which it is restarted (*How it runs*), and it does not fall by itself. The restart
is barred, as at the stop of 14:00: one of the owner's projects is still marked modified
(*Lessons*, `new_board()`), which the opening answer excepts. The owner closes that project
without saving, or saves it with the two test boards taken off its list. Every item step is
committed, none pushed since `806d438`. To go on:

1. `modflag.py` lists nothing (from `server/`, in the venv; in
   `%LOCALAPPDATA%\altium-mcp\checks`), then `restart_altium.ps1 -Tag r1226-3` there. The two
   documents with no path still open, a `PCB3` and a `Schlib1`, are the tests' own.
2. The live classes left, one leg per call by `live_leg.ps1 -Name <log> -Tests <classes>` there
   (it reads the memory before, refuses past the limits, and lists the modified documents
   after): `test_live_drc` (`LiveDrcTest` in two calls, one for each other class),
   `test_live_unrouted`, `test_live_set_layer_stackup`, `test_live_replace_component`,
   `test_live_region_kind`, `test_live_replace_wires`, `test_live_layer_stackup`.
3. The release; then the check. Offline need not run again unless the code changes.

Done in this step: offline 1,129/1,129; the listing 230,889 characters (231,177 after group 1);
live, `test_live_new_board` 1/1 after its setUp was repaired (be9ec8d; 92k tokens, 3 min, 19
calls, Sonnet), failing on the old helper, so the tests that call `new_board()` may run;
`LiveDrcTest.test_a_stopped_check_names_the_rules_without_a_line` 1/1, `test_live_layout` 3/3,
`test_live_outjob_writer` 1/1 (it took X2 from 2,472 to 2,727 MB).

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
- [ ] Group 2: tests and release (build: ), started 2026-12-26 18:12
- [ ] Group 2: check (session id: ), its outcome sorted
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

### A72 - `check_schematic` misses overlaps a screenshot shows - OPEN 2026-11-22

2026-11-19 (thirteenth), point 1: a sheet reported clean while a placed symbol's own pin
names crossed (a top pin's vertical name over the left pins' names, three bottom pins' names
over the right side's). (fifteenth), point 1: two power ports overlapping (a ground port 300
mil above a rail port at the same x, twice); `text_overlap` takes a port's text against
wires, pins, parts and other text, but not a port's graphic against another's text.

Proposed: local; a `pin_name_overlap` issue (each shown pin name's box against the part's
others, the library symbol named as the fix), and each power port's box (symbol and shown
name) against the other ports and part bodies. Not decided.

### A82 - `check_schematic` does not report a part that lacks its body lock flag - OPEN 2026-11-23

From Run 2026-11-22, the part of A71 its plan left out (`closed_items.md`, A71): a placed
part whose children lack the flag that locks its body (`IsNotAccesible=T` in the saved file)
passes `check_schematic` unreported. A71's toggle fixed the tools' own placements, not
sheets drawn before it or by other means. The flag is not readable from DelphiScript
("Undeclared identifier: IsNotAccesible"), only from the saved file.

Proposed: local; `check_schematic` reads the saved sheet and reports such a part, A71's
toggle named as the fix. Not decided.

### A81 - The memory guard refuses a read of the unsaved flags, so a restart cannot be checked first - OPEN 2026-11-23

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

### A106 - While Altium starts, calls answer "not responding" and `get_server_status` cannot tell - OPEN 2026-12-01

Sorted out of the entries of 2026-11-25, point 5, and 2026-11-25 (eleventh), point 1, build
`0.7.0-20261115-172812`. Altium started from `X2.EXE` stays "not responding" for 40 s to two
minutes while it loads its projects; `run_altium_script` and `get_layout` answer "Not run:
Altium is not responding. A script or a long command is still running in it ...". Meanwhile
`get_server_status` says `"server": "Running"`, `altium_found` true, `last_call` "alive", so
a session cannot tell whether Altium would answer. Waiting for the process to respond with
its main window titled was enough.

Proposed by the entries: the message names a start-up as one cause, and `get_server_status`
gives a `responding` field from a probe. Not decided.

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
point 1; the wait after it is A32 (e), the board left unsaveable A88).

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

### A32 - `run_altium_script` answers Altium's messages its own way - OPEN 2026-11-14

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

### A31 - A22's guard misses a call that starts with no window in front - OPEN 2026-11-14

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

### A33 - An OK-only message open before a bridge call is neither pressed nor named - OPEN 2026-11-14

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

### A85 - Small points of `build_schematic` seen by A45 and A46 - OPEN 2026-11-23

From Run 2026-11-22, what A46 and A45 (`closed_items.md`) list as seen and left, by reading
the code, not tested: (a) a build with a missing part comes back as the error text, with no
pin map, and a failed build's warnings are inside that text; (b) `pin_map.txt` in the
exchange folder is read after the bridge's lock is released, so two sessions building at
once could read each other's map; (c) the same part given twice under one designator is
placed twice, unreported; (d) text placement by `param_placement.txt` measures the body
over all of a symbol's parts, not the part placed.

Proposed: local; each confirmed by a test first. Not decided.

### A44 - A live test leaves a temporary `Parts.SchLib` open in Altium - OPEN 2026-11-15

After the release's
live tests a `Parts.SchLib` from a live test's temporary folder was still in Free Documents.
Local: find the test (those that build a `.SchLib`) and close the library in its tear-down,
so a scenario test starts from a clean Altium. (2026-11-15, third entry, 8.) For the next
run.
Met again 2026-11-23 (findings 2026-11-23, point 7), build `0.7.0-20261123-001227`, in
kind: at the start of its scenario test the project in focus, not a test project, held three
`PCBn.PcbDoc` with no path, unsaved: a live test made boards while that project had focus.
A live test leaves boards behind as well as a library.

### A87 - Offline tests that reach the real server's folders and Altium's windows - OPEN 2026-11-23

From Run 2026-11-22, its recipes step (`closed_items.md`, A55): `test_build_info`'s
`ServerStatusTest` calls the real `get_server_status`, so an offline run looks for Altium's
windows and may write and prune the resident's folder; `test_symbol_footprint` made and
removed a temporary file in the real exchange folder, and the server's log grew. The step
then ran the list with a scratch exchange and data folder. Nine tests of the offline list
(`InUseTest` 2, `ExchangeLockTest` 2, `test_dblib`'s database tests 4, `ServerStatusTest`
1) start or stop processes or look for Altium's windows.

Proposed: local; the offline tests given a scratch exchange and data folder by default, and
those that touch processes or windows marked apart. Not decided.

### A98 - No read gives a placed part's box against its origin - OPEN 2026-12-01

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

### A101 - No tool places or moves a free pad - OPEN 2026-12-01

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

### A111 - `place_components` refuses `designator_text` with `visible` alone, and takes its list only inline - OPEN 2026-12-01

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

### A61 - `edit_schematic` leaves Altium's focus or selection changed - OPEN 2026-11-22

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

### A62 - No tool changes a project option - OPEN 2026-11-22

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

### A47 - No tool sets a sheet's size, title block or document parameters - OPEN 2026-11-22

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

### A52 - No tool takes a sheet out of a project, so a sheet cannot be built again in place - OPEN 2026-11-22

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

### A54 - No tool returns the compiled netlist - OPEN 2026-11-22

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

### A107 - No read gives a placed part's parameters, description or symbol - OPEN 2026-12-01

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
After: it passes; offline 1,129 OK. Proof: the scenario test of group 2's build.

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
scenario test of group 2's build.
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
`get_unrouted_connections` 1,796 to 1,793. Proof: the scenario test of group 2's build.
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
characters. Proof: the scenario test of group 2's build.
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

### A83 - `get_project_components` returns too much - OPEN 2026-11-23

From Run 2026-11-22, A57's line of 2026-11-22 (`closed_items.md`, A57; findings 2026-11-22,
point 1): `get_project_components` gave 63k characters of results in one session (7
calls). A57's fix took the library reads only; the run left this one out.

Proposed: local; a smaller result by default, by the owner's token rule (the intro). Not
decided.

### A108 - `run_altium_script` takes the script's body only, not a file - OPEN 2026-12-01

Sorted out of the entries of 2026-11-25 ("BOM export", point 5, and (second), point 3),
build `0.7.0-20261115-172812`: the same 110- and 120-line bodies sent three times each (dry
run, one sheet, all), about 2.5k tokens each, changed in two or three strings.

Proposed by the entries: a `script_path` with `defines` to substitute. Not decided; a new
argument, by the owner's token rule.

### A73 - The tool listing weighs about 41k tokens - OPEN 2026-11-22

The tools' names, descriptions and schemas, as `main.mcp.list_tools()` gives them, were 80 tools and 164,529 characters at `f120b3f` (about 41k tokens). Whether Claude Code sends it in every turn or defers it to tool search was not measured. Written 2026-11-22 by the owner's choice (the opening answer of `## Run 2026-11-22`), for a later run, not that one: measure what a session is sent, then trim the descriptions (examples and repeated advice first) where it is sent.

Decided 2026-12-01 by the owner (the opening answer of the run of 2026-12-01): the measure taken into that run after the update (what a session is sent, deferred or whole); the trim stays for a later run.

Measured 2026-12-05 (Run 2026-12-01), release `0.8.0-20261205-114339` (100 tools, 211,618 characters of names, descriptions and schemas, about 53k tokens if sent whole): `claude -p "Balas: ok" --output-format json`, no tool called, once as registered and once with `--strict-mcp-config` and an empty `--mcp-config`, one turn each. Registered: input 2 + cache creation 20,302 + cache read 14,930 = 35,234 tokens. No server: 2 + 9,189 + 22,050 = 31,241 tokens. Difference 3,993 tokens, the cache split differing with what was cached, so the sums are what compares. **Deferred, not sent whole**: 3,993 tokens is the 100 tool names, not 53k. A session that ran the scenario test of the release (transcript read, not printed): its first request was 2 + 20,746 + 14,805 = 35,553 tokens, the same size as the bare prompt above; it called `ToolSearch` once (23 assistant messages in all), one `select:` query naming 10 `mcp__altium-mcp__` tools, the reply holding 10 `tool_reference` blocks, then called the tools. So what a session pays is about 4k tokens a turn for the names, plus the descriptions and schemas of the tools it loads, in the turn it loads them (about 2k tokens each on average, 53k / 100 by characters; a load of ten is about 5k). For the trim, a later run's: shortening descriptions does not lower the 4k a turn (names only) and lowers only the load of a tool a session uses, so it is worth less than A73 assumed; a session that loads many tools (a design session) pays most. Not measured: the characters per tool, to find the largest descriptions before cutting. Item stays Open.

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

### A134 - Live tests leave their `*_live_*` folders in %TEMP% - OPEN 2026-12-06

Sorted out of the entry of 2026-12-06 (third, the scenario test of build
`0.8.0-20261206-083001`), point 10, a lesson for the fork's sessions. 26 folders `*_live_*`
(`intlib_live_` and others) from live tests run between 2026-11-12 and 2026-12-06 remain in
`%TEMP%`, though the tests' cleanup removes them with `ignore_errors`; Altium probably still
held a file in them when the cleanup ran, so the removal failed unsaid. Near A44 (a live
test leaves a library open in Altium).

Proposed: a live test closes in Altium what it opened from its folder before removing it,
and a removal that fails is said. Not decided; not taken into the run of 2026-12-01, for
the owner.

### A140 - `set_pcb_layer_stackup`'s dry run lists 16 values where the call counts 15, and both new layers say `above` the same layer - OPEN 2026-12-06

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

### A141 - `run_altium_script` froze Altium opening and compiling a project not yet open - OPEN 2026-12-12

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

### A143 - `get_screenshot` with a `document:` target says no Altium window was found while Altium runs, and leaves a sheet unfitted - OPEN 2026-12-12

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

### A144 - `render_sheet` draws neither parameter sets nor blankets - OPEN 2026-12-12

Sorted out of the entry of 2026-12-06 ("net class directives by blanket", point 2), build
`0.8.0-20261206-133918`. A directive's glyph over a pin, or a blanket over wires, is not in `render_sheet`'s
picture, so a check of a sheet made on it does not see them; seen only by `get_screenshot`
of the document (A143 (b)).

Proposed by the sort: local; `render_sheet` draws both, or its description says it leaves
them out. Not decided.

### A145 - `run_altium_script`'s automatic snapshot misses a document whose path the script builds from parts - OPEN 2026-12-12

Sorted out of the entry of 2026-12-06 ("net class directives by blanket", point 3), build
`0.8.0-20261206-133918`. A script building every path from one prefix
(`P := 'C:\...\'; OpenSchDoc(P + 'x.SchDoc')`) got no snapshot, the note saying "the script
names no document by its full path". Two sheets changed with no rollback. Passing
`snapshot=[...]` works.

Proposed by the entry: usage; the note (`nothing_snapshotted_note`) says a path built from
parts is not seen either. Not decided.

Met again 2026-12-25 (findings 2026-12-25, point 8), build `0.8.1-20261225-115647`: a run that
saved a library under a path joined from two strings took no snapshot, the same note.

### A146 - `run_altium_script`'s lint warns of BeginModify inside an iterator loop for a script with no such loop - OPEN 2026-12-12

Sorted out of the entry of 2026-12-06 ("net class directives by blanket", point 4), build
`0.8.0-20261206-133918`, the build that carries A99's lint (closed). A script renaming 20 nets on a board
(`IPCB_Net.Name`) drew the warning "BeginModify inside the loop over an iterator" for the
nets; the entry says no loop over an iterator made the change. A warning, the run went
through. The script is not in the entry, so which construct the lint read as the loop is not
known.

Proposed by the sort: local; the lint's test given a script of that shape once one is at
hand. Not decided.

### A159 - `check_placement` measures no distance between two layers, and its description says it does - OPEN 2026-12-26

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
no live case; proof: the scenario test of group 2's build.

### A164 - `run_drc` gives 0 for a rule of a kind the board's batch DRC does not check - OPEN 2026-12-26

Found in the run of 2026-12-26 while A160 was built, by reading, not yet in a run: one of
Altium's example boards has an enabled Hole Size rule, no kept report of it (all of stopped
checks) has a line for that kind, and its batch set (`RULESETTOCHECK` in the file) seems to lack
it. With `rules` naming the kind, a finished check would give `matching_count` 0 and no line in
the report, with nothing said. Cost: an unchecked rule is read as passed.

Proposed: local; on a finished check, a name whose rules are enabled but have no line in the
report gets a null count and is named as not checked by this DRC. First a live test: a hole
size rule the board fails.

## Waiting

### A1 - `get_server_status` reports no version or commit - BUILT 2026-11-12, proof: upstream PR #136

It returns the Altium exe and the
script path only, so a result cannot be tied to the code that ran. Until fixed, the release
folder in `script_path` names the stamp, and its `BUILD.txt` the commit (`CLAUDE.md`,
*Release and run*). Local: add the `manifest.json` version and the content of `BUILD.txt`
when present; upstream PR for the version part.
Fixed in `e2ecb5c`: the status adds `version` and `build` (the `BUILD.txt` line, `null` in a
checkout); offline tests in `test_build_info.py`. Released in `build-20261112-101037`.
Scenario test of that build held (2026-11-12, 1): `version` 0.7.0, `build` equal to the
release folder's `BUILD.txt`, `script_path` in the same folder. Waits for the upstream PR
for the version part.

Decided 2026-12-26 by the owner: A1 goes upstream next, as a PR of its own, the way A2 did
(#135). By a read of the code only, upstream 0.8.1's `get_server_status` still gives no
version: `server`, `altium_exe`, `script_path`, `altium_found` and `script_found`. The PR
is the version part alone, a field added; `build` and `BUILD.txt` are this fork's.

Sent 2026-12-26 as upstream PR #136, opened by the owner, from `fix-server-status-version`
(`e4e4d23` on upstream 0.8.1): `version` read from `manifest.json`, `null` when it cannot be.
Offline 572 OK, the two new tests in `test_server_status.py` failing without the change; it does
not reach Altium, so no live test.

### A2 - `get_pcb_layer_stackup` reports success with the dielectrics missing - BUILT 2026-11-12, proof: upstream PR #135

On a 2-layer
board with a 60 mil FR-4 core and a 0.4 mil solder mask on each side it returns
`total_layers` 2, `total_thickness_mils` 2.8 (the two coppers only) and "No Dielectric",
height 0, on both copper layers. The script walks `Board.ElectricalLayerIterator` and reads
`LayerObject.Dielectric` of each copper layer, which is empty on AD25; a walk of
`Board.LayerStack_V7` with `First/Next(eLayerClass_Dielectric)` lists all three (core
h=60 mil, er=4.8, FR-4; masks h=0.4 mil, er=3.5). Local: list the stack in order from
`LayerStack_V7`, the dielectric layers as entries of their own, and sum the thickness from
them; upstream PR, the code is upstream's. (2026-11-12, 2.)
Fixed in `975fe36`: `layers` is the stack top to bottom from `LayerStack_V7`
(`eLayerClass_Physical`), copper and dielectric entries told apart by `material_type`,
overlays and pastes left out; `total_thickness_mils` sums both, `total_layers` still counts
copper, `dielectric_layers` added. A dielectric with no type set reads `eNoDielectric` on
AD25 and is given as "Dielectric". Live test `tests/test_live_layer_stackup.py`
(`ALTIUM_LIVE=1`): a new board (16.2 mil) and a copy of the 16-layer Mini PC example
(cores and prepregs in turn, 79.84 mil); 2/2 pass in AD25, 2/2 fail on the old script.
Released in `build-20261112-120520`. Scenario test of that build held (2026-11-12, third
entry, 1): mask 0.4 / copper 1.4 / core 60 (FR-4, er 4.8) / copper 1.4 / mask 0.4,
`total_thickness_mils` 63.6, `dielectric_layers` 3, as a `LayerStack_V7` walk gives.
Waits for the upstream PR.

Run 2026-11-22: following upstream PR #113 was offered in its opening question and not
taken; it stays the owner's choice.

Run 2026-12-01: upstream merged its own fix of this fault (#113) before that run; closing A2 as fixed upstream was offered in its opening question and not taken. The update's merge keeps upstream's code where `ad25`'s live test passes on it, and says so here.

The merge of 2026-12-01 (A84) keeps `ad25`'s read for the dielectrics, with upstream's `substack_count` and `thickness_without_soldermask_mils` added, because upstream's code failed `ad25`'s live test `test_new_board` (it gives the copper layers only). The 16-layer example of that test was not run on the merged code: memory (A84).

Checked 2026-12-05 after the update (R1), code: the merged `pcb_utils.pas` (merge `7031abe`)
walks `Board.LayerStack_V7`, `ad25`'s read, and adds upstream's `substack_count` and
`thickness_without_soldermask_mils`, as the line above says. A2 stays as it stands.

Decided 2026-12-26 by the owner: A2 goes upstream as a PR of its own, before A7 and A1. By a
read of the code only, upstream 0.8.1 still takes each dielectric from
`LayerObject.Dielectric` (its #113), so the PR changes that fix and names the case it misses:
`test_new_board`, the copper layers only. To do first: run that live test on upstream 0.8.1,
and the 16-layer example on the merged code, not run since 2026-12-01.

Checked 2026-12-26, live in AD25 on upstream 0.8.1: that case is no fault. The new board
reads 16.2 mil with its 12.6 mil dielectric and both masks, the 16-layer example 79.84 mil,
the rigid-flex example 32.15 mil: `test_new_board` fails there on the reply's format only
(a dielectric is given on the copper above it, the masks apart). What upstream does miss: two
dielectrics in a row between two coppers. `LayerObject.Dielectric` gives them as one, a 62 mil
core and a 7 mil prepreg as a 69 mil `Core`, "Composite dielectric", with the prepreg's
constant; the total is right. `ad25`'s read lists both. No example board has such a stack: it
was made in the file's stack records of a copy of the 2-layer example. On `ad25`'s merged
code `test_live_layer_stackup` passes 2 of 2, the 16-layer example among them.

Decided 2026-12-26 by the owner: the PR keeps upstream's format and adds a list of the
dielectrics where there are several, not `ad25`'s format. On `fix-layer-stackup-dielectrics`
(`a376b5f` on upstream 0.8.1, pushed to the fork): `StackupPliesJSON`, `dielectric_plies` on
the upper copper layer. Offline 571 OK; live, run beside it, 4 of 4 (new board, 16 layers,
rigid-flex, two in a row), and on upstream without the fix the last one fails. Sent
2026-12-26 as upstream PR #135, opened by the owner.

### A148 - `replace_component` calls a net open where the new pin lands on the old wire's far end, and leaves the stub - BUILT 2026-12-25, proof: upstream PR #134

Sorted out of the entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-115647`), point 5. The new pin landed exactly on the far end of a short wire
from the old pin (wire 100 mil, pin moved 100 mil along it). Reported: `wires_not_moved`,
"the wire is too short for the move", and the warning "the nets there are open until they
are reconnected". The net was not open: the pin sits on the junction the wire led to, and
`compare_netlist` said the same netlist. The old stub stays on the sheet under the new pin;
`check_schematic` then lists it as a dangling wire and the pin as a pin tap. The call
reported success. Workaround: `delete_at` the stub.

Proposed: upstream, whose tool it is: that case told apart, the stub removed or named as
left over, no warning of an open net. Not decided.

Fixed in `3d2eaa6`. A wire end that cannot follow its pin is looked at again: where a wire
with a vertex at the pin's old place touches the new one, the pin is on its wire still, and
neither `wires_not_moved` nor the warning names it. The stub under it is taken off the sheet
(only its segment, when the wire goes on from there) and listed in `wires_removed`, when
nothing is on it and another wire or a pin is at its far end; otherwise the wire is kept and
listed in `wires_kept` with the reason (a label, port, junction, marker or other pin on it,
another wire, a corner at the old place, nothing else at its far end). A dry run says the
same and changes nothing. A pin past its wire's far end is reported as open, as before.
Live test `tests/test_live_replace_wires.py`, the netlist Altium compiles compared before and
after each case: 9/9 pass in AD25; on the old script 8 fail, the ninth being the net that is
open. One Undo brings a shortened wire back, and the saved file has no stub. Of the reasons
to keep a wire, the label, the other wire and the corner were run live; the port, power
port, junction, No ERC marker, directive, other pin and nothing at the far end were not, nor
a mirrored part. The four tests of `test_live_replace_component` pass; offline set
1058/1058. Released in `build-20261225-223905`.
Seen on the way, not changed: a pin that moved with no wire at its old place at all ("no wire
ends at the pin") gets the same warning of an open net, also when it was on no net.

Held 2026-12-25: the scenario test of build 0.8.1-20261225-223905 (findings 2026-12-25,
second entry, point 1): in the case it came from the stub removed, no warning, the netlist
the same and no dangling wire in the saved file; then twelve parts in one call, the one pin
that went past its wire's end the only net changed and the only one warned of. Run there for
the first time, each right: a port, a power port, a junction, a No ERC marker or another pin
on the stub, nothing at its far end, and a mirrored part. A directive on the stub was not
run. What is left of it is A151 and A152. Waits for the upstream PR.

Sent 2026-12-26 as upstream PR #134, with A149, A151 and A152, opened by the owner from
`fix-replace-component-wires` (`b5d60b1` on upstream 0.8.1): `SettleWireAtPin`, `OnStub` and
`ReplaceSchComponent` as on `ad25`, and A152's null lists written apart from A153, whose
smaller reply is not in it. The live tests are not in it, as upstream has none. On that
branch: offline 571 OK; live, run beside it from `ad25`, `LiveReplaceWiresTest` 15 of 15, a
mirrored part among them, the project made by script as upstream has no `create_project`. On
upstream without the fix 14 of the 15 failed, the one that passed being the net that is open.

### A149 - `replace_component` with `library` names a `workspace` in `details` though none was used - BUILT 2026-12-25, proof: upstream PR #134

Sorted out of the entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-115647`), point 6. The new part came from the `.SchLib` given, and `details`
carried `workspace` with the old part's library name: it reads as the new item's source. The
replacement itself was right. Small.

Proposed: upstream, with A148: the field left out when `library` is given. Not decided.

Fixed in `3d2eaa6`, with A148: `details` has `workspace` only when the new part came from
one. Live test `test_no_workspace_named_for_a_part_from_a_file` in
`tests/test_live_replace_wires.py`: passes in AD25, fails on the old script. A replacement
from a workspace, which still names it, was not run. Released in `build-20261225-223905`.

Held 2026-12-25: the scenario test of build 0.8.1-20261225-223905 (findings 2026-12-25,
second entry, point 2): no `workspace` in `details`, in the dry run or the real one, for
parts from a `.SchLib`. Waits for the upstream PR.

Sent 2026-12-26 in upstream PR #134, with A148, where its tests are.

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

### A151 - `replace_component` leaves the stub under the pin when only a power port is at its far end - BUILT 2026-12-26, proof: upstream PR #134

Sorted out of the second entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-223905`), point 4. A pin, a 100 mil wire and a ground symbol: the new pin
lands on the symbol, the wire is kept, "no other wire or pin is at its far end"
(`wires_kept`). The net is right and nothing is warned, but the wire stays under the pin and
`check_schematic` lists it as dangling, as in A148's first report. Reported as success.
Workaround: `delete_at` the wire (not run there).

Proposed: local, and in A148's upstream PR: a power port at the far end counts as a wire or a
pin there does, once a live test shows that one right on the pin holds the net (not known).
A port or a net label alone there is the same question. Not decided.

Decided 2026-12-25 in the plan, not the owner: a power port, a port or a net label at the
far end counts as a wire or a pin does only where the probe shows that one alone on the
pin holds the net, because a stub removed wrongly opens a net. Taken into the run of
2026-12-25.

Probe, live, 2026-12-26: two parts, the same object alone right on a pin's end of each, no
wire, the project compiled and the netlist read. Each of the three holds the net: with a
power port and with a net label both pins are on the net it names; with a port, by its left,
right or lower end, both pins are on one net. Controls: with nothing there, or the ports
100 mil off the pins, two nets.

Cause: `SettleWireAtPin` (`schematic_utils.pas`) took only a wire or a pin at the stub's far
end as holding the net. Fix: a power port, a net label, or either end of a port there counts
too, and the stub is removed.

Decided 2026-12-25 by the run, not the owner: the reason for a stub that is kept says what
is missing ("no other wire, pin, port, power port or net label is at its far end"), not what
else is there, because all three objects hold the net and none is left to name; a No ERC
marker alone there still keeps the wire.

Test: `tests/test_live_replace_wires.py`, five new cases (power port, port by its left end,
port by its upper end, net label, No ERC marker). Before: 5 of 5 failed, the four stubs in
`wires_kept` ("Lists differ: [] != [('2', [2600, 6600], [2700, 6600])]" for the power port),
the marker on the reason's text. After: 14 of 14 in AD25; for the four the compiled netlist
is the same before and after, the pin is on the net of the other pin its object joins (the
power port's and the label's by name), and the saved file has no dangling wire there.
`test_live_replace_component` 4 of 4, offline 1073 of 1073. No description changed. Goes with
A148's upstream PR. Fixed in `d3118f2`,
released in `build-20261226-004526`.

Checked 2026-12-26 by the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26,
point 7): held. Only a power port, a net label, a port by its left end, a port by its right
end (mirrored part) and a power port (mirrored part) at the stub's far end, each net joined
to a second part by name: the stub removed in all five, no warning, the netlist the same, no
dangling wire there in the saved file; the stubs with something on them kept, each with its
reason. It waits for its upstream PR.

Sent 2026-12-26 in upstream PR #134, with A148, where its tests are.

### A152 - `replace_component`'s dry run of a mirrored part gives empty wire lists, as if no wire were touched - BUILT 2026-12-26, proof: upstream PR #134

Sorted out of the second entry of 2026-12-25 (the scenario test of build
`0.8.1-20261225-223905`), point 5. `wires_moved`, `wires_not_moved`, `wires_removed` and
`wires_kept` are all empty, where the real run removed a wire. The `note` says that only
`pin_spacing` is exact, but an empty list reads as "no wire touched". Small.

Proposed: local, and in A148's upstream PR: the four lists null in that case, as the pins'
new positions are. Not decided.

Decided 2026-12-25 by the owner: taken into the run of 2026-12-25, the four lists null in
that case, as proposed.

Cause: `sch_edit.replace_report` made a list for each of the four wire keys, whether or not the
wires had been looked at; the bridge looks at none in a mirrored part's dry run.
Fix: the four are null then, and the `note` says the wires are known after a real run.
Before: `test_mirrored_dry_run_gives_spacing_only` failed with `AssertionError: [{'pin': '2',
'from': [1100.0, 100.0], 'to': [1200.0, 100.0]}] is not None : wires_moved`. After: offline
1,075 tests OK; live `test_live_replace_component` 4 OK, `test_live_replace_wires` 14 OK.
Goes upstream in A148's PR. Fixed in `ea314d4`,
released in `build-20261226-004526`.

Checked 2026-12-26 by the scenario test of build 0.8.1-20261226-004526 (findings 2026-12-26,
point 8): held. Two mirrored parts in a dry run: the four wire lists null, the `note` says
why; the real run then removed the stub of each. It waits for its upstream PR.

Sent 2026-12-26 in upstream PR #134, with A148, where its tests are.

### A158 - The fixes of `route_path` (A122, A154, A155) are not offered upstream - BUILT 2026-12-26, proof: upstream PR #133

Left by the run of 2026-12-25. `route_path` is upstream's tool, and A154's fault is there too:
every route it places or takes off can split the net's other tracks, unsaid, because
`GeoRoute` calls `Board.AnalyzeNet`. A122 (a via with no ring placed) and A155 (the refusal's
wording and the modified flag, on A122's code) go with it. Boards already routed by
`route_path` on a build before `build-20261226-013137` may hold such split tracks: the copper seen is the same
net's, its shape was not compared.

Proposed: upstream, one PR from a branch on `upstream/main` with `3e7aa03` and the
`route_path` part of `4a0e25e`. The branch and the PR are the owner's word.

Decided 2026-12-26 by the owner: sent, as proposed. PR #133, opened by the owner from
`fix-route-path-net-tracks` (`25540a8` on upstream 0.8.1): `GeoRoute` as on `ad25`, the
refusal in `main.py` and its offline test; the live tests are not in it, as upstream has none.
On that branch: offline 571 OK; live, run beside it from `ad25`, `LiveRouteViaHoleTest` 3 OK
and `LiveRouteTakenOffTest` 5 OK. On upstream without the fix, three of the eight run, all
failed: a route taken off changed the net's copper from 375 objects to 459, a placed one
changed four of its tracks, and a via with hole = diameter from the rule was placed.
Left out, and named in the PR: upstream's two other calls of `Board.AnalyzeNet`, in
`pcb_layout.pas`, already gone on `ad25`.

### A39 - `write_outjob` and `set_pcb_layer_stackup` return more than a check needs - BUILT 2026-12-26, proof: the scenario test of group 2's build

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
match, are still to be run (no Altium in this step). Fixed in the commit that moves it
here.

### A43 - `search_dblib` warns of `max_rows` at exactly `max_rows` matches - BUILT 2026-12-26, proof: the scenario test of group 2's build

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

### A160 - `run_drc` does not say that a name in `rules` matches no rule of the board - BUILT 2026-12-26, proof: the scenario test of group 2's build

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
reads them by the board's path now, and is still to be run, before the release. Neither was run
on the old code in Altium. Fixed in the commit that moves it here.

### A163 - `run_drc` gives no measured value for a violation whose values are written in both units - BUILT 2026-12-26, proof: the scenario test of group 2's build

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

### A161 - `query_objects` lists a differential pair without its name, and counts an "object 0" under `All` - BUILT 2026-12-26, proof: the scenario test of group 2's build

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
The live run is still to come, of (a) above all, whose script line has not been compiled:
`tests.test_live_region_kind`, `test_query_objects_names_a_differential_pair`. Fixed in the
commit that moves it here.

### A162 - `place_components` keeps a part's rotation when asked for a negative one - BUILT 2026-12-26, proof: the scenario test of group 2's build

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
[270, 270, 90]` for `set_component_position`. After: both pass; offline 1,129 OK. The live
run is still to come: `tests.test_live_layout`, class `LivePlaceReplyTest`, which asked -90
of a part and expected it unturned, and now expects 270. Fixed in the commit that moves it
here.
