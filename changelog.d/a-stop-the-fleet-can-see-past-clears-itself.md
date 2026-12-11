PATCH

**A slice that waits for another slice to merge carries on when it does.** A stop written as *QST29 merged to
trunk; then retry* waited for a person to press Done, however long ago that slice had merged. It is now the
fleet's to tick: a need may carry `--check merged:<slice>`, and a captain's stop that opens with a slice and
*merged* is given that check.

**A slice that was at its merge goes straight back to it.** After a red trunk turned green, or a push that
failed was let go, the slice was run again from the top with nothing left to do, and that run counted as one
of the few it may have. It now asks for its merge again where its demo and its seed still stand.

**Committing the event model or the design guide after the demo no longer puts the evidence out of order.**
`docs/` is read as records, like `specs/`, so a demo and a seed stay good across a commit that changes only
those.

**A push the forge refused for no stated reason is made once more.** Where trunk has not moved in the
meantime, the merge step waits five seconds and pushes again. A second refusal says everything the forge
said, where before it said only that the push failed.

**An ADR waiting to be accepted stops nothing.** Nobody on a run may accept one, so a slice that asked for
that waited for a person and held every slice behind it. The slice now builds on it as `Proposed` and merges;
`fleet.py tell` refuses a need that asks for an ADR to be accepted, and the decider, asked anyway, says the
run goes on.

**ADR numbers are handed out once.** `python3 scripts/agents/ids.py reserve adr 1 <slice>` counts trunk and
every slice in flight, so two slices worked at once no longer write two ADRs under one number.

**Catch-up:** `slipwai upgrade`, then restart the fleet. ADRs that already share a number keep it; renumber
them by hand if you cite them by number.
