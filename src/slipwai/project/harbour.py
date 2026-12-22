"""`harbour.json`: the numbers a run is held to, in the project rather than in anybody's head.

The experiment spent 104 hours and, at its worst, hundreds of millions of input tokens on one slice, with
nothing anywhere saying what too much was. A stage that has no budget cannot be over one, so the only
signals were a person noticing and the bill arriving. Both are late.

So every bounded thing a run does gets a number here: how long a stage may take and what it may spend, how
severe a finding has to be before it stops a merge, how many decisions may go unreviewed, and how long any
wait may last. They are in the project, versioned with it and visible in a diff, because a number in a
prompt is a number nobody can find afterwards and a number in somebody's head is not a number.

**What happens at a budget is stowing, not stopping.** A stage that runs out writes what is left into its
capability's `stowed.md`, which the harbourmaster carries into the fairway's careen at the merge, and goes
on, and the slice merges. The exceptions are the ones that would be dishonest: work
above the severity bar parks for a person instead, and nothing CRITICAL — nor any finding of a never-stowed
kind (`careen.NEVER_STOWED_KINDS`) — is ever stowed. That ordering is the
whole point — the first attempt's alternative was carrying gaps into the next slice, where a slice that
inherits one pays for it without having chosen to.

**These are defaults, and defaults are the thing most likely to be wrong.** They are written where a person
can change them for exactly that reason. Slice 7.3 adds the telegraph on top: named positions that set
several of these at once, so a person rings `half-ahead` rather than editing six numbers. The numbers stay
individually settable underneath it, which is the point of them being a file. The severity bar is not one
of the telegraph's: it is written here as its own setting, MEDIUM, and only `--set bar=…` moves it.
"""
from __future__ import annotations

import json

from ..telegraph import BAR, settings
from .careen import NEVER_STOWED_KINDS, ROW_HEADER, RULE, careen_path, never_stowed_list, stowed_path

CONFIG = "harbour.json"
#: Where a fresh harbour's telegraph starts. Not `full-ahead`: a first run is the one nobody has watched yet,
#: and the position that spends most is a strange place to begin.
START = "half-ahead"
#: Wall-clock minutes and thousands of work tokens one stage may take. Per stage, because a converge and
#: an implement are not the same kind of work and one number for both would be wrong for each.
STAGE_BUDGETS: dict[str, dict[str, int]] = {
    "default": {"minutes": 30, "tokens": 400},
    "example-map": {"minutes": 20, "tokens": 200},
    "gaps-lookout": {"minutes": 20, "tokens": 200},
    "plan": {"minutes": 30, "tokens": 300},
    "tasks-quartermaster": {"minutes": 15, "tokens": 150},
    "implement-shipwright": {"minutes": 90, "tokens": 1200},
    "converge-navigator": {"minutes": 30, "tokens": 400},
    "review-mate": {"minutes": 25, "tokens": 300},
    "adversary-privateer": {"minutes": 40, "tokens": 500},
    "mutation-shipworm": {"minutes": 60, "tokens": 200},
}
#: How many decisions may stand unread by a person before a fairway parks. The experiment reached 125
#: decisions with 105 of them never reviewed, which is not a record of judgement, it is a backlog of it.
DECISION_CEILING = 10
#: Minutes a wait may go with nothing written to the harbour log — waiting for a mark, for a person, for a
#: lock — before it becomes a `parked` line with a reason. In the first attempt a wait with no bound was
#: indistinguishable from a run that had stopped. What it is a bound on is *silence* and not elapsed time:
#: a harbourmaster answering a merge is on the far side of a rebase and the project's whole gate, which is
#: a different length on every machine, so a clock started at the request measures the gate rather than the
#: harbour's health. Any new line restarts it; a harbour that has stopped writing is what it still catches.
WAIT_BOUND = 60

COMMENT = (
    "What this run is held to. `stages` is minutes and thousands of work tokens per stage — uncached input "
    "plus output, the tokens the work cost rather than the context re-read on every turn — `default` for "
    "any not named; `scripts/agents/benchmark.py` prints what is left at every `start` and says over budget "
    "at every `end` that passed one. `bar` is the severity at or above which a finding must close before the "
    "merge; below it a finding is stowed into the fairway's careen and the slice merges, and nothing "
    "CRITICAL is ever stowed, nor whatever its severity a finding of the kinds "
    + ", ".join(f"`{tag}`" for tag in NEVER_STOWED_KINDS) + " — " + RULE.lower() + ". The bar is its own "
    "setting and no telegraph position moves it: `slipwai telegraph --set bar=HIGH` changes it. "
    "`decision_ceiling` is how many decisions may stand unread before a fairway "
    "parks. `wait_bound` is how long a wait may go with nothing written to the harbour log before it is a "
    "parked line with a reason — a bound on silence, so a harbourmaster that is writing is waited for. "
    "`attempts` is how many times a captain may re-dispatch `/sail` for one slice — a demo sent back is a "
    "retry, not a park — before the fairway parks naming what is still missing. `walks`, two where it is not "
    "named, is how many times one slice or one capability is walked at its demo: after the last, what is not "
    "critical is fixed or stowed and nothing is walked again. `readings`, `capability` where it is not named, "
    "is whether converge, the gaps trace, the design review and the hand's walk run once over a whole "
    "capability or over every slice as well (`slice`) — for a product whose merges reach somebody at once. "
    "`browsers` is how many "
    "browser-driven test runs may be in flight on this machine at once, whichever worktrees they are in — "
    "several berths are still one machine's CPU, and the symptom of too many is a suite that is slow one "
    "run and flaky the next. `captain` says whether each stream's captain is an agent choosing over the "
    "program (`agent`) — which slice starts next, what follows a missed gate, what to do about a stuck slice, "
    "where something said to the stream goes — where its session can be held over the Agent Client Protocol, "
    "and how many seconds it has for each choice from when that session is ready (`bound`) before the "
    "program's own rule decides. `answers` lets it answer a slice's mid-turn question, each answer a decision "
    "for a person to review: off by default, because no program can tell an operational question from a "
    "product one and under /cruise nothing bounds what it answers. `ci` is how the "
    "harbourmaster asks the forge whether trunk is green before it grants any merge: absent means `gh` "
    "where it is installed, a list of words is a command for another forge with `{trunk}` and `{limit}` "
    "filled in, and `off` says not to ask — which reads as unverified and never as green. Change "
    "them here, or ring the telegraph — `slipwai telegraph slow-ahead` sets the group, `slipwai telegraph --set "
    "boilers=2` sets one, and `slipwai telegraph` shows where it is."
)


