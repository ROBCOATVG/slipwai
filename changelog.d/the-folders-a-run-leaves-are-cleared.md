PATCH

**The folders a run's helper agents leave are cleared away.** A slice's session gives parts of its work to
helper agents, each in a worktree of its own under `.claude/worktrees/`. They were removed only where trunk
held the helper's exact commit, which it almost never does: the work reaches trunk through the slice's
branch, under other commits. One project held 91 of them, 56 GB. A helper's folder now goes, with its
branch, once its work is on trunk or on another branch; and one nothing has touched for six hours loses its
folder and keeps its branch, so nothing committed is lost.

**They are cleared after every merge**, where before it was only when the fleet was started.

**A merged slice's folder is no longer kept for an uncommitted line in its own records.** Where the only
edits left are under `specs/`, `fairways/` or `.slipwai/`, they are saved as a patch under
`.slipwai/run/berths-left/` and the folder goes.

**Catch-up:** `slipwai upgrade`, then `python3 scripts/agents/fleet.py tidy` to clear what is already there.
