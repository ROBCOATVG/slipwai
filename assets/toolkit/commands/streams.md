---
description: Show every stream side by side — who holds it, what it is on, what may start, what waits and on what, and what it owes a person — read off the chart and the logs, changing nothing
argument-hint: [stream]
---

# Streams

The overview a person sailing by hand asks for: every stream at once, without putting `/claim`, `/clearance`
and the deck logs together by hand. It works with or without a fleet running, and it takes nothing and
writes nothing.

- **No argument:** run `python3 scripts/agents/streams.py`. A block a feature: a finished one is one line with
  each stream's count; one with work left has each stream's share under it and that stream's slices not yet
  done — running, may start, queued, waiting — each with the reason the chart gives. Then the streams: each
  one's state, who holds it, the last line it wrote, and what it is waiting on you for.
- **A stream:** run `python3 scripts/agents/streams.py $ARGUMENTS`, which lists every slice of that stream
  that is not done, rather than the first few.
- **A feature**, whole or by its number (`004`): the same command, with only that feature's slices.

Put every line it printed in your reply, unchanged, in a fenced block, before anything else: the harness folds
a command's output, so what it said reaches a person only through your reply.

Then, in a sentence or two, say what matters most: a stream **waiting on you** first, with what it waits for
and that `/cruise-tell <stream>` answers it under a fleet; then a stream that is **blocked** with nothing
running, and what holds its first slice. A stream that is finished needs no sentence.

Where the script says the chart could not be read in time, say that the machine was too busy to answer and
nothing is known about the streams from this read. Never report the streams as empty or finished from it.

For one slice's reasons in full, `/clearance <slice>`. To take a stream for this machine, `/claim <stream>`.
To start the next slice, `/sail`.
