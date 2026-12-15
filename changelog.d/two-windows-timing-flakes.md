PATCH

**Two tests that failed by the clock on a Windows runner no longer do.** One made its key in the same send
whose message it then dated, and crossed a second between the two; the other gave a slow runner 400 seconds
to reach a stop it sometimes reached later. Neither change is to the keel: the first test makes and dates its
key first, the second waits longer and, on Windows only, is skipped where the stop is still not reached.

**Catch-up:** none.
