MINOR

**A parked slice or stream has a Go ahead button.** Wherever the board draws a park a person can let go on
with one press — a slice that has used every run it may without a person, one whose session went quiet or
stopped with an error, a demo sent back, a spent stage budget, a park waiting on something only a person can
land — its card carries one big button whose words say what pressing it means: *Go ahead: run it again*, *Go
ahead: it is right as it is*, *Go ahead: give it more time*, *Done: carry on*. A park that lifts by itself (a
usage limit, a red trunk), a question that wants its answer, and a mock-up waiting on Approve or Reject get
none. `python3 scripts/agents/fleet.py go <stream> [--slice <id>] [--read-decisions] [<note>]` is the same
from a terminal, planned by the same module, so the two answer a park one way.

**Going ahead ticks what a person owes and leaves the fleet's checks to the fleet.** The old *Sorted, carry
on* and *I have landed it, carry on* buttons sent a word, and a word clears a park whatever its needs: a
slice waiting on a fix and a check of it ran again before the fix had landed. Go ahead ticks every need a
person owes, sends a word only where nothing else answers the park, and says when the park waits on a check
the harbourmaster runs against trunk.

**Under `/cruise` the decision ceiling no longer holds a person's answer.** The ceiling parks nothing under
`/cruise` — the skipper decides because the person said it should — and yet a person's go-ahead to a park was
held while more decisions stood unread than the ceiling allows: manda's modelling stream sat parked all night
with its answer written. The harbourmaster and the board's *HELD* line now agree with the inbox. Outside
`/cruise`, a held go-ahead is offered as *Mark N decisions read, and go ahead*, the reading the ceiling asks
for, written as the board's Mark read writes it.

**A captain with nothing to start names the slice parked for a person first**, rather than the first slice
not yet claimed, which on manda was a slice of a long-finished feature.

**A story step's file is sent as its bytes.** `try_it.py` sent every body through JSON, so a step uploading a
CSV as `application/octet-stream` reached the app as one quoted line and was recorded as no grid at all. A
string body under a content type that is not JSON is now sent as written; everything else is JSON as before.

**Catch-up:** `slipwai migrate`, which carries `fleet.py go`, the shared `go_ahead.py`, the harbourmaster's
reading of the ceiling under `/cruise` and `try_it.py`'s file bodies; then restart the harbourmaster
(`/cruise-stop`, then cast off again), since a running one keeps the rule it started with. Nothing in a
project's own code changes, and no setting moves.
