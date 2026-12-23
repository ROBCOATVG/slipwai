---
description: Drive one slice through planning, implementation, and an actor-visible demo
argument-hint: [slice-id-or-feature] [fairway=<name>]
---

# Drive

Deliver one small vertical slice under `AGENTS.md`. Once the ladder below has produced it, resolve
{{resolution}}.

## What the argument narrows

**Bare is the normal form.** With no argument this takes the ready slices of every fairway nobody holds,
works them, and goes on to the next without being invoked again — *Ready-set selection* below is the whole
rule, and it stops only when the split is exhausted or everything left is blocked. Each of the three
arguments narrows that and nothing else:

| Written | What ready means for this session |
| --- | --- |
| `/sail` | every fairway nobody holds, every ready slice of each |
| `/sail fairway=<name>` | that fairway's ready slices; the rest are named as another fairway's and left |
| `/sail <feature>` | that feature's ready slices, across whichever fairways they are in |
| `/sail <slice-id>` | that slice, and nothing else |

A `fairway=` may be written with any of the others. Nothing here chooses a slice for you where several are
ready: rule 6 says run them concurrently, and that holds in every form but the last. **The fleet honours it
too.** A captain dispatches the last form, one session per slice, but it dispatches one for every slice the
ready set and the slice graph let run together — each in a worktree of its own, up to the number the
harbourmaster gives the fairway out of `boilers` (`abreast` in `harbour.json` caps it, three by default) —
so a fairway worked by the fleet fans out exactly as one worked by `/sail fairway=<name>` does.

**Words that name no slice, fairway, or existing feature are a new idea, handed here.** Capture them, and
any document this session can read, under `docs/intake/<slug>/` as `docs/intake/README.md` describes. State
what was captured. Then ask whether it is a new feature before Spec Kit assesses it, and do not run
`/speckit-specify` until that assessment's `decision.md` says `go`. Spec Kit specifies it on the profile
`project.json` already names — `event-modelling` or `standard` — and on the one preset
`.specify/presets/.registry` enables for it. Do not enable the other preset, do not change `project.json`,
and do not scaffold again. Under `/cruise` the question goes to
`sail-decide-skipper`. A session given a slice id stays on that slice. The product-specification rung below
is the rest of the order.

**More work for a feature already specified is not a new idea.** An idea under `docs/intake/<slug>/` with an
`extends` file — written by the board's *Ingest a feature* when a person chose *More work for an existing
feature*, or by you when they say the words are more work for a feature they name — names that feature. Do not
confirm or assess it as a new feature. Read its `brief.md`, and `carries.json` where there is one: the items
earlier features carried over that this work is to close. Amend that feature's `spec.md` in place where the
work changes a requirement, never rewrite it, and add the work's slices to the model and the chart each with
`feature: <that feature>` and `intake: <slug>`, which is how the stages above the chart tell it is modelled and
charted. The board's **Model** and **Continue the build** buttons run exactly those two steps for it.

## Enter at the first incomplete stage

Read artifacts from disk rather than conversation memory and walk this ladder from the top. The entry stage
is the first one whose artifact is missing, empty, or still a placeholder — **including the stages upstream
of the slice loop**. State the entry stage and the evidence that selected it before changing anything, then
run that stage and every stage after it. Never rerun a completed stage merely to check. Where this project has
adopted a code index, a caller or blast-radius question is one call to it, by a route its block in `AGENTS.md`
names, and not a text search; grep is for words in documents.

**The checkout goes stale the way conversation memory does, so check the branch before the artifacts.**
Every signal the ladder reads — a slice's `status`, whether `examples.md` or `tasks.md` exists, the slice
graph — is a property of this commit, and a branch behind trunk reads exactly like a project where the work
was never done: a `/sail` fifty-seven commits behind wrote a second example map for a slice that had
shipped. So fetch and compare first — `git fetch`, then `git log --oneline HEAD..@{u}`, or against
`origin/main` where the branch has no upstream. Behind by anything, stop and say so rather than deriving:
the artifacts about to be read are not the project's current ones. The evidence line names the branch, its
head and its distance from trunk in the same breath as the stage. Where the fetch could not run — no remote,
or a remote this environment cannot reach — the line says *could not verify this checkout is current*, and
that never reads as *current*.

**And the commit is only half of what goes stale: run `{{make}} arrive` in the same breath as the fetch.**
The plans are in git and arrive with the clone; the loop's own record — what was claimed, what mark was
set, which question is open, which branch has work in flight — is in the deck logs, which git ignores and
which travel as `refs/slipwai/logs/*`. A checkout that has not landed them has the plans and none of the
history, which reads exactly like a project where nothing has been started: one run saw six slices as
unstarted that another machine had prepared that morning, rebuilt their work on trunk, and abandoned eight
worktrees nobody could reach. `{{make}} arrive` is one command and it is the difference between those two
readings. Where it could not run, the evidence line says *could not land what other machines wrote* — and
that never reads as *nothing has been started*.

{{ladder}}

Being invoked before any of this exists is a valid start, not an error: it means the entry stage is near the
top of the ladder. Step back to that stage and say so rather than reporting that the request came too early.
Never invent a principle, specification, event, command, stream, or slice to skip a stage — a missing
artifact is work to do with the user, not a gap to fill from context. A stage needing a real product
decision is a stop.

## Who runs each stage

`.specify/models.json` says which model each stage runs on, by role: `strong` where a stage decides what to
build or whether it was built, `fast` where the input is already fully specified on paper — a plan into
tasks, `examples.md` into tests and code, a mutation run. Before running a stage, read its line:

```sh
python3 scripts/agents/models.py implement   # keyed by the command the stage runs; `{{make}} models` prints them all
```

