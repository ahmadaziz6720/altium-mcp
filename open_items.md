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

**Open: A11, A15, A23, A31 to A34, A36, A39, A42 to A44, A47, A51, A52, A54, A59 to A65, A67 to A69, A72, A73, A76, A79 to A83, A85 to A87, A90, A91, A95, A97, A98, A100 to A112, A116 to A118, A120 to A122, A125.** Sorted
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

A run of 2026-12-01 is planned, its section before Open: the update to upstream, then the items that report success with a wrong result or lose work, in the order above, and two groups of what misleads a session; re-planned 2026-12-05 to take in the items sorted that day, in eight groups.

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
- [ ] Group 4: scenario test (session id: `1f311dad-890c-4a8a-bc8f-2599e6c23489`), its outcome sorted
  Altium restarted (645 files unchanged, no dialog), 638 MB; 2373 MB free. Launcher
  `%LOCALAPPDATA%\altium-mcp\checks\check_20261205-234756.ps1` (`-Resume` for a resume).
- [ ] A90: committed
- [ ] A91: committed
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
- [ ] Group 5: tests and release (build: )
- [ ] Group 5: scenario test (session id: ), its outcome sorted
- [ ] A116: committed
- [ ] A120: committed
- [ ] A67 (g): committed
- [ ] Group 6: tests and release (build: )
- [ ] Group 6: scenario test (session id: ), its outcome sorted
- [x] A37: committed
  One Sonnet subagent, offline only while group 3's restart is blocked: 93,471 tokens, 3
  minutes, 22 calls. Taken before groups 3 to 6, decided 2026-12-05 by the run, not the
  owner, because it needs no Altium. `test_layer_stack` 39/39, offline 921/921; no
  description change. A48 in `f683a9a`.
- [ ] A68: committed
- [ ] A42: committed
- [ ] A36: committed
- [ ] A23: committed
- [ ] Group 7: tests and release (build: )
- [ ] Group 7: scenario test (session id: ), its outcome sorted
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
- [ ] A112: committed
- [ ] A32 (f): committed
- [ ] Group 8: tests and release (build: )
- [ ] Group 8: scenario test (session id: ), its outcome sorted
- [ ] The report

## Open

### A90 - `get_screenshot` of a sheet returns another document than the one it names - OPEN 2026-12-01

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

### A91 - `run_output_jobs` runs outputs that `get_outjob_settings` reads as unconnected - OPEN 2026-12-01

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

(c) BUILT 2026-12-05, proof: the scenario test (Run 2026-12-01, group 5, with A64 (c)), for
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

### A72 - `check_schematic` misses overlaps a screenshot shows - OPEN 2026-11-22

2026-11-19 (thirteenth), point 1: a sheet reported clean while a placed symbol's own pin
names crossed (a top pin's vertical name over the left pins' names, three bottom pins' names
over the right side's). (fifteenth), point 1: two power ports overlapping (a ground port 300
mil above a rail port at the same x, twice); `text_overlap` takes a port's text against
wires, pins, parts and other text, but not a port's graphic against another's text.

Proposed: local; a `pin_name_overlap` issue (each shown pin name's box against the part's
others, the library symbol named as the fix), and each power port's box (symbol and shown
name) against the other ports and part bodies. Not decided.

### A68 - `edit_schematic` `delete_at` removes every object at the point - OPEN 2026-11-22

Sorted out of the entry of 2026-11-19 (third), point 7: with `kind: no_erc` at points
holding two markers it removed both (34 to 22 for six points), while its description says
it removes "the object located there"; reported 6 applied.

Proposed: local; one object per op, or the count removed in the result. Not decided.

Decided 2026-12-01 in the plan, not the owner: one object per op, with the count removed, not every object at the point, because the description already promises one and a caller can repeat the op.

### A36 - A board open under its short (8.3) path is opened a second time - OPEN 2026-11-15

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

### A79 - A footprint linked by name keeps the case it was typed in, not the library's - OPEN 2026-11-23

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

### A80 - `build_schematic` into the focused project names that project in `detached_from` - OPEN 2026-11-23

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

### A42 - `edit_schematic` that applies nothing leaves the sheet modified - OPEN 2026-11-15

