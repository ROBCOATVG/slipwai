MINOR

**Every stop on the board is a question from the agent that owns it, and every agent can be reached.** One
project's *Waiting on you* asked its owner to open two levels of Details, work out which line a decision number
meant, and otherwise type a `fleet.py tell` command. The plan is `docs/agent-first-board-plan.md`.

- **The board is laid out around who asks.** Agents down the left, with the feature selector and the board's
  own session, which is now an agent you open and not a log in the page. The step strip folds to its names.
  The tabs lead with **Board**, then **Needs you** and **To read**: decisions taken for you and notes are one
  list with *Mark all read*, and no longer cards among the questions. Whoever you open sits on the right.
- **Asks.** Each row of *Waiting on you* says who asks, one question, and the buttons that answer it. The
  numbered steps, which named commands, are no longer drawn on the board. *Open* shows the rest in the agent
  view: what is known, what nobody could check, a box whose words go to whoever asked, and their conversation.
- **Checked first.** A row that is *probably done* is read against trunk once by a session that can only
  read. What trunk proves is ticked, by the check and never as a person, and listed under *Cleared by the
  check* with *Put it back*. What it cannot prove is asked in plain words with what it found.
  `ask_check: false` in `harbour.json` turns the check off, and `ask_clear_proven: false` keeps proven rows
  for a person to clear.
- **Every agent in one row.** The captains, the merge agent, the mender, the feedback reader, the planner and
  Try it, each with what it is doing. The merge agent, the mender and the planner can be typed to from the
  console's new *to* line.
- **The merge agent, the mender and the planner do what they are asked.** A reply may end with one order
  from a closed list (`land-again`, `fix`, `plan-again`); the board checks it as it checks the button that
  does the same thing, carries it out or refuses it, and says which. The session itself only reads.
- **The planner asks.** Confirmed feedback whose plan the gate refused three times is asked about under the
  strip, with *Plan it again*.
- **Fix it.** A red trunk the mender gave up on has one thing to press, with a box for what you know. The
  mender's attempts start afresh with your note; how it fixes it is its own to work out.
- **Land it again.** Work the merge agent refused is queued for the full gate again from the board, where it
  used to say to run `landing.py`.
- **The feedback reader can be answered,** from a box under its log, and a record may say `after: NNNN`:
  feedback is then planned in the order you asked for.
- **`fleet.py tell` from a person goes through the inbox,** as the board's own messages do, so it is
  delivered with a receipt. A hand-back with needs is the line it was.
- **A captain's agent is handed the conversation so far** with each new message.
- **Try it makes room.** Where another project's Try it holds the usual ports, this one steps up to free
  ones, says so, and keeps them.

**Catch-up:** `slipwai upgrade`, install the board app of the same version, then `slipwai migrate` in each
project and restart its fleet. Nothing in a project's own files needs changing.
