# Phase 27: every stop on the board is a conversation with the agent that owns it

Written 2026-12-15, from one project's board. Its *Waiting on you* list held six items under *Tidy up*. The
first asked a person to open two levels of Details, work out what "chart D41 (1)'s quest device entry on trunk
in the quest fairway" referred to, press Done beside the right line, and otherwise run
`python3 scripts/agents/fleet.py tell reminders --slice REM13 "<your answer>"` in a terminal. The owner's
ruling: all interaction is through an agent, every agent can be talked to, and everything that waits on a
person can be resolved from the board.

A clickable prototype was reviewed with the owner the same day (the *Agent-First Board* page on the owner's
artifacts). Its markup is the reference for layout and wording, not for code. Where this plan and the
prototype differ, section 9 says which is right.

This builds on `docs/captain-agent-plan.md` (2026-11-16). That plan already gave each slice a held-open
session, each stream a captain agent, an inbox with receipts, and one *Waiting on you* list. This phase does
not redo any of it. It changes what a person is shown and asked, adds the agents that cannot be spoken to
today, and amends one decision (14, in 27.6).

## 1. What exists, and where it falls short

Read from the code on 2026-12-15 (`s/` is `src/slipwai/`, `t/` is `assets/toolkit/scripts/agents/`).

| Who | Can a person talk to it today? | How |
|---|---|---|
| A slice in flight | Yes, live | `talk/<fairway>/<slice>/inbox/`; `t/drive.py` holds the session open, delivers on turn end or interrupt, writes receipts |
| A stream's captain | Yes, where the harness has a protocol launch | `talk/<fairway>/_captain/inbox/`; `t/captain_agent.py`, confined to `orders.py`. Started fresh at each wake-up with no memory of the thread |
| A stream with no protocol launch | Message drop only | `heard_stream` writes a `told`; nothing answers |
| A stage (draft, assess, mockups, model, triage, launch, adopt) | Yes, while it runs and after | `StageSession`, `/stage/say`, `/stage.json`; resumed through `storyboard_card.talking_to` |
| The merge process (harbourmaster) | **No** | Reads a person's `told` only to clear parks, and `mend-again` |
| The trunk mender | **No** | One prompt from the harbourmaster per try (`t/mender.py`) |
| The carrier of more work (`t/more_work.py`) | **No** | A script; its planning session is a `launch` stage it runs headless |
| Try it | **No** | A script (`t/try_it.py`) with verbs |
| *Ask about this project* | Yes, and it cannot act | `s/console.py`: tools `Read,Grep,Glob`, `BoardAgent(reads_only=True)`, and its prompt |

Where it falls short for a person:

- **The board hands out instructions.** `s/block_actions.py:97 told_from_terminal` writes the `fleet.py tell`
  line, and the same module's steps tell a person which line to press Done beside. `trunk_card.unlanded_item`
  tells a person to run `landing.py`.
- **The question is in the fleet's words.** A row's `what` is the park's or the need's own text. The `plain`
  field exists on `parked` and `question` and is often empty or as long as the original.
- **Nothing is checked before a person is asked.** A need "ticks itself when trunk has it" only where a rule
  can tell. Everything else is listed as *probably done* and left.
- **`fleet.py tell` goes round the inbox** (`t/fleet.py:501` appends `told` to the deck log). Known and
  deferred in the November plan, decision 8. Sessions also use it for hand-backs, which is how one slice
  broadcast a need to five streams.
- **One child at a time.** A board runs one `Fitting`. Talking to a finished stage is refused while anything
  else runs, and so is triage.
- **Three agents and two scripts cannot be spoken to**, as the table says.

## 2. Rules this phase keeps

1. **No page tells a person to type a command.** Nothing drawn by the board contains `scripts/agents/`,
   `python3 `, `make ` or `slipwai ` as an instruction. A guard test scans every page the server can draw.
2. **The agent checks first.** Before a person is asked, what can be read is read, and the ask says what was
   found and what could not be proven.
3. **Buttons for the likely answers, a box for anything else.** Every button is an existing route. The box
   goes to the agent that owns the ask, through its inbox.
4. **Every agent is addressable**, and the board says truthfully how soon it will hear: now, at the end of
   its turn, at its next step, or when it next runs.
