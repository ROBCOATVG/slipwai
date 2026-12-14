PATCH

**A hand-back is not broadcast.** `fleet.py tell --everyone` now refuses a `--need` or a `--slice`. One slice's
session sent its hand-back that way with its stream's name after the flag: the name became the first word of
the message, and every other stream was given a copy of a question that was not its own. A need, and a word
about one slice, go to the stream that slice is in.

**Catch-up:** `slipwai upgrade`, then restart the fleet. Copies already on the board are answered or ticked
like any other card; nothing clears them for you.