With only a
`place_component` whose symbol is not in the `.IntLib` (`applied` 0, `saved` false) the sheet
was left marked modified, nothing on it changed. Also seen: a part placed from a `.SchLib` is
saved with library name, library path and target file name `*` and no Design Item ID, where
an `.IntLib` part (A40) is linked to its library, so the two ways differ. Local: the sheet's
flag put back when no operation applied; the `.SchLib` link worth a probe (what Altium's own
placement from a `.SchLib` stores). (2026-11-15, third entry, 6.) For the next run.

Decided 2026-12-01 in the plan, not the owner: the flag put back when nothing applied; the `.SchLib` link's probe left out of the run of 2026-12-01, because it is a probe, not a small fix, and nothing reported it wrong.

### A82 - `check_schematic` does not report a part that lacks its body lock flag - OPEN 2026-11-23

From Run 2026-11-22, the part of A71 its plan left out (`closed_items.md`, A71): a placed
part whose children lack the flag that locks its body (`IsNotAccesible=T` in the saved file)
passes `check_schematic` unreported. A71's toggle fixed the tools' own placements, not
sheets drawn before it or by other means. The flag is not readable from DelphiScript
("Undeclared identifier: IsNotAccesible"), only from the saved file.

Proposed: local; `check_schematic` reads the saved sheet and reports such a part, A71's
toggle named as the fix. Not decided.

### A76 - Component revision warnings come and go between compiles, and `total` with them - OPEN 2026-11-23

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

### A23 - `get_unrouted_connections` read by net names no pad - OPEN 2026-11-14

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

### A86 - Every tool drops an argument it does not have, without a word - OPEN 2026-11-23

