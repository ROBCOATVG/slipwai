# The deck log and the harbour log

Status is folded from log lines, and it is stored nowhere. **A slice that wrote no line made no progress.**

There are two logs. The split between them is about who writes them, not about what they contain. Each file
has one writer, and that is all of the mechanism. No two processes ever append to the same file, so neither
log can have a conflict.

| | Deck log | Harbour log |
|---|---|---|
| Path | `.slipwai/run/logs/<feature>/<fairway>.jsonl` | `.slipwai/run/logs/harbour/<machine>.jsonl` |
| One per | Fairway | Machine |
| Written by | That fairway's captain program, and a person's receipts and messages from the project's own scripts (below) | That machine's harbourmaster, and nothing else |
| Read by | Everybody | Everybody |
| Synced through | `refs/slipwai/logs/<fairway>` | `refs/slipwai/logs/harbour/<machine>` |

Neither log is committed. `.gitignore` lists `.slipwai/run/`, because heartbeat and token lines arrive
every few seconds and do not belong in trunk's history. The harbourmaster pushes and fetches the logs
through their own refs. So a captain on another machine reads the same lines without a commit on `main`.

Three things besides the captain program append to a deck log, each through the project's own scripts:
`/cruise-tell` (`fleet.py tell`) writes a person's `told`, a slice's session writes a `told` to hand something
back, and the board writes a `read` when a person presses **Done** on a note or marks a decision read, and a
`need-done` when a person ticks a need. A person's **Go ahead** on a parked card, or `fleet.py go` from a
terminal, writes what one press means for that park: a `need-done` for each need a person owes, a `read` for
each decision the ceiling counts where the person chose to mark them read, and a person's `told` only where
nothing else answers the park — never past a need the fleet checks itself. What a person says to a slice or a captain on the board is not a
deck line: it goes to that conversation's inbox under `.slipwai/run/talk/`, and the captain program writes a
`told` from it where it answers a park.

## Where the run's state lives

Since 2.1 everything a run writes about itself is under `.slipwai/run/`: the logs, `running/` and its pid
files, `berths/`, the ACP, console and stage sessions, `activity/`, `try-it/`, `walks/`, `catch-up/` and the
catch-up page, `run-state.json`, `harbourmaster.json`, `preflight.json`, the merge and mend scratch
worktrees, and the drawing's pid files. The ignore file has one line for all of it. What stays at
`.slipwai/` is committed: `dispatch/`, `extensions.json`, `hooks.json`, `guards.json`, `quickstart.json`,
`packages/`, `migration.json` and `shape-transitions/`.

A project made before 2.1 keeps its state at `.slipwai/<name>` until it migrates. Code reads the layout from
`.gitignore`: when the file has the line `.slipwai/run/`, the state is under the new folder; otherwise the
old places are still read and written. `slipwai migrate` moves the state in and rewrites the ignore lines.
It refuses while a fleet is running, because a log moved under a process still appending to it loses lines.
Stop the fleet first with `python3 scripts/agents/fleet.py stop`.

A log ref carries its file at the path the logs had before 2.1, `.slipwai/logs/...`, whatever this
machine's layout is. A machine not migrated yet then still lands every line where it reads them. A
migrated machine lands either spelling into `.slipwai/run/logs/`.

A push that is not an append is refused. If a local log does not continue what the ref holds, its push would
drop every line that the ref has, and nobody could tell.

A project that was written before there were three writers has one `.slipwai/run/logs/harbour.jsonl`. The fold
still reads that file with the rest, and nothing rewrites it: these lines are the only record.

---

**Beside the logs, and never synced or committed**, the board keeps three records of a person's acts:
`decisions-read.json` (decisions with no deck line marked read), `decisions-confirmed.json` (decisions a person
confirmed), and `features-closed.json`: each feature a person closed, with an outcome for each thing it owed,
the slices it held, and the receipts clearing it wrote. The decision ceiling leaves out the decisions of a
closed feature's slices — on the captain's side and the board's alike — while the chart gives that feature no
slice the record does not hold. A machine without the record counts every decision, which parks sooner,
never later.

## Every line carries `v`

`v` is the format version of the line. When a reader meets a version that it does not know, it refuses the
line and names `slipwai upgrade`. It does not guess which fields moved.

A kind that the reader does not have is refused the same way. A new kind is added without a new `v`, so a
board older than the log — one that predates `dispatched` and `noted`, say — refuses the first such line,
says which line, and shows nothing more of that fairway until the app is updated. The log itself is whole.

