PATCH

**A slice that keeps failing is looked at before a person is asked.** A slice that used its runs, missed its
gate every time it was allowed, or had its merge refused the same way again went straight to *waiting on
you*. It now gets one more session first, told what stopped it and told to find and fix the cause and not
climb the ladder again; its gate and its merge are tried once more after that. It still stops for a person
where that look does not put it right, and it gets no look where the stop is not its branch's to answer: an
open question, a usage limit, a red trunk, a budget, a merge refusal nothing on the branch answers, or a
stop a person made.

**A stopped slice no longer stops its stream.** A slice that stopped while it was the only one running in its
stream held the whole stream, so the slices ready behind it were never started and the stream's captain
exited. The stop now holds that slice alone. Only a usage limit still holds a stream.

**A run that moved the slice's branch does not count against its run limit.** The limit is there for a slice
going round in circles, and it counted every run, so a large slice used its allowance by being built. Only
runs that left the branch where it was count now; a slice whose every run commits something and which never
finishes is stopped at four times the limit.

**Seeding a story again costs no run.** A merge refused only because a commit followed the seed sent the
slice back for a run that counted as one of the few it may have. That run is now free.

**A handed-back question gets a number of its own.** `fleet.py tell --check decide` numbered its question by
counting the questions already asked, and could give it the id of a decision the slice had already recorded;
the slice then stopped for a person on a question the decider was never shown.

**A need that waits on a slice is no longer listed as yours.** A hand-back to a file a slice in flight is
changing, or one the mender looked at and said waits on a slice's merge, was drawn under *waiting on you*.
It is now the fleet's, and the mender takes a need it declined up again when the slice it named merges;
before, nobody tried again until a person pressed the button.

**A session says how each need it hands back is proved.** `fleet.py tell --need` from a session is refused
without a `--check`: a change to a file takes `text:<path>:<has>` and is then the mender's to make, and
`--check person` says only a person can do it. A person's own `tell` needs none, as before.

**A stream that comes back with work is not left behind one that holds two sessions.** It is given one
session over `boilers`, one at most, until a session ends.

**The captain's agent is told a park is the last thing it orders.**

**Catch-up:** `slipwai upgrade`, then restart the fleet. A stream already stopped behind one slice stays
stopped until that slice is answered once; after that the new rule holds.
