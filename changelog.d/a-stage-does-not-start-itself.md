PATCH

**A stage's session cannot start the stage again.** A launch session ran `scripts/agents/launch.py --help` to
see what the script takes. The script read `--help` as the fleet's flags and launched: a second session, which
asked the same, and a third inside that, until they were ended by hand. `launch.py` and `model.py` now answer
`--help` with what they are, and refuse to run from inside the session they started.

**A launch is judged by the idea it charted.** With several pieces of more work waiting, charting the first
made the stages about the second, and the launch then said its session had split nothing. It asks which idea
it is charting before the session and judges that one.

**Catch-up:** `slipwai upgrade`.
