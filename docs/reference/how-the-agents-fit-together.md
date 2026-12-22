# How the agents fit together

**Only the harbourmaster moves trunk. Every other agent coordinates by writing lines to logs.** No agent
calls another. A captain notices a new line the next time it reads the logs, and so does the board. That is
why a run can be stopped, moved to another machine and read afterwards: everything that happened is a line.

This page is the map. The rules each part follows are on their own pages:

- [The fairway, the captain, the harbourmaster](fairways-and-captains.md) says who holds what.
- [The deck log and the harbour log](the-logs.md) lists every line kind and the fields it carries.
- [Clearance](clearance.md) says what lets a slice start.

## From a document to trunk

```mermaid
flowchart LR
  you([You, on the board]) --> draft[Draft] --> board[Storyboard] --> model[Model] --> launch[Launch: chart + split]
  launch -->|you cast off| cast[Cast off: publishes the plan to trunk]
  cast -->|one per fairway| capA[Captain: fairway A]
  cast --> capB[Captain: fairway B]
  capA -->|claims, cuts a berth, dispatches /sail| s1[Slice session in its berth]
  capB --> s2[Slice session in its berth]
  s1 -->|delegates stages| del[Delegates: quartermaster, shipwright, review-mate, demo-hand, ...]
  capA -->|request merge| hm[[Harbourmaster: one per machine]]
  hm -->|granted| capA
  hm -->|rebase, make verify, push| trunk[(Trunk on the forge)]
  hm -.->|red trunk| mender[Trunk mender] -.->|fix forward or revert| trunk
```

**Before the split, the board runs one session per stage.** Draft, storyboard, model and launch are each one
agent session, started by the board over the Agent Client Protocol where the harness has a proven launch,
and in print mode where it has not. Launch writes the chart and the split. Casting off publishes the plan to
trunk (`published.py`) so that every slice's worktree has it, then starts the fleet.

**From the split on, the fleet runs on its own.** There is one harbourmaster per machine and one captain per
fairway. A captain claims a cleared slice, cuts a berth for it (a worktree on `slice/<id>` with its own
ports and database), and dispatches `/sail` into it. The slice's session delegates its stages to named
agents. When the slice's gate is closed, the captain asks the harbourmaster to merge. The harbourmaster
merges one slice at a time: it rebases onto trunk, runs `make verify`, pushes, and writes `granted`.

## Who is who

| Who | What it does | What it may never do |
|---|---|---|
| Stage session | Runs one stage for the board and writes project files. A stage that needs a person ends its reply on `parked: <what they decide>` | Write a park into a log, or claim a slice |
| Harbourmaster | Allocates berths, gates and merges one slice at a time, watches trunk's CI, clears parks whose needs are met, sends the mender. The only process with credentials | Choose what to build, or change a gate to pass |
| Captain program | Reads the logs, gives clearance, claims slices, cuts berths, dispatches runs, holds each run to its gate, parks a slice when a run ends without it, asks for merges | Merge, hold a credential, or write the harbour log |
| Captain agent | Optional. Makes a few of the captain's choices: what starts next, retry or park, a stuck slice, where a person's words go. It acts only through signed orders, and the program checks each one | Run a shell, or answer a product question unless `captain.answers` is on |
| Driver | Holds a slice's session open across turns over the Agent Client Protocol. The only writer of its conversation thread | Allow a write outside the berth |
| Slice session | Runs the `/sail` ladder in its berth and writes its deck lines through commands: `deck_line.py`, `try_it.py seed`, `fleet.py tell` | Merge, or append JSON to a log by hand |
| Trunk mender | A session sent when trunk goes red, to fix forward or revert on its own branch | Merge, or touch scripts, hooks, the Makefile or the gates |

The captain agent is on where `harbour.json` says `captain.agent: true`, which is the default for a new
project, and the harness has a proven launch. Where it is off, silent or refused, the program's fixed rule
decides.

## Where the lines go

