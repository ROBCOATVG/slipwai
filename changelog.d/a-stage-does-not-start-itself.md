PATCH

**A stage's session cannot start the stage again.** A launch session ran `scripts/agents/launch.py --help` to
see what the script takes. The script read `--help` as the fleet's flags and launched: a second session, which
asked the same, and a third inside that, until they were ended by hand. `launch.py` and `model.py` now answer
`--help` with what they are, and refuse to run from inside the session they started.

**A launch is judged by the idea it charted.** With several pieces of more work waiting, charting the first
made the stages about the second, and the launch then said its session had split nothing. It asks which idea
it is charting before the session and judges that one.

**Feedback's work is followed onto trunk.** `more_work.py` handed its chart to the harbourmaster on a branch and
called that done. Trunk's gate refused the first one, the idea's folder had gone onto the branch with it, and
nothing listed it any more. What the harbourmaster did with the branch is now read back: a refused chart is
mended on its branch by a session told what the gate said, and handed on again, as one of its three tries.
The next idea is not started until the one before it is on trunk, since two modelled side by side took the
same slice ids.

**A person's feedback records stay on the board while their work is charted.** The session that charted one
item committed two other records with it, and they left the checkout with its branch: the Feedback card
listed one item of three. What is kept uncommitted under `docs/feedback/` and `docs/intake/` is put back
after the stage. A refused chart is mended in a worktree of its branch, so the checkout the board is drawn
from does not move.

**Catch-up:** `slipwai upgrade`.
