MINOR

**Feedback about work that has merged becomes work, with nobody pressing again.** A confirmed *defect* or
*change* in a merged slice was sent to that stream's captain with the words *add a fix slice*. A captain can
chart nothing, and a stream that has finished has no captain, so nothing was built and the board said it had
been handed on. Confirming it now captures it as more work for that slice's feature, an idea under
`docs/intake/` with `extends`, and the harbourmaster runs the two steps **Model** and **Continue the build**
run: the model, then the chart and the split, landed on trunk through the full gate. The stream is then lit
for the new slices like any other. The Feedback card says, beside what each item became, whether its slices
are on the chart yet.

One idea is carried at a time, behind any new feature a person is still specifying. One that fails three
times is left with the reason on the Feedback card, and Model and Continue the build still take it by hand;
`python3 scripts/agents/more_work.py --again <slug>` gives it its tries afresh. Feedback about a slice still
being built goes to that slice as before. With no fleet running, nothing carries it until one is cast off.

**Catch-up:** `slipwai upgrade`, then restart the fleet. An item already confirmed as *told \<stream> about
\<slice>* for a merged slice made no work: say it again on the board and confirm it.