5. **The program stays underneath.** As in the November plan (decision 15): an agent chooses, the program
   checks and does. No agent added here writes a log, lands a branch or edits a gate directly.
6. **No gate is softened from a chat.** No button and no order skips, edits or disables a test or a gate.
7. **No new log kinds unless named below.** Every MINOR here is additive: new optional fields, new files
   under `.slipwai/run/`, new routes.

## 3. The work

### 27.1 The ask: one shape for everything that waits on a person

Today each kind of row is drawn by its own code (`waiting_inbox.group_row`, `inbox_row`, `mender_card`,
`trunk_card`, `feedback_card.proposal_html`, the stage cards, `try_card`, `fleet_halt`). Each becomes an
**ask**, built by one adapter per source and drawn by one card.

```
ask = {
  "id":      stable, from the source row (park id, need index, question id, feedback number, …),
  "agent":   who asks and who hears the reply: {"kind": "slice"|"captain"|"stage"|"merge"|"mender"|"tryit"|"reader",
                                                 "fairway": …, "slice": …, "command": …},
  "question": one sentence a person can answer, ending in a question mark,
  "found":   [what was checked and held],          # may be empty
  "unproven": [what could not be checked, and why],
  "options": [{"label": …, "primary": bool, "post": "/need", "body": {…}, "says": the words recorded}],
  "holds":   what is stopped until it is answered, or "" for when-you-have-time,
  "since":   instant, "labels": ["REM13", "D275"]   # small print only
}
```

- New module `s/asks.py` (the shape and the adapters) and `s/ask_card.py` (the drawing). `on_you.waiting()`
  keeps its two groups and its counts and returns asks. `waiting_inbox.py` loses its row drawing.
- Each option maps to a route that exists: `/need`, `/dismiss`, `/keep`, `/tell`, `/mend-again`,
  `/decisions/confirm`, `/feedback`, `/try`, `/fleet/start`, `/fleet/leave`, `/stage/answer`, `/go-ahead`,
  `/park/verdict`. Pressing one also drops its `says` in the agent's thread, so the conversation shows what
  was answered and by which button.
- `block_actions.told_from_terminal` and every step that names a line to press are removed from pages. The
  CLI keeps `fleet.py tell`; `slipwai fleet` in a terminal may still print it.
- **The question.** Where the source has a short `plain`, it is used. Where it does not, the checker (27.3)
  writes one. Where neither exists yet, the card shows the source text and the box, never a command.
- **Bulk.** *Clear all N* stays for asks the checker proved; it is never offered for unproven ones.

### 27.2 The screen

As the prototype: the step strip and the trunk light at the top; the roster on the left (27.5); the tabs in
the middle (Board with its swimlanes, Waiting on you, Feedback, Try it, Decisions, and the rest as today);
the conversation with the selected agent on the right.

- The right-hand panel replaces the dock in the corner. It is `talk_fold`'s thread for the selected agent,
  drawn by `turn_cards.drawTurn`, with the selected agent's open asks and their buttons under the thread.
- **Slice cards keep their progress bar** and their stage steps, exactly as they are drawn today (the owner,
  2026-12-15: "I liked that"). An ask with several needs keeps its *n of m done* bar too.
- A slice card on the swimlanes selects its slice's conversation. A slice in *Waiting on you* opens with its
  ask. The slice's own window (example map, log) stays, opened from the card.
- Receipts are shown on every message a person sends, as the November plan defined them: *Queued* (may be
  withdrawn), *Delivered*, *Answered*, *Not delivered* with why.
- Narrow screens: the three columns stack; the conversation opens over the board.
- `bridge.py`, `fleet.py` and nearly `voyage_page.py` are at their line budgets. New routes go in
  `s/ask_routes.py` and are chained from an existing line, as `fleet_halt.route_post` is.

### 27.3 The checker: the agent looks before it asks

For an ask whose answer may already be on trunk (a need, a *probably done* hand-back, a `told` nobody
answered), a read-only session checks it.

- Run by the board, with the console's confinement (`BoardAgent(reads_only=True)`, tools `Read,Grep,Glob`).
  It is not a `Fitting`, so it never competes with a stage. One at a time per project.
