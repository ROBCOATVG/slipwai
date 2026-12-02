MINOR

**The board draws each slice and each decision under the feature its chart row names.** A further feature's
slice nobody had claimed yet sat under the first feature, and so did its screenshots and any decision of it
whose entry was written in the first feature's record. A project with a chart per feature had only the first
chart's slices drawn at all. Every chart is read now, and each slice's own row says whose it is.

**A finished feature never parks a stream that is still at work.** The decision ceiling counted every unread
decision of the project, so decisions of a feature somebody had finished and closed kept a stream on another
feature parked until they were all marked read. A decision of a closed feature's slice is no longer counted,
by the captain or by the board; a decision that names no slice still is.

**Catch-up:** `slipwai migrate`, which carries the new ceiling rule into the project's `scripts/agents/`. Until
then the board keeps counting the way the project's captain does, so it never says *not blocking* over a stream
that will park.
