MINOR

**The board is organised by feature.** A project with more than one feature, or with an idea waiting to be
one, has a rail down the Voyage window: All features, the features in progress, and the finished ones
collapsed. Choosing one puts it in the window's address (`/voyage?feature=<name>`), and its Work, Decisions,
Screens & storyboards, Model and Spec are that feature's. All features opens on an overview of tiles and a row
per feature, and its Work tab is a swimlane per feature, then a Hardening swimlane per careen fairway and a
Project-wide one for what names no slice or feature. A project with one feature sees the window it always
did.

**A feature is Built when every slice is done, and Finished when it owes nothing or you close it.** Its pill
says what it still owes — ungated capabilities, release blockers, demos you have not accepted, careen rows,
parks, unread low-confidence decisions. **Close feature** asks for an outcome for each: a capability built
before gating existed is written off as "predates gates" with one press, a demo can be accepted there and
then, and anything else can be carried over to a project-wide **Carried over** list, from which a new feature
or more work can be started. Closing clears the feature's noise by writing read receipts for its own
high-confidence decisions and notes; nothing is moved or archived, and the shared views simply leave finished
features out.

**A finished feature never parks a stream that is still at work.** The decision ceiling counted every unread
decision of the project. A decision of a closed feature's slice is no longer counted, by the captain or by the
board; a decision that names no slice still is.

**More work for a feature has a way in.** The ingest form asks whether an idea is a new feature or more work for
an existing one. More work is recorded as `docs/intake/<slug>/extends` — a hand-written `routed` file is read
the same way, so such ideas stop waiting for a yes that they are new — and the board's Model and Continue the
build buttons add its slices to that feature. Notes from a slice's session record their slice, and what a person
says from a feature's window records that feature, so each lands with the feature it is about.

**The board also draws every slice and decision under the feature its chart row names**, where a further
feature's unclaimed slices, their screenshots and some of their decisions sat under the first feature, and it
reads every chart rather than the first.

**Catch-up:** `slipwai migrate`, which carries the new decision ceiling, the `--feature` and slice-recording
`tell`, and the extension-aware `model.py`, `launch.py` and chart into the project's `scripts/agents/` and
commands. Until then the board keeps counting the ceiling the way the project's captain does, so it never says
*not blocking* over a stream that will park, and more work captured on the board waits for `/sail`.
