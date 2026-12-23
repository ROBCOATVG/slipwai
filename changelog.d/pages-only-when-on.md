PATCH

**The model page is published only where GitHub Pages is on.** A private repository usually has Pages off,
and no agent may turn it on, so the event-model workflow's publish job failed with a 404 on every push: the
run still passed, but a red job read as a broken build to everybody who looked. The workflow now asks
whether the repository has a Pages site first, skips packaging and publishing where it has none, and says so
once as a notice. Turning Pages on is all it takes for the next push to publish.

**Catch-up:** `slipwai migrate` brings the new `.github/workflows/event-model.yml`.
