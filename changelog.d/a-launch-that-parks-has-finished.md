PATCH

**A launch that parks on your decision has finished, and says so.** A launch that stopped on a question
only you could answer was told three times it had not finished, because the board looked for a split and
nothing else. colleague-feed's launch, told so, wrote a `park` line into a deck log by hand to be seen
parking; `park` is a harbour-log kind, every reader refused the log at that line, and the fairway's captain
would not start. The board now reads a session that ends on `parked: <why>` as parked: it asks nothing
more, says what you have to decide, and casts nothing off.

**A stage writes its decision and its question through a command.** `scripts/agents/deck_line.py decision`
and `question` write the chart's context answer and an open seam, checked as every captain line is, where
the chart and event-modelling pages had a session append JSON by hand. A stage says a park; it never
writes one.

**Catch-up:** `slipwai migrate` brings the new `deck_line.py`, `commands/chart.md` and `commands/launch.md`
into a project. A deck log that already holds a hand-written `park` line still stops its captain: delete
that line (the `question` beside it already says what is waiting).
