PATCH

**A stage the board runs works on a branch of its own, and hands it on.** Run from a terminal, a draft, an
assessment or a launch steps the checkout onto its own branch first and, when its session ends, pushes what
was committed, queues it for the harbourmaster and returns to trunk. Run from the board, the session had none
of that round it. One project's planning session made a branch itself, committed the chart there, was refused
the push and told its owner to run a script; the checkout stayed on that branch, and the next migration was
committed there. The board now makes the same two calls round the session, through the project's
`landing.py` (`--aside`, `--back`), and hands on whichever stage branch the checkout is on when it ends.

**Catch-up:** `slipwai upgrade`, install the board app of the same version, and `slipwai migrate` in each
project, which brings the `landing.py` the board calls. A project not migrated yet runs its stages as before.
