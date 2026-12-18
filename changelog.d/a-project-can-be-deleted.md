MINOR

**A project can be deleted, so it can be started again under the same name.** The voyage has a *Project*
tab: type the project's name and press Delete. Its folder goes, with the slice and Try it checkouts git made
beside it, and the board forgets what it held about it, so a project made again with that name starts from
nothing; the window goes back to the Board. `slipwai project delete [<folder>]` does the same from a
terminal, asking for the name, or taking it as `--confirm <name>`; on a hosted machine the project's name
will do for the folder. It is refused while anything still runs there — the fleet, a step, a conversation
answering, Try it's apps — and the refusal says what to stop. A repository the project was pushed to is not
touched. On a hosted board only a project in its projects folder can be deleted; on your own machine only a
folder with a `project.json`, and never your home folder or anything above it.

**Catch-up:** nothing; the tab and the command come with the upgrade.
