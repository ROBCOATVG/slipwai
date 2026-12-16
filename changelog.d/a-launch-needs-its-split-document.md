PATCH

**A launch does not cast off until the split has written its document.** A chart holding the feature's
slices was the whole of "split", and on the event-modelling profile `make chart` puts them there from the
model before the split has run. One launch charted, skipped `specs/<feature>/story-split.md` because the
model already held the order, and cast off a fleet with no slice graph and no surfaces and states per slice.
Now `make launch` and the board's Continue the build both hold a feature to be split only where the chart
holds its slices and the document is there; where it is not, the launch session runs again and carries on
from the split, and a session that ends without it casts nothing off and says so.

**A first feature's chart is written under that feature.** `make chart` chose the first `specs/` folder with
a `slices/` directory, which a feature not yet sliced does not have, so the chart went to
`specs/model/chart.yaml`. It now stays where a chart already is, else takes the folder with slice records as
before, else the feature in hand.

**Two pages never answer to one surface name.** A page's surface is named by what follows the last dash in
its `<title>`, so four pages titled `<surface> — <product>` were four blocks in `mock-states.md` under the
product's name, of which `check-surfaces` kept the last and dropped three pages' approved states. The board
now calls pages that share a name by the part of the title before the dash, or by their file name;
`check-surfaces` refuses a `mock-states.md` in which one name heads two blocks; and `/mockups` says a page's
title is the surface's own name.

**`beside.py --fill` writes its decision as a record.** It appended to `decisions.md` alone, which
`make check-rendered` refuses until somebody moves the entry by hand; it now writes
`specs/<feature>/decisions/<id>.md` and renders the log, as `make decisions` does.

**Catch-up:** `slipwai migrate`, which carries the scripts and the page. A project whose chart is at
`specs/model/chart.yaml` moves it under its feature and runs `make chart`. A feature whose `mock-states.md`
has two blocks under one name approves its storyboard again, which names each page apart.
