PATCH

**What a board starts in a new project is started for the person who made it.** On a board several people share,
`./init` was told of nobody, because nobody had acted in the new folder yet: its commits had no co-author, and
a deployment target that asks who made an app got no answer.

**A deployment that could not be set up no longer stops the rest of `./init`'s work.** Setting up the cloud is
its last step, and where that failed what it had written before was left uncommitted, which a slice's scope
check then refuses. It is committed, the draft goes on, and the voyage's *Init* row says the app is not deployed
yet and that `make bootstrap` sets that up. It used to say Init was done.

**Catch-up:** in a project where `./init` stopped at the bootstrap, commit what it left: `git status` shows it.