- Input: the ask's source lines, the slice's spec and examples, trunk's head. Output, written to
  `.slipwai/run/asks/<id>.json`: `{"trunk": <head>, "verdict": "proven"|"not-done"|"unproven",
  "question": …, "found": […], "unproven": […]}`. Kept until trunk's head or the source row changes.
- **Proven.** The need is ticked with a `need-done` carrying `by: "checker"` and the evidence (an optional
  field; additive). The ask leaves the list and is shown under *Done today* with *Put it back*, which
  writes the reverse. Setting `asks.clear_proven`, default on; off, a proven ask is listed with *Clear it*
  as its one button.
- **Not done.** The ask says what is missing, and its first option is to tell the owning stream.
- **Unproven.** The ask is listed with what was checked and what could not be, as in the prototype's REM13.
- Cost: one short session per ask per trunk head. Reported in the Fleet tab's tokens as *checks*. Setting
  `asks.check: false` turns it off, and asks are then drawn from source text.

### 27.4 What a person types reaches the agent that owns the ask

- **Slices.** Already live. Nothing to build but the panel.
- **Captains.** Already there where the protocol is. Two changes: each wake-up's `message` event carries the
  last ten turns of the thread (`t/captain_agent.py`), so a reply reads as a conversation; and a stream with
  no captain agent says so in the panel ("this stream reads messages at its next step and does not reply").
- **`fleet.py tell` goes through the inbox.** It writes a signed inbox file as `s/talk.py send` does, and the
  driver or the captain delivers it and writes the receipt. This closes the gap left open in November
  (decision 8), and `assets/cruise/cruise.md` loses "read the inbox at every stage boundary". A session's
  hand-back keeps working through the same command. `--everyone` with a need or a slice stays refused.
- **Stages.** `/stage/say` as today. See 27.5 for the one-child limit.

### 27.5 The roster, and the agents that cannot be spoken to today

`s/roster.py` builds one row per agent from `fleet_record.processes`, the kept stages under
`.slipwai/run/stages/`, the mender's state, `more-work.json` and Try it's state. Each row: name, state in a
few words, open asks, and **how it hears** (`now` / `end of turn` / `next step` / `when it next runs`).

Names a person reads: *<stream> stream* (its captain), a slice by its title, *Merge agent*, *Mender*,
*Planner*, *Feedback reader*, *Try it*, *The project* (questions only). "Harbourmaster" stays out of
everything a person reads, as decided.

- **Merge agent.** A new `talk/_harbour/_merge/` inbox, and `t/harbour_agent.py` on the captain agent's
  pattern: a protocol session woken by a message or by something the harbourmaster cannot decide, confined
  to `t/harbour_orders.py`. Orders: `say`, `ask`, `land-again <branch>`, `hold <branch> <why>`,
  `release <branch>`, `explain <branch>`. The harbourmaster carries out an order only if its own rules
  allow it, and the full gate still runs on every landing. No protocol launch: no merge agent, and the
  panel says messages are noted and not answered.
- **Mender.** A `talk/_harbour/_mender/` inbox. Its ask has one option, **Fix it** (decided with the owner,
  2026-12-15): a person is not asked to choose between trying again and undoing, because how trunk gets
  green is the mender's to work out. *Fix it* gives the mender a fresh set of tries (`mend-again`, which
  gains an optional `note`), and whatever the person has typed in the box goes into the next try's prompt
  as that note. Within those tries the mender may itself choose to revert the merge that `broke_it` names;
  a revert goes through the landing queue and the full gate like any other change. There is no *skip the
  test* (rule 6).
- **Planner.** The planning session `more_work.py` runs is a `launch` stage; it is run through
  `StageSession` with its session kept, so the panel can show its turns as it works (as triage now does)
  and it can be spoken to afterwards.
- **Feedback reader.** Triage's kept session, as now. One addition so that "do this one first" works: a
  feedback record gains an optional `after:` naming the record it follows; `feedback.confirm` writes it
  into the intake idea, and `more_work.due()` carries ideas in that order.
