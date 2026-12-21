PATCH

**An agent installed on a machine no longer moves every board to itself.** With *Runs on* left at Auto, a board took
the first agent found as a program, so installing opencode moved boards that ran on Codex. Where the machine's policy
lists `harnesses`, Auto is now the first of them it can launch: the order of the list is the owner's.

**A conversation stays with the agent it was begun with.** A sketch's was loaded on whichever agent the board ran on,
and one agent's session is an invalid id to another. The agent is kept beside the session, and a sketch goes on with
it while this machine can launch it. Where it cannot, or in a console or a stage, a new conversation is begun and says
so, from the files as they are.

**Catch-up:** nothing; put a policy's `harnesses` in the order they are preferred.