A line that the reader cannot read stops the fold. The reader does not skip it. A log that is missing the
events it could not parse looks exactly like the log of a run that did not have those events. A board that
is folded from a log with gaps is wrong, and it looks certain.

Fields are checked when a line is written, as well as when it is read. If a line is written with a field
missing, a reader weeks later cannot use it, and by then nobody knows what the missing value was.

---

## The deck log's kinds

Every line has `v`, `t` and `kind`. Each kind also has the fields named here.

| Kind | Carries | What it records |
|---|---|---|
| `claimed` | `fairway`, `slice` | This captain has taken the slice |
| `mark-set` | `fairway`, `slice`, `mark` | A contract is published. Written at the setting slice's first stage, in its own worktree — this is what gives a sibling [clearance](clearance.md), which is why it is not `merged` |
| `demo` | `fairway`, `slice`, `verdict` | The hand walked the examples. `verdict` is one of `accepted`, `behaviour` or `implementation`, and nothing else |
| `accepted` | `fairway`, `capability` | A capability was accepted: by the hand's verdict, the default, or by a person where `demos` is `person`. Against a capability, not a slice |
| `demo-due` | `fairway`, `capability` | A capability's last slice has merged, so a person's demo is owed. Written only where `demos` is `person` |
| `merged` | `fairway`, `slice`, `commit` | The slice is on trunk |
| `withdrawn` | `fairway`, `slice`, `why` | A claim let go because no chart names its slice any more (the feature was charted again); it answers that slice's park |
| `decision` | `fairway`, `id`, `what` | A decision, with the fairway-carrying id that makes renumbering impossible |
| `question` | `fairway`, `slice`, `id`, `what` | A product question this slice cannot be guessed past, waiting on a person. Open until a `decision` line carries the same `id`, or the harbourmaster writes a `question-met` for it because nobody owes it an answer any more; while it is open [clearance](clearance.md) reports the slice as *awaiting decision* and names the siblings the wait reaches |
| `told` | `fairway`, `message` | A person said something to this captain. It may carry `slice` or `feature`, saying what it is about: a slice's session records its own slice, and a person's message records the feature their window was showing. The board files a line that names neither in the Project-wide swimlane |
| `read` | `fairway`, `told` | The captain read it. Carries the `t` of the `told` it answers, which is what makes it a receipt rather than an assertion. A receipt the board wrote when a person cleared a finished feature carries `cleared: <feature>@<instant>` |
| `heartbeat` | `fairway` | Still working |
| `request` | `fairway`, `id`, `what`, `detail` | Something outside the berth is wanted: `push`, `merge`, `deploy`, `flag` or `publish` |
| `berth-request` | `fairway` | A berth is wanted |
| `stowed` | `fairway`, `slice`, `from`, `what` | Work moved into the careen when a stage ran out of budget. Written with `deck_line.py stowed`, beside the rows in the capability's `stowed.md` |
| `taken-over` | `fairway`, `slice`, `from` | Another machine went past its lease and this captain took the claim, the log and the in-flight branch over mid-slice. The one thing in a fairway's history a later reader cannot work out from any other line |
| `stopped` | `fairway`, `slice` | The captain was asked to stop — `fleet stop`, a reboot, a Ctrl-C — while on this slice. It ended the running stage and gave its claim back; the next captain lit for the fairway carries the slice on. Not a park: nobody is asked anything |
| `yielded` | `fairway`, `to` | The captain gave its berth up to the fairway named in `to`, which the harbour's priority put ahead. Not a park |
| `parked` | `fairway`, `why` | This fairway has stopped and says why. With `slice` as well, only that slice has stopped, and its siblings carry on |
| `need-done` | `fairway`, `parked`, `need` | A person ticked one need of a park on the board |
| `mend-again` | `fairway`, `parked` | A person asked on the board for the trunk mender to try a hand-back's needs again. The harbourmaster answers it and resets the mender's attempts |
| `seeded` | `fairway`, `slice`, `records`, `commit` | The slice's story ran green against the app its berth runs, at the Demo rung |
| `dispatched` | `fairway`, `slice` | One run of `/sail` for the slice, written when it ends. `free` says why it cost no attempt, where it did not. The program counts these before every run: between a person's words to a slice, at most `2 × attempts + 1` that cost an attempt, then the slice parks for a person |
| `noted` | `fairway`, `what` | What the captain program says about its captain agent for a person to read: that it failed and the fairway runs on the program alone, or that its session was refused commands. Nothing waits on it, and it never holds the fairway |

---

## The harbour log's kinds

A captain never appends to the harbour log. The harbourmaster copies across what other fairways need, and
records the answers that it owes.

