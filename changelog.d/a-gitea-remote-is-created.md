PATCH

**A remote on Gitea is created, as one on GitHub always was.** A project given `https://<gitea>/<owner>/<name>` and a target that deploys nothing had its `origin` added and a push tried, and only GitHub was ever created on: moustache-rating-app's push found no repository, and the project was finished without one. Where `GITEA_TOKEN` is set and the host answers as a Gitea, the board now creates the repository, private, by the calls the cloud targets' `bootstrap.py push` makes, then pushes `main`. With no token, the line that says the push failed says to create it or set `GITEA_TOKEN`.

**A fleet never casts off onto a remote nothing was pushed to.** Cast off and Continue the build publish an `origin` that has never been pushed to first, and refuse with what the forge said where it is still not there. moustache-rating-app's three captains spent an hour on their first claim, each a push to a repository that did not exist.

**A refused claim says what the forge answered.** The captains said "a forge that cannot be reached, not a race" of a forge that answered every push with *Repository not found*. A claim refused because `origin` does not exist now says so and how to make it; any other refusal carries git's own reason.

**Catch-up:** `slipwai migrate` brings the new `claims.py`; restart a running fleet to pick it up. The board's changes need nothing beyond upgrading slipwai.
