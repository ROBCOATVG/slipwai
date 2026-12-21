MINOR

**The page from a brief asks where the project runs and how it goes live.** It used to decide both and say so
in passing. Now there are two questions with every answer in front of you. *Where it runs* lists the places
this machine can start on, and *How it goes live* is one of three: production only; test, then production when
you say so; or test, then production automatically. The brief picks the first answer (customers, or an
emergency when it is down, start with a test environment and production held) and you change it on the page.
The form asks the same. The answers become `--shape` and `./init --auto-promote`, which a board had no way to
give before, so a board's project went live by itself without a word about it.

**It asks for the repository too.** Without one `./init` skips the push and the bootstrap, so a project made
from a brief for a cloud was never deployed. A brief that names a cloud installed from somewhere other than
slipwai's own list is now taken there as well, instead of starting on the laptop.

**The page says when nothing signs people in.** It said "Signed in by the people who work here, and nobody
else" of projects with no sign-in, or with one whose flow is not written yet. For a product's own users it now
says where the service does not yet check who is calling it, which is any language with no framework.

**A release that fails its smoke test in production goes back by itself**, to the last one that worked, and the
run stays red. Only where the deployment target says its smoke test waits for an environment to wake and proves
the release just deployed (`rolls_back` in its pipeline answers); no published target says so yet.

**A machine's policy can say where projects go**, with `target` and `repository`:
[a hosted board](docs/reference/a-hosted-board.md).

**Catch-up:** `slipwai migrate` brings the workflow to a project whose target says `rolls_back`. Nothing else.