| Log | Where it is | Who writes | Who reads |
|---|---|---|---|
| Deck log, one per fairway | `.slipwai/run/logs/<feature>/<fairway>.jsonl` | The captain program writes its own kinds. Sessions write through `deck_line.py`, `try_it.py` and `fleet.py tell`. The board writes what a person does | That fairway's captain, the harbourmaster, the board |
| Harbour log, one per machine | `.slipwai/run/logs/harbour/<machine>.jsonl` | Only that machine's harbourmaster | Every captain, the board |
| Conversations | `.slipwai/run/talk/<fairway>/<slice>/` | Signed messages into `inbox/`; the driver writes `thread.jsonl` | The driver, the captain, the board |
| Captain-agent events | `.slipwai/run/events/<fairway>/` | The captain program writes a choice; the agent answers with signed orders | The captain agent, the captain program |

**A line no reader can read stops that reader at that line.** That is deliberate: a board folded from a log
with holes in it is confidently wrong. It is also why a session never appends JSON to a log by hand. Every
line a session owes has a command that checks it before writing it.

## Which line, written by whom

| Line | Log | Written by | What it does |
|---|---|---|---|
| `question` | deck | A slice's delegate, the chart stage through `deck_line.py question`, or a hand-back that needs a decision | Holds the slice as awaiting a decision until a `decision` carries the same `id`. Under `/cruise` the skipper answers it |
| `parked` | deck | The captain program, from how a run ended: its gate missed, a question open, a limit, or the session's own `cruise: parked:` line | Holds that slice, or the whole fairway for a limit. Carries a cause, needs, and a plain sentence for a person |
| `park` | harbour | The harbourmaster: a copy of each `parked`, and a red trunk it cannot explain | The cross-fairway view. A `park` line in a deck log is refused by every reader |
| `told` | deck | A person, through the board, Go ahead or `/cruise-tell`; a slice handing something back through `fleet.py tell`, with `needs` | A person's `told` after a park clears it. A hand-back's needs are ticked against trunk |
| `decision` | deck | A person, a stage through `deck_line.py decision`, the captain or its agent | Closes the question with the same `id`. Unread ones count toward the decision ceiling |
| `need-done` | deck | A person ticking one need on the board | Answered by `need-met` |
| `mend-again` | deck | A person, on the board | Lets the trunk mender try a hand-back's needs again |
| `read` | deck | The board, when a person marks something read; the captain, after acting on a message; a session through `deck_line.py read` | The receipt for a `told` or a `decision`: proof it was seen |
| `need-met`, `cleared`, `told-met` | harbour | The harbourmaster | One need met; a park over; every need of a hand-back met |
| `claimed`, `dispatched`, `stopped`, `noted` | deck | The captain program | A slice started; a run counted; a stop the next lighting carries on; news about the captain agent |
| `mark-set`, `demo`, `accepted` | deck | A slice session through `deck_line.py` | A contract published; the demo's verdict; a capability accepted |
| `seeded` | deck | `try_it.py seed --slice` | The slice's story ran green against its berth |
| `stowed` | deck | A slice session through `deck_line.py stowed`, beside the rows it writes in the capability's `stowed.md` | Work left for the fairway's careen. The harbourmaster carries the rows into the careen when the slice merges |
| `request`, `granted`, `merged` | deck, harbour, deck | The captain, the harbourmaster, the captain | The merge: asked for, gated and pushed, recorded |

## How a wait opens and closes

```mermaid
sequenceDiagram
  participant S as Stage or slice session
  participant C as Captain
  participant H as Harbourmaster
  participant P as You, on the board
  S->>S: meets what only a person can decide
  alt a stage
    S-->>P: reply ends "parked: ...", and nothing is cast off
  else a slice
    S-->>C: reply ends "cruise: parked: ...", or its gate is missed
    C->>C: writes parked, with a cause and needs
    H->>H: copies it as park
  end
  P->>C: told, decision, or need-done
  H->>H: need-met, then cleared (or told-met)
  H-->>C: lights the captain again
  C->>S: dispatches the slice again
```

**A park is the only thing that stops work for a person.** *Waiting on you* shows open parks, hand-backs with
unmet needs, open questions and a red trunk. A park caused by a limit, or one with an `until` still ahead,
waits on the harness and does not show there.

**A wait closes on a receipt, never on an assumption.** The harbourmaster writes `cleared` naming the
fairway and the park's own instant, so one answer cannot close two waits. Over the decision ceiling, except
under `/cruise`, a person's `told` is held and clears nothing until the unread decisions are read.
