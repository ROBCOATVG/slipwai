PATCH

**A fix you agree on the board reaches trunk while trunk is red.** When the trunk mender cannot fix a red
trunk — it may not add a step to a CI workflow, say — the fix is a person's: you choose it on the board, and
the session commits it beside trunk and queues it for the harbourmaster. The harbourmaster used to land
nothing from that queue while trunk was red, so the commit that would have turned trunk green waited for the
green only it could bring, and you were told to push to `main` by hand. The queue now lands on a red trunk
through the same rebase and full gate as before, exactly as the mender's own fix always did. A fix whose
gate fails is refused with the reason, under *Waiting on you*, rather than waiting silently. Slices still
merge only onto a green trunk.

**Catch-up:** `slipwai migrate`, which carries the harbourmaster's new rule; then restart the harbourmaster
(`/cruise-stop`, then cast off again), since a running one keeps the rule it started with. A fix already
sitting in the queue lands on the first pass after the restart.
