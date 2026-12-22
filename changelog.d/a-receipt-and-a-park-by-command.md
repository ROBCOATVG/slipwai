PATCH

**A message's receipt is written by command, and a park under `/cruise` is said, never written.** `/cruise`
told its session to answer each message with a `read` line and to "write the park line", with no command
for either, so the only way to do it was to append JSON to the deck log by hand. That is how one launch
wrote a `park` line every reader refused. Now `python3 scripts/agents/deck_line.py read --fairway <stream>
--told <instant>` writes the receipt, but only for a `told` that log holds and only once. A cruise park is
the last line of the reply, `cruise: parked: <what a person must provide or decide>`, as every other stage
says it.

**The captain's event record gives `cost.ready_seconds` in seconds.** It held the clock's raw reading, the
machine's uptime, instead of how long the captain's session took to be ready.

**Catch-up:** `slipwai migrate` carries the new `deck_line.py`, `captain_events.py` and the reworded
`/cruise` page into a project.