The line chooses the model; it does not require that model to inherit this session's context. Prefer a fresh
sub-agent whenever the stage can get all of its inputs from artifacts on disk. The stages in the table below are exactly that,
and each is a **named agent type** this project carries in `agents/`, projected into the installed harness by
`{{make}} agents` with its model and as much of its scope as that harness can enforce:

{{delegable-types}}

Every stage in that table is named for its purpose and then for the crew member who runs it, and every
stage that is not in it is named for the work alone — so the key says whether a stage has a delegate at all.
The gaps rung runs twice and only the pass after implementation is delegated — once per capability, at
*Capability gates* — while the pre-planning one, per slice, may have to ask a product question, which is the
whole reason a stage stays here. Any other conversational stage stays
here too, and has no type for that reason. There is one more type, `sail-slice-watch`, for a whole slice
rather than a stage: *Running ready slices concurrently* is where it is delegated, and it reads this section
from inside its own worktree to choose a model for each stage it then runs. The last three rows,
`decide-skipper`, `demo-hand` and `unblock-bosun`, are `/cruise`'s: the product owner, the actor and the one
who gets a blocked run moving, delegated only when that command is running this ladder on its own
(`commands/cruise.md`). Under `/sail` alone they run nothing; a person is the owner and the actor.

Delegate to the type by name. The type is the standing brief, so the call adds only the task, its contract and
the file manifest — it never describes the role again or restates the scope, and it does not give the delegate
conclusions. It may give it a map: which precedent to copy, which decision in `research.md` governs, which
helper already exists — a file and a section, which the delegate then opens and reads for itself. Naming where
a fact lives is a pointer and costs a sentence; asserting what it says is a conclusion, and a brief that asked
the delegate to read a decision itself and report what it says has caught what a brief that summarised it got
wrong. Where a brief offers a delegate more than one way of working, every permission is written into each
mode that has it, even at the price of a repeated paragraph: a fresh delegate reads a silence conservatively,
and the conservative reading is the expensive one. The page each type is written on is `docs/delegated-agent-safety.md`, the standing boundary every
delegation is held to: reference it, restate none of it (`AGENTS.md`, *Delegated agents*).

**A delegate does not inherit this session's code-index connection, and needs none.** Where `AGENTS.md`
carries a code index's extension block, three of the types above — `sail-converge-navigator`, `sail-gaps-lookout` and
`sail-adversary-privateer` — are exploration-heavy, and *what does this code not yet do* is a blast-radius question the
index answers. Delegate them as the table says: a delegate reaches the index by the routes that block names,
which are the shell's and the harness's rather than this session's, so its brief's first route is one it has.
It names the route that answered, and falls back to text search only when the index says there is none. Never
pass the parent conversation merely to carry the connection.

Delegate both when the line names another model and when the same strong model can run in a fresh context.
On a harness whose agent file names a model (`scripts/agents/registry.json`, `agentFile`) the type already
carries the one the table resolved; everywhere else set it explicitly through the mechanism the registry
names, and never accept that mechanism's implicit default. If the harness cannot start a fresh sub-agent on
the selected model, run the stage here and say why. Then read its result from disk the way every stage is
read. Either way the stage says, in one line, which type ran it, which model, whether it was delegated and
whether its context was fresh (`sail-implement-shipwright · model: sonnet · delegated, fresh context` ·
`sail-adversary-privateer · model: host · delegated, fresh context` · `model: host, current context — harness cannot
delegate`). Those lines make type, model and context measurable; a stage that switched any of them silently
cannot be compared with one that did not. Nothing about what a stage produces changes with who runs it — the
artifacts, gates and stops are the same — and a sub-agent that meets a product decision hands the
question back here rather than answering it.

A stage is not always one delegate. Before delegating implementation, read `tasks.md` for its `[P]` markers and
its *Parallel opportunities* section: the tasks command writes both, and they are the plan for what may run
alongside what — written by one half of this workflow to be read here, not decoration. Every unchecked `[P]`
task whose files are disjoint from the batch already running is a concurrent sibling, delegated in the same turn
with a manifest of its own — and so is a task with no marker whose manifest shares no file with the batch. The
marker is the tasks command's reading of production-code contention, and it under-reports: one slice's list
marked one pair concurrent, said of the rest "none, by construction", and left two pairs that shared no file
to run in sequence. The manifests are the artifact; read them, and let only an overlap with a running
sibling's files, or what the section rules out, keep a task waiting. How many rules one delegate is handed
— a task, a rule or a user story — and how many RED tests each cycle opens with are `.specify/sail.json`'s
two settings (*How implementation is delegated* below), said in the stage line and put on the record. What the
section rules out stays sequential whatever the markers seem to allow — a RED-GREEN-REFACTOR increment starts
from a green, committed suite, and two of them at once is the batched-tests anti-pattern with a `[P]` on it.
The siblings are `sail-implement-shipwright` delegates, and that type is where the rule they cannot infer for
themselves already lives: **no concurrent delegate writes `tasks.md`**. It is the one file every sibling would
otherwise contend for, so each reports which task it finished and this session ticks the checkbox.
**Tick each task when its delegate reports it, and commit the tick then**, not once for the batch: a list
ticked `0` to `13` in one commit is thirteen tasks the board could not show being done. Each delegate's own
commit opens with the slice's id and its task's (`GN2 T004: …`), which the board counts as it lands.