- **Try it.** Stays a script. Its failures become asks with buttons. For the port clash: `try_it.py` reads
  which process holds the port; where it is another project's Try it, the options are *Stop that one and
  start this* (that project's own `try_it.py stop`) and *Run both* (the offset written to the project's
  settings, not an environment variable). Typed words go to *The project*, which can answer and cannot act.
- **More than one conversation at a time.** A person's turn with a kept stage, the checker and the console
  each run outside the board's one `Fitting`, in a small registry (`s/talks_running.py`) capped at three.
  A kept stage is refused only while that same stage is running, or while its turn would write where a
  running stage writes (the launch stage while the fleet's own launch runs).

### 27.6 *The project*: still answers only, and can hand on (amends decision 14)

Decision 14 stays in force for the console itself: its tools, `reads_only` and prompt do not change. What
changes is where a person's words can go from the same box:

- The panel has a *to* line. *The project* is the console. Any other choice is that agent's inbox.
- When the console is asked for something to be done, it answers with who can do it and a drafted message,
  and the person sends it with one press. The console never sends.

So no agent that can read everything can also change anything, and the owner's rule holds: whatever a
person wants done, they can get done from the same place.

### 27.7 Every stop, as an ask

| Stop today | Asked by | Question, in outline | Options (existing routes unless marked new) |
|---|---|---|---|
| Hand-back with needs, *probably done* | the slice's stream | "Is <effect a person can see> working now?" | Yes, clear it (`/need`) · No (`/tell`, reopens) · Check it in Try it (new, 27.8) |
| Park on a product question | the slice | the question | each recommendation (`/keep`), or the box (`/tell` with `question`) |
| Decisions awaiting review | the stream | "N decisions were taken for you. Keep them?" | Keep all (`/decisions/confirm`) · Show me · Change one (Feedback box, as now) |
| Unread decisions past the ceiling | the stream | "Keep going, or stop to review?" | Raise the limit (`/set`) · Review now |
| Mender tried and could not land | Mender | what fails, what it tried | Fix it (`/mend-again` + note from the box) |
| Trunk red, nobody mending | Mender | what fails | Fix it (new: wakes the mender) |
| Branch landed nowhere (`unlanded_item`) | Merge agent | "This work is finished and not on trunk. Land it?" | Land it (new: `land-again` order) · Hold it |
| Stage question or permission | the stage | as asked | `/stage/answer` |
| Storyboard verdict | the drawing stage | "Approve these screens?" | Approve · Change, with words (`/storyboard`) |
| Feedback proposal | Feedback reader | "Your message became N pieces. Build them in this order?" | Build all · Drop one · the box (`/feedback`, `/stage/say`) |
| Capability ready for a demo | the stream | "Have a look at <capability>?" | Accept · Not yet, with why (`/feedback`) |
| Try it failed | Try it | the fault in a sentence | per fault (`/try`; two new verbs) |
| Fleet stopped | Merge agent | "Nothing is building. Start again?" | `/fleet/start` · `/fleet/leave` |
| Slice paused by a person or its captain | the slice | "Carry on?" | Resume (`/talk/steer`) |
| Log unreadable | Merge agent | what cannot be read and what was skipped | Show it · Carry on without it |

### 27.8 *Check it in Try it*

Where a slice has a recorded walk (`try_it.py walks`), an ask about something a person would see offers
*Check it in Try it*: the walk is run against Try it's current build and the result (pass or fail, and its
film where one is made) is added to the ask's `found`. The ask stays open and says a browser walk is not a
device. First step of this slice is an inventory of which slices have a walk; where few do, this option is
shown only for those.

## 4. Order of build

Each row is one pull request to the keel, and each leaves the board working.

| # | Contents | Why here |
|---|---|---|
| A | 27.1 and the Waiting-on-you tab of 27.2: asks, the card, options on existing routes, no commands on any page, the guard test | The complaint that started this, fixed with no change to any agent |
| B | 27.2 in full: roster from what exists, the conversation panel, receipts, slice cards opening conversations | Everything already conversable is reachable from one screen |
| C | 27.3: the checker, proven asks cleared, plain questions | Removes most of *Tidy up* |
| D | 27.4: `fleet.py tell` through the inbox, thread history to the captain agent | Closes the November gap; replies read as conversations |
| E | 27.5: the registry for concurrent talks; Planner and Feedback reader conversable; `after:` ordering | |
| F | 27.5: Merge agent and Mender inboxes and orders; *Fix it* with a note; `land-again` | The only part that adds agents |
| G | 27.5 and 27.8: Try it's asks, the port settings, *Check it in Try it* | |
| H | 27.6: the *to* line and the console's hand-on | Last, once every agent has an inbox to hand on to |

