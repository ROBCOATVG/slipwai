MINOR

**`/streams` shows every stream side by side.** A person sailing by hand had `/claim` for who holds each
stream, a column of every slice from `/clearance`, and the deck logs for what a stream waits on them for, and
put them together themselves. `/streams` (`scripts/agents/streams.py`) says them once a stream: its state —
waiting on you, working, ready to start, blocked or finished — merged of total, who holds it, the last line it
wrote, what it waits on a person for, and each slice not yet done with the reason the chart gives. Merged
slices are counted, not listed; `/streams <stream>` lists every open slice of one. It reads and changes
nothing, with or without a fleet, and a chart too slow to read is said as that, never as empty streams.

**A withdrawn slice's park no longer reads as waiting on you in `inbox.py`.** `logs.open_parks` already took a
later `withdrawn` as answering a park; the inbox's own copy of the rule took only a `claimed`, so manda's S118,
S120 and S127, withdrawn on 2 December, still counted two days later.

**Catch-up:** `slipwai migrate` brings the command and the script.
