MINOR

**`/streams` shows every stream side by side, by feature.** A person sailing by hand had `/claim` for who
holds each stream, a column of every slice from `/clearance`, and the deck logs for what a stream waits on them
for, and put them together themselves. `/streams` (`scripts/agents/streams.py`) says them once: a block a
feature — a finished one in a line, one with work left with each stream's share under it and its open slices
with the chart's reason — then each stream's state, holder, last line and what it waits on you for.
`/streams <stream>` lists every open slice of one stream, and `/streams 004` one feature. It reads and changes
nothing, with or without a fleet, and a chart too slow to read is said as that, never as empty streams.

**A withdrawn slice's park no longer reads as waiting on you in `inbox.py`.** `logs.open_parks` already took a
later `withdrawn` as answering a park; the inbox's own copy of the rule took only a `claimed`, so manda's S118,
S120 and S127, withdrawn on 2 December, still counted two days later.

**Catch-up:** `slipwai migrate` brings the command and the script.