A, B and C change only the board. D to H each touch the toolkit, so each needs `fence.py --why`, a
changelog fragment with its catch-up line, and a migrate of running projects.

## 5. Contracts

- **Files.** `.slipwai/run/asks/<id>.json` (27.3). `talk/_harbour/_merge/` and `talk/_harbour/_mender/`,
  with the inbox and thread layout `s/talk.py` already defines.
- **Fields, all optional.** `need-done.by: "checker"` and `need-done.found`. `mend-again.note`. Feedback
  front matter `after:`. Intake idea file `after`.
- **Routes.** `/asks.json` (every open ask, for the panel and the tab); `/ask/check` (run the checker
  again); `/ask/back` (put a cleared ask back). Everything else exists.
- **Settings.** `asks.check` (default true), `asks.clear_proven` (default true), Try it's port offset.
- **Orders.** `harbour_orders.py`: `say`, `ask`, `land-again`, `hold`, `release`, `explain`.

## 6. Tests and guards

- **No commands on a page.** One test draws every page and band the server has, over fixtures with every
  kind of row, and fails on an instruction to run anything.
- **Every option posts somewhere real.** For each adapter, each option's route and body are sent to a
  fixture project and the log line they should write is read back.
- **The checker cannot write.** A stand-in that asks to edit, run or delete is refused each time; a proven
  verdict with no evidence is treated as unproven.
- **The merge agent cannot pass the gate.** A stand-in that orders a landing of a failing branch, a branch
  that does not exist, or a hold on trunk is refused each time, and with no merge agent the harbourmaster
  runs line for line as today (its suites unchanged).
- **`tell` through the inbox** writes the same `told` a captain would have read, with a receipt; the
  existing suites that count `told` lines are the regression.
- **Evals, not tests:** recorded asks put to the real checker, scored on verdict against what a person
  decided, reported with cost. On demand, never a merge gate.

## 7. What this does not do

