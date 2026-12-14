MINOR

**A board several people share says who did what.** On a hosted board, the gateway in front of it names the
signed-in person, and the machine's policy says which header and which address to believe
(`"person": {"header": ..., "from": ...}`). Each message, steer, answer and log line a person's action writes
then carries their login, every page says "you" for its reader and `@login` for anyone else, and the commits
an action's agents make carry that person as a co-author. A board with no such policy, which is every board
on a person's own machine, is unchanged: nobody is named and everything says "you" as before. See
`docs/reference/a-hosted-board.md`, People.

**Catch-up:** `slipwai migrate`, which carries the `prepare-commit-msg` hook into `.githooks/`. Until then a
hosted board's commits name nobody; on a machine a person sits at the hook does nothing either way.