When several delegates form one batch, report once when the batch completes rather than once per delegate.
Verify their claims by spot-checking the recorded reproduction or RED evidence; do not repeat each complete
investigation in the host context. Do not re-investigate. **The spot-check is this session's, never a
reviewer's**: `sail-review-mate` reads the slice's whole diff once, after its examples are proven (the *Review and
reshape* rung), and a return sent to it instead is a review the rung did not ask for and a fix round the
slice pays for — one run paid eight of each for nine pieces of coding. **And what is integrated is a
commit, named by its hash in the return**: `sail-implement-shipwright` commits each green increment locally and
reports the hash, and this session takes that commit into the slice's tree — `git cherry-pick` or a merge
from the delegate's worktree — never files copied out of a working tree, which is how a host once took a
sibling's files while its next rule was still RED and spent a verification run on the mixture. A return
that names no hash while its tree carries edits is refused at the boundary by the `after-delegate` guard
(`scripts/agents/session.py`) and goes back to the delegate; `no commit` with a reason is the honest empty
return and is not refused. A delegate that was stopped has filed nothing:
everything in its stop notification is a lead, never a result, and a lead is re-run before it is written
anywhere outside this session. An adversary pass is the same kind of batch:
disjoint-manifest seams of one pass are concurrent `sail-adversary-privateer` siblings in one turn, and the host
writes the log after the batch rather than re-attacking. It records the type and the explicit model that
ran each seam in `specs/<feature>/adversary-log.md`, especially when seams use different models.

The table is the project owner's to change at any point, and it is read before every stage rather than once,
so a change takes effect at the next stage — and rewrites the agent types, which carry the model on every
harness that reads one from a file: `/model-delegation-settings implement=strong claude.fast=haiku` edits it checked
(`commands/model-delegation-settings.md`, over `python3 scripts/agents/models.py --set`), or edit the file by hand and let
`make check-agents` hold the shape. When the owner asks for a different model at a stage, `/model-delegation-settings` is the
change — not a note, and not a switch made silently in the delegation. Commit the file: the choice is versioned with the project, and `slipwai
migrate` merges a newer factory's table over it rather than replacing it.

{{stage-costs}}
{{implementation}}
{{budget}}
{{hook-points}}
## Once inside the slice

