PATCH

**An update from the board runs `/catch-up` straight after it merges.** `slipwai migrate` only writes what the
newer factory asks of a project's own code; `/catch-up` is what does it, before anything is pushed, and on a
hosted board nobody had a terminal to run it in. Now the project's agent runs it as the update's last step,
commits what it changed as a commit of its own, and says what it found on the Updated card. Push and deploy is
held until catch-up has run and passed, and Run catch-up runs it on an update it did not follow. Undo takes its
changes back with the update.

**Catch-up:** nothing; it comes with the board.
