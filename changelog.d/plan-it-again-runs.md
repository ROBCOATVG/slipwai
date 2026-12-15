PATCH

**Plan it again works from the installed app.** It started the project's planning script with the board's own
interpreter, which in the packaged app is the app itself: the script's path was read as one of its verbs, and
the button answered with a usage line. It is started under the project's own Python, as every other script
of the toolkit is.

**Catch-up:** `slipwai upgrade`, and install the board app of the same version.