Start the slice from a green `make verify`. During implementation, take one RED-GREEN-REFACTOR increment per
task — one rule of the example map with its examples, where the map numbers its rules — run only the quickest
relevant tests in the same file or area, commit that increment locally, and keep
task checkboxes truthful. A local commit is not a push: it does not run the full gate and it does not start
CI. Do not push increment commits until every example in this slice's `examples.md` is proven by a passing
test (the *Demo* rung's `## Examples proven`). Before an increment that changes a
shared function, ask this project's code index what calls it and what the change reaches — by the route its
block in `AGENTS.md` names, loaded by name where the harness defers a tool — and name those callers in the
delegate's manifest; a project that has adopted none answers with a text search and says so.

When the tasks are done, go straight to the examples: record each of this slice's examples against the
test that proves it, from the unpushed slice branch, and have the slice's diff reviewed once. **Nobody is
stopped here, nothing converges, and no browser is opened.** Converge, the gaps trace, the design review,
the adversary pass and the hand's walk are the capability's — *Capability gates*, on its last slice's branch before
that slice merges — and the capability's acceptance follows them, usually several slices later: the hand's verdict,
or a person's under `demos: person`, is given on the whole thing rather than its instalments. No release mode changes that, `open` included. Only where `harbour.json` says `"readings": "slice"`, for a product whose merges
reach the actor at once, the slice converges and is traced by `/gaps` at the end of *Implementation*, the
hand walks its examples here as well and the push waits for its verdict, and a slice that widened
authorisation, identity or money is attacked before its push; the capability's converge, adversary pass and
mutation still run. With every example proven — and only then — a project that has adopted a code index
brings it up to the tree, then the full `make verify`, then the first push of those increment commits (and
the merge that lands them on trunk). That push is the integration boundary. A claim of `slice/<id>` at the start of the slice may still push a
lock ref from `main`; that is not the implementation.

**What the slice has done is said in its fairway's deck log, by command and never by hand.** A captain
reads those lines and nothing else, so each has a writer: `python3 scripts/agents/deck_line.py mark-set
--slice <id> --mark <mark>` once a contract the chart says this slice sets exists; `python3
scripts/agents/try_it.py seed --slice <id> --api <service>` for its story; and `python3
scripts/agents/deck_line.py demo --slice <id> --verdict <accepted|behaviour|implementation>` for the verdict
the run ends on. **Nobody walks a slice to write it**: once every example is under `## Examples proven`, the
verdict is `accepted`, with no `--by`, and it says the tests proved them. Only where `harbour.json` says
`"readings": "slice"` is it the hand's verdict, with `--by` and `--log` naming who walked it and the demo log
that records it. A mark
stands once it is set; the `demo` line is owed by every run a captain dispatches, because it is the one
that is true of this head. Never append to a `.jsonl` log yourself: a harness that judges each action
refuses a session editing the record it is judged by, and a refused line is a slice that is built and
cannot say so.

{{demo-stop}}

### After the examples are proven, and after the slice is done

With the examples proven and the review closed, run `/adversary` for the slice's trigger record: its
trigger table, written as `specs/<feature>/adversary-log/<slice-id>.md` and rendered into
`specs/<feature>/adversary-log.md` by `{{make}} decisions`, attacking nothing — `make check-decisions`
holds every done slice to that row. Only where `harbour.json` says `"readings": "slice"` is a record with the authorisation, identity
or money trigger `widened` attacked here as well: close that adversary benchmark entry after its findings
are triaged, and implement confirmed defects through failing tests, each in an `implement` entry. Then run
`make verify`. `commands/adversary.md` owns the trigger table and the decision, so do not make it here.
**The capability gates are not run here**: converge over the capability's diff, gaps over it, the design review, the capability's adversary
pass where a slice widened a trigger, `/mutation` and the hand's walk run once per capability, on its last slice's branch before that slice merges and before the demo
stop accepts it (*What the demo stop has to contain*) — the *Capability gates* rung says what this slice
records meanwhile, and what the last slice of a capability starts. The order holds when they run: the
adversary pass adds tests, and mutation measures whatever exists when it runs. Stop earlier only for a product decision or
unavailable input.

**A session a captain dispatched ends its turn at the two handovers its prompt names** — once `tasks.md` is
committed, and once the implementation is committed with its review findings closed. That is not ending the
loop: the captain starts the slice's next part at once, in a new session. Everything here about continuing
on the same run is said of a person's own `/sail`, and of a dispatched session between its handovers.

Once that evidence is clean, **continue on the same run**: mark the finished slice done —
{{done-marker}} — and confirm its
`plan.md`, `research.md`, `data-model.md`, `quickstart.md` and `tasks.md` are under
`specs/<feature>/slices/<id>/` with their relative links pointing at what they cite (they have been since it
was planned; a regular file still at the feature root is moved there now, and the canonical links dropped).
Then refill from the **ready** set as *Refill at every boundary* says — this is one of its boundaries and
not the only one — and re-enter the ladder at whichever stage each slice's own artifacts require, which is
usually its example map or its plan rather than the top. Do not wait to be invoked again.

**Ready-set selection** (which slices may start now, and whether this session takes one or all of them):

1. Read the slice graph — {{slice-graph}} — and which slices are **done**:
   {{done-marker}}. A slice with `plan.md` under `slices/<id>/` and no such mark is in
   flight, not done.
2. An open `CRITICAL` in `specs/<feature>/adversary-log.md` is the next slice, ahead of every ready
   product or method slice.
3. Otherwise **ready** = not done, every `depends_on` done. Which ready slices may run *together* is
   `parallel_ok_with`: `—` there restricts nothing, exactly as `—` in `depends_on` depends on nothing; a
   list names the siblings it may run beside; `each other` is its row's own slices; `alone` runs beside
   nothing. A fairway held to one slice by that column, with sessions free, is said on the board in those
   words — never shown as an ordinary *working* — and `make check-chart` refuses it without a decision.
4. If ready is empty, stop — the split is exhausted or every remaining slice is blocked.
5. If ready has one slice, claim it and take it.
6. If ready has several, **name the full ready set with each slice's state** —
   `python3 scripts/agents/clearance.py` prints it, and *Running ready slices concurrently* says what each
   state admits — split into *claimed* and *unclaimed* by the forge's `slice/<id>` branches, and start every
   unclaimed one in the band its state allows, in the same turn: a *preparation-ready* slice prepares, an
   *implementation-ready* slice implements. Nothing waits for its contract to be settled before preparing,
   because preparing is what settles it. Where the harness cannot delegate, claim the earliest in the
   ordered split for this session and leave the rest named, so another session can claim a sibling. Do not
   stop merely to choose among them unless the user asks.
7. **A fairway narrows all of the above.** Given one — `fairway=<name>` in this command's argument — ready is
   that fairway's slices and no other; the rest of the ready set is named as *another fairway's* and left.
   Given none, take the ready slices of every fairway nobody holds, and leave a fairway whose `held_by` names
   somebody else to them, naming its slices as *held*. *Fairways* below says where a slice's fairway is read
   from.

### Running ready slices concurrently

{{independence}}
So one session need not take one slice at a time. Fan out over the ready set when, and only when, the
four things below hold; the reference implementations of this method parallelise exactly this way, and
these are the primitives they add. The rules after them say how the fan-out is kept full, how a wait stays
local to the slice that is waiting, and what bounds it — each written down because a run followed the four
and still ran one slice at a time.

**It has clearance.** A ready slice runs alongside its siblings when every mark it steers by has
been set, and a mark is set when some slice wrote a `mark-set` line for it at its own first stage, in its
own worktree. So a sibling unblocks this slice by having **planned**, not by having merged — if a merge
were the signal, every fairway would wait on every other one, which is what version 1 did. **A view or an
automation steers by many marks and folds whatever exists**: it has clearance when one is set, and its
story (`try-it.json`'s `given`) gives the rest, so the screens and the engines — the things a person can
judge — are not the last rows of every fairway. On the event profile every mark is typed in `model.yaml`
before any slice runs, which is what a mark being set is *for*. A `state-change` and a `translation` still
wait for every mark they steer by.

Ask, never assume:

```sh
python3 scripts/agents/clearance.py           # every slice that may start now
python3 scripts/agents/clearance.py <id>      # whether that one may, and what it waits on
```

It reads `specs/<feature>/chart.yaml` for what each slice sets and steers by, and the deck logs for the
`mark-set` lines. **Never a status field**: in the first attempt `model.yaml` said `planned` for eight
slices that were built and merged, because the field was written at plan time and never reconciled. A log
line is written by the thing that did the work at the moment it did it.

**Clearance is a state, not a yes.** For every slice `clearance.py` answers with one of eight words and the
sentence that says why, and the state is what decides what happens next, so read the word and not the
colour: *blocked* (which marks, and who owes each); *migration-evidence-required* (the setter shipped before
marks were logged, or a crossing's hold still stands — *Migrated prerequisites* below); *awaiting-decision*
(a `question` line stands open against it, or its fairway is parked, and which siblings the answer would
unblock); *preparation-ready*; *implementation-ready*; *running* (claimed, and in which band); *awaiting-demo*
(its capability is due a person's demo, which only `demos: person` in `.specify/cruise.json` makes); *done*
(merged). A slice with no clearance is not a stop — it is a
slice whose turn has not come. Name what it waits on and take a cleared one. A mark the chart declares that
*no slice sets* is a different thing and is a stop for the host: `make check-chart` refuses that chart, and
the sentence clearance prints says so.

**Two bands, and clearance admits a slice to one of them.** *Preparation* is the example map, the contract
files its marks name, and the gaps pass before planning — the stages that end with the slice's own
`mark-set` lines. It needs clearance and nothing else. *Implementation* is the plan onward: tasks,
increments, the examples proven. It needs the slice's own marks set and no open question, which
is what *implementation-ready* means. This page used to say *run every ready slice whose contract is
settled*, and a slice settles its contract by preparing, so a host reading that waited on the one thing the
wait was stopping: two cleared slices with HTTP contracts still to decide sat idle for an afternoon while
their example maps, their route drafts and their gap reviews could all have been running. Preparation is
the band that *finds* the question; it is never the band that waits for the answer.

**Each slice is claimed.** A claim is a `slice/<id>` branch on the forge — nothing in the model changes,
so `check-model` learns nothing new. Claim by pushing the branch and expecting it not to exist:

```sh
git push --force-with-lease=refs/heads/slice/<id>: origin HEAD:refs/heads/slice/<id>
```

Rejected means another session got there first: skip to the next unclaimed ready slice, never retry,
never error. Read the claims back with `git ls-remote --heads origin 'slice/*'`; the board shows 🔀
*Ready* split into *claimed by* and *unclaimed*. A claim whose last commit is days old is reported as
stale, never silently taken — its owner may be mid-slice. Without a remote, the local branch is the claim,
and say so. A remote that is configured and cannot be reached is the other case, and it looks like success:
`ls-remote` fails, every slice reads as unclaimed, and that is exactly the answer that lets two sessions take
one slice. A failed read is reported as *claims could not be read*, never as *unclaimed*, and no slice is
claimed on the strength of it.

**Each slice has its own worktree and one delegate.** For every unclaimed slice the schedule starts, in
the same turn: claim it, give it a worktree (`git worktree add ../.<project>_slices/<id> slice/<id>`; on Claude Code
the Agent tool's `isolation: worktree` makes one — and a session a captain dispatched, with `SLIPWAI_BERTH`
set, is already standing in it, its `.slipwai/run/logs` the project's own, and makes no other), run `{{make}} preflight` in it — toolchains on PATH, build
caches writable, a localhost socket a test may bind, dependencies installed, the code index present where one
is elected — and fix what it reports here, once, before anything is dispatched: one run's delegates found
each of those in series, a dispatch and a host repair apiece, and none of it was about the product.
Preflight also answers whether this checkout can delegate **at all**: the delegate types are derived from
`agents/` and git ignores them, so a fresh clone has none and a session there is reading a method built on
delegates with nothing to call. That answer is a reading, not a judgement — `scripts/agents/harness.py
--can-delegate` is the whole of it.

**Then `{{make}} dispatch`, before any delegate is called.** It writes one line per slice to the
dispatch ledger under `.slipwai/dispatch/` — the slot, the worktree and the delegate, or *this session could
not delegate and here is the reason* — and it is committed, because a run that fanned out and a run that
took the ready set one slice at a time were otherwise indistinguishable afterwards except by reading a
transcript by hand. **Each slice's line is its own file, `.slipwai/dispatch/<feature>/<id>.jsonl`, and the
slice branch commits it** — written into the slice's worktree where one exists, and allowed there by
`check-slice-scope`, which holds a branch to its own file and no other — so the evidence rides to trunk in
the pull request that lands the slice. A line that had to reach trunk first, on a trunk that only moves
through pull requests, was a records pull request and a full CI run per line ahead of every slice it named,
and one file five branches appended to conflicted at its last line. `dispatch` also writes each started
slice's `claimed` line, so clearance counts it as running; `--slice <id>[,<id>]` narrows it to the slices
`/sail <slice-id>` names. Clearance reads the ledgers and git too: a slice with a `dispatched` line is running
until trunk merges its `slice/<id>` branch, and is done from that merge whether or not a `merged` line was
written. `{{make}} verify` refuses a commit naming a slice no line
accounts for, and so does the `pre-push` hook `{{make}} hooks` installs. Then
delegate the band its state admits to one fresh
`sail-slice-watch` delegate (`agents/sail-slice-watch.md`, the standing brief) with a manifest naming the
**band** — `prepare`, `implement`, or `whole` — the worktree, the slice's block of the model, its
`examples.md`, and the shared-surface rule below. A *preparation-ready* slice is handed `prepare`, and its
delegate returns at the slice's `mark-set` lines; the same slice, now *implementation-ready*, is handed
`implement` by a fresh delegate that enters at the plan. An *implementation-ready* slice nobody has prepared
— one that sets nothing, or whose marks a baseline recorded — is handed `whole`. That type takes no stage's
model, because *Who runs each stage* still chooses one stage by stage inside the delegate, where `[P]` tasks
still fan out to `sail-implement-shipwright`: the two levels nest. Inside one slice the stages stay strictly
sequential. A delegate that meets a product question writes a `question` line to the stream's deck log — one
log, under the chart's feature whichever feature the slice is of, which `$SLIPWAI_DECK` holds — `fairway`,
`slice`, `id`, `what` — records it in the slice's `plan.md`, and returns; the slice reads *awaiting-decision*
from that line until a `decision` carries the same `id`, and it is never guessed past.

**Refill at every boundary.** The ready set is not read once at the top and remembered. It is recomputed —
`python3 scripts/agents/clearance.py` again — at every one of these, and the free slots filled from what it
says: a delegate returning, prepared or proven; a `mark-set` landing in any log; a `decision` answering a
question; a demo verdict; a merge; a claim refused because another session got
there. Each of those changes what may start, and a host that revisits its siblings only when its current
slice is finished is a host whose siblings waited for nothing. **Where eligible work waits with a slot free,
say why**, in the line that names the ready set: the schedule's own reasons are the only ones there are —
no slot, claimed elsewhere, claims unreadable, harness cannot delegate, fairway held — and *I had not
looked* is not among them.

**A wait is local to the slice that is waiting.** A question stands against one slice. Under `/sail` the
person is the owner: put the question to them — the `question` line, the slice's `plan.md`, and the line
that names the ready set, which says exactly which slices the answer unblocks — and **keep going**: the
independent siblings' delegates are still running, the slots the blocked slice is not using are filled
from the ready set, and the answer is taken at the boundary it arrives at. A demo wait is the same shape:
*awaiting-demo* is the slice's own state and never a sibling's, and a sibling's implementation never stalls
behind a demo it is not part of. Merges stay ordered within a fairway, as *Fairways* says; order is a rule
about merging and not about starting.

**Count the whole tree, and read the two numbers as the two things they are.** A whole-slice delegate
carrying `[P]` tasks is not one agent: it is one plus `fanout` (`harbour.json`), and the slices running at
once are bounded by `boilers`, so the harness is asked for up to `boilers × (1 + fanout)` agents at the
fan-out's widest. `boilers` bounds slices; `fanout` bounds the delegates inside one slice; neither is the
other, and a run that read the slice number as the delegate number dispatched two where it had room for
three and then wrote that the harness disagreed with the configuration. `python3 scripts/agents/clearance.py`
prints both on its second line, with the slots left and the tree they add up to — read it there rather than
from memory. **Inside a running slice the same duty holds at every boundary**: a `[P]` task or a
disjoint-manifest sibling left undispatched while `fanout` has room has one of these reasons, said in the
stage line — an overlapping writer, a RED-GREEN-REFACTOR cycle in progress on the same files, a `question`
it waits on, the stage's budget, or the harness's own limit — and *I had not looked* is not among them,
there either. Hold the product to what the harness
can actually run at once — its own limit, where it states one — and lower `boilers` before `fanout`, since
a slice that cannot start costs nothing and a slice that starts and starves costs the retry. Browser-driven
checks are bounded separately, by `browsers`: several worktrees are still one machine, and five Playwright
runs on it are not five times faster, they are slow one run and flaky the next. A delegate about to run one
waits for a `browsers` slot, in split order, and says so in its own lines.

**Migrated prerequisites.** A slice that shipped before this project logged marks has no `mark-set` line
and no line at all, and a sibling steering by what it sets is not *blocked* — it is told
*migration-evidence-required*, and nothing is cleared on the done marker's word. Record the evidence once:
`python3 scripts/agents/clearance.py --baseline-marks` writes a `mark-set` line to the harbour log for every
such mark, carrying `provenance: baseline` and what it was read from, so a reader can always tell it from a
mark a stage earned; a second baseline is refused, and a slice finished since writes its own line at its
own first stage.

**The shared-surface rule**, which the delegates cannot infer and `{{make}} check-slice-scope` holds on
every `slice/<id>` branch: a slice's commits touch its own `specs/<feature>/slices/<id>/`, the feature's
cumulative artifacts (`spec.md`, `story-split.md`, `contracts/`, `checklists/`, its own adversary rows as
`adversary-log/<slice-id>.md`,
`people/` — one JSON file per person a story signs in as — and
each decision `/cruise` records during the slice as its own `decisions/D<n>.md`, with the two logs
`{{make}} decisions` renders from them), its own block of `model.yaml`
with the committed canvas `model.drawio` regenerated from it (`{{make}} model-drawio` — `check-drawio`
holds the canvas to the model, so a slice that advanced its block cannot pass `verify` without it) and, on the
event-modelling profile, the chart `specs/<feature>/chart.yaml` re-rendered the same way (`{{make}} chart`,
which `check-chart` holds to the model), the mockups, the code and tests of the service that owns it — one bounded context where the service holds
several — the context's events module *additively*, **new** migration files named by a timestamp
(`date -u +%Y%m%d%H%M`, so two slices never mint the same name), a **new** ADR under `docs/adr/` at
`Proposed` (never an edit to one that stands), the composition root, its own flag's declaration in
`infra/service/flags.auto.tfvars` — additively and seeded `off`, in the same change as the code that reads it
— and its own dispatch ledger file. `scripts/check-slice-scope.py` is the exact list. Nothing else —
`Makefile`, `project.json`, the workspace's root manifests, the local services' files under
`docker/`, `scripts/`, `skills/`, `agents/`, the other docs — is a slice's to write. **The manifest and lock
of the service that owns the slice are that service's code, and are the slice's**: a dependency or a build
step it needs goes there in the same change as the code that uses it, and is never handed back. **So is
the workspace's one lock at the root**, where the workspace keeps it there (`package-lock.json`,
`pnpm-lock.yaml`, `uv.lock`): add the dependency to the service's manifest, run the package manager, and commit
the lock it wrote with the code that uses it. A lock is derived, so where two slices' locks meet the
harbourmaster takes trunk's and writes it again from the merged manifests; nobody resolves one by hand. For the
rest: a delegate that needs one of them hands the need back here, and it lands on `main`
before the fan-out or between merges. **A hand-back that names a file is a need, not a note**, and the fleet's mender lands it wherever a
slice may not write, but for a gate, the cloud under `infra/`, and another slice's work:
under `/cruise` it is a `told` with `needs`, one item per thing that has to change, each with a `check`
wherever trunk can prove it landed — a dependency is `text:<manifest>:"<package>"`, a realm user is
`text:<realm file>:"<username>"`, a flag line is `text:.env.example:<KEY>=` — written with
`python3 scripts/agents/fleet.py tell <fairway> --need '<what>' --plain '<plain>' --check <check> <message>`.
**Every need carries a `--plain`**, in the order of the `--need`s: one or two sentences in plain English
saying what is wrong and why it matters, for a person who reads only the board — no paths, identifiers or
line numbers, held to the rule a decision's **In short** is held to, and refused without one. The board leads
with it and keeps `<what>` under *Details*, and says who acts: the mender, the slice's own merge, whoever
decides, or a person and why. The
harbourmaster ticks each need against trunk as it ticks a park's, the board groups it by need, and a slice that ships a stub around the need still ships with the need open against it,
which is what keeps a merged slice's dark story from reading as finished. Where the need is why the slice's story cannot
seed yet, add `--slice <id> --dark`: the line then names the story it keeps dark, and the harbourmaster
merges a slice with a story only on a `seeded` line or on that hand-back — never on one about something else.
**A story that cannot seed for want of a seed door is the fleet's to mend, never a person's**: the project builds
its own door as a `seed-<service>` target in `project.mk`, the project's own Make file beside the Makefile and
never included by it, with the check Try it's *no seed door yet* names, and the mender lands it. A language
package's next release is not something a slice waits on.
**A slice that reaches the wall it handed back does not park for a person**: where it must wait, its park names
the same need with the same `check` and `by: fleet`, so the harbourmaster clears it the moment trunk has it. The canonical slot at the feature
root is a link, never committed.

**A hand-back that needs the slice's own code is a patch, and it lands with the slice.** A need goes to the
mender, which lands it on trunk on its own and usually before the slice merges — so a change that names
the slice's code, or reads what only its branch holds, fails there, and one that lands first can fail the
full gate without the slice. Write it instead as a patch in the slice's own record,
`specs/<feature>/slices/<id>/handback/<name>.patch`: make the change in the berth, `git diff -- <paths> >`
that file, put the reason in a line or two of prose above the first `diff --git`, put the change itself
back (`git checkout -- <paths>`), and commit the patch. At the slice's merge the harbourmaster applies
each one on the slice rebased onto trunk and runs the one full gate over both: both land, or neither does,
and a patch that no longer applies is refused with the slice, to write again against the rebased branch.
A patch that touches a gate (anything the mender may never change) or the cloud under `infra/` (but for its
own flag's declaration) is not applied — the `granted` line names it as `withheld` — so those stay a need
for a person, raised as above. A prose need stays right for what cannot be a patch: a secret, a grant,
another slice's merge, or a change the slice does not depend on.

**A product or model decision is a question, not a need.** A follow-up slice, an event's name, a change
to the chart, the model or the split is not a change for the mender to land: it needs somebody to decide
it. Hand it back with `--check decide` (with `--slice <id>`), or as a need checked in the chart or the
model, which is read the same way: `fleet.py tell` also writes it as a `question` against the slice, so the
skipper decides it under `/cruise` and the person under `/sail`, and the `decision` that answers it ticks
the need. The mender never takes one.

**An ADR waiting to be accepted is neither.** One this slice wrote stays `Proposed`: build on it, merge with
it, and leave its acceptance to the person who reads the list of proposed ADRs afterwards. Never hand back
*accept or reject ADR NNNN*, as a need or as a decision, and never stop for it — nobody on a run may accept
one, so the slice would wait for a person and hold every slice that depends on it. `fleet.py tell` refuses
such a need. **A need that is another slice's merge** carries `--check merged:<slice>` and is the fleet's to
tick: the harbourmaster meets it when that slice lands, and nobody is asked.

**Prove on the slice branch, then verify, then push.** As delegates report their examples proven, check each slice's
`## Examples proven` from its unpushed worktree in split order — never from `main`, never by pushing increment
commits first (and, only where `harbour.json` says `"readings": "slice"`, have the hand walk it there). A claim may already have
pushed a lock ref from `main`; leave the increment commits local until every example is proven. Then: bring
the code index up to the tree if the project has adopted one, `{{make}} verify` green, then push the slice's
commits and merge into `main` in split order — never in finishing order. That is the first implementation
push, and it is what starts CI. The last slice of a capability ran that capability's gates on its branch before this merge (*Capability
gates*); once it has merged the hand's verdict accepts the capability, or, under `demos: person`, the capability is *awaiting-demo*
for a person; its siblings are not. The composition root and the cumulative
artifacts are where two merges meet, and split order is what makes those resolutions predictable;
regenerate the Mermaid diagrams (`{{make}} model`) after a merge, never in a branch, and the canvas
(`{{make}} model-drawio`) after each merge as well, taking both sides' blocks. A slice's closing work — its trigger
record, its done mark and `{{make}} verify` — is done on its own branch once its examples are proven, before the
push, and a sibling never waits on another's; the gates are
the capability's, once, on its last slice's branch before that slice merges. Delete the
`slice/<id>` branch once the slice has merged: the claim is spent.

**Where the harness cannot delegate**, run one slice at a time here — claim the earliest in split order,
name the rest — and say so in the line that says which model ran (`harness cannot delegate`). **That is a
reading and never a judgement**: `{{make}} dispatch` has already asked
(`scripts/agents/harness.py --can-delegate`), written the answer and its reason into the ledger, and
marked the earliest *taken-here* and the rest *left-named*. Thirty of the registry's thirty-six harnesses
cannot delegate at all, so this is the ordinary path rather than the rare one — which is exactly why it is
recorded rather than asserted. A run that decided this for itself, wrote no line and pushed eighteen
commits to trunk is what the ledger exists to make impossible to mistake for the other thing.

**And at every boundary, `{{make}} depart`.** A slice marked done, a demo accepted, the turn ending: push
this machine's deck log and in-flight branch so the next session — on another machine, in the cloud, under
another harness — lands them with `{{make}} arrive` and reads the same loop. Work that never departed is
not merely unclaimed but unreachable, and the machine that holds it may be one nobody opens again.

### Fairways

A **fairway** is one bounded context's slices, in split order, held by one at a time: a person, a `/sail`
session, a captain on another machine. Two fairways share nothing but **marks** — the contracts one sets and
another steers by — so a slice in one merges and demos without waiting on a slice in another, and a second
person or machine joins the work by taking a fairway rather than by racing for the next slice in one list. A
project with one context has one fairway, and nothing in this section changes for it.

**The chart names them, and nothing else does.** `specs/<feature>/chart.yaml`'s `fairways` block has one
entry per fairway — its context, its service, and the paths it owns — and each slice's entry names the
fairway it belongs to. `/chart` writes that on the standard profile and `{{make}} chart` renders it from
the model on the event profile. The split's `## Fairways` table is **read from the chart**, never typed
beside it: a second place to say which fairway a slice is in is a second place for it to be wrong, and the
one that is wrong is always the one somebody typed. A slice whose work straddles two contexts is two slices,
or a boundary question for the chart, and never one slice in two fairways.

**The block's order is which fairway goes first**, and it is a decision like the split's own. Where there
are fewer berths than fairways — `boilers` in `harbour.json` — the fairways at the top of the block are the
ones whose captains are lit, and a scarce slot goes to the earlier fairway's ready slice. Across fairways
only: inside one, the split's order is the whole rule, which is what keeps the merge order predictable.
`fairways` in `harbour.json` moves a stream up while a run is going — `slipwai telegraph --set
fairways=billing` — and it moves the names it holds to the front and nothing else, so a stream is never
stopped by a setting that forgot to mention it. A captain whose fairway drops below the lit line finishes
the slice it is on, writes `yielded` naming the fairway that displaced it, and exits; the harbourmaster
lights the one that came above the line on its next pass. Ringing the telegraph never changes this: a run
slowed down at four o'clock has not changed its mind about which stream matters.

**A session takes one fairway, or every free one.** `/sail fairway=<name>` confines the ready set to that
fairway. Given none, a session takes the ready slices of every fairway nobody holds. `held_by` in the split's
table is routing, not a lock: whoever is named there gets that fairway's slices left alone, and the board
shows them as held; the claim is still the `slice/<id>` branch, so two sessions on one fairway are two claims
and the mutex holds. **The column is rendered from `refs/slipwai/claims/<fairway>` and nothing writes it by
hand** — a name typed into the row does not survive the next `make decisions`, which writes what the refs
say. `make check-rendered` leaves the column alone, since the refs move while a fleet runs. A person takes a fairway the way a captain does: `python3 scripts/agents/claims.py --take
<fairway>`, which is a push a second taker cannot win, and `--release` gives it back.

**Merges are ordered within a fairway and not across.** Inside one, merge in split order as *Running ready
slices concurrently* says. Across fairways, merge as each is accepted, whichever finished first. **The
fleet's captain is the one exception inside a fairway**, and only for slices it ran abreast: each merges as it
passes its gate, one at a time through the harbourmaster's queue, which rebases it onto the trunk the last
one left and gates it there — so the predictability split order bought is bought instead by the queue, and
a sibling waiting for a slower one's merge would be a sibling parked for nothing. The
composition root and the cumulative artifacts are where two merges meet and the second takes both sides; the
events module grows additively for exactly that reason, because the merge of two additions is a union. The
decisions and adversary logs are not merged at all: each entry is its own file, so two slices never write one,
and a conflict in the rendered `decisions.md` or `adversary-log.md` is answered by taking either side and running
`{{make}} decisions` — never by keeping both by hand, which drops the lines the two endings share. A
real conflict in a mark is a contract change: stop both fairways for the host, never resolve it in a branch.
A fairway's release flag is its own, and `check-slice-scope` refuses a branch that touches a path another
fairway owns, so the boundary is held rather than remembered. The board's lines are grouped by fairway where
there is more than one, each with its own `N of M` and its `held_by`.

The stops are a required product decision, an input that is genuinely unavailable, a split with no ready
slice left in it, and the next slice's own demo. **A slice having finished is not one of them.**

Demo feedback re-enters the ladder at the stage that owns the change, which may sit well above the slice
loop. Re-derive the entry stage from artifacts instead of assuming the loop resumes where it paused.

**A capability — and a slice, where `harbour.json` says `"readings": "slice"` — is walked twice at most** — `walks` in `harbour.json`, two where it names none:
the walk, and one more to see that what it sent back was put right. After the last one allowed, nothing is
walked again for a finding that is not critical: fix what a test can prove fixed, stow the rest in the
capability's `specs/<feature>/capabilities/<capability>/stowed.md` — one row each in the careen's shape, *From*
`demo`, with the screenshot or example that shows it; never in `fairways/`, which the harbourmaster writes from
that record when the slice merges — and record the verdict
with `python3 scripts/agents/deck_line.py demo --slice <id> --verdict accepted --stowed <how many>`. A finding
is critical where an example fails, where something stops the actor finishing what they came to do, or
where data is lost or shown to the wrong person — and then the next walk is opened saying so, `python3
scripts/agents/benchmark.py start <dir> demo critical="<what is critical>"`, which is the only way
`benchmark.py` opens a walk past the bound. Where a message sits, a control's label and where the focus
lands are findings worth fixing and are not that. What a person sends back at their own demo is always worth
another walk, opened the same way with their words.

<!-- section: push-check -->
### Before you push, name the release constraint

A push to `main` is a production deploy here: `verify` passes, `deploy.yml` applies staging, smokes it,
applies production and smokes that, with nobody in between. So the last thing before pushing is to say, in
the turn that pushes, what holds this change back from the actor. That follows from the mode the slice's
*Release constraint* rung read (`python3 scripts/agents/release_state.py`) and wrote in its plan. Under
**open** nothing holds it back and nothing has to: nobody uses the product yet, so say that and push, and
ask nobody. Under **keystone** the capability's entry point holds it, until the capability's last slice
wires it. Under **flagged**, and where no state is recorded, a flag does — name the flag key, and that it
is `off` in both environments.

**Under flagged, if nothing does — no flag, or a flag that is already on — stop and ask the user to confirm
that this is a release they want now.** Do not push and mention it afterwards, and do not decide on their behalf that the
change is small enough to be safe: there is no later gate at which somebody would catch it, which is the
whole reason the question is asked here. A refactor with no actor-visible behaviour is not a release and
needs no flag; say that it is one, rather than saying nothing.
<!-- end section -->
