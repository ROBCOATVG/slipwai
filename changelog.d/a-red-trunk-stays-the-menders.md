PATCH

**A red trunk is not handed to a person while the mender is still fixing it.** Two attempts written in the
same second were read by their time, so the second was given the first one's failure and counted as spent
while it was at work: trunk was parked for a person a moment before the fix landed, and nothing looked at it
again. An attempt is now read by the outcome written after it.

**A fix that lands and leaves trunk red is followed by another.** Where CI fails on the mender's own commit,
by another test or by one that passes where the fix was made, the mender is sent again with its attempts
afresh. A person is asked once three of its fixes have landed and trunk is still red.

**A trunk handed to a person is held at the commit that was named.** Red at a later commit, the mender's
fix or a person's push, is the mender's to look at again.

**Catch-up:** `slipwai upgrade`, then restart the fleet.