def harbour_config() -> str:
    """`harbour.json` as generated: the defaults, and the comment that says what each one holds."""
    # The telegraph's own numbers, from the position a fresh harbour starts at, so one file holds every
    # number a run is held to and `slipwai telegraph` has something to ring from the first generation.
    document = {
        "_comment": COMMENT,
        "v": 1,
        "position": START,
        "stages": STAGE_BUDGETS,
        # A new project's stream captains are agents over the program (`scripts/agents/captain_agent.py`), where
        # their sessions can be held over the protocol; an existing project is never switched by migrating.
        "captain": {"agent": True, "bound": 60, "answers": False},
        # The bar is its own setting and not a position's number, so it is written by name — the
        # telegraph's default, which no ring moves.
        "bar": BAR,
        # Last, so the file matches the position it declares exactly. `decision_ceiling` and `wait_bound`
        # are the telegraph's rows now, and `START`'s are the constants above — written once here rather
        # than twice, because two sources for one number is how a board starts lying.
        **settings(START),
    }
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def budget_section() -> str:
    """The `/sail` section that says what a stage does when it reaches its budget."""
    return f"""### When a stage reaches its budget

Every stage has one, in `{CONFIG}`: wall-clock minutes and thousands of **work tokens** — uncached input
plus output, the tokens the work itself cost. Not all input: a budget on all input measured the context
re-read on every turn, and a long host context spent its 1,200k in a few turns of nothing while nobody
looked. A stage that reaches either does **not** keep going, and does not quietly hand its leftovers to the
next slice. It stows.

**The number is read at every bracket, not remembered.** `python3 scripts/agents/benchmark.py start` prints
the stage's budget and what the slice has spent of its bunker; `end` says *over budget* when the stage
passed either number, and writes it on the entry. Under `/cruise` the captain also ends a stage whose log
has gone silent for its minutes; under `/sail` those two lines are the control, and a session that reads
*over budget* stows before the next rung's `start` rather than after it.

1. **Write what is left into the capability's record** — `{stowed_path()}`, the capability the
   chart puts the slice in, one row per item in the careen's shape (`{ROW_HEADER}`), each saying what is
   wrong and what closing it would take, with `budget` as the row's *From* and `open` as its *State*.
   Never into `fairways/`: the careen is shared by every slice of the stream, so a slice may not write it
   (`check-slice-scope`), and the harbourmaster carries the record's rows into
   `{careen_path('<name>')}` when the slice merges.
2. **Say so in a `stowed` line**, by command and never by hand: `python3 scripts/agents/deck_line.py stowed
   --slice <id> --from <stage> --what '<how many items; the budget, and what was spent>'`.
3. **Go on.** The slice continues to its next rung and may merge. Stowed work is the careen's, and the
   careen is the fairway's last slice, which its captain starts once every planned slice is merged.

Three exceptions, and they are the ones where stowing would be dishonest:

- **Anything at or above the severity bar parks for a person** instead of being stowed. The bar is
  `{CONFIG}`'s `bar` — `{BAR}` where it names none — and the point of a bar is that what is above it does
  not get deferred by a clock. It is its own setting: ringing the telegraph faster never raises it.
- **Nothing CRITICAL is ever stowed**, whatever the budget said. Data of one actor reaching another, or an
  actor gaining a role, is the next slice.
- **{RULE}.** A finding of one of these kinds is never stowed, whatever its severity, whatever the bar and
  whatever the budget said; it parks or is fixed exactly like a finding above the bar, and its finding
  carries `kind: <tag>` so the careen can see why it is not on the list:

{never_stowed_list("  ")}

**Say the number, not just that it was reached.** The `stowed` line and the careen rows record what the
budget was and what was spent, because a budget that is hit every time is a budget that is wrong, and
nobody can see that from the word *stowed* alone.

In the experiment no stage had a budget, so no stage was ever over one: 104 hours and hundreds of millions
of input tokens on a single slice, with the only signals a person noticing and the bill arriving.
"""
