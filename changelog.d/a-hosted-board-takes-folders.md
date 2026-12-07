MINOR

**A hosted board no longer asks for a path on a machine nobody at it can see.** A board on your own machine asks that machine for a folder, with its own dialog. A board somebody hosts has no dialog, and fell back to a text box for a path on the host. Where the machine's policy names a `projects` folder, each of those questions is now what it is for somebody at a browser: the folder a brief is in is chosen on your own computer and uploaded, with every file in its place; a requirements document on the adopt tab is uploaded the same way; a repository to adopt is given by its address and cloned; the project a window shows is picked from a list by name; and where a project is made is not asked. An upload is held to what a brief already is, 200 files and 50 MB, and a dotfile is not sent. `docs/reference/a-hosted-board.md` has the rest under *Folders*.

**Catch-up:** nothing; without `projects` in `/etc/slipwai/policy.json` every folder is chosen exactly as before.
