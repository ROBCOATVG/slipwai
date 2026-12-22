MINOR

**A project made by an older slipwai can be updated from its Voyage, with no terminal.** The board used to say
`slipwai migrate` brings the project up to date, which a hosted board gave nobody a way to run. Now the Voyage
has an Update card: it lists the changes that touch the project's own files and runs the migration with a
press. The result is one commit on this machine. Nothing is pushed until you press Push and deploy, which
starts a deploy, and Undo puts the project back until then. Where the update and the project changed the same
lines, the card names the files and offers two choices: have the project's agent settle them (you check what it
did before anything is committed), or cancel the update. The button is held, with the reason, while the fleet,
a step or a conversation is running, or while work is uncommitted. Not now puts the offer away until the next
version.

**Catch-up:** nothing; the card comes with the board after `slipwai upgrade` and a restart.
