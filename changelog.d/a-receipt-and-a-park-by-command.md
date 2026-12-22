PATCH

**A message's receipt and stowed work are written by command, and a park under `/cruise` is said, never
written.** `/cruise` told its session to answer each message with a `read` line and to "write the park
line", and `/sail` told a stage over budget to append a `stowed` line, with no command for any of them. The
only way to do it was to append JSON to the deck log by hand. That is how one launch wrote a `park` line
every reader refused. Now `python3 scripts/agents/deck_line.py read --fairway <stream> --told <instant>`
writes the receipt, only for a `told` that log holds and only once, and `deck_line.py stowed --slice <id>
--from <stage> --what <…>` writes the stowed line against a slice the chart holds. A cruise park is the
last line of the reply, `cruise: parked: <what a person must provide or decide>`, as every other stage
says it.

**The captain reads a slice's park.** A slice's session that ended its reply on `cruise: parked: <why>`
without closing its gate was run again for the attempts it had, and parked at last on a missing mark. The
captain now parks it at once, on its own words, with a need a person answers.

**The captain's event record gives `cost.ready_seconds` in seconds.** It held the clock's raw reading, the
machine's uptime, instead of how long the captain's session took to be ready.

**Docs:** a new reference page, *How the agents fit together*, maps the flow from a document to trunk, who
runs each part, which line each writes, and how a wait opens and closes. The glossary and the logs page
list every line kind `logs.py` declares.

**Catch-up:** `slipwai migrate` carries the new `deck_line.py`, `captain.py`, `captain_events.py` and the
reworded `/cruise` and `/sail` pages into a project.
