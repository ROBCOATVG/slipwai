PATCH

**A slice that merged trunk into its branch and resolved the conflicts lands as it resolved them.** The
merge step rebases, and a rebase drops merge commits, so the conflicts a slice had already settled came back
and were settled a second time, another way. One project's stream stopped for sixteen hours on a lint error
that was never on its branch. Now the branch's own resolution is kept, and trunk's history stays linear.

**The repair at a merge answers for what it leaves.** When the gate fails on a file the repair settled, the
repair is sent once more with what the gate said, before the slice hears of it. A refusal that still follows
says the repair had a hand in the file, and that merging trunk into the branch is enough to settle it.

**A merge is not asked for a third time when nothing changed.** A second refusal for the same reason, after
a run that left the branch where it was, stops the slice there. What its session said as it ended goes on
the card, where before a person saw only the gate's output.

**A scratch folder is no longer mistaken for a gate.** A command that wrote to a folder whose name merely
ended in `tools` or `scripts` was refused as an edit to one.

**Catch-up:** `slipwai upgrade`, then restart the fleet; nothing else.
