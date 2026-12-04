PATCH

**An answer typed on the board lets the slice that asked it start.** An answer to a question goes to the
slice that asked it, where only that slice's own session reads it. A slice is never started while one of
its questions stands open, so for a slice that had not run yet nothing ever read the answer: the question
stayed open, the captain said *nothing to start* and exited, and the feature said *building* with every
other slice merged. manda's last slice of a feature sat like that until somebody pressed *Done* on the
hand-back card that asked the same thing. The harbourmaster now reads a person's answer waiting in the
inbox and writes the question's `question-met` receipt, which takes it, and the hand-back's decision need,
off *Waiting on you* and lets the slice start. The words stay in the inbox and reach the slice's session
when it runs. Only a person's signed message that has not been taken back counts, and a changed answer
counts as the newer one.

**Catch-up:** `slipwai migrate`, which carries the harbourmaster's new reading; then restart the
harbourmaster (`/cruise-stop`, then cast off again), since a running one keeps the rule it started with. An
answer already sitting in an inbox is picked up on the first pass after the restart.
