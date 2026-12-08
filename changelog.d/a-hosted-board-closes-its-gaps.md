PATCH

**A machine whose policy turns installs off installs no tools either.** `"installs": false` removed the Install button beside an agent and left the ones on the Settings page's *This machine* card, so a board an organisation hosts still offered to fetch Git, Node or Python onto its machine. Under that policy the card now carries no Install button, says that the machine's administrator installs what is missing, and the board refuses the install if it is asked for anyway. The line atop a start page says the same.

**A hosted machine hands a browser one known range of ports.** Try it serves each app on its `project.json` port plus 1000. Where the policy carries `preview`, Try it now refuses to start a web app that would land outside ports 3000 to 9999, and says which app and how to move it, so whoever runs the gateway opens that range and no other. `docs/reference/a-hosted-board.md` says which ports a gateway and a network rule have to let through.

**Catch-up:** `slipwai migrate` brings the new `try_it.py` and `machine.py`. Without a policy file nothing changes: every port and every Install button is as it was.
