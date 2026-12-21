MINOR

**A deployment target can say who can open an app, and put something in front of it on Try it.** How people
sign in to an app is its owner's business and slipwai has no view on it, but a place an app is deployed to may
have one: a company's landing zone can stand a sign-in in front of everything there. The hand-over page then
said "nothing signs them in" of an app that is behind one, and Try it ran the app without what it is told by it.

- **`access`** in a target package's answers: a question, its answers and a sentence for each, in the target's
  own words. The page asks it, says the sentence, and tells the project's `./init` the answer in
  `SLIPWAI_ACCESS`.
- **`scripts/in-front.py`** in a project, shipped by a target: Try it starts it in front of the browser app and
  opens that address instead.

- **`rules`** in a target's `skiff` row: what its `agent_rules` say that holds without a staging environment too.
  A skiff's `AGENTS.md` has a paragraph of its own in place of the target's, so such a rule was in a liner alone.

No published target answers either, so nothing changes for `aws` and `azure`.

**Catch-up:** `slipwai migrate` brings the new Try it to an existing project.
