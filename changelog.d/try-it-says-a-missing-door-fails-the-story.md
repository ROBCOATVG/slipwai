MINOR

**A project builds its own seed door where its language brings none, and a story never waits on a person for
one.** Where a service's Makefile had no `seed-<service>` target, Try it said the given was "validated by
check-try and not applied", which read as a story carrying on without it, and said the language package's next
release would bring the door. The story was failed, which is right, because its steps read what the given would
have written. But the slices read the message as waiting on a release, handed the door to a person, and no
slice could merge until somebody acted. The mender could not build it either, because the Makefile is a gate's.

Now Try it also runs a door the project built for itself: a `seed-<service>` target in `project.mk`, the
project's own Make file beside the Makefile. The Makefile never includes it, so nothing in it can change what a
gate runs, and the mender may write it. Where neither file has a door, the message says the story fails, and
says what to hand back: a need for the fleet with `--check 'text:project.mk:"seed-<service>:"'` and `--dark`,
for a target that runs a script beside the service appending each given through the service's own event-store
adapter. `/sail` says the same: a missing seed door is the fleet's to mend, never a person's. A door the
language brings, in the Makefile, is still used first.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/try_it.py` and `commands/sail.md`. A park
already waiting on a person for a seed door is not rewritten; release it from the board, or let the slice run
again.
