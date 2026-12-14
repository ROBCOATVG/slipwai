PATCH

**The mender waits for CI to reach its fix.** A commit pushed while the mender was at work went red for the
same reason a minute after its fix landed, and a second mender was sent at a trunk the fix was already on. It
found nothing to change, and trunk was handed to a person until CI passed on the fix. A red commit that does
not carry the landed fix now starts nothing.

**Catch-up:** `slipwai upgrade`, then restart the fleet.
