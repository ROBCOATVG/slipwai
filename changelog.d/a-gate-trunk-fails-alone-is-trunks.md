MINOR

**A gate that fails on every branch is trunk's, and trunk is what gets mended.** One project's trunk began to
fail the day after its last merge: a test read the machine's date. Its CI, which had run the day before, still
said green, and trunk's state was read from nowhere else. Every branch queued after that was refused for a
failure none of them had touched: four pieces of confirmed feedback used all their tries, the sessions sent to
mend each rightly changed nothing, and a person was asked whether to plan them again.

- **Trunk is gated by itself when a branch's gate fails.** Once per trunk commit. Where trunk alone fails, the
  branch is not judged and nothing is counted against it.
- **That trunk is red**, whatever its CI last said, until something lands that moves it. The board says so
  and no slice is sent back into its berth for it.
- **The mender is sent**, told what the gate said and that a gate which passed when trunk was pushed and fails
  now is often a test that reads the date or the clock.
- **Queued work waits; it is not refused.** Each queued branch is gated once against that trunk, because one of
  them may be the mend, and lands on the trunk the mend leaves.

**Catch-up:** `slipwai upgrade`, then `slipwai migrate` in each project and restart its fleet. Feedback the
planner gave up on while trunk failed by itself is given its tries again with *Plan it again*.