| Kind | Carries | What it records |
|---|---|---|
| `mark-set` | `fairway`, `slice`, `mark` | A mark carried across from a deck log |
| `flag-hoisted` | `flag`, `where` | A [release flag](release-modes.md) turned on, and in which environment |
| `flag-struck` | `flag` | A release flag removed |
| `berth-allocated` | `fairway`, `berth` | The answer to a `berth-request` |
| `fires-banked` | `step`, `why` | The [telegraph](the-telegraph.md) stepped down because the bunker ran out |
| `park` | `fairway`, `why` | A park carried across, so other fairways and the inbox see it |
| `telegraph` | `position` | The lever was rung |
| `granted` | `fairway`, `request`, `what` | A `request` was done. A merge's answer, granted or refused, also says where its time went, in whole seconds: `waited_s` queued for the harbourmaster, `lock_s` waiting on `refs/slipwai/merge`, `gate_s` running the gate, each as far as the merge got. `attempt` says which attempt at that slice it was |
| `refused` | `fairway`, `request`, `why` | A `request` was not. Both outcomes are written: a refusal that left no line is one the captain waits on for ever and nobody can explain afterwards |
| `cleared` | `fairway`, `parked`, `what` | The receipt a `parked` owes — see below |
| `trunk-red` | `commit`, `job`, `why` | Trunk's own CI went red. Written once per change of state, because a log saying `trunk-red` every fifteen seconds is one nobody reads |
| `trunk-green` | `commit` | And once per change back |
| `fix-trunk` | `fairway`, `slice`, `commit`, `job` | Sent to the captain whose `merged` line names the commit that went red |
| `merge-taken-over` | `from`, `since` | The merge ref was taken from a machine that had not renewed it within its lease. `since` is the last time that machine said it was still merging |
| `slots` | `fairway`, `slots` | How many slice sessions this fairway may run at once, out of `boilers` — breadth first, then depth by priority, capped by `abreast`. Written when the number changes; a captain reads it before it starts a slice beyond its first. `running` says what the fairway was running when it was written, and `to`, where `slots` is 0, names the fairway the slot went to |

Trunk can go red because of a check that `make verify` never ran. For this reason, the four trunk kinds are
in the harbour log and not in one fairway's log. If nothing explains a red trunk, the harbourmaster writes a
`park` for a person.

---

## What a `parked` owes

Each `parked` line needs a `cleared` receipt in the harbour log. The receipt names two things: the
**fairway, and the timestamp of the original park**. A later heartbeat does not count, and another
fairway's park does not count. The fairway's wait clock runs until that receipt arrives.

The receipt names the park for this reason: if an answer did not name which park it answered, one answer
could close two waits. The second fairway would then continue on an answer that nobody gave it.

**Two things cause the receipt to be written.** The harbourmaster writes it in both cases, because the
harbourmaster is the only writer of the harbour log:

- **A `told` line after the park.** `/cruise-tell` and `make cruise-tell` each write a `told` line in the
  fairway's deck log. The board's answer box places the answer in the slice's inbox instead, and the
  captain program writes the `told` when it next runs. On each pass, the harbourmaster reads every deck log in full. For
  each open park that has a later `told` for the same fairway, it writes `cleared` with that park's
  timestamp. `what` is the last such message. A second pass writes nothing, because the receipt has already
  closed the park.
- **`harbourmaster.py --clear <fairway>`**, which a person types.

A third needs nobody. A merge refused only because trunk was red carries `waiting: "green-trunk"`. When
trunk is no longer red, the harbourmaster writes `cleared` for each open park whose last answer was that
refusal, and the fairway asks for its merge again.

**While a park is open, the harbourmaster does not light a captain for that fairway.** It lights a captain
for the fairway again on the pass after the receipt.

---

## Which machine this is

Each machine has one identity. Slipwai works it out; nobody chooses it. The identity is the first label of
the hostname, in lower case. Every character that is not safe in all three of these places becomes `_`:

- a git ref component;
- a path component;
- an unquoted SQL identifier.

The identity is at most sixteen characters long. It names three things: the claim ref that a captain takes,
the harbour log that this machine writes, and the database that a berth allocates.

`SLIPWAI_MACHINE` is the one place where a person types a name, and they type it once. Two containers made
from one image share a hostname. Without `SLIPWAI_MACHINE`, the first sign of this would be a shared
database, not a message.

---

Next: [fairways, captains and the harbourmaster](fairways-and-captains.md) ·
[clearance](clearance.md) · [let it cruise](../guide/let-it-cruise.md)
