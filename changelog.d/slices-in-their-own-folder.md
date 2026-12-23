MINOR

**A slice's worktree is made in a hidden folder of its project's own, not beside it.** The fleet used to
check each slice out as `<project>-<slice id>` next to the project, so a folder of projects, and a hosted
board's project list, filled up with `colleague-feed-S1`, `colleague-feed-S2` and so on. A new one is made in
`.<project>_slices/<slice id>`: one hidden folder per project, so two projects side by side never share it.
A hosted board's project list also leaves out any folder that is a git worktree, so one left in the old
place, or a project's `-try` checkout, is not shown as a project either.

**Catch-up:** nothing to move. `slipwai migrate` brings the new scripts and `/sail`; a slice already checked
out as `<project>-<slice id>` finishes there and is tidied away when it merges, as before, and every later
slice is made in `.<project>_slices/`.
