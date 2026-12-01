# changelog.d

One file per change, `<a-few-words>.md`. `slipwai package version` assembles them into the next entry of
`CHANGELOG.md` and deletes them.

One file per change rather than a block at the top of the changelog, because two changes in flight at once
are two branches inserting at the same spot. There is no shared line to conflict on here.

## The shape

```markdown
MINOR

**What changed, in a sentence somebody installing this would recognise.** Then a paragraph: what it does
for them, and what it cost if that matters.

**Catch-up:** what an existing project has to do to get it, as a command where there is one.
```

The first line is the level this change claims — `PATCH`, `MINOR` or `MAJOR`. The entry's level is the
highest any fragment claims, so a release carrying a fix and a new option is a MINOR and not both.

The conformance suite holds `VERSION`, `CHANGELOG.md` and this directory together: a released version has
an entry under its number and no fragments left over. That is why cutting a release is a command and not
an edit.
