PATCH

**A stage's session cannot start the stage again.** A launch session ran `scripts/agents/launch.py --help` to
see what the script takes. The script read `--help` as the fleet's flags and launched: a second session, which
asked the same, and a third inside that, until they were ended by hand. `launch.py` and `model.py` now answer
`--help` with what they are, and refuse to run from inside the session they started.

**Catch-up:** `slipwai upgrade`.
