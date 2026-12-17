PATCH

**Try it no longer says a story's given is skipped when it fails the story.** Where a service's Makefile had no
`seed-<service>` target, Try it said the given was "validated by check-try and not applied", which read as a
story carrying on without it. The story was failed, which is right, because its steps read what the given would
have written, and a failed story stops the slice merging. The message now says the story fails, that the door
comes with the service's language package and not with any slice, and how to add it: `slipwai language upgrade
<language>`, then `slipwai migrate`.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/try_it.py`.