From Run 2026-11-22, what A58 (`closed_items.md`) lists as seen and left: an inline argument
a tool does not have is dropped silently (the mcp package's argument model), so a misspelt
argument reads as success; A58's test before got its false success so. Only `spec_file`
refuses a name it does not know.

Proposed: upstream, the code is upstream's; an unknown argument refused, if the package
allows it without a new argument. Not decided.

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

### A97 - `check_placement` counts box overlaps over the clearance as violations, and checks no whole board - OPEN 2026-12-01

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

### A51 - `build_schematic`'s net labels take no justification - OPEN 2026-11-22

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

### A11 - No tool to update the board from the schematic - OPEN 2026-11-12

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

### A39 - `write_outjob` and `set_pcb_layer_stackup` return more than a check needs - OPEN 2026-11-15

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

### A43 - `search_dblib` warns of `max_rows` at exactly `max_rows` matches - OPEN 2026-11-15

With 20 matches
and the default `max_rows` 20 it says a table reached max_rows (20) though there is no 21st;
every reply repeats the `tables` list (about 0.3k characters), and a search of 20 matches is
8k. Local: fetch one row more to tell; the tables list once, or only when asked. (2026-11-15,
third entry, 7.) For the next run.

### A73 - The tool listing weighs about 41k tokens - OPEN 2026-11-22

The tools' names, descriptions and schemas, as `main.mcp.list_tools()` gives them, were 80 tools and 164,529 characters at `f120b3f` (about 41k tokens). Whether Claude Code sends it in every turn or defers it to tool search was not measured. Written 2026-11-22 by the owner's choice (the opening answer of `## Run 2026-11-22`), for a later run, not that one: measure what a session is sent, then trim the descriptions (examples and repeated advice first) where it is sent.

Decided 2026-12-01 by the owner (the opening answer of the run of 2026-12-01): the measure taken into that run after the update (what a session is sent, deferred or whole); the trim stays for a later run.

Measured 2026-12-05 (Run 2026-12-01), release `0.8.0-20261205-114339` (100 tools, 211,618 characters of names, descriptions and schemas, about 53k tokens if sent whole): `claude -p "Balas: ok" --output-format json`, no tool called, once as registered and once with `--strict-mcp-config` and an empty `--mcp-config`, one turn each. Registered: input 2 + cache creation 20,302 + cache read 14,930 = 35,234 tokens. No server: 2 + 9,189 + 22,050 = 31,241 tokens. Difference 3,993 tokens, the cache split differing with what was cached, so the sums are what compares. **Deferred, not sent whole**: 3,993 tokens is the 100 tool names, not 53k. A session that ran the scenario test of the release (transcript read, not printed): its first request was 2 + 20,746 + 14,805 = 35,553 tokens, the same size as the bare prompt above; it called `ToolSearch` once (23 assistant messages in all), one `select:` query naming 10 `mcp__altium-mcp__` tools, the reply holding 10 `tool_reference` blocks, then called the tools. So what a session pays is about 4k tokens a turn for the names, plus the descriptions and schemas of the tools it loads, in the turn it loads them (about 2k tokens each on average, 53k / 100 by characters; a load of ten is about 5k). For the trim, a later run's: shortening descriptions does not lower the 4k a turn (names only) and lowers only the load of a tool a session uses, so it is worth less than A73 assumed; a session that loads many tools (a design session) pays most. Not measured: the characters per tool, to find the largest descriptions before cutting. Item stays Open.

### A112 - `run_altium_script` leaves Altium wedged with no dialog named, and its recovery fails - OPEN 2026-12-05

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

### A116 - `place_component` from a `.SchLib` links a footprint of the same name in another folder, not the `.PcbLib` beside it - OPEN 2026-12-05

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

### A120 - `edit_schematic` cannot bring a sheet in Altium's second editor window to the front - OPEN 2026-12-05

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

### A121 - `render_pcb` paints a non-copper Multi Layer region over the whole board, and `objects_in_area` gives a region no kind - OPEN 2026-12-05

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

### A122 - `route_path` with via size and hole 0 places a via with no ring and its check passes it - OPEN 2026-12-05

Sorted out of the entry of 2026-12-05, point 4, the scenario test of build
`0.8.0-20261205-114339`, small; the tool is upstream's, new in the update (A84).
`route_path` with `via_size` and `via_hole` left at 0 took the board's routing via style
rule's preferred values and placed a via 15 mil across with a 15 mil hole (no annular ring);
`check` passed it, no warning, `success` true. The rule was the board's own odd one, but a
via no fabricator can make went in silently.

Proposed: a warning, or a refusal, when a via's hole is not smaller than its diameter,
whichever way the values came. Not decided.

### A125 - `query_objects` lists a differential pair object as "object 18" in `by_kind` - OPEN 2026-12-05

Sorted out of the entry of 2026-12-05 (fourth, the scenario test of build
`0.8.0-20261205-194401`), point 5. With a differential pair on the board, `query_objects`
counts the pair object in `by_kind` under `"object 18"`, the kind's number, not a name. The
counts are right; only the kind is unnamed. `query_objects` is upstream's tool.

Proposed: upstream or local; the kind named in `by_kind` (a differential pair). Not decided.

Met again 2026-12-05 (findings 2026-12-05, fifth entry, point 7), build
`0.8.0-20261205-201347`: a differential pair object still listed as `"object 18"` in
`query_objects`' `by_kind`.

## Waiting

### A1 - `get_server_status` reports no version or commit - BUILT 2026-11-12, proof: the upstream PR for the version part, not sent yet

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

### A2 - `get_pcb_layer_stackup` reports success with the dielectrics missing - BUILT 2026-11-12, proof: the upstream PR, not sent yet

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

### A7 - `get_pcb_rules` repeats each rule's scope - BUILT 2026-11-12, proof: the upstream PR, not sent yet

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

### A48 - The project compile reads stale sheets after a script's edit - BUILT 2026-12-05, proof: the scenario test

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

### A37 - `set_pcb_layer_stackup`'s dry run leaves out the existing dielectric's changes - BUILT 2026-12-05, proof: the scenario test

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

### A99 - A script that changes objects inside the `BoardIterator` that finds them runs without end - BUILT 2026-12-05, proof: the scenario test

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

### A53 - `run_altium_script`'s lint refuses scripts that run - BUILT 2026-12-05, proof: the scenario test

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

### A94 - The ratsnest stays at parts' old places after a move by script - BUILT 2026-12-05, proof: the scenario test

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

### A89 - `route_connections` routes on layers it was not given - BUILT 2026-12-05, proof: the scenario test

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

### A93 - The silkscreen tools treat tented vias as open, and `create_pcb_rule` cannot tent - BUILT 2026-12-05, proof: the scenario test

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

### A96 - `run_drc` leaves its report folder when Altium holds the `.html`, and later puts it back as the user's - BUILT 2026-12-05, proof: the scenario test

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

### A123 - `set_designator_positions` with only `visible` turns a bottom designator's rotation back to 0 - BUILT 2026-12-05, proof: the scenario test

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

### A126 - `create_pcb_rule`'s refusals do not say which scope failed or why, and name the server's own text position - BUILT 2026-12-05, proof: the scenario test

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