- It does not let any agent change a gate, skip a test, or land without the full gate.
- It does not give the console the means to act.
- It does not make a headless stream answer; it says that it will not.
- It does not replace a device. A walk in the browser is evidence, and the ask says which kind.
- It does not change who answers product questions under `/cruise` (the November plan's decision 12).

## 8. Decided, and still to decide

Decided with the owner on 2026-12-15:

1. **Proven asks clear themselves** (`asks.clear_proven` on by default), shown under *Done today* with *Put
   it back*.
2. **The mender's one option is *Fix it*.** Not *Try again*, not *Undo*: the person says fix it, and may say
   what they know; the mender chooses how.

3. **The merge process is an agent that can be typed to** (the owner's preference), built in step F. Where
   the harness has no protocol launch it falls back to buttons, and says so.

Still open, with what this plan assumes until told otherwise:

4. **Order A to H** (assumed: as written). C, the checker, could go before B if clearing the pile matters
   more than the screen.

## 9. Where the prototype differs from this plan

- The prototype's mender first offered *Skip this test*, *Try again* and *Undo*. It now offers *Fix it* only.
- The prototype answered at once. Real replies arrive when the agent hears: a slice at the end of its turn
  or on interrupt, a captain at its next wake-up, the merge agent and the mender when next run. The panel
  shows the receipt in between.
- The prototype's *Try it* replied to typed words. Try it is a script; words go to *The project*.
- The prototype had no *The project* row and no *how it hears* label on the roster. Both are in 27.5.
- The prototype's reorder was instant. Real reordering is the reader's reply plus the `after:` field.

## 10. What was built, and what was not (2026-12-15)

Built in one pull request, in the order of section 4.

| Step | Built | Not built, or built differently |
|---|---|---|
| A | Asks for every row of *Waiting on you* (`ask_card`, `waiting_inbox`); no numbered steps on the board (`block_card.action_html`) | The guard is on the waiting list, not on every page the server draws. Stage descriptions and agents' own quoted words still name commands |
| B | The agent view (`agent_view`): a panel that opens on whoever asked, the ask's detail above their conversation window in a frame. Cards are short. The row of agents (`captains_strip`), a column in the left margin on a wide screen | Not the three-column screen of the prototype: the board's own layout is kept, with the panel over it |
| C | The check (`ask_check`): one read-only session a row, proven rows ticked by `checker`, *Cleared by the check* with *Put it back* | Settings are `ask_check` and `ask_clear_proven` in `harbour.json`, with no control on the Settings tab. Its tokens are not reported on the Fleet tab. *Put it back* tells the stream; it does not un-tick the need |
| D | The captain agent's `facts.earlier` | `fleet.py tell` still writes a `told`. Routed through the inbox it broke a stream run by the program alone: a slice's inbox is read only by its driver, which is not up while the slice is parked, so a person's word to a parked slice was never counted (`test_captain_review5.AloneTest`). The November plan deferred it for the same reason |
| E | The feedback reader answered from a box under its log (`/feedback/say`); `after:` on a record, carried to the idea, kept by `feature_stages.extension_in_hand` | No registry for concurrent talks: a kept stage is still refused while another stage runs. The planner has a row and takes no words |
| F | *Fix it* (`/mender/fix`, `harbourmaster.fixes_asked`, `mender.trunk_turn`); *Land it again* (`/merge/land`); the merge agent and the mender as conversations of their own (`console_agents`) | Those conversations read and answer; neither can give an order. Everything that changes anything is a button a person presses |
| G | Try it steps up to free ports and keeps them (`try_it.make_room`) | No *Stop that one* button, since moving needs no question. *Check it in Try it* (27.8) |
| H | The console's *to* line: the project, the merge agent, the mender | The console does not draft a message to hand on. Captains and slices are opened from the row of agents and from an ask's *Open* |

Still drawn as they were, and not yet asks: decisions to confirm, the storyboard's verdict, a capability
ready for a demo, a log that cannot be read (which has no repair from the board yet).

### After the owner looked at it (2026-12-15)

The first build kept the board's layout and added to it, and the owner saw no difference. Rebuilt on the same
pull request, to option B of three drawn for the middle panel:

- **Layout** (`board_layout`, `voyage_page`): the agents' column on the left with the feature rail and the
  board's own session; the strip folded; what holds work up under it; tabs led by Board, Needs you, To read.
- **To read** (`waiting_lists.reading`): decisions that hold nothing up, and notes, as one list.
- **Orders** (`console_agents.settle`, `agent_routes.carry_out`): the merge agent, the mender and the planner
  act on what they are asked, through one checked order each. This replaces "neither can give an order" in
  rows F and H above.
- **The planner** (`planner_card`): asks about feedback it could not chart, with *Plan it again*, and is on the
  console's *to* line. This replaces "takes no words" in row E.

Still not built: a repair sent automatically to a stage branch the gate refused (one project's second feature
was stranded on one, for want of a regenerated file); the storyboard's verdict and demos as asks; the check's
switches on the Settings tab; a kept stage spoken to while another runs; *Check it in Try it*.

### The follow-ups (2026-12-15, later)

- **Built:** the mend of a refused stage branch (`landing_repair.py`, `harbourmaster.repair_landings`), which
  also covers a rendered file the assessing session left stale, since the gate names the render and the mend
  runs it; the storyboard's verdict, demos, feedback to confirm and the session's questions as asks on the
  *Needs you* tab (`waiting_lists.other_asks`); the check's two settings as switches (`/ask/setting`).
- **A stage the board runs hands its branch on** (`stage_branch`), found the same day: over the protocol a
  session had no branch stepped onto and none handed on.
- **Not built, and why.** *A kept stage spoken to while another runs*: a board holds one `Fitting`, and every
  stage's lines, cards and Stop are read from it; two at once is a change to that, not an addition beside
  it. *Check it in Try it*: there is no walk to run again. What a slice has is the film the demo hand
  recorded once; checking it afresh is a new session that drives the running app, which is its own piece
  of work.
