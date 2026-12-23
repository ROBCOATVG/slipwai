<!-- One entry per release, newest first, assembled by `make release` from `changelog.d/`.
     Never edited by hand above the line a release wrote: write a fragment instead. -->

# Changelog

What changed in each release, for the person who just upgraded. `slipwai upgrade` prints the entries
between the version you had and the version you got, so this file and that command say the same thing.

Each entry's level — `PATCH`, `MINOR` or `MAJOR` — is the highest any of its changes claimed.

## 2.3.0 — MINOR

**An agent installed on a machine no longer moves every board to itself.** With *Runs on* left at Auto, a board took
the first agent found as a program, so installing opencode moved boards that ran on Codex. Where the machine's policy
lists `harnesses`, Auto is now the first of them it can launch: the order of the list is the owner's.

**A conversation stays with the agent it was begun with.** A sketch's was loaded on whichever agent the board ran on,
and one agent's session is an invalid id to another. The agent is kept beside the session, and a sketch goes on with
it while this machine can launch it. Where it cannot, or in a console or a stage, a new conversation is begun and says
so, from the files as they are.

**Catch-up:** nothing; put a policy's `harnesses` in the order they are preferred.

**A brief's service is written in its app's language, or the catalogue's default, not in Python by
accident.** The hand-over from a brief that named nowhere to run took every answer from the `laptop-trial`
quickstart, its language among them, and that quickstart says Python. So a brief that drew screens got a
TypeScript browser app over a Python service, and one with no screens got Python too, while the start
page's own default was TypeScript. On that start the service is now written in its app's language, and with
no app in the catalogue's default (TypeScript, while it is the lowest `order`). A brief that names a place
keeps that place's quickstart's language. *Change something* still offers every language.

**Catch-up:** nothing. A project already generated keeps its language.

**A launch that parks on your decision has finished, and says so.** A launch that stopped on a question
only you could answer was told three times it had not finished, because the board looked for a split and
nothing else. colleague-feed's launch, told so, wrote a `park` line into a deck log by hand to be seen
parking; `park` is a harbour-log kind, every reader refused the log at that line, and the fairway's captain
would not start. The board now reads a session that ends on `parked: <why>` as parked: it asks nothing
more, says what you have to decide, and casts nothing off.

**A stage writes its decision and its question through a command.** `scripts/agents/deck_line.py decision`
and `question` write the chart's context answer and an open seam, checked as every captain line is, where
the chart and event-modelling pages had a session append JSON by hand. A stage says a park; it never
writes one.

**Catch-up:** `slipwai migrate` brings the new `deck_line.py`, `commands/chart.md` and `commands/launch.md`
into a project. A deck log that already holds a hand-written `park` line still stops its captain: delete
that line (the `question` beside it already says what is waiting).

**What a board starts in a new project is started for the person who made it.** On a board several people share,
`./init` was told of nobody, because nobody had acted in the new folder yet: its commits had no co-author, and
a deployment target that asks who made an app got no answer.

**A deployment that could not be set up no longer stops the rest of `./init`'s work.** Setting up the cloud is
its last step, and where that failed what it had written before was left uncommitted, which a slice's scope
check then refuses. It is committed, the draft goes on, and the voyage's *Init* row says the app is not deployed
yet and that `make bootstrap` sets that up. It used to say Init was done.

**Catch-up:** in a project where `./init` stopped at the bootstrap, commit what it left: `git status` shows it.

**A storyboard turned down is drawn again.** Over the Agent Client Protocol, which is how a board draws, the agent was
asked for the same command with no word of the disapproval, found its drawings there, and ended its turn: the board
called that drawn. It is told the reason now and that this is a redraw, is held to having changed a drawing, is asked
once more where it has not, and then says that it failed, with *Draw the storyboard* still offered.

**What a person says at the storyboard is said of the specification too.** Where a reason, or a message in the
storyboard's conversation, goes against `spec.md`, their word wins and the specification is changed in the same turn.

**The Models tab says what each profile runs on, and changes it.** It could give a stage a profile and not a profile a
model. The project's default model is there as well. Each is written by the project's own script.

**A machine's policy may name `profiles`**: the model a new project's `fast`, or any other, runs on for each agent. A
profile with no model of its own is said to run on the host model, where it was said to have "no identifier mapped",
which an agent read as a stage that cannot run.

**A place the drawing guessed does not outrank the machine's.** A brief whose *Where it runs* said "nowhere yet
(proposed)" made a project that is deployed nowhere on a board whose projects go somewhere.

**Catch-up:** nothing for a new project. In an old one, set a profile's model on the Models tab.

**A project can be deleted, so it can be started again under the same name.** The voyage has a *Project*
tab: type the project's name and press Delete. Its folder goes, with the slice and Try it checkouts git made
beside it, and the board forgets what it held about it, so a project made again with that name starts from
nothing; the window goes back to the Board. `slipwai project delete [<folder>]` does the same from a
terminal, asking for the name, or taking it as `--confirm <name>`; on a hosted machine the project's name
will do for the folder. It is refused while anything still runs there — the fleet, a step, a conversation
answering, Try it's apps — and the refusal says what to stop. A repository the project was pushed to is not
touched. On a hosted board only a project in its projects folder can be deleted; on your own machine only a
folder with a `project.json`, and never your home folder or anything above it.

**Catch-up:** nothing; the tab and the command come with the upgrade.

**A message's receipt and stowed work are written by command, and a park under `/cruise` is said, never
written.** `/cruise` told its session to answer each message with a `read` line and to "write the park
line", and `/sail` told a stage over budget to append a `stowed` line, with no command for any of them. The
only way to do it was to append JSON to the deck log by hand. That is how one launch wrote a `park` line
every reader refused. Now `python3 scripts/agents/deck_line.py read --fairway <stream> --told <instant>`
writes the receipt, only for a `told` that log holds and only once, and `deck_line.py stowed --slice <id>
--from <stage> --what <…>` writes the stowed line against a slice the chart holds. A cruise park is the
last line of the reply, `cruise: parked: <what a person must provide or decide>`, as every other stage
says it.

**The captain reads a slice's park.** A slice's session that ended its reply on `cruise: parked: <why>`
without closing its gate was run again for the attempts it had, and parked at last on a missing mark. The
captain now parks it at once, on its own words, with a need a person answers.

**The captain's event record gives `cost.ready_seconds` in seconds.** It held the clock's raw reading, the
machine's uptime, instead of how long the captain's session took to be ready.

**Docs:** a new reference page, *How the agents fit together*, maps the flow from a document to trunk, who
runs each part, which line each writes, and how a wait opens and closes. The glossary and the logs page
list every line kind `logs.py` declares.

**Catch-up:** `slipwai migrate` carries the new `deck_line.py`, `captain.py`, `captain_events.py` and the
reworded `/cruise` and `/sail` pages into a project.

**A storyboard's screens are styled on a hosted board, as they are on your own.** The storyboard framed
each screen in a bare `sandbox`, which takes the frame's origin away. The screen's stylesheet was then
requested as if from another site, and the browser sent no cookie with it. Behind a hosted board's sign-in
the stylesheet was refused, and the screens showed as unstyled text, put up for your verdict. On a board
with no sign-in they rendered, so the stage never saw it. The storyboard skill now frames a static screen with
`sandbox="allow-same-origin"`, which still withholds scripts, forms, popups, navigation and downloads, and
`existing.py --check`, which the drawing runs and the stage runs when it ends, refuses a frame without it.

**Catch-up:** `slipwai migrate` carries the new `skills/storyboard/SKILL.md` and
`scripts/agents/existing.py`. A storyboard already drawn keeps its frames: disapprove it with "frames need
`sandbox="allow-same-origin"`" and the redraw follows the skill.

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

**Start from an idea leads you through its four steps before the hand-over.** The agent used to stay on
*Describe* for as long as you kept asking for changes, and the hand-over button appeared as soon as anything
was written, so the obvious next move was to hand over a brief whose states were never walked or checked.
Now the agent moves on by itself once you are happy with the drawing, and every answer ends with a question
or with what comes next. A line under the steps says what the current one is for, and a **Next** button moves
on when the agent has not. **Hand over** appears only once the agent says the brief is ready.

**Catch-up:** nothing; the board serves the new page after `slipwai upgrade` and a restart. A sketch already
under way carries on from its current step.

**Work a stage left uncommitted no longer holds the Update card back with no way out.** The update needs a clean
project so it can be undone on its own, and on a hosted board nobody can commit what the storyboard or the model
wrote. Where that is the only thing in the way, the card lists the files and offers Commit them and update: they
are committed first, as work in progress, then the update runs, and Undo comes back to them. A running fleet,
step or conversation still holds it.

**Catch-up:** nothing; it comes with the board.

**Where nobody has picked a model, a session runs on the first one the machine's policy lists.** The page a project is
made from picked the first in the alphabet, which put Claude Code's specifications on Haiku, and a board's own
sessions ran on whatever the agent chose. A policy's `models` are now read in order, for both.

**Catch-up:** nothing; put each harness's `models` in a policy strongest first.

**A question about how the work splits no longer reads as the fleet waiting on you.** When modelling or the chart
asks you to confirm how it divides the work, nothing waits on the answer: the build goes ahead on its
recommendation. The Voyage's steps counted it as the fleet stopped, so Slices turned red before anything was split
and the next step said "Answer what the fleet is waiting on" instead of Continue the build. Now Slices stays
untouched, Chart & split says the split is yours to confirm, and the next step is Continue the build.

**Catch-up:** nothing; the board reads it this way after an upgrade.

**The repository's own checks finish in about half the time, and a test that hangs says which it is.** Nothing changes
for a project; this is the keel's CI. The suite now runs in six shards a platform instead of four, balanced on timings
re-read from a recent run (`scripts/test-durations.py`; half the test modules had never been timed). The captain
parity check runs as its own job alongside the shards, instead of after one of them. And each shard's tests run under
`scripts/watchdog.py`, which stops a stuck shard at 20 minutes and names the test it was stuck in. Before, the job hit
its 30-minute limit and was cancelled with no log at all. One last job, `all checks passed`, waits for all the
others, so the branch rules can require that one name however many shards there are.

**Catch-up:** nothing; it is the keel's own CI.

**Hand over stays hidden until the brief is ready.** The button's own style drew it even while the page
had hidden it, so it showed on every sketch with a document, ready or not.

**Catch-up:** nothing; the board serves the fixed page after `slipwai upgrade` and a restart.

**An update from the board runs `/catch-up` straight after it merges.** `slipwai migrate` only writes what the
newer factory asks of a project's own code; `/catch-up` is what does it, before anything is pushed, and on a
hosted board nobody had a terminal to run it in. Now the project's agent runs it as the update's last step,
commits what it changed as a commit of its own, and says what it found on the Updated card. Push and deploy is
held until catch-up has run and passed, and Run catch-up runs it on an update it did not follow. Undo takes its
changes back with the update.

**Catch-up:** nothing; it comes with the board.

**A project made by an older slipwai can be updated from its Voyage, with no terminal.** The board used to say
`slipwai migrate` brings the project up to date, which a hosted board gave nobody a way to run. Now the Voyage
has an Update card: it lists the changes that touch the project's own files and runs the migration with a
press. The result is one commit on this machine. Nothing is pushed until you press Push and deploy, which
starts a deploy, and Undo puts the project back until then. Where the update and the project changed the same
lines, the card names the files and offers two choices: have the project's agent settle them (you check what it
did before anything is committed), or cancel the update. The button is held, with the reason, while the fleet,
a step or a conversation is running, or while work is uncommitted. Not now puts the offer away until the next
version.

**Catch-up:** nothing; the card comes with the board after `slipwai upgrade` and a restart.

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

**The page a project is made from asks which agent runs its board, and on which default model.** It took the board's agent and said so in
one line; another one was behind *Change something*, and the model was nowhere. Now the agents this machine can run
are rows with the board's own picked, and the models of the one picked are under it. The answer is the project's: the
board's Settings do not move. It is said as the default, with what it does not decide: a stage whose profile has a
model of its own in `.specify/models.json`, as the fast ones have on Claude Code, still runs on that.

**Every session a project starts is put on its default model.** `.specify/cruise.json`'s `model` was read by the captains and
by nothing else, so a draft, a storyboard, a model or a launch ran on whatever the agent chose by itself. They all
read it now, the board's sessions in the project too. The board notes beside it, as `model_for`, which agent it was
picked for, so `./init` run again for another agent is not handed a name that agent does not know.

**opencode takes a model in its headless sessions**, as `--model`.

**A project that is made opens its voyage by itself.** It was opened in another tab, which a browser refuses that long
after the click, so a link was left to press. The same window goes there.

**Catch-up:** nothing; a project with no `model` set runs as it did. `/cruise-settings model=<name>` sets one.

## 2.2.0 — MINOR

**The board no longer sails a fleet onto a repository that isn't there.** Cast off and Continue the build
already checked that origin existed, creating it through the project's forge where it did not. But a board
moving on by itself after the model, or after an approved storyboard, started the launch without that check,
and every captain then failed the same claim push. Now the check is the launch's first step whichever way it
starts. Where origin can't be created, the launch stops there and says why, and nothing is cast off.

**Catch-up:** nothing; the board does it from this release.

**The board is organised by feature.** A project with more than one feature, or with an idea waiting to be
one, has a rail down the Voyage window: All features, the features in progress, and the finished ones
collapsed. Choosing one puts it in the window's address (`/voyage?feature=<name>`), and its Work, Decisions,
Screens & storyboards, Model and Spec are that feature's. All features opens on an overview of tiles and a row
per feature, and its Work tab is a swimlane per feature, then a Hardening swimlane per careen fairway and a
Project-wide one for what names no slice or feature. A project with one feature sees the window it always
did.

**A feature is Built when every slice is done, and Finished when it owes nothing or you close it.** Its pill
says what it still owes — ungated capabilities, release blockers, demos you have not accepted, careen rows,
parks, unread low-confidence decisions. **Close feature** asks for an outcome for each: a capability built
before gating existed is written off as "predates gates" with one press, a demo can be accepted there and
then, and anything else can be carried over to a project-wide **Carried over** list, from which a new feature
or more work can be started. Closing clears the feature's noise by writing read receipts for its own
high-confidence decisions and notes; nothing is moved or archived, and the shared views simply leave finished
features out.

**A finished feature never parks a stream that is still at work.** The decision ceiling counted every unread
decision of the project. A decision of a closed feature's slice is no longer counted, by the captain or by the
board; a decision that names no slice still is.

**More work for a feature has a way in.** The ingest form asks whether an idea is a new feature or more work for
an existing one. More work is recorded as `docs/intake/<slug>/extends` — a hand-written `routed` file is read
the same way, so such ideas stop waiting for a yes that they are new — and the board's Model and Continue the
build buttons add its slices to that feature. Notes from a slice's session record their slice, and what a person
says from a feature's window records that feature, so each lands with the feature it is about.

**The board also draws every slice and decision under the feature its chart row names**, where a further
feature's unclaimed slices, their screenshots and some of their decisions sat under the first feature, and it
reads every chart rather than the first.

**Catch-up:** `slipwai migrate`, which carries the new decision ceiling, the `--feature` and slice-recording
`tell`, and the extension-aware `model.py`, `launch.py` and chart into the project's `scripts/agents/` and
commands. Until then the board keeps counting the ceiling the way the project's captain does, so it never says
*not blocking* over a stream that will park, and more work captured on the board waits for `/sail`.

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

**Try it lists what there is to try by capability, each with its stories.** The card showed one link per
record every slice's story made — ninety-one in one list on a real project, their labels the slices' own
acceptance scripts. It now shows each capability that has something built, whether it is walked and
accepted, and the stories in it: a short title, who to sign in as, and a link that opens it. Where the hand
filmed a capability's walk, the chapters of that walk are its stories. A story whose data did not load is a
row that says what refused it, and its capability is open when the card is.

**A capability that is held back says by what.** Its chip counts what its record names — stand-ins, screens
the walk could not reach, slices with no story — and each line is listed under it.

**A further feature has a view of its own.** Where a project has more than one feature, the card offers
each: its new stories, and the stories it added to capabilities an earlier feature built, marked *new* and
*changed*.

**A story can name a day in the past.** `{today-8}` is read as `{today+3}` always was. Before, it was
written into the record as it stood, and one such date in a workspace's creation time made a project's list
of every deal answer 500. `make check-try` and the seed now refuse any `{today…}` or `{next-…}` they cannot
read, naming it, where they used to pass it through.

**Try it notices when its kept data is gone.** It loads only the stories it has not loaded, and trusted its
own list of which those were; a database made again under that list left links to records that did not
exist. It now remembers which Compose volumes its data is in and when they were made, and loads every story
again when they are not the ones it remembers.

**A capability with a screen is not the hand's to accept without its film.** The film of a capability's
walk is what a person watches before they use the thing, and its chapters are the stories the card lists; a
walk whose recording failed used to be accepted all the same. `deck_line.py accepted` and `demo-due` now
refuse a capability one of whose stories opens a screen until its film is there, saying how to make it. A
person's Accept on the board is not held by it, and a capability accepted already stays accepted. The card
says *no film* on a walked capability that has none.

**A stop asked of the fleet is no longer undone by the harbourmaster.** The harbourmaster's stop was raised
as an ordinary fault, and a pass that happened to be relighting the fleet when it arrived caught it, said
*the fleet could not be relit ()*, and carried on — then lit again the captains that had stopped. It now
leaves whatever it was doing.

**Two slices that wait on each other no longer stop a stream in silence.** A view that creates a screen
steered by the one event a later slice sets, and that slice depended on the view because it extends the
screen: clearance held both and each captain said *nothing to start*. A view or an automation whose only
setter waits on it now has clearance, and is told its story has to give the event. For any other pattern
the model check refuses the split, and a captain that meets one already charted parks its stream for a
person, saying which two slices and why.

**A waiting judgement is talked through, not answered in one line.** A row under *Needs your judgement* has
**Talk about this** where its answer box was. It opens *Ask about this project* on that question: the session
says what is being asked and what each answer leads to, the person asks what they like, and the answer is sent
from a box under the conversation — typed, or drafted from the talk at a press and theirs to change — to the
slice that asked, as the box sent it. The one-line box is still under the row's *Details*.

**On a Mac, a root an administrator put in the System keychain now counts.** The keel verified HTTPS against
OpenSSL's own file and never the keychain, so a self-hosted forge behind an organisation's proxy answered
`curl` and refused the keel: the probe that asks a remote's host which forge it is failed on the certificate,
no forge was recorded, and the project's first merge was refused. The System keychain's certificates are
now added to what every request verifies against; a login keychain is not read.

**A remote typed for a cloud target is no longer asked for again while `./init` is adding it.** A target that
deploys is handed its repository by `./init`, which adds `origin` near its end; until then the board read the
project as having no remote and showed *Add the remote* for the URL just typed. The URL is now kept until
`origin` exists, the question is not shown meanwhile, and where `./init` stopped before adding it, Cast off
adds it and publishes.

**Catch-up:** `slipwai migrate`, then *Update to newest* on the card (`make try-update`). A Try it started
before this has no record of its volumes, so where its links already open nothing, *Start over with fresh
data* (`make try-fresh`) once.

**An answer typed on the board lets the slice that asked it start.** An answer to a question goes to the
slice that asked it, where only that slice's own session reads it. A slice is never started while one of
its questions stands open, so for a slice that had not run yet nothing ever read the answer: the question
stayed open, the captain said *nothing to start* and exited, and the feature said *building* with every
other slice merged. manda's last slice of a feature sat like that until somebody pressed *Done* on the
hand-back card that asked the same thing. The harbourmaster now reads a person's answer waiting in the
inbox and writes the question's `question-met` receipt, which takes it, and the hand-back's decision need,
off *Waiting on you* and lets the slice start. The words stay in the inbox and reach the slice's session
when it runs. Only a person's signed message that has not been taken back counts, and a changed answer
counts as the newer one.

**Catch-up:** `slipwai migrate`, which carries the harbourmaster's new reading; then restart the
harbourmaster (`/cruise-stop`, then cast off again), since a running one keeps the rule it started with. An
answer already sitting in an inbox is picked up on the first pass after the restart.

**A fix you agree on the board reaches trunk while trunk is red.** When the trunk mender cannot fix a red
trunk — it may not add a step to a CI workflow, say — the fix is a person's: you choose it on the board, and
the session commits it beside trunk and queues it for the harbourmaster. The harbourmaster used to land
nothing from that queue while trunk was red, so the commit that would have turned trunk green waited for the
green only it could bring, and you were told to push to `main` by hand. The queue now lands on a red trunk
through the same rebase and full gate as before, exactly as the mender's own fix always did. A fix whose
gate fails is refused with the reason, under *Waiting on you*, rather than waiting silently. Slices still
merge only onto a green trunk.

**Catch-up:** `slipwai migrate`, which carries the harbourmaster's new rule; then restart the harbourmaster
(`/cruise-stop`, then cast off again), since a running one keeps the rule it started with. A fix already
sitting in the queue lands on the first pass after the restart.

**`/streams` shows every stream side by side, by feature.** A person sailing by hand had `/claim` for who
holds each stream, a column of every slice from `/clearance`, and the deck logs for what a stream waits on them
for, and put them together themselves. `/streams` (`scripts/agents/streams.py`) says them once: a block a
feature — a finished one in a line, one with work left with each stream's share under it and its open slices
with the chart's reason — then each stream's state, holder, last line and what it waits on you for.
`/streams <stream>` lists every open slice of one stream, and `/streams 004` one feature. It reads and changes
nothing, with or without a fleet, and a chart too slow to read is said as that, never as empty streams.

**A withdrawn slice's park no longer reads as waiting on you in `inbox.py`.** `logs.open_parks` already took a
later `withdrawn` as answering a park; the inbox's own copy of the rule took only a `claimed`, so manda's S118,
S120 and S127, withdrawn on 2 December, still counted two days later.

**Catch-up:** `slipwai migrate` brings the command and the script.

**An idea can be deleted from the first page.** Each idea under *Pick up where you left off* has a × beside it.
It asks first, then removes the idea's conversation and its folder, with the brief and the prototype. A project
already started from that idea keeps the copy of the brief it took. An idea whose answer is still being written
is not deleted: stop the answer, then delete it.

**Catch-up:** nothing; the board does it from this release.

**A machine can carry a policy, so an organisation can host the board for its people.** `/etc/slipwai/policy.json` (`%ProgramData%\slipwai\policy.json` on Windows) names the harnesses, the models for each harness and the deployment targets that machine may use, and can turn off the Settings page's Install and Sign in buttons. Anything outside a list is not offered at all: not on the Settings page, not to Auto, not in the first page's questions, and `generate`, `adopt` and `make check-agents` refuse it by name. A fleet stage mapped to a model the policy leaves out runs on the host model and says so. A missing key is no limit and a missing file is no policy, so a machine without one behaves exactly as before. `docs/reference/a-hosted-board.md` has every key.

**A board behind a gateway takes its own controls.** Every button on a board reached as `https://board.example.org` was refused as a POST from another site, because the board only knew the address it had bound. The policy's `origin` names the one other address the board is reached at. A POST from any other origin is still refused.

**The app Try it runs can be opened from another machine.** The policy's `preview`, such as `https://try-{port}.example.org`, says what a port on the board's machine is called from a browser elsewhere. Try it gives the app's address in that form, starts the browser app listening on every address, and tells Vite the name it will be asked for.

**The Try it card opens the app already signed in.** Where the browser app can take it, each link on the card and an *Open as them* link beside each person open the app signed in as that person, with no name or password to type. The board asks the project's `try_it.py session <person>` for the tokens and hands them to the app in the address's fragment. The service checks them as it checks any token. This is what makes a product with sign-in usable on a hosted board, where the browser cannot reach the local sign-in server. An app that cannot take a handed sign-in keeps the name and password on the card.

**Catch-up:** `slipwai migrate` brings the new `try_it.py`, `models.py` and `machine.py`. *Open as* also needs a browser app whose sign-in module takes a handed sign-in, which arrives with the TypeScript language package's next release. Without a policy file nothing else changes.

**A gate that fails on every branch is trunk's, and trunk is what gets mended.** One project's trunk began to
fail the day after its last merge: a test read the machine's date. Its CI, which had run the day before, still
said green, and trunk's state was read from nowhere else. Every branch queued after that was refused for a
failure none of them had touched: four pieces of confirmed feedback used all their tries, the sessions sent to
mend each rightly changed nothing, and a person was asked whether to plan them again.

- **Trunk is gated by itself when a branch's gate fails.** Once per trunk commit. Where trunk alone fails, the
  branch is not judged and nothing is counted against it.
- **That trunk is red**, whatever its CI last said, until something lands that moves it. The board says so
  and no slice is sent back into its berth for it.
- **The mender is sent**, told what the gate said and that a gate which passed when trunk was pushed and fails
  now is often a test that reads the date or the clock.
- **Queued work waits; it is not refused.** Each queued branch is gated once against that trunk, because one of
  them may be the mend, and lands on the trunk the mend leaves.

**Catch-up:** `slipwai upgrade`, then `slipwai migrate` in each project and restart its fleet. Feedback the
planner gave up on while trunk failed by itself is given its tries again with *Plan it again*.

**A storyboard made from a hand-over is complete: every screen is on it.** The
board's first page hands each surface over as a page of state headings with a sentence under each, and the
storyboard stage took any page under `docs/design/` for a finished mock-up: frame it where it lies, review
it, never draw it again. So a project that began on the first page got a storyboard of paragraphs, with the
only screens inside the prototype embedded above them, and a review listing states nobody then drew. Now
`/mockups` draws a handed-over state that is said in words as a page beside the storyboard — the same as the
prototype shows it, where it does, and in the same look where it does not — with the page's title, state
headings and `data-decided` marks kept. And the storyboard it ends with is complete: every surface the
specification implies has a page and every screen is drawn — a state that is a drawn one with a small
thing different may be described against it — so a state the review finds missing is
added and listed under `## Improved` in `research.md`, not left as a finding. A Blocker or an open question
does not leave a screen out: the state is drawn as handed over, or as recommended and marked proposed where
it was missing, and the question stays open. Nothing is written under `docs/design/`. `existing.md` says, under *Design*,
how many states of each handed-over page are in words and not drawn.

**Catch-up:** `slipwai migrate`, which carries the page and the script. A feature whose storyboard frames handed-over pages of words can be drawn again: disapprove
the storyboard with that as the reason, or press Draw the storyboard where no verdict was given.

**A machine whose policy turns installs off installs no tools either.** `"installs": false` removed the Install button beside an agent and left the ones on the Settings page's *This machine* card, so a board an organisation hosts still offered to fetch Git, Node or Python onto its machine. Under that policy the card now carries no Install button, says that the machine's administrator installs what is missing, and the board refuses the install if it is asked for anyway. The line atop a start page says the same.

**A hosted machine hands a browser one known range of ports.** Try it serves each app on its `project.json` port plus 1000. Where the policy carries `preview`, Try it now refuses to start a web app that would land outside ports 3000 to 9999, and says which app and how to move it, so whoever runs the gateway opens that range and no other. `docs/reference/a-hosted-board.md` says which ports a gateway and a network rule have to let through.

**A target can be installed without any language having heard of it.** A language names the targets it is offered under, so a new target, or an organisation's own copy of a cloud's target, was refused at `generate` until every language package named it. A target that needs nothing of a language beyond what every backend already answers now says `"any_backend": true` in its `target.json`, and is offered with every installed language. A target without it is offered where a language names it, as before. `docs/reference/package-kinds.md` has the rule.

**Catch-up:** `slipwai migrate` brings the new `try_it.py` and `machine.py`. Without a policy file nothing changes: every port and every Install button is as it was.

**A hosted board offers no package to install.** On a machine whose policy turns installs off, the Packages
tab lists only what is installed (and, of the targets, only those the policy allows), with no Install
button, no install command and no count of what a channel offers; the install route refuses as well. A
machine with no policy is unchanged.

**Catch-up:** nothing; the change is to the board on a machine with a policy, not to any project.

**A hosted board no longer asks for a path on a machine nobody at it can see.** A board on your own machine asks that machine for a folder, with its own dialog. A board somebody hosts has no dialog, and fell back to a text box for a path on the host. Where the machine's policy names a `projects` folder, each of those questions is now what it is for somebody at a browser: the folder a brief is in is chosen on your own computer and uploaded, with every file in its place; a requirements document on the adopt tab is uploaded the same way; a repository to adopt is given by its address and cloned; the project a window shows is picked from a list by name; and where a project is made is not asked. An upload is held to what a brief already is, 200 files and 50 MB, and a dotfile is not sent. `docs/reference/a-hosted-board.md` has the rest under *Folders*.

**Catch-up:** nothing; without `projects` in `/etc/slipwai/policy.json` every folder is chosen exactly as before.

**A card names its slice when the slice's id is hyphenated, wherever the model keeps the name.** One launch
numbered its slices `JV-01` to `JV-13`, and every card on the board came through with an id and no title: the
board read names only for ids with no hyphen, read the model's `name:` only on the line right after `id:`
where this model wrote `capability:` between them, and dropped a name that carried an apostrophe.

**Catch-up:** none. The board reads the names, so a newer board shows them on a project as it stands.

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

**A launch session that stops before the split is asked to carry on, and the board offers no cast-off until
the split is written.** One launch started a checklist in the background, said it was waiting on it and
ended its turn, which ends the stage: the chart was rendered and the split never begun. The launch then
failed, as it should — and the board offered **Cast off the fleet** all the same, because a chart with slices
on it was all that button asked for, while **Continue the build** was refused as "charted already". The
fleet started on a plan that was never committed, and its captain waited for it to land. Now the board gives
the launch session up to two more turns where it ended with no `story-split.md`, telling it what is left;
Cast off is offered only once the split's document is there; Continue the build is offered again where the
chart is written and the split is not; and `/launch` says a session never ends a turn waiting on a delegate.

**Catch-up:** `slipwai migrate`, which carries the page. A project whose fleet was cast off on a chart with no
`story-split.md` stops the fleet and continues the build, which finishes the split.

**The mender waits for CI to reach its fix.** A commit pushed while the mender was at work went red for the
same reason a minute after its fix landed, and a second mender was sent at a trunk the fix was already on. It
found nothing to change, and trunk was handed to a person until CI passed on the fix. A red commit that does
not carry the landed fix now starts nothing.

**Catch-up:** `slipwai upgrade`, then restart the fleet.

**A slice that merged trunk into its branch and resolved the conflicts lands as it resolved them.** The
merge step rebases, and a rebase drops merge commits, so the conflicts a slice had already settled came back
and were settled a second time, another way. One project's stream stopped for sixteen hours on a lint error
that was never on its branch. Now the branch's own resolution is kept, and trunk's history stays linear.

**The repair at a merge answers for what it leaves.** When the gate fails on a file the repair settled, the
repair is sent once more with what the gate said, before the slice hears of it. A refusal that still follows
says the repair had a hand in the file, and that merging trunk into the branch is enough to settle it.

**A merge is not asked for a third time when nothing changed.** A second refusal for the same reason, after
a run that left the branch where it was, stops the slice there. What its session said as it ended goes on
the card, where before a person saw only the gate's output.

**A scratch folder is no longer mistaken for a gate.** A command that wrote to a folder whose name merely
ended in `tools` or `scripts` was refused as an edit to one.

**Catch-up:** `slipwai upgrade`, then restart the fleet; nothing else.

**A model picked in Settings while Runs on is Auto is kept.** The save recorded a model only against a
named agent, so on Auto it was dropped and the list went back to the agent's own choice the moment the page
reloaded. The page now says which agent's list the model was picked from, and the save records it against
that agent — the one Auto came to — whatever *Runs on* is set to in the same save.

**Catch-up:** none.

**A hand-back is not broadcast.** `fleet.py tell --everyone` now refuses a `--need` or a `--slice`. One slice's
session sent its hand-back that way with its stream's name after the flag: the name became the first word of
the message, and every other stream was given a copy of a question that was not its own. A need, and a word
about one slice, go to the stream that slice is in.

**Catch-up:** `slipwai upgrade`, then restart the fleet. Copies already on the board are answered or ticked
like any other card; nothing clears them for you.

**A red trunk is not handed to a person while the mender is still fixing it.** Two attempts written in the
same second were read by their time, so the second was given the first one's failure and counted as spent
while it was at work: trunk was parked for a person a moment before the fix landed, and nothing looked at it
again. An attempt is now read by the outcome written after it.

**A fix that lands and leaves trunk red is followed by another.** Where CI fails on the mender's own commit,
by another test or by one that passes where the fix was made, the mender is sent again with its attempts
afresh. A person is asked once three of its fixes have landed and trunk is still red.

**A trunk handed to a person is held at the commit that was named.** Red at a later commit, the mender's
fix or a person's push, is the mender's to look at again.

**Catch-up:** `slipwai upgrade`, then restart the fleet.

**A stage's branch the gate refused is mended and landed again, with nobody pressing.** One project's second
feature was assessed on a branch trunk's gate refused for one rendered file. Nothing looked again: the feature
was on that branch and nowhere else, and its owner noticed when a control left the board.

- **The merge process mends it** (`landing_repair.py`). Where the refusal names a render (`Run: make
  decisions`), that is run on the branch and committed, with no session. Otherwise a session is sent, told
  what the gate said and held to what the branch added. The branch is handed on to the same gate, twice at
  most; one it cannot mend is left for a person with why.
- **The board says so.** *Finished work that is not on trunk* shows *being mended* while that is under way, and
  *Land it again* only for a branch nobody is working on.
- **Everything that needs a person is on the Needs you tab.** A storyboard waiting for its verdict, a
  capability on film or ready for a demo (with *Accept*), feedback with a route to confirm and a question from
  the board's own session are asks there, each with the press that goes to it.
- **The check's two settings are switches on the board**, under *How the board checks before it asks*:
  whether trunk is read before you are asked, and whether what that proves is cleared without a press.

**Catch-up:** `slipwai upgrade`, install the board app of the same version, then `slipwai migrate` in each
project and restart its fleet: the mend is the project's own script, which the migration brings.

**A slice that keeps failing is looked at before a person is asked.** A slice that used its runs, missed its
gate every time it was allowed, or had its merge refused the same way again went straight to *waiting on
you*. It now gets one more session first, told what stopped it and told to find and fix the cause and not
climb the ladder again; its gate and its merge are tried once more after that. It still stops for a person
where that look does not put it right, and it gets no look where the stop is not its branch's to answer: an
open question, a usage limit, a red trunk, a budget, a merge refusal nothing on the branch answers, or a
stop a person made.

**A stopped slice no longer stops its stream.** A slice that stopped while it was the only one running in its
stream held the whole stream, so the slices ready behind it were never started and the stream's captain
exited. The stop now holds that slice alone. Only a usage limit still holds a stream.

**A run that moved the slice's branch does not count against its run limit.** The limit is there for a slice
going round in circles, and it counted every run, so a large slice used its allowance by being built. Only
runs that left the branch where it was count now; a slice whose every run commits something and which never
finishes is stopped at four times the limit.

**Seeding a story again costs no run.** A merge refused only because a commit followed the seed sent the
slice back for a run that counted as one of the few it may have. That run is now free.

**A handed-back question gets a number of its own.** `fleet.py tell --check decide` numbered its question by
counting the questions already asked, and could give it the id of a decision the slice had already recorded;
the slice then stopped for a person on a question the decider was never shown.

**A need that waits on a slice is no longer listed as yours.** A hand-back to a file a slice in flight is
changing, or one the mender looked at and said waits on a slice's merge, was drawn under *waiting on you*.
It is now the fleet's, and the mender takes a need it declined up again when the slice it named merges;
before, nobody tried again until a person pressed the button.

**A session says how each need it hands back is proved.** `fleet.py tell --need` from a session is refused
without a `--check`: a change to a file takes `text:<path>:<has>` and is then the mender's to make, and
`--check person` says only a person can do it. A person's own `tell` needs none, as before.

**A stream that comes back with work is not left behind one that holds two sessions.** It is given one
session over `boilers`, one at most, until a session ends.

**The captain's agent is told a park is the last thing it orders.**

**Catch-up:** `slipwai upgrade`, then restart the fleet. A stream already stopped behind one slice stays
stopped until that slice is answered once; after that the new rule holds.

**A stage's session cannot start the stage again.** A launch session ran `scripts/agents/launch.py --help` to
see what the script takes. The script read `--help` as the fleet's flags and launched: a second session, which
asked the same, and a third inside that, until they were ended by hand. `launch.py` and `model.py` now answer
`--help` with what they are, and refuse to run from inside the session they started.

**A launch is judged by the idea it charted.** With several pieces of more work waiting, charting the first
made the stages about the second, and the launch then said its session had split nothing. It asks which idea
it is charting before the session and judges that one.

**Feedback's work is followed onto trunk.** `more_work.py` handed its chart to the harbourmaster on a branch and
called that done. Trunk's gate refused the first one, the idea's folder had gone onto the branch with it, and
nothing listed it any more. What the harbourmaster did with the branch is now read back: a refused chart is
mended on its branch by a session told what the gate said, and handed on again, as one of its three tries.
The next idea is not started until the one before it is on trunk, since two modelled side by side took the
same slice ids.

**A person's feedback records stay on the board while their work is charted.** The session that charted one
item committed two other records with it, and they left the checkout with its branch: the Feedback card
listed one item of three. What is kept uncommitted under `docs/feedback/` and `docs/intake/` is put back
after the stage. A refused chart is mended in a worktree of its branch, so the checkout the board is drawn
from does not move.

**Catch-up:** `slipwai upgrade`.

**A stage the board runs works on a branch of its own, and hands it on.** Run from a terminal, a draft, an
assessment or a launch steps the checkout onto its own branch first and, when its session ends, pushes what
was committed, queues it for the harbourmaster and returns to trunk. Run from the board, the session had none
of that round it. One project's planning session made a branch itself, committed the chart there, was refused
the push and told its owner to run a script; the checkout stayed on that branch, and the next migration was
committed there. The board now makes the same two calls round the session, through the project's
`landing.py` (`--aside`, `--back`), and hands on whichever stage branch the checkout is on when it ends.

**Catch-up:** `slipwai upgrade`, install the board app of the same version, and `slipwai migrate` in each
project, which brings the `landing.py` the board calls. A project not migrated yet runs its stages as before.

**A slice that waits for another slice to merge carries on when it does.** A stop written as *QST29 merged to
trunk; then retry* waited for a person to press Done, however long ago that slice had merged. It is now the
fleet's to tick: a need may carry `--check merged:<slice>`, and a captain's stop that opens with a slice and
*merged* is given that check.

**A slice that was at its merge goes straight back to it.** After a red trunk turned green, or a push that
failed was let go, the slice was run again from the top with nothing left to do, and that run counted as one
of the few it may have. It now asks for its merge again where its demo and its seed still stand.

**Committing the event model or the design guide after the demo no longer puts the evidence out of order.**
`docs/` is read as records, like `specs/`, so a demo and a seed stay good across a commit that changes only
those.

**A push the forge refused for no stated reason is made once more.** Where trunk has not moved in the
meantime, the merge step waits five seconds and pushes again. A second refusal says everything the forge
said, where before it said only that the push failed.

**An ADR waiting to be accepted stops nothing.** Nobody on a run may accept one, so a slice that asked for
that waited for a person and held every slice behind it. The slice now builds on it as `Proposed` and merges;
`fleet.py tell` refuses a need that asks for an ADR to be accepted, and the decider, asked anyway, says the
run goes on.

**ADR numbers are handed out once.** `python3 scripts/agents/ids.py reserve adr 1 <slice>` counts trunk and
every slice in flight, so two slices worked at once no longer write two ADRs under one number.

**Catch-up:** `slipwai upgrade`, then restart the fleet. ADRs that already share a number keep it; renumber
them by hand if you cite them by number.

**The board says when nothing is building, and shows feedback being read.** One project's machine restarted
for a system update while its streams were idle. The merge process went with it, the board looked as it had,
and feedback a person then sent had nothing left to build it and nothing saying so.

- **Nothing is building.** A card at the top of the Voyage where the merge process has gone without anyone
  stopping it: when, the restart where the machine came up after its last line, what is left waiting, and
  two buttons, *Start building again* and *Leave it stopped*. Nothing is started for you. Where every stream
  ended cleanly under a merge process that is still there, the card says so calmly instead.
- **The Feedback card says it too.** While nothing builds, a line beside the proposals says confirmed items
  will wait, and each confirmed item not yet slices reads *waiting: nothing is building*.
- **What the reading session is doing.** The card's one sentence while triage ran is now a log of the
  session's turns as they happen, drawn as the console draws them, with a clock. When it ends the log folds
  to one line with how long it took, and *Show what it did* opens it again.

**Catch-up:** `slipwai upgrade`, and install the board app of the same version. Nothing in a project changes.

**A service on an embedded store can have a seed door.** `make seed-<service>` was written only for the
store `make migrate` applies, so a service on SQLite had no way to load the events a slice's story gives,
and a slice whose story gave any could not prove it and could not merge. The target is now also written for
a store the language names a door for in its `feature_tooling`. The TypeScript package does so for SQLite
from 1.4.0. A language that names none is given no target, as before.

**Catch-up:** upgrade the language package, then `slipwai migrate`; the target arrives with the door.

**An idea nobody is assessing no longer reads as being assessed.** An idea agreed as a new feature showed its
assessment as working whether or not a session was on it, so one whose session ended with the board — an app
replaced, a restart — looked busy for as long as nobody pressed anything. Its step now waits on you, and says
what moves it: Continue the next feature, on the Ingest a feature tab.

**Catch-up:** none.

**Confirm confirms the decision you pressed it on.** A launch writes several decisions in the same second, and
the board told them apart by stream and second alone, so Confirm on one of them confirmed whichever sorted
first. On one project, Confirm on D11 was refused with "D9 is not awaiting confirmation". Each
decision on the board is now named by its number as well, and its read receipt is written as before.

**Catch-up:** nothing; press Confirm again from the decision's own card.

**Each feature has its own state on the board, an idea is a feature you can follow, and what a feature owes can
be read and talked about.** One project's owner chose each feature from the rail in turn and the strip above
said the same thing whichever was chosen: the project's.

- **A feature's own steps.** A window about one feature draws that feature's strip: handed in, assessment,
  specification, storyboard, its model, split, slices, accepted, each from what the board read of it, with
  the box under it saying that feature's next step. The project's buttons are offered only in the window of
  the feature they act on. *All features* keeps the project's strip.
- **An idea is chosen from the rail like any feature**, from the moment it is handed in. Its strip says it is
  being assessed, by a session now or waiting for one, that its branch is being mended, or that it waits on
  your yes; its tab is the idea itself, with a button to follow the session working on it.
- **Owed.** A feature that owes anything has an *Owed* tab: each kind under a plain heading with how many,
  the items a press away, and *Talk about this* on each kind and each item, which opens the console on it.
  A built feature that owes something is at its *Owed* step, not at the demos. Settling is still *Close
  feature*.

**Catch-up:** `slipwai upgrade`, and install the board app of the same version.

**Every stop on the board is a question from the agent that owns it, and every agent can be reached.** One
project's *Waiting on you* asked its owner to open two levels of Details, work out which line a decision number
meant, and otherwise type a `fleet.py tell` command. The plan is `docs/agent-first-board-plan.md`.

- **The board is laid out around who asks.** Agents down the left, with the feature selector and the board's
  own session, which is now an agent you open and not a log in the page. The step strip folds to its names.
  The tabs lead with **Board**, then **Needs you** and **To read**: decisions taken for you and notes are one
  list with *Mark all read*, and no longer cards among the questions. Whoever you open sits on the right.
- **Asks.** Each row of *Waiting on you* says who asks, one question, and the buttons that answer it. The
  numbered steps, which named commands, are no longer drawn on the board. *Open* shows the rest in the agent
  view: what is known, what nobody could check, a box whose words go to whoever asked, and their conversation.
- **Checked first.** A row that is *probably done* is read against trunk once by a session that can only
  read. What trunk proves is ticked, by the check and never as a person, and listed under *Cleared by the
  check* with *Put it back*. What it cannot prove is asked in plain words with what it found.
  `ask_check: false` in `harbour.json` turns the check off, and `ask_clear_proven: false` keeps proven rows
  for a person to clear.
- **Every agent in one row.** The captains, the merge agent, the mender, the feedback reader, the planner and
  Try it, each with what it is doing. The merge agent, the mender and the planner can be typed to from the
  console's new *to* line.
- **The merge agent, the mender and the planner do what they are asked.** A reply may end with one order
  from a closed list (`land-again`, `fix`, `plan-again`); the board checks it as it checks the button that
  does the same thing, carries it out or refuses it, and says which. The session itself only reads.
- **The planner asks.** Confirmed feedback whose plan the gate refused three times is asked about under the
  strip, with *Plan it again*.
- **Fix it.** A red trunk the mender gave up on has one thing to press, with a box for what you know. The
  mender's attempts start afresh with your note; how it fixes it is its own to work out.
- **Land it again.** Work the merge agent refused is queued for the full gate again from the board, where it
  used to say to run `landing.py`.
- **The feedback reader can be answered,** from a box under its log, and a record may say `after: NNNN`:
  feedback is then planned in the order you asked for.
- **A captain's agent is handed the conversation so far** with each new message.
- **Try it makes room.** Where another project's Try it holds the usual ports, this one steps up to free
  ones, says so, and keeps them.

**Catch-up:** `slipwai upgrade`, install the board app of the same version, then `slipwai migrate` in each
project and restart its fleet. Nothing in a project's own files needs changing.

**Feedback about work that has merged becomes work, with nobody pressing again.** A confirmed *defect* or
*change* in a merged slice was sent to that stream's captain with the words *add a fix slice*. A captain can
chart nothing, and a stream that has finished has no captain, so nothing was built and the board said it had
been handed on. Confirming it now captures it as more work for that slice's feature, an idea under
`docs/intake/` with `extends`, and the harbourmaster runs the two steps **Model** and **Continue the build**
run: the model, then the chart and the split, landed on trunk through the full gate. The stream is then lit
for the new slices like any other. The Feedback card says, beside what each item became, whether its slices
are on the chart yet.

One idea is carried at a time, behind any new feature a person is still specifying. One that fails three
times is left with the reason on the Feedback card, and Model and Continue the build still take it by hand;
`python3 scripts/agents/more_work.py --again <slug>` gives it its tries afresh. Feedback about a slice still
being built goes to that slice as before. With no fleet running, nothing carries it until one is cast off.

**Catch-up:** `slipwai upgrade`, then restart the fleet. An item already confirmed as *told \<stream> about
\<slice>* for a merged slice made no work: say it again on the board and confirm it.

**A board several people share says who did what.** On a hosted board, the gateway in front of it names the
signed-in person, and the machine's policy says which header and which address to believe
(`"person": {"header": ..., "from": ...}`). Each message, steer, answer and log line a person's action writes
then carries their login, every page says "you" for its reader and `@login` for anyone else, and the commits
an action's agents make carry that person as a co-author. A board with no such policy, which is every board
on a person's own machine, is unchanged: nobody is named and everything says "you" as before. See
`docs/reference/a-hosted-board.md`, People.

**Catch-up:** `slipwai migrate`, which carries the `prepare-commit-msg` hook into `.githooks/`. Until then a
hosted board's commits name nobody; on a machine a person sits at the hook does nothing either way.

**Plan it again, on a plan the gate refused, sends that plan back to the gate.** It gave the idea its tries
again and wiped the reason it was refused, and left it marked refused: the next pass sent a session to mend a
chart with nothing said to be wrong with it. Three such sessions each changed nothing and the idea was spent
again within minutes. The branch is handed on to the gate as it is, which is what says whether the chart is
at fault.

**Catch-up:** `slipwai upgrade`, then `slipwai migrate` in each project.

**Plan it again works from the installed app.** It started the project's planning script with the board's own
interpreter, which in the packaged app is the app itself: the script's path was read as one of its verbs, and
the button answered with a usage line. It is started under the project's own Python, as every other script
of the toolkit is.

**Catch-up:** `slipwai upgrade`, and install the board app of the same version.

**Read, on the To read tab, opens the decisions.** It was a link to the Decisions tab, which a project with
several features does not draw on that page, so the press did nothing. It opens what each decision was, in
the row.

**Catch-up:** `slipwai upgrade`, and install the board app of the same version.

**Talk about this starts a conversation of its own.** Pressed on a waiting row, it added its question to
whatever had last been asked in *Ask about this project*, so the talk and the answer drafted from it drew on
both. It now ends the conversation before it and begins another on that row.

**Catch-up:** nothing to do. The board carries it once the app is updated.

**An agent opened on the board shows its own project's conversation.** The agent view draws a captain's or a
slice's conversation in a frame, and a frame is fetched by the browser with no script's help: its address
carried no seat, so the board answered for whichever folder another window was looking at, and a captain
opened on *This project has no stream called quest*. The seat is put on the frame's address.

**Catch-up:** `slipwai upgrade`, and install the board app of the same version.

**A brief may say what kind of app the product has to be, and the start page starts with that one.** A
product that must be installed on a phone was started as the usual browser app with a Python service,
whatever its brief said, because the start page took the app from the catalogue's default and the language
from the smallest start. A fourth line under `## Who runs it`, `- Built as: <name> — <why>`, now names a
browser app as `slipwai list` prints it under *Frontends*. The first page writes it only where what the
person said rules the usual browser app out, and never asks them to pick one by name. The start page then
proposes that app and says so, and where the project starts on this machine it writes the service in that
app's own language, so there is one toolchain to install and gate. A cloud's own quickstart keeps its
language. A name this machine cannot write is said on the start page, which starts with the usual browser
app. A brief without the line is answered exactly as before.

**Catch-up:** nothing; it is the board's first page and start page that change, and they come with slipwai itself. A brief already written gets the line added by hand, or its start changed on the page.

**The folders a run's helper agents leave are cleared away.** A slice's session gives parts of its work to
helper agents, each in a worktree of its own under `.claude/worktrees/`. They were removed only where trunk
held the helper's exact commit, which it almost never does: the work reaches trunk through the slice's
branch, under other commits. One project held 91 of them, 56 GB. A helper's folder now goes, with its
branch, once its work is on trunk or on another branch; and one nothing has touched for six hours loses its
folder and keeps its branch, so nothing committed is lost.

**They are cleared after every merge**, where before it was only when the fleet was started.

**A merged slice's folder is no longer kept for an uncommitted line in its own records.** Where the only
edits left are under `specs/`, `fairways/` or `.slipwai/`, they are saved as a patch under
`.slipwai/run/berths-left/` and the folder goes.

**Catch-up:** `slipwai upgrade`, then `python3 scripts/agents/fleet.py tidy` to clear what is already there.

**The board's tabs are always in view.** A voyage's tabs now lead its page, above the strip, where they sat
a window's height down; and that bar, a slice's and the board's own hold at the top of the window as the
page scrolls. A tab pressed opens at its start, under the bar, where it used to open wherever the last one
had been scrolled to, or below the window.

**Catch-up:** none.

**A project builds its own seed door where its language brings none, and a story never waits on a person for
one.** Where a service's Makefile had no `seed-<service>` target, Try it said the given was "validated by
check-try and not applied", which read as a story carrying on without it, and said the language package's next
release would bring the door. The story was failed, which is right, because its steps read what the given would
have written. But the slices read the message as waiting on a release, handed the door to a person, and no
slice could merge until somebody acted. The mender could not build it either, because the Makefile is a gate's.

Now Try it also runs a door the project built for itself: a `seed-<service>` target in `project.mk`, the
project's own Make file beside the Makefile. The Makefile never includes it, so nothing in it can change what a
gate runs, and the mender may write it. Where neither file has a door, the message says the story fails, and
says what to hand back: a need for the fleet with `--check 'text:project.mk:"seed-<service>:"'` and `--dark`,
for a target that runs a script beside the service appending each given through the service's own event-store
adapter. `/sail` says the same: a missing seed door is the fleet's to mend, never a person's. A door the
language brings, in the Makefile, is still used first.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/try_it.py` and `commands/sail.md`. A park
already waiting on a person for a seed door is not rewritten; release it from the board, or let the slice run
again.

**Try it starts a project that keeps nothing in Compose but its own apps.** A project on an embedded store
has no database and no sign-in server in `docker-compose.yml`, only its apps in the `app` profile. `docker
compose up` then says *no service selected* and fails, and Try it stopped at *starting the database and
sign-in*. That step is now skipped where the file has no service a plain `up` starts.

**Catch-up:** `slipwai upgrade`, then start Try it again.

**Two tests that failed by the clock on a Windows runner no longer do.** One made its key in the same send
whose message it then dated, and crossed a second between the two; the other gave a slow runner 400 seconds
to reach a stop it sometimes reached later. Neither change is to the keel: the first test makes and dates its
key first, the second waits longer and, on Windows only, is skipped where the stop is still not reached.

**Catch-up:** none.

## 2.1.1 — PATCH

**Forges are on the Packages tab.** The forge was added as a fifth kind of package without a row on the board's Packages tab, so an installed forge was not listed there and one the chandlery offers had no button: a person could only install `github` or `gitea` with `slipwai forge install`. The tab now has a Forges table beside Targets, with each forge installed or installable in one press, its publisher asked about as a target's is.

**Catch-up:** nothing beyond upgrading slipwai.

## 2.1.0 — MINOR

**A package's release holds what its tag holds, and registering by hand lists the file that was published.**
`slipwai package release` and `package register` built the release file from the package directory as it
stood, so a clone holding anything a clean checkout does not built a different file from the one CI built
off the tag — an empty directory was enough, and it is how `codegraph` 1.0.1 was nearly listed under the
digest of a file nobody had published. A `.DS_Store` or a scratch note in the directory would have been
published with it. In a git repository the release now holds the files `HEAD` tracks under the package and
nothing else, so two clones of one commit build the same bytes; both verbs refuse while the package's
working tree differs from `HEAD`, naming what differs, as `migrate` does. Outside a repository the directory
is read as before, and a clean checkout builds the same bytes it always did, so no published digest moves.
The file is also compressed at a stated level, where a newer Python's default wrote a different file from
the same contents.

`package register` takes `--entry <file>`: the entry a release already wrote is listed as it stands and
nothing is built. A package's CI, where it has no token for the channel, now names that command.

**Catch-up:** nothing for a generated project. A publisher finishing a release by hand runs
`gh release download <tag> -p '<name>-<version>.json'` and
`slipwai package register . --entry <name>-<version>.json --channel <a channel checkout>`; a package
repository whose `dist/` is not ignored adds it to `.gitignore`, since an untracked file in the package
now refuses the next release.

**An extension's files are listed in the same order on every platform.** The list of what an extension
package gives a project promised a stable order and sorted paths as paths, which Windows compares without
case: `README.md` came after `bin/` there and before it on Linux and macOS. It is now sorted on the path as
a `/`-separated string, which reads the same everywhere. Nothing a project is given changes — the same
files, written to the same places.

**Catch-up:** nothing; only the order a list is read in moved, and no file's contents or place.

**An extension that declares a hook or a guard and does not ship its script fails conformance.** The suite
looked for the `init` script and no other, and reported a package missing even that one as "not run", which
is a pass. So a package could declare a hook at any point, leave the file out, pass
`slipwai package check` and be published: `codegraph` 1.0.0 declared `after-stage` as `hooks/sync.py`,
shipped no such file, and synced its index after no stage for the life of that version. Conformance now
prints a `ships` line before the six obligations and fails it for each declared script that is not in the
package, naming the point and the path; the defaults count, so a package with no `init.py` that names
another script at `init` has to name one at `project` too. `slipwai extension list` and
`slipwai extension check` say which of an extension's points have no script, where they listed the point as
though it were there. A manifest's `tools` are names an agent calls, not files, so nothing of theirs is held.

`docs/extensions.md` gave `"stages": ["implement", "converge"]` as its example of an `after-stage` hook.
A captain fires `before-stage` and `after-stage` with two names, `drive` and `decide`, so that example
described a hook that never ran. The page now says which names are fired and its example uses one.

**Catch-up:** nothing for a generated project. A publisher runs `slipwai package check .` before the next
release, and a package whose hook names `stages` checks them against `drive` and `decide`. If
`slipwai extension list` says an installed package is not whole, `slipwai extension install <key>` takes a
release that is.

**A crossing from version 1 says, as it moves version 1's run files, exactly how to put them back.** The
crossing moves them into `.slipwai/run/v1/` and writes version 1's history into deck logs under
`.slipwai/run/logs/`. Walking away — `git merge --abort`, or `git reset --hard ORIG_HEAD` — restores what
git tracks and version 1's `.gitignore`, which names neither place, so the files stayed where the crossing
put them and nothing said so. `slipwai migrate` now ends its report with one `mv` line for each file it
moved and one `rm` line for the deck logs it seeded, and the catch-up page carries the same under *If you
walk away from this crossing*. It does not guess that you walked away, and there is no verb that undoes part
of a crossing: the lines are yours to run.

**Catch-up:** nothing for a project that crossed and stayed. One that walked away from a crossing before this
version has the files under `.slipwai/run/v1/` still: for each, `mv .slipwai/run/v1/<name> <where version 1
wrote it>` — `specs/cruise-checkpoint.md`, and the rest under `.specify/`. Do that
before crossing again: a crossing reads version 1's history from where version 1 wrote it.

**A project's copy of an extension holds what runs or is read there, and no longer the package's repository.**
Electing an extension copied every file of its package into `scripts/extensions/<key>/`: its `.github/`
workflows, its `tests/`, its `CHANGELOG.md` and `changelog.d/`, its `.gitignore`. Nothing in a project runs
any of them, and an agent reading the tree took them for the project's own. Those paths at a package's root
now stay in the package, for every extension, with no line in any manifest, and a package can name more of
its own under `withhold` in `extension.json`. A script the manifest declares at a hook or a guard is always
given, with every module of the package it imports; so are `README.md`, a licence and a notice. What a
release packs, and its checksum, are unchanged. `slipwai extension check <dir>` says what a project is
given, and conformance runs the entry point against exactly that.

**Catch-up:** `slipwai migrate` — the merge removes each of those files this project left as it was given;
one somebody changed here is kept as it is, without a conflict, and `.slipwai/run/catch-up.md` names it
under *Extension files a project is no longer given, and this one still has*: `git rm` it, or keep it on
purpose. An extension author has nothing to do unless a hook opens a file under `tests/`, `.github/` or
`changelog.d/` as data rather than importing it: move that file, then `slipwai conformance --extension <dir>`.

**An extension can be un-elected, and can take back what it wrote outside its own directory.** An extension
may write a file elsewhere in a project — `codegraph` writes `scripts/codegraph` — and nothing recorded that
it had, there was no moment at which it could remove it, and no way to un-elect an extension at all. Three
things are new. An `extension.json` may declare `writes`, the paths it writes outside
`scripts/extensions/<key>/`, and an election records them. There is an eleventh hook point, `remove`, fired
for one extension as it is un-elected. And `python3 scripts/extensions/hooks.py --remove <key>` un-elects:
it fires that hook, names every recorded path still in the project, and takes the extension out of
`.slipwai/hooks.json`, `.slipwai/extensions.json` and `AGENTS.md`. It removes no file itself, and a hook
that crashes is reported and does not stop it. `slipwai extension remove <key>`, run in a project that
elected the extension, does that first; anywhere else it prints the line to run in each project.

**Catch-up:** `slipwai migrate`, which brings a project the runner that can un-elect; nothing else for a
project that keeps its extensions. A guard an un-elected extension was agreed to stays in
`.slipwai/guards.json` until a person withdraws it. An extension author who writes outside the package's own
directory: declare each such path under `writes`, and a `remove` hook that takes back what is wholly the
extension's — a package that declares either needs this version of slipwai or newer to load.

**`slipwai upgrade` moves an installed extension as it moves a language.** It listed each extension against
what was published and left the moving to you, one `extension install` at a time. Now an extension that a
newer compatible release reaches is upgraded in the same run; `slipwai upgrade --check` prints the command
that would run and changes nothing; and one whose newer release needs another core schema is held back, with
that reason, in the words a language gets. `slipwai extension upgrade [<key>...]` is the same move by name,
or for every installed extension where you name none. An upgrade agrees to nothing for you: a release from a
publisher this machine has not accepted is refused, with the command that accepts them, and the upgrade
exits non-zero; and a guard a newer package declares is still agreed to in each project, at election.

**Catch-up:** `slipwai upgrade`, then `slipwai migrate` in each project that elected an extension that moved —
the installed package is what moved, and a project's copy under `scripts/extensions/<key>/` follows at its
next migration.

**`check-dispatch` lets a finding id through after the slice it belongs to.** The ids the review, gaps,
adversary and converge stages mint — `F1`, `G1`, `G-1`, `MS-1` — were refused as work no plan knows about
even in a subject that named its slice first, such as `S61 F1: …`, which blocked the push and sent the
mender round. A finding-shaped id that comes after a planned slice in the same subject, and does not open
with that slice's letters, now qualifies the slice rather than claiming work: the slice is still held to
the plan and the dispatch ledger. A subject whose only id is unknown, `UI3: …`, is refused as before, and a
range of slices such as `SB4-SB7` still has each end judged as a slice.

**Catch-up:** `slipwai migrate` carries `scripts/check-dispatch.py`. Nothing to change in a project; a
slice that wrote `S62 G-1:` to dodge the rule can go back to `S62 G1:`.

**A slice whose park is cleared no longer parks again because a sibling's berth was removed at that
moment.** Finding a slice's berth looks through every worktree git lists for one left mid-rebase, and git
lists a merged sibling's worktree until it is pruned. Where that sibling's folder was removed after its merge
while the look ran, starting git in it raised, and the cleared slice parked on "the captain met
FileNotFoundError" naming the sibling's berth. A folder that is gone is now stepped past: it holds no rebase
of anything. The captain abreast case that let two slices go at once now lets them go one at a time, so
`make parity` reads the same decks on every run (slipwai#154).

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/moorings.py`.

**Every block on the board says why it is stuck and what to do about it, an answer that is held says so,
and a mock-up verdict can be given from the card.** A parked slice's card read `waiting on you for 2546m
(past wait bound): S97: S97 can…`, cut off, with nothing to do but chat; its owner answered three times and
each answer was silently held by the decision ceiling. Now every parked or blocked card — `slipwai fleet` and
the board page alike — carries `Why:`, one sentence in full, and `Do:`, numbered steps that each name the
command or the board control that does them, for a question, the decision ceiling, a mock-up verdict, a
person's need or a cloud grant, a hand-back, a run that stopped on the machine, a demo sent back, a pause and
an unreadable log; a block of no known kind quotes its park whole. Where the harbourmaster's own rule would
hold a person's answer — the decision ceiling, or a park only reading lifts — the card says `Your answer
'<text>' (<time>) is HELD: 34 unread decisions, ceiling 12` and puts first the step that releases it. A
block that waits on a mock-up verdict offers Approve and Reject (with a one-line reason) while a drawing waits
on one: they write `mock-states.md` exactly as the storyboard's verdict does and answer the park through the
card's own signed message, so it clears as any person's answer does.

**Catch-up:** `slipwai migrate`, which carries the harbourmaster, `inbox.py` and `logs.py` that now share one
rule for whether an answer can clear a park; the board's own changes need nothing.

**What waits on you is only what you can move: needs trunk already has leave, a merged slice's hand-back is
asked to be confirmed, a park from before the move to version 2 is dismissed once, and a refused merge is one
sentence.** manda's Work tab said *53 waiting* over forty-seven *a slice needs this on trunk* items, most
landed days before. Now the board asks trunk itself, by the harbourmaster's own reading, and a need trunk
holds leaves before any receipt is written — including a check a shell left quoted (`has: '"intakeTagsOf"'`),
which is now read as the words it quotes, by the harbourmaster too; on manda that alone closed thirty. A
merged slice's need nothing can check goes under *Probably done — confirm?*, where a tick writes the usual
`need-done`; one whose check trunk still fails stays, since a slice built on a stand-in has not landed the
rest. A park an earlier slipwai wrote and the crossing carried is drawn once as *obsolete since 1.5.1 →
2.1.0.dev93* with **Dismiss**, and once dismissed no captain, harbourmaster or board holds it open. Unread
decisions say *N to review* rather than a second headline number. A refused merge reads *S81's merge gate
failed 6 tests in the merge worktree, after its own gate passed in its berth*, with the gate's own words behind
a disclosure; and a waiting card shows a person's answer once.

**Catch-up:** `slipwai migrate`, which carries `need_check.py` and the harbourmaster, `inbox.py` and `logs.py`
that read quoted checks and dismissed obsolete parks; the board's own changes need nothing.

**Ringing the telegraph no longer changes what may merge unfixed, and some findings are never stowed
whatever the bar.** The severity bar used to be one of each position's numbers: `full-ahead` set it to
`HIGH`, so a project rung up for throughput quietly began stowing every MEDIUM finding into the careen. On
one real run that was forty-six of them, among them a coerced request body that countersigned an
agreement, a control character that forged a line in a signed PDF, and a rounding error that fed a
valuation. The bar is now its own setting. It is `MEDIUM` unless a person changes it with
`slipwai telegraph --set bar=HIGH`. No ring and no banking of the fires moves it, and `slipwai telegraph`,
`slipwai fleet` and the board's Speed tab show it beside the position. A bar that is not a severity is
refused. Separately, a finding that leaves a feature unusable or untrustworthy for its actor is never
deferred. That covers a CRITICAL, as before. It now also covers these kinds, whatever their severity:
`validation-bypass` (input coercion or validation bypass on a state-changing route), `document-forgery`
(forgery or injection into a generated PDF or email), `erasure-leak` (personal data surviving or leaking
after deletion) and `money-arithmetic` (wrong arithmetic in a money figure). Each parks or is fixed like a
finding above the bar. `/adversary`, the budget section of `/sail`, the capability gates and the careen
page all say so.

**Catch-up:** run `slipwai migrate` to get the new `scripts/agents/telegraph.py` and the reworded
`commands/adversary.md`, `commands/sail.md` and careen pages. Your `harbour.json` keeps its `bar`. If it
reads `HIGH` because you rang `full-ahead`, or `LOW` because you rang `dead-slow` or `stop`, then a position
chose it, not a person. Put it back with `slipwai telegraph --set bar=MEDIUM`. Leave it only if somebody
chose that bar on purpose. Then reopen any row in `fairways/*/careen.md` whose finding is one of the four
never-stowed kinds: it was stowed by the old rule and is now owed before the capability is done.

**What a slice stows reaches the careen, and the careen runs.** Before this, `/sail` and `/adversary` told a
slice to write its stowed findings into `fairways/<name>/careen.md`, and `check-slice-scope` refused a slice
that file. A slice wrote the rows, was refused, handed them back, and then conflicted with the mender's
landing of its own rows. On manda that cost S62 five merge attempts. Of 174 stowed rows, 41 reached a
careen, and one fairway had no careen file at all. Now a slice stows only into its capability's record,
`specs/<feature>/capabilities/<capability>/stowed.md`, which it may write, in the careen's row shape. On
every merge that brings such a record in, the harbourmaster appends its new rows to
`fairways/<fairway>/careen.md` under the capability's heading. It does this as a plain file operation in the
merge's own worktree, before the gate, so trunk moves once. A row already there is never added twice, and
the careen file is created where a fairway had none.

**The captain starts the careen as the fairway's last slice.** Once every planned slice of a fairway is merged
and its careen still has an open row, the captain starts `<fairway>-careen`, on `slice/<fairway>-careen`,
running `/careen <fairway>`. Before, it reported "every slice is claimed or merged" and stopped. This
happens whatever the release state. A pre-launch product hoists no flag, so a careen that waited "before
its flag is hoisted" never ran. The careen slice is the one slice `check-slice-scope` lets write its
fairway's `careen.md`, so it can close the rows. Its demo line, `deck_line.py demo --slice
<fairway>-careen --verdict accepted`, is the gate the captain merges it on. A fairway whose careen has no
open row ends as before.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/careen.py`, the changed `harbourmaster.py`,
`captain.py` and `check-slice-scope.py`, and the reworded `commands/` and `agents/` pages. Rows a project
already stowed in a capability's `gates.md` under *Stowed*, or anywhere but a `stowed.md`, are not carried.
Move them into that capability's `stowed.md`, in the careen's row shape. The next merge that changes that
`stowed.md` carries them. Rows already in a `careen.md` without a capability heading are kept, and are not
added again.

**The captain runs a capability's gates before it asks to merge the slice that makes it whole.** The
harbourmaster refuses that merge until the capability's `gates.md` says `Cleared:` on the slice's branch, and
the captain used to ask anyway, be refused, and only then send the slice back to run the gates — a refusal
that was certain every time, 23 of them on one run. The captain now asks the same predicate the
harbourmaster holds the merge on, which moved to `scripts/agents/capabilities.py` so there is one copy of
it, and where the gates are owed it dispatches them first and asks for the merge once it would be granted.
The harbourmaster still refuses an ungated last merge, whoever asks.

**Catch-up:** `slipwai migrate` carries `scripts/agents/captain.py`, `scripts/agents/capabilities.py` and
`scripts/agents/harbourmaster.py`. Nothing to change in a project; restart a running fleet to pick it up.

**A hand-back that needs the slice's own code now lands with the slice's merge, and a product question is
no longer sent to the mender.** A slice that needs a change to a file it may not write can now carry it as
a patch in its own record, `specs/<feature>/slices/<id>/handback/<name>.patch`, with its reason in the prose
above the diff. At that slice's merge the harbourmaster applies each patch on the slice rebased onto trunk,
in its merge's scratch tree, and runs the one full gate over both: both land, or the merge is refused and
neither does. A patch that no longer applies refuses the slice with it. A patch that touches a gate or the
cloud under `infra/` (other than the flag declaration) is not applied; the `granted` line names it under
`withheld`, and it stays a need for a person. On manda 43 mender jobs failed because a hand-back sent on its
own needed the slice's unmerged code, failed the full gate without it, or cited what only the slice's branch
held.

A need that is a product or model decision — `fleet.py tell --need … --check decide --slice <id>`, or a
need checked in the chart, the event model or the story split — is now also written as a `question` against
the slice, so the skipper decides it under `/cruise` and the person under `/sail`, and the `decision` that
answers it ticks the need. The mender never takes one. Prose needs work as before for everything that
cannot be a patch.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/harbourmaster.py`, `mender.py`, `fleet.py`
and `commands/sail.md`; a slice in flight that already raised a prose need keeps it, and one written from
now on can hand back a patch instead.

**A merged slice's berth no longer stays on the machine because something was still running in it.** When a
slice merged with its dev server or an index daemon still writing into its worktree, git deleted the folder
while they wrote files back, failed with "Directory not empty" having already forgotten the worktree, and the
folder stayed beside the project for good: no tidy saw it again, and a later berth for that slice id was
refused as "already there and is not a worktree". Leaving a berth now stops the slice's own processes first —
the Try it processes its berth recorded, as whole process groups, and any process whose working directory is
inside the berth (read from `/proc`, or `lsof` on macOS; on Windows only the recorded ones) — then removes the
worktree, and removes outright whatever git leaves of the folder, since its tracked files were already shown
to hold nothing uncommitted. `fleet.py tidy`, and every cast-off, also sweeps the `<project>-<slice id>`
folders of merged slices that are no longer worktrees (never one holding a `.git`, never one of a slice that
has not merged), and removes the worktrees Claude Code made for delegated agents under `.claude/worktrees/`
whose commit trunk already holds, with their branches — never one git does not list, one with tracked edits
nobody committed, or one holding work trunk has not got; those are counted in one line.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/moorings.py`; then `python3
scripts/agents/fleet.py tidy` clears what merged slices already left behind.

**A decision, and a slice's adversary rows, are each written as a file of their own, and the two logs are
rendered from them.** Every slice appended to one `specs/<feature>/decisions.md` and one `adversary-log.md`,
and when two slices running abreast merged, the union of their two endings dropped the lines the endings
shared — most often a record's `- **Status:** standing` — so `check-decisions` refused the next merge (six
repair commits on one project in three days). Now a decision is `specs/<feature>/decisions/D<n>.md` and a
slice's rows are `specs/<feature>/adversary-log/<slice>.md`; `make decisions` renders the two logs from them,
`make check-rendered` holds the logs to them, `check-decisions` holds each record to one decision named for its
id, and `check-slice-scope` lets a slice write its own. Two slices never write one file, and where both changed
the rendered log the harbourmaster renders it again at the merge instead of weaving it. An entry a page older
than this appends to the log is not lost: `make decisions` moves it into a record of its own.

**Catch-up:** `slipwai migrate` splits each feature's existing `decisions.md` and `adversary-log.md` into one
file per entry and renders both logs again, in its commit after the merge — the split loses no entry and keeps
every number. A branch in flight that still appends to a log is carried across at its merge; anyone resolving
a conflict in either log by hand takes either side and runs `make decisions`.

**A capability built on a stand-in is a release blocker, not a finished one.** A capability whose path to its
actor runs through a stand-in — a no-transport or drop-directory mailer, an empty source, a fake — now says so
in its `gates.md` with a `Stand-in: <port> · <adapter> · <the missing piece>` line, and a screen the hand's walk
could not reach from seeded state with `Unreached: <screen> · <why>`. A slice of it whose `try-it.json` is empty
counts the same. Any of these keeps the capability out of done whatever `Cleared:` says:
`capabilities.py --blocked` lists it, no demo is owed and neither the hand nor a person can accept it, and the
board says *Merged, not done: … built on a stand-in* where it would have said *Built*. It ends when the stand-in
is replaced and its line removed, or when a person adds `· Accepted-by: <who> <date>` to the line to say the
stand-in is the intended behaviour; an `Accepted-by:` naming an agent is not read. The plan rung and `/chart` now
ask for a missing cloud resource — a sending domain, an IAM grant, a queue — once and early, as one bundled
question to a person, and have the slice build the real, contract-tested adapter behind the port so only the
grant is missing. A story's `given` may name the fields its product seals and the key it seals them under,
`"seal": {"key": "<whose key>", "fields": ["<field>"]}`, and `check-try` holds that to the event's data and the
model; the language package's seed door does the sealing. A project that cleared an email capability on a stand-in
found the BD was never told in any environment, and its founder screens were proven only by tests.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/capabilities.py` and `scripts/agents/try_it.py`
and the new `/sail` and `/chart` pages. Then add a `Stand-in:` line to the `gates.md` of each capability that
already cleared on one, and an `Unreached:` line for each screen its walk never reached, so the board shows
them as release blockers.

**A stream's captain session no longer grows for the whole run, or carries over into the next one.** The
captain agent held one session per stream across every event and loaded it again at the next fleet start, so
each wake-up paid for every one before it: manda's intake captain reached 655k tokens a call after 634 calls,
while its brief says to believe the stream's state over anything it remembers. A captain program now always
starts its session fresh, and at an event boundary closes it for a fresh one once its context passes
`captain.context_ceiling` in `harbour.json` (150000 tokens), as the agent reports it over the protocol
(`usage_update`). Where the agent never reports its context, `captain.wake_ceiling` (100 wake-ups) stands in
for it. The captain's session also carries `SLIPWAI_STAGE=captain` in its environment, as it already did,
which a prompt hook can read to stay out of it.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/captain_agent.py` and `scripts/agents/drive.py`;
the next `fleet.py start` begins every captain fresh. Set `captain.context_ceiling` or `captain.wake_ceiling`
in `harbour.json` only to change the defaults.

**Your checkout now keeps up with trunk while the fleet merges, and commits only it holds are named instead of
left silent.** Before, the harbourmaster pushed each merge to the forge and never touched your local `main`, so
on a long run your checkout fell further and further behind. The board read that old project as if it were
current, the harbourmaster ran the scripts it held, and commits you made on that `main` were never pushed and
never mentioned. On manda that was 493 commits and three of the person's own records. Now, after each push:

- **If your checkout is on trunk**, it is fast-forwarded with git's own `merge --ff-only`. Where an
  uncommitted change would be overwritten, git refuses, the tree is left exactly as it is (never detached,
  reset or rebased), and the merge's `granted` line says so.
- **If it is on another branch**, the local trunk ref moves only as a strict fast-forward, the way `git fetch
  origin main:main` would move it, and never under a worktree that has it checked out.
- **If local trunk holds commits the forge's does not**, it is never moved. The harbourmaster names those
  commits at start and at every merge. The board puts them under *Waiting on you* with their subjects and how
  to land them: put them on a branch and push it.

The board also says at the top when the folder it reads is behind the forge's trunk, and by how many commits.
The harbourmaster says at start when its checkout is behind. After a merge that changes its own scripts on
disk, it says it is running older code and wants a restart.

**Catch-up:** `slipwai migrate` brings the new harbourmaster. Your checkout may already be behind, so before
pulling, run `git log --oneline origin/main..main` (use your trunk's name if it is not `main`). Any commits it
lists are yours alone: put them on a branch and push it (`git branch keep-local main`, `git push origin
keep-local`), then `git switch -C main origin/main`. With nothing listed, `git pull --ff-only` is enough. Then
restart the harbourmaster.

**A slice may widen its context's events module: a new enum member, a new member of a union of literals or
an optional field is no longer refused as a removed line.** `check-slice-scope` held the events module to
"a line may be added, none removed", counted by line, so `z.enum(['alert', 'reminder', 'digest'])` gaining
`'invite'` read as a removed line. manda's S115 was refused for exactly that, could land it no other way,
and parked for good with its fairway's captain. The gate now reads the module as tokens, with comments and
layout dropped, and lets a slice add lines, members of an enum or a union of literals, and optional fields.
That covers TypeScript and zod (`z.enum`, `z.union([z.literal(…)])`, string-literal unions, `enum`,
`field?:`, `.optional()` and `.nullish()`), Python (`Literal[…]`, enum members, unions), Go (literal slices,
`const` blocks) and Java (enum constants, with or without a value, and `permits` lists). A reworded comment
or a reflowed list is no change at all. A member removed or renamed, a field removed, renamed or made
required, a type changed, a required field put inside an existing shape on its line, a member added beside
`exclude`, `omit`, `pick` or `required`, and anything else the gate cannot read as growth are still refused.
The refusal now names which of these it saw, quotes the tokens, and says the rule plainly: *the events
module may only grow on a slice branch*.

A slice parked on that rule now gets its own card on the board. The card names the rule and what the gate
saw, says the change lands on trunk as a commit of its own, and offers **I have landed it, carry on**,
which tells the slice to merge trunk and carry on. It no longer says *a person or the host*. The board has
no button that lands the change itself yet.

**Catch-up:** `slipwai migrate` carries the new `scripts/check-slice-scope.py`. Nothing else changes in a
project: the board's card is the keel's.

**A slice's `demo` and `seeded` lines count at its branch's head, whichever run wrote them, and a missed
gate names everything still owed at once.** The captain counted only the lines the run that just ended had
written, and its refusal named the first missing line of an if/else chain. manda's S114 spent its three
attempts at one commit that way: run 1 demoed and was told it had not seeded, run 2 seeded and was told it
had not demoed, run 3 demoed again and was told it had not seeded, and it parked for a person with nothing
wrong with its code. The harbourmaster's own hold counted any `seeded` line ever written, so the two could
disagree about the same slice.

- One rule, in the new `scripts/agents/evidence.py`, read by the captain's gate and the harbourmaster's
  hold: a line counts while the code it was written against is the branch's. A later commit makes it stale
  where it changes the code or, for `seeded`, the slice's `try-it.json`; a commit that only adds records —
  under `specs/`, a fairway's careen, the captain's dispatch ledger under `.slipwai/` — does not.
- `deck_line.py demo` now writes the commit it was walked at, as `seeded` always has. A line that records
  no commit is read as before: the captain counts it only where this turn wrote it, the harbourmaster
  wherever it is.
- The refusal, and the park it becomes, lists the marks, the demo and the seed still owed in one message,
  says when a line is stale rather than missing, and tells the run to write what is owed after its last
  commit.
- A run that finishes with its evidence whole at the head, whichever runs wrote it, is through its gate and
  spends no further attempt.
- A fairway's careen can write its `demo` line: `deck_line.py demo --slice <fairway>-careen` was refused as
  a slice on no chart, so manda's `modelling-careen` parked seven times with every row done. It is accepted
  where `fairways/<fairway>/careen.md` exists, and a careen still sets no mark.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/evidence.py` and the changed `captain.py`,
`harbourmaster.py` and `deck_line.py`. Nothing else changes in a project.

**Waiting on you holds only what waits on you, each card says who acts and why, and it leads with a sentence
in plain English.** manda's board showed seven things *Waiting on you* and one of them needed a person. The
rest were the fleet's own work, stranded, and every card was in the slice agent's words for another agent.

- **A plain line on every need and question.** `fleet.py tell --need` now takes a `--plain` per need: one or
  two sentences saying what is wrong and why it matters, with no paths, ids or line numbers. It is held to the
  rule a decision's **In short** is held to (one rule, `NOT_PLAIN`, now in the logs module and used by
  `check-decisions` too), and a need without one is refused. A question asked for a decision carries its
  need's plain line. The board and `slipwai fleet` lead with it and keep the agent's words under *Details*;
  a card written before there was a plain line still draws, and says the wording is the agent's own.
- **The card says who acts.** A need the mender takes is drawn as *The mender will do this*, in a card of its
  own beside *Waiting on you* and not counted as a wait. *Have the mender try again* appears only where the
  mender would take the need and has spent its attempts. A need that is a person's says why: the cloud, a
  secret, nothing on trunk can prove it, an open slice is changing the file.
- **No orphans.** A need on source or tests is the mender's where no open slice's branch changes that path,
  and so is a merged slice's own folder; the full gate is still what lets it land. A hand-back that names
  its patch lands with its slice's (or careen's) merge instead of being asked as a decision, and a patch to
  the model or the chart lands there only where it adds no name the code does not already have and removes
  or renames none; otherwise it is withheld as a decision. `NEVER` and the cloud rule are as they were.
- **Stale cards close themselves.** A question whose need is met, or whose slice has merged and which a
  recorded decision it cites answers, gets a `question-met` and leaves the board; a decision need of a
  merged slice that cites a recorded decision gets a `need-met` saying so. A text check's `has` was already
  read with one pair of surrounding quotes trimmed; the mender's brief now quotes it the same way.
- **An attempt that changes nothing says why.** The staff-directory need that the mender tried twelve times
  and never committed was pinned by a test, and a test was never a need's to change. The mender may now
  change it with the seed in one commit. Where it still cannot land a need, it writes its reason, the
  `mend-failed` line carries it as `declined`, the card shows it, and it is not sent again until a person
  presses *Have the mender try again*.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/need_owner.py` and the changed mender,
harbourmaster, `fleet.py`, `check-decisions.py` and the mender's brief. A session that raises a need now
passes `--plain`; older lines need nothing.

**The captain's own parks lead with a sentence in plain English, and a question the harbourmaster has
closed no longer holds its slice.** Two things the plain-cards change left behind.

- **Every park and need the captain writes has a plain line.** A slice out of runs, a gate's attempts
  spent, a session that went quiet or exited, a park its captain agent ordered: each now says first, in one
  or two sentences with no paths or ids, what is wrong and what lets it go on. The captain's own words stay
  under *Details*, and the card no longer says the wording is the agent's own. A need the captain carries
  leads with its own words where they pass the same plain-wording rule, and with a plain sentence where they
  do not. A park that has no needs leads with its plain line too.
- **"Is this question open" is one rule, read by the board, the captain and clearance.** A question is open
  until a decision carries its id or the harbourmaster writes a `question-met` for it. Before, only the
  board read `question-met`: a question closed that way left the board, but clearance still held its slice
  and its capability's gates, and the captain still put it to the skipper. The harbourmaster clears a park
  that waited on such a question by the same rule.

**Catch-up:** `slipwai migrate` carries the changed captain, clearance, harbourmaster and logs scripts. Lines
already written need nothing: a park without a plain line still draws, in the captain's words.

**A split can no longer quietly make a fairway run one slice at a time.** The split template offered `—`
for "none" in `depends_on`, and the fleet read the same `—` in `parallel_ok_with` as "runs beside nothing".
A split written with nobody present put `—` on every row of a 38-slice fairway, which then ran serially all
night with sessions free. `—` now means "nothing declared" in both columns. "Runs beside nothing" is the
word `alone`. The split stage fills the column from what slices would actually collide on (the same
stream, screen or file) with `python3 scripts/agents/beside.py --fill`, and records that as a decision for
a person to confirm. `make check-chart` refuses a fairway of more than one slice whose column was never
filled, or in which no two slices may run together, unless a decision says why. The board now says "can
only run one slice at a time because the split says so" where it used to show an ordinary *working*.

**Catch-up:** `slipwai migrate` lists any fairway whose split has `—` on every `parallel_ok_with` row and
no decision about it. For each one, `/catch-up` runs `python3 scripts/agents/beside.py --fill --feature
<feature>`, then `make check-chart`, and you commit the split and `decisions.md`. Until you do, those
fairways run unrestricted: slices that share a stream or a screen are no longer kept apart. A running fleet
picks up the refilled graph at its next boundary, with no restart.

**Triage, and any stage run while a fleet is going, no longer commits onto your local `main`.** The board's
triage used to commit its proposals onto local `main` in your checkout and push nothing. The harbourmaster
could then not bring that `main` up to the forge's without throwing those commits away, so it left it, and
the board — drawn from that folder — showed an ever older project. Triage now commits on `triage/<numbers>`,
built from the forge's trunk, without touching your checkout. It pushes that branch, and the harbourmaster
lands it through the full gate like a slice. Assess, draft and launch, while a harbourmaster is running,
work on a branch of their own (`assess/<slug>`, `draft/…`, `launch/<feature>`) and are landed the same way.
When local `main` does hold commits the forge has not got, the board says so once under *Waiting on you*,
with the safe fix. A branch the harbourmaster would not land is listed there too. And the captain's
timeline now shows a merge's `note` (why your checkout was not brought level) instead of hiding it.

**Catch-up:** `slipwai migrate` and `/catch-up` check whether local `main` has commits `origin/main` has
not got (`git log --oneline origin/main..main`), and the page lists them. Nothing moves them. Put them on a
branch (`git branch keep-local main`, `git push origin keep-local`), open a pull request, and only once it
has merged run `git switch -C main origin/main`.

**`make crossing` no longer reports a finished careen as a slice folder in no chart.** A careen slice
(`<fairway>-careen`) is started by the captain after every planned slice of its fairway and is never put on
the chart, so its folder under `specs/<feature>/slices/` is finished work. The report flagged it anyway and
told you to add it to the model, which would have been wrong. It now recognises a careen's id the way the
captain names it, and still asks about any other folder the chart does not name.

**Catch-up:** nothing; `slipwai migrate` brings the corrected `scripts/check-crossing.py`, and a careen
folder it used to flag needs no change.

**The folder `generate --brief` reads has a reference page, `docs/reference/the-brief.md`, and a worked
example beside the suite.** The page says how the requirements document is found, where everything else
lands, what a surface page has to carry for the board to read its states, and what each refusal means and
how to fix it, so a person filling a folder by hand or a tool writing one has one shape to meet. The board's
*Everything else* question and the runsheet point at it. `tests/fixtures/brief/` is a whole brief as a
prototyping tool would export it, which the suite reads so the page cannot drift from the code.

**Catch-up:** nothing; a page, and nothing a project carries.

**`slipwai brief check <dir>` says what `generate --brief` will read from a folder, before anything is
generated.** Five lines: the requirements document and how it was found, the surfaces and the states on
their pages, the look, the people and the facts, and what the draft will have to assume because the
document says it left it open. It reads with the same sorting, the same page reader and the same limits as
the generate, so a page it counts is a page the board can approve. A folder with no document is an answer,
not a refusal; a page with no state article is one state, `shown`, and the line names it. The page reader
itself now lives in one module, `drawn.py`, so the Voyage window's approve button, the upstream stop and
this verb cannot read a page three ways.

**Catch-up:** nothing; it is a verb of the command, which `slipwai upgrade` brings.

**The draft declares the people the brief names.** A folder handed over with `--brief` may carry a
`people.md`: one `## ` heading per person, a `role:` line and a sentence of what they do. It lands as
`docs/design/people.md` as before, and `commands/draft.md` now has a step that writes one
`specs/<feature>/people/<username>.json` per heading, in the shape the try-it stories sign in as and
`check-try` holds — the heading lowercased as the username, a generated password, the project's realm, the
role, no email — and lists them under `## People` in the specification, so the first stories a slice
writes sign in as people the brief named rather than people the plan invented. A project with no realm
folder has nothing to sign in to: the draft writes the heading and no files, and says so. The draft's
say-back names every person declared.

**Catch-up:** `slipwai migrate` carries the page. A project whose draft has already run writes the files by
hand from `docs/design/people.md`, in the shape `scripts/check-try.py` states, and runs `make check-try`.

**The brief's `domain.md` lands as `.specify/domain/brief.md`, where a fact is cited.** A folder handed over
with `--brief` may carry a `domain.md`: one `## ` heading per fact and a line saying where it came from.
It used to land under `docs/design/` with the wireframes, where nothing cites it. Now the folder's
top-level `domain.md` is lifted out of the material and written beside the project's own domain files,
with a first line saying it was handed over, so a decision cites a fact by its heading the way the domain
README says and the skipper reads what the business already knows rather than guessing it. The `brief:`
line `generate` prints says so. A `domain.md` deeper in the folder still travels as material.

**Catch-up:** a project generated from a brief that carried one: `git mv docs/design/domain.md
.specify/domain/brief.md`, and add the first line that says it was handed over, or leave it where it is;
nothing reads either place by name.

**A handed-over surface page can say who chose each state, and the board keeps it.** `data-decided="person"`
or `data-decided="proposed"` on a state's `<article>` says whether a person asked for the state or the
prototyping tool put it in because every good version of the screen has it. The storyboard's note on the
Voyage window counts them before you approve — *16 states: 10 decided by a person, 6 proposed* — and each
line `mock-states.md` writes ends `(decided by a person)` or `(proposed)`, after the verdict, so
`check-surfaces` and the split read the line as before. `slipwai brief check` says the same counts. A page
that does not say is read and written exactly as it was.

**Catch-up:** `slipwai migrate` brings the mock-up page that tells a redraw to keep the attribute; nothing
else changes for a project whose pages do not carry it.

**The board can hold a conversation that writes a brief, before a project exists.** `brief_session.py` is
one session of the coding agent with a person, on the console's shape: turns behind a lock, a poll, a
session id the first turn mints and every later one resumes. It has a workspace of its own under
`~/.slipwai/sketches/<name>/`, with `brief/` for the folder the start page takes and `prototype/` beside
it for the thing with taps, and it can read and write there and nowhere else. Its system prompt is the
eight steps of the prototyping plan, `assets/brief/sketch.md`, with the brief's shape folded in and held
to the reference page by a test; the three design skills it names are projected from the toolkit into the
workspace before the first turn. After each answer it reads the brief back with the same check the start
page uses. Nothing on the board shows it yet: that is the next slice.

**Catch-up:** nothing; a project is not involved.

**The board has a first page: Describe a product.** A tab beside *Start a project*, never in front of it:
a person with a document, or with nothing, starts a project from the next tab exactly as before. On it, a
conversation draws the product as a thing to tap through, the brief counts itself up beside it in the five
lines the start page will read, and the prototype is embedded from the sketch's own folder. The header
carries the four steps — describe, walk the states, check, hand over — with the one the session is at
marked. The page's routes are its own, hand straight to the session, and serve files from the workspace
and nowhere else. The check in plain words and the hand-over button are the next slice.

**Catch-up:** nothing; a project is not involved.

**The first page checks the brief in plain words and hands it over with one button.** The five lines the
start page will read are shown with a green mark where the builder can start without asking and an amber
one for what the draft will decide and say — the open questions, or a brief with no document yet. Once
the brief has a document, a button opens *Start a project* with its last field, *Everything else*, already
filled with the brief's folder; the person reads the form and presses Generate as anyone does. The start
page takes that one answer from its address and nothing else about it changes: opened the old way it is
byte for byte the page it was.

**Catch-up:** nothing; a project is not involved.

**The first page asks the right questions, and takes a document a person already has.** The session's
prompt now carries the questions a builder will need answered — what problem and for whom, why now, the
one thing that must get better and what must not get worse, what is out of scope; for each thing it does,
where the information comes from, the rule, what happens when it fails, who may and may not; for each
flow, stopping halfway, steps out of order, two people at once — asked in the person's words, one or two
at a time, before the second drawing. The page with no sketch gains a field for a document, pasted or
chosen as a file, which lands as the brief's own before the first turn; the session reads it first as a
reviewer would, writes every miss under `## Open`, says what it settled, and only then draws. The check
the page already shows is the verdict. The prompt also says a fact's shape, and that the person sees the
prototype beside the conversation. Both doors are optional.

**Catch-up:** nothing; a project is not involved.

**The keel speaks the Agent Client Protocol's client half.** `slipwai.acp` is one session of whichever
coding agent a person has: it spawns the agent, shakes hands, opens or loads a session, puts each turn as
a prompt and hands every update to the caller as it arrives; it answers the agent's permission requests by
a policy — a write inside the working directory is allowed this once without a word, anything else goes
to the person — and its questions by handing them to the person, and it cancels a turn the way the
protocol requires, answering every open permission `cancelled`. Written with the standard library: the
keel still ships with no dependencies. Nothing on the board uses it yet; the slices after this one move the
first page, the console and then the stages onto it.

**Catch-up:** nothing; no project file changes.

**The harness registry says how each coding agent is launched over the Agent Client Protocol.** Every row
gains an `acp` column: an `npx` package with its arguments, or a binary with its arguments, copied from the
protocol's own registry on the date the row says, with whether it is the agent itself or an adapter, and
`proven: false` until a session has run on it from the board — 24 of the 36, Junie and Kiro among them,
which have no headless row. The twelve without say why. `slipwai.harness.acp_launch` turns a row into the
command this machine can make, or a sentence naming what is missing: Node for a package, the binary for
the rest. Nothing reads it yet; the settings page and the sessions after this do.

**Catch-up:** nothing; a generated project's copy of the registry gains the column on its next `migrate`,
and no script in a project reads it.

**The board gains a Settings tab: which coding agent its conversations run on.** *Runs on* lists every
harness the registry can launch as an Agent Client Protocol agent, each with where this machine found it
or what is missing — Node for a package, the binary for the rest — and *Auto*, the first found, as the
default. The model beside it is only ever one the agent itself offered when a session began; the board
names none of its own. Saved to `~/.slipwai/board.json`. A project's own answer to `./init` still wins
for its console. Nothing here is required: a board with no file, or no agent it can launch, runs its
conversations as it did before and says so on the page.

**Catch-up:** nothing; the board is served from the installed command.

**The first page's conversation runs over the Agent Client Protocol, on whichever agent the Settings tab
names.** Where this machine can launch one, the page's session is that agent's: the eight steps go at the
head of its first prompt, and every update the agent sends is on the page as it happens — its words, a
tool call as a line that changes colour as it runs, its plan as a list that ticks. A permission the board
cannot grant on its own, a write outside the sketch's folder, is a card with the agent's own options; a
question the agent asks is a card with a box to answer in, and the conversation goes on in the same
session. A turn under way has a Stop. The session is kept beside the brief, so a board restart loads it
where the agent can, with the history the agent replays. The page says which agent it is on. Where no
agent can be launched, the page runs as it did, on `claude` by name, and says so.

**Catch-up:** nothing; the board is served from the installed command.

**The console runs over the Agent Client Protocol too, on the project's own agent.** The dock on the
Voyage page is a session of the harness the project's `./init` recorded, where this machine can launch it,
and of the Settings tab's agent otherwise. It can still read and cannot do: a read or a search is allowed
as it was, and any permission for a change is refused with the agent's own reject option and said on the
dock. What the agent reads shows as it reads it, a question it asks is a card, a turn has a Stop, and the
dock says which agent it is on. The session is kept under the project's `.slipwai/console/`, so a board
restart loads it where the agent can. With nothing to launch, the dock runs as it did, on `claude` by name.

**Catch-up:** nothing; the board is served from the installed command.

**The first page has run on two real agents.** On 2026-11-06 one brief went through the first page on
Claude's adapter and one on OpenCode signed in to OpenAI, each from *Make ready* to a prototype and a
brief, and both registry rows now carry the proof. The captain's protocol path still waits on the board
turning it on for a project; that is the next change.

**Catch-up:** nothing; the rows are data.

**The conversation shows the agent's work, not its inside.** On an agent that streams its reasoning —
OpenCode does, Claude's adapter does not — the page drew every thought as a turn, and a tool call as the
protocol gave it: the kind as a word, the whole shell command as the title, the path in full. Now a thought
is never a turn; while one streams, the log's last line and the button both say *Thinking…*, and *Working…*
otherwise, so the wait is explained without the reasoning being read. A tool call is one quiet line: a verb
a person reads — Reading, Writing, Running, Searching — the title cut to a line with the whole of it on
hover, and the path only when it is inside the sketch. The cards a person has to act on, a permission and
a question, are unchanged.

**Catch-up:** nothing; the board is served from the installed command.

**A tool line says what the call is about.** An agent that titles a call with its tool's name — OpenCode's
`shell`, `skill` — sends the command or the skill's name as the call's input, and the better title in the
update that follows. The line now keeps the input's telling field and reads the update's title too, so
"Working skill" becomes "Loading the skill frontend-design" and "Running shell" the command, cut to one
line with the whole of it on hover. The prototype's frame says "Nothing drawn yet" in the page's own words
where it reloaded before the first drawing existed.

**Catch-up:** nothing; the board is served from the installed command.

**Every conversation says which agent and model it is on.** The head of the first page's conversation and
of the console dock reads the agent as it named itself at the handshake, with its version, and the model it
is on as the agent names it — "on OpenCode 2.2.5 · GPT-6.1 Sol fast" — and a stage's receipt says the same
on its first line. On the Voyage there is no one answer, since the stage decides: the draft and the surfaces
on the project's agent with the board's model, the captains on the cruise settings' model, so each running
part says its own. *Make ready* now opens and closes a session as well as shaking hands, so the models an
agent offers are on the Settings tab to pick from before the first conversation rather than after it.

**Catch-up:** nothing; the board is served from the installed command.

**A reopened sketch picks its conversation up at once.** The board keeps a conversation in memory, and a
restart lost it from the page until the next message, when the agent loaded the kept session and replayed
it. Opening a sketch now loads the kept session straight away where the agent can, so the box shows what
was said before and the person can go on, on the agent and model it names.

**Catch-up:** nothing; the board is served from the installed command.

**A replayed conversation keeps the person's messages apart.** When a sketch's kept session is loaded, two
messages sent with no answer between them came back as one bubble. The agent replays each message whole,
so each is now a turn of its own, and the agent's words before a message stay before it.

**Catch-up:** nothing; the board is served from the installed command.

**The draft runs over the Agent Client Protocol from the board, and can ask instead of assume.** Where the
board can launch the project's agent, the draft after `./init` is a session of it rather than a headless
child: the agent's words and tool calls are lines on the receipt as they happen, a permission the board
cannot grant and a question only the person can answer are cards under it, answered there, and a turn under
way has a Stop. Every stage's prompt now carries one rule: ask the person what only they can decide, one
thing at a time, and write it down; assume only what the project already settles. `make draft` from a
terminal, and the draft on a project whose agent has no launch row, run as they did.

**Catch-up:** nothing; the board is served from the installed command.

**The surfaces and the assessment run over the Agent Client Protocol from the board, as the draft does.**
Where the board can launch the project's agent, Draw the surfaces and the next-feature assessment are
sessions of it: what the agent reads and writes is on the receipt as it happens, a permission the board
cannot grant and a question only the person can answer are cards under it, and a turn under way has a
Stop. `make surfaces` and `make assess` from a terminal, and both on a project whose agent has no launch
row, run as they did. The model, triage, launch, the adoption steps and the captain's drives still run
headless; each has more than one session in it, and comes in its own change.

**Catch-up:** nothing; the board is served from the installed command.

**The model, triage and launch run over the Agent Client Protocol from the board, as the draft does.**
Where the board can launch the project's agent, approving a storyboard, Send on the Feedback card and
Continue the build are sessions of it, with the agent's words and work on the receipt, its questions as
cards, and a Stop. The model is asked with the project's own script's prompt (`scripts/agents/model.py
--prompt`), less the sentence written for a session with nobody to ask; triage is given the numbers nobody
has routed; a launch charts and splits over the protocol and then enables `/cruise` and casts off as the
script does. A stage that ended without what it was for — no slice in the model, a record left unproposed,
no split — is a failed step that says so, and each stage's end is said in its own words rather than a
`make`'s. A running model or drawing is seen from another window of the project by the same marker the
scripts write. The scripts from a terminal, and every stage on a project whose agent has no launch row, run
as they did. The adoption steps and the captain's drives still run headless.

**Catch-up:** `scripts/agents/model.py` gains `--prompt`; a project generated before it runs the model
headless from the board until `slipwai migrate` carries the script in.

**An adoption step only the agent can take runs over the Agent Client Protocol from the board.** The
build floor, `smoke`, the parity list and the rest of what a decided strategy hands to the agent are, where
the board can launch the project's agent, sessions of it: the agent's reading and writing on the receipt
as it goes, a question only the person can answer as a card, and a Stop. The step is asked with the
project's own script's prompt (`scripts/agents/step.py --prompt`), so the words are one place's. The chain
still reads the tree afterwards, and the step is done when the tree says so. A project whose agent has no
launch row, and the script from a terminal, run as they did.

**Catch-up:** `scripts/agents/step.py` gains `--prompt`; an adoption refreshed before it runs its steps
headless from the board until `slipwai adopt --refresh` writes the script again.

**The captain's drives can run over the Agent Client Protocol.** The toolkit carries the keel's protocol
client (`scripts/agents/acp.py`, written by `make shared`), and `scripts/agents/drive.py` is a `/sail`
session on it with a process's face: the captain's watch on the deck log drives it as it drives a print
session, the agent's words and tool calls are lines in the fleet's stream, the model `cruise.json` names is
set where the agent offers it, and a stop is the protocol's cancel. Nobody is in the berth, so a write
inside it is allowed this once, one outside it refused with a line, and a question declined; a stage that
must ask parks on a `question` line as it did. The skipper's round takes the same way. Opt-in by
`SLIPWAI_ACP`: `1` takes the initialised harness's launch row, any other value is the command that starts
an agent. Unset, every drive runs in the harness's print mode exactly as it did; the launch rows are
unproven, and the board will turn this on for a project once one is.

**Catch-up:** the two scripts arrive with the toolkit on `slipwai migrate`; nothing changes for a project
that does not set the variable.

**The board reads a project's script for its prompt flag before it runs it.** The model stage and the
adoption step ask the project's own script for their prompt with `--prompt`. A project generated before
that flag existed keeps the older script, which ignores its arguments and runs the stage: asked for its
prompt, it started the very session the board was about to start, under a timeout that killed it thirty
seconds later, and the Voyage meanwhile showed the run as somebody else's. The board now reads the script's
text for the flag and never runs a script that does not know it; such a project runs its stage headless,
once, as before.

**Catch-up:** nothing; `slipwai migrate` carries the scripts with the flag in.

**Make ready and Sign in, on the Settings tab.** Under each agent this machine can launch, *Make ready* does
the handshake once, ahead of the first conversation — the agent started exactly as a session starts it,
through the board's own client, in a folder of the board's — and keeps what the agent said of itself: its
name and version, how long it answered in, whether it can pick a conversation up again, and the ways it
offers to sign in. An agent fetched with `npx` is fetched here, with its lines shown, so the first turn of
somebody's first conversation is not also a download. *Sign in* calls the agent's own `authenticate` for
a method of its kind; for a method of the terminal kind the page shows the one line to run. An agent that
cannot start is a recorded fault on its row, and one this machine cannot launch gets no button.

**Catch-up:** nothing; the board is served from the installed command.

**Install an agent from the Settings tab.** A harness distributed as a binary now carries, on its registry
row, the protocol registry's archive for each platform — the URL, the command inside it, and the sha256
where the manifest gives one. On a row this machine cannot launch the page offers *Install*: the archive
is fetched, its sha256 checked against the registry's, and its command unpacked under `~/.slipwai/agents/`,
where the board's launch finds it from then on; *Make ready* is its first start. Where the manifest gives
no checksum — Cursor, Devin and Junie, on 2026-11-05 — the board fetches nothing and shows the link and
the one command to put on PATH. A fault is said on the row. Nothing here installs Node, the board or a
cloud target.

**Catch-up:** nothing; the rows are data, and the board is served from the installed command.

**Auto on the Settings tab picks what was made ready, not the first `npx` row.** With Node present every
package row can be launched, and *Auto* took the first in the registry's order — Auggie — over the Claude
Code and OpenCode the machine had. It now takes the first agent made ready that needs no sign-in or has
had it, then the first made ready, then the first found as a binary, on PATH or installed by the board,
and a package `npx` would fetch last; the row says which. A row installed but never started no longer
reads as ready. And every page's script is parsed by Node in the suite, after a Python escape that was not
a JavaScript one broke the Settings tab's buttons on 2026-11-06 with nothing to say so.

**Catch-up:** nothing; the board is served from the installed command.

**A project's captains can run over the Agent Client Protocol, switched on from the board.** `sessions`
joins the cruise settings: `print`, the agent's print mode as it always has been, or `protocol`, where a
captain's `/sail` session is one the board can see into — its work shown as it goes in the fleet's stream,
and a stop that stops. The *Who answers* card on the Voyage sets it, through the project's own
`/cruise-settings` script, and the captain reads it. A project that never flips it runs exactly as before;
`SLIPWAI_ACP` in the environment still says first.

**Catch-up:** `slipwai migrate` carries the new setting's explanation into `commands/cruise-settings.md`; a
`.specify/cruise.json` without the key reads as `print`.

**The app checks that it is the same release as the project it opens.** A project records the newest
slipwai that wrote it, `generator.updatedWith` in `project.json`. 2.1 moved a run's state under
`.slipwai/run/`, so an older app opened on a migrated project would show an empty board and write your
answers where no captain reads them. Now:

- If the project is newer than the app, every page says so, and the app changes nothing until you update
  it.
- If the project is older than the app, the board works and suggests `slipwai migrate`.

From 2.1, the app also tells the scripts it starts which release it is. The project's own
`scripts/agents/fleet.py` then refuses `start`, `relight` and `tell` from an older app. Running it yourself
from a terminal is never refused. An app older than 2.1 cannot be held to this, so update the app at the
same time as you migrate.

**Catch-up:** `slipwai migrate` brings in the new `fleet.py`. Update the app in the same sitting.

**A cruising run no longer stops to wait for a reply nobody owes it.** Under `/cruise` with
`decide: recommended-first` or `skipper-always`, a slice's note that has gone unanswered past `wait_bound`,
and a count of unread decisions over `decision_ceiling`, used to park the whole fairway. One of these stopped
a fairway overnight because of a slice's own note about an ignore file. Both now stay on the board under
*Waiting on you*, to be read whenever you get to them, and the fairway carries on. A cruising fairway still
parks for anything no agent may supply. Outside cruise, both rules work exactly as before.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/inbox.py` and `captain.py`.

**Everything a run writes about itself now lives in one folder, `.slipwai/run/`, and the ignore file has one
line for it.** Deck and harbour logs, `running/` and its pid files, berth records, the ACP, console and stage
sessions, `activity/`, `try-it/`, `walks/`, the catch-up page and its archive, `run-state.json`,
`harbourmaster.json`, `preflight.json` and the merge and mend scratch worktrees all moved there. Before this,
the run's files were ignored one name at a time, and the list kept falling behind: `.slipwai/acp/`,
`console/`, `stages/` and two pid files were never ignored, so `check-slice-scope` failed every slice's berth
on files no slice wrote. What stays at `.slipwai/` is committed: `dispatch/`, `extensions.json`,
`hooks.json`, `guards.json`, `quickstart.json`, `packages/`, `migration.json` and `shape-transitions/`.

**A project that has not migrated keeps working.** The board and the toolkit read the layout from
`.gitignore`. Until the line `.slipwai/run/` is there, they read and write the old places. Log refs keep the
old path spelling, so a machine not migrated yet still receives every line from one that is.

**Catch-up:** stop the fleet first (`python3 scripts/agents/fleet.py stop`), then run `slipwai migrate`.
It moves the run's state from `.slipwai/<name>` into `.slipwai/run/<name>` and rewrites the ignore lines,
including an adopted repository's marked block. It refuses while any process under `running/` is still
alive. Running it a second time changes nothing. Restart the fleet afterwards.

**A red trunk stops the line, and an agent is sent to fix it.** When trunk's CI goes red, every captain
holds at its next boundary and starts nothing new until trunk is green again. The harbourmaster sends the
new trunk mender (`agents/harbour-trunk-mender.md`) into a worktree of its own, with the red commit, the job
that failed and its log. The mender fixes forward, or reverts the merge that went red, and its branch lands
through the same `make verify` gate as a slice's. Before this, a red trunk only refused merges, and the
order to fix it could go missing: it went to the captain whose `merged` line named the commit, and that
line can arrive many minutes after the red. Each attempt shows on the board as `mend`, then `mended` or
`mend-failed`. After `attempts` failed tries the red parks for you, with the mender's last reason. To be
asked about every red straight away instead, set `"mender": "off"` in `harbour.json`.

**What the mender may change is checked, not trusted.** It may never edit a gate or what runs one:
`scripts/`, `tools/`, the hooks, the `Makefile`, the controlled files and the agents' own material are all
refused. In `.github/workflows/` it may only move an action's `uses:` to another ref of the same action, for
example `upload-artifact@v3` to `@v4` when GitHub refuses the old one at *Set up job*. A revert may touch
only what the reverted merge touched.

**It also lands what slices hand back.** While trunk is green, the mender takes one open need at a time:
the `.env.example` lines, a `docs/design.md` section or a `packages/` change that a slice may not make
itself. It takes needs written `by: fleet`, and under `/cruise` also needs written `by: person`, as long as
their check reads a shared file. The need's own check then ticks it on trunk, and the slice's park clears
without anybody being asked.

**Catch-up:** `slipwai migrate` brings in `scripts/agents/mender.py`, the new brief, and the updated
harbourmaster and captain. Restart the fleet afterwards.

**A forge is a fifth kind of package.** Where a project's repository lives and its CI runs — GitHub, a
Gitea, later a GitLab — can now arrive as a package, as a language, an extension and a cloud already do.
A forge package carries a `forge.json` (the hosts it claims, the one GET that recognises a host it does
not, the credential every refusal should name, whether a pipeline there can become a cloud identity, and
the CI dialect it runs) and a standard-library `scripts/forge.py` that is the one implementation of every
call to that forge's API. `slipwai forge list|install|remove|check` manage them, and
`slipwai package new <name> --kind forge` writes one that passes its own checks as written. Two installed
forges claiming one host are both refused, each naming the other, since nothing could choose between them.

`python -m slipwai.conformance --forge <dir>` holds a forge package to its manifest, its `FORGE`, the
scripts it ships, its version, and **contract 1**: `forge.py describe` and `ci-runs` are run against the
package's own stand-in, served on this machine, and every verb it does not claim must exit 3. No network
and no account. The catalog schema is 9.1; every language, extension and target package built for 9.0
loads unchanged, and the `[forge]` section of `import-surface.txt` promises one module,
`slipwai.forge_protocol`.

Nothing yet asks a forge anything: pushing, creating a repository and reading trunk's CI do exactly what
they did. The plan that follows is `docs/forge-plan.md`.

**Catch-up:** nothing; no project changes, and a machine with no forge installed behaves as before.

**Cast off makes the repository on the forge your remote is on, through that forge's package, and never runs
`gh` for a remote that is not on GitHub.** The board works the forge out from `origin`: an installed forge
that claims the host, else one whose probe the host answers. That forge's `scripts/forge.py` makes the
repository (always private) and main is pushed; a missing token or sign-in is refused by name, for example
"set GITEA_TOKEN where the board runs". A remote given when a project is made, or added on the board, also
records `"forge"` in `project.json` and gives the project `scripts/forge.py`. Where no installed forge
handles the host, nothing is guessed: the board looks in the package index for a forge whose probe answers
there and says which to install (`slipwai forge install gitea`), and never installs it for you. A github.com
remote with no forge package installed works exactly as before. The keel's own Gitea call is gone; it lives
in the gitea forge package.

**Catch-up:** nothing for a project on GitHub. A project on a Gitea runs `slipwai forge install gitea`
before its next Cast off; nothing is recorded in its `project.json` until `slipwai forge use` arrives.

**`slipwai forge use <name>` chooses a project's forge, and the harbour reads trunk's CI on that forge, not
always with `gh`.** In a project, `slipwai forge use gitea` records the forge in `project.json`, gives the
project the forge's `scripts/forge.py`, and commits both. `slipwai forge use none` says the project has no
forge. While a fleet is out, the command is refused. From the next merge, the harbourmaster reads trunk's CI
through `scripts/forge.py ci-runs`, and the mender gets a failed run's log through `failed-log`. A remote that
is not on GitHub, with no forge chosen, is never asked with `gh`. It reads "CI unread: no forge for
<host>", and the message names the install, not `gh auth login`. Wherever a chosen forge says its CI lives,
that place is guarded as `.github/workflows` is.

`./init` no longer installs or signs in `gh` for a project whose recorded forge is not GitHub. A new target
from `slipwai package new --kind target` gets a `bootstrap.py` that asks `scripts/forge.py` and names no
forge. An adopted repository's gate goes where its installed forge keeps CI.

**Catch-up:** nothing for a project on GitHub, or for one with `"ci"` set in `harbour.json`; both read CI as
before. A project on a Gitea runs `slipwai forge install gitea` and then `slipwai forge use gitea`.

**`slipwai generate --remote <url>` asks that remote's forge what this machine needs.** The board passes the
repository it was given. For a Gitea remote, a target that deploys is checked for `GITEA_TOKEN`, never for
`gh`. A target that asks its forge through `scripts/forge.py` is refused beside a remote no installed forge
handles, and the refusal names the forge to install. On a migration, Renovate's workflow pattern follows the
recorded forge's CI directory.

**A slice's worktree left in the middle of a rebase is put back on its branch.** A session rebasing its
slice when the fleet is stopped leaves the worktree on a detached HEAD with the rebase open. Nothing then
had the branch checked out, the folder stood in the way of a new worktree, and the slice parked for a person
to move it or check the branch out. The open rebase is aborted, which leaves the branch as the session last
committed it; the harbourmaster rebases at the merge.

**Catch-up:** `slipwai migrate` carries `scripts/agents/moorings.py`. Nothing to change in a project.

**A freed slot is taken, and a cleared slice is carried on, while the turn is still running.** Two faults
left a cleared slice unstarted beside a free slot until the fleet was stopped. A `slots` line that already
counted the ended slice out was read as the number from before it whenever the harbourmaster wrote it ahead
of the captain's own `merged`, so the stream stayed at the sessions it had. And a park that names its slice
only at the head of its why, as a captain's own park of one slice does, was not recognised once cleared.

**Catch-up:** `slipwai migrate` carries `scripts/agents/captain.py`. Nothing to change in a project.

**A slice in flight takes a migration even where trunk's other work conflicts with its own.** The captain
brought a migration into a slice's worktree by merging the whole of trunk. The day after that shipped, three
of lean-coffee-club's five slices refused it: a sibling's merged code touched what the slice was writing, the
merge was abandoned, and those slices ran on the pages the migration had replaced. Now only the files the
migration changed are taken, as trunk has them, and committed in the worktree; a sibling's work is met at
the slice's own merge, as before, and the harbourmaster's rebase drops the commit because trunk already says
the same. A file of the migration that the slice changed itself is left as the slice has it, and the captain
names it.

**Catch-up:** `slipwai migrate` carries `scripts/agents/moorings.py`. Push the migration and start the fleet
again.

**A test of the board no longer fails at random on a slow runner.** A start page asks `git`, `node`,
`python` and `make` for their versions before it answers, and the board the suites drive asked the
runner's own: one Windows run took twelve seconds over that while the test's window waited five. A board
under test now has a machine that lacks nothing unless a case says otherwise. Its server is also stopped
before its socket is closed, where it was closed first — the `WinError 10038` a Windows log carried once
a case, from a thread still selecting on a socket that had gone.

**Catch-up:** nothing; it is this repository's own tests.

**A brief can say where the product runs, and the hand-over starts it there.** *Who runs it* takes a third
line, `- Where it runs:` — your AWS account, your Azure subscription, a platform another team runs, or
nowhere yet — and the first page proposes it from what was said or asks. The hand-over then starts from the
quickstart that place names (`aws-customer-product`, `azure-staff-service`, `existing-platform-service` or
`internal-tool`) instead of always the laptop, so the shape the brief's other two lines give reaches
`generate --shape`. It does so only where this machine can reach the place; otherwise it starts on this
machine and says what is missing. On the laptop the page no longer promises a staging environment while
deploying nowhere: it says what the build will be when it goes live.

**Catch-up:** none. A brief without the line starts on this machine, as before.

**A park you clear is carried on even where the fleet was stopped while it stood.** A captain that was
asked to stop wrote `stopped` after the slice's `parked` line, and the check that picks a cleared park up
mid-turn read only a park as the slice's last word. So a slice parked, stopped with the fleet and then
cleared was stepped past until the turn ended: a finished slice waited one merge request from trunk while
its captain started the next one.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/captain.py` into the project.

**A conflict at a merge is settled where the rebase stopped, and a capability's last slice can record its own
gates.** A project's second feature, five slices at once, was refused 53 times for 34 merges. Three causes
are answered here.

- *The feature's record files are woven.* `decisions.md`, `adversary-log.md` and `benchmark.md` are added to
  by every slice. The rule for them held only a commit that added to the very end of the file and changed
  nothing else; a slice that reworded a line of its own entry in the same commit was refused. Now the
  commit's changes and trunk's are both applied wherever they do not touch the same lines, and two additions
  at one place are both kept, trunk's first. Only the same lines changed two ways is still a conflict.
- *Any other conflict is the mender's before it is the slice's.* Under `/cruise`, one bounded session of
  `agents/harbour-trunk-mender.md` runs in the harbourmaster's scratch worktree, mid-rebase, on the files git
  stopped on — code included, and a rendered file such as the draw.io canvas by its `make` target. It is held
  mechanically: the rebase must be where it was left, no other file may have changed, and no conflict marker
  may remain. The whole gate runs on the result. Where the mender does not settle it, the merge is refused as
  before, with the reason, and the slice resolves it in its own worktree. Each session is a `mend` line and
  its outcome in the harbour log, job `conflict`. `harbour.json`'s `conflict_minutes` bounds it (15 where
  unsaid); `0` turns it off.
- *A capability's record is its slices' to write.* The harbourmaster holds the merge that makes a capability
  whole until `specs/<feature>/capabilities/<capability>/gates.md` says `Cleared:` on that slice's branch,
  and `check-slice-scope` refused that path to every slice, so each one handed the record back and was
  refused until the mender had landed it on trunk. A slice may now write its own capability's folder, under
  the feature that capability's slices are under, and is told that path where it wrote another.

**Catch-up:** `slipwai migrate` carries `scripts/agents/conflicts.py`, `harbourmaster.py`, `mender.py`,
`scripts/check-slice-scope.py` and `agents/harbour-trunk-mender.md`. Nothing to change in a project. A
project that wants every conflict to go back to its slice sets `"conflict_minutes": 0` in `harbour.json`.

**A prototype and a storyboard can be sent to somebody who is not at the board.** Both were served from
this machine only, so there was nothing to link to, and a storyboard is a folder: its file alone is a page
of empty frames. *Save a copy to send* — under the prototype on the first page, and under the storyboard on
the Voyage — downloads one HTML file with everything the page shows inside it: stylesheets and scripts
written in, pictures as data, each framed page in its frame, each linked page drawn at the end. A strip on
the copy says what it is and when it was made; a storyboard's says where its verdict stood. A copy carries
only what the board would have served for that page, names what it left out, and says how much of it still
loads from the internet. Nothing is uploaded and nothing is written to the project; a verdict is still
given on the board.

**Catch-up:** nothing; the board is served from the installed command.

**A crossing from version 1 can be confirmed.** `python3 scripts/check-migration.py --confirm` could never
succeed on some projects, and until it does nothing can be claimed in the proposed fairways, so `/cruise`
and `/sail` could take no work. Two things were wrong:

- The crossing searched a story split's whole text for anything shaped like an id. Scenario, requirement and
  rule ids quoted in its notes (`CS-3`, `FR-006`, `V-10`) were listed as slices to place. It now reads a
  split's slices from the first column of its `## Slice graph` table, and from the `slices/` directories.
- On the event-modelling profile it listed slices only the split holds. The chart is rendered from the
  model, so those could never be placed. They are now left out of `unplaced` and named on the catch-up page,
  under *Slices the model does not hold*.

`--confirm` now judges the chart: it passes when no slice on the chart sits outside a named fairway. A name
the crossing listed that the chart does not hold is reported, not refused.

**Catch-up:** `slipwai migrate`, which brings the corrected `scripts/check-migration.py`. A project that
already crossed and could not confirm then runs `make chart` and `python3 scripts/check-migration.py
--confirm`: it passes once the chart has no `unplaced` slice, and prints the listed names it set aside.

**The Decisions tab lists each decision once.** A decision a launch took was written to the deck log with
its number as the line's `id` and a sentence as its words, so the tab showed it as "D9 (not in
decisions.md)" and showed the `decisions.md` entry again beside it: twenty rows for ten decisions. The
line is now matched to its entry by that `id`, and one row carries the question, the options and the
receipt.

**Catch-up:** nothing; the board is served from the installed command.

**A decision the chart took is said as one, not asked.** The chart recorded its context decision and then
posted it as a question, so every launch stopped a person to confirm what the stage had already decided
with its reasons written down. It posts a `decision` line now, worded with the way to overturn it, which
the board lists under *Read and mark read*; a `question` is kept for a seam the evidence cannot settle. The
box under a question answers that question — the answer is the `decision` that closes it, written by the
person, as `decided_by: human` — where it used to write a note beside it and leave the question standing.

**Catch-up:** a project regenerates its command pages with `slipwai migrate` to get the chart's new words;
nothing else changes.

**A fairway that is waiting for its first slice is "not started", not "stalled".** A launch writes its
decisions into the fairway they are about, so a fairway whose slices all wait on another's had lines in
its log and no captain writing more. After the stall bound the Fleet tab's headline read "Stalled: nights
stopped writing without a word" over a fleet that was working. A fairway is stalled only once a captain
has claimed a slice of it or written a heartbeat.

**Catch-up:** nothing; the board is served from the installed command.

**A further feature is drawn, modelled and split before it is built, and a launch no longer skips all
three.** In a project that had finished a feature, **Continue the build** on the next one exited in a second
and said the fleet was cast off: every stage above the chart asked whether the *project* had a model, a chart
and a storyboard, the first feature answered yes, and the fleet started on a chart with nothing left in it.
**Draw the storyboard** drew the finished feature, **Model** was never offered, and the stage strip read
done. Each stage now asks about the feature in hand, the one `.specify/feature.json` names. A slice in
`docs/event-model/model.yaml` may say which feature it belongs to (`feature: <its directory under specs/>`),
`make chart` carries that into the chart, and a slice that says nothing belongs to the feature the chart is
written under, so a project with one feature reads as it did. The model step for a further feature adds its
slices to the model and leaves the ones already there alone. Still one chart per project: where a further
feature's slice records and deck logs live is not changed by this (#131).

**Catch-up:** `slipwai migrate` carries `scripts/agents/feature_stages.py`, `launch.py`, `model.py` and
`surfaces.py`, `scripts/event-model/chart.py` and `model.ts`, `commands/launch.md` and the re-rendered
`commands/sail.md`. An existing model and chart need no edit. For a further feature that was launched before
this and built nothing: press **Draw the storyboard** again.

**A further feature's slices are built, merged and logged like the first feature's.** A project has one chart,
written under its first feature, and a later feature's slices are rows on it that name their own feature. The
fleet took the chart's feature for every slice, so a later feature's slice was read in the wrong folder: its
hand-overs counted as failed attempts, its story was never owed a seed, its capability's gates were not found
at the merge, `clearance.py --feature <later feature>` refused to answer, and its decisions hid behind the
first feature's of the same number. A slice's files are now read under the feature its chart row names. A
stream has one log, under the chart's feature, and a session is told where it is in `$SLIPWAI_DECK`; lines a
session already wrote to a log under the later feature are still read, and still travel. A project with one
feature behaves as it did.

**Catch-up:** `slipwai migrate` carries the toolkit's scripts under `scripts/agents/`, `scripts/render-fairways.py`
and the three pages that say where a session writes its lines (`/sail`, `/chart`, the captain's brief).

**A remote on Gitea is created, as one on GitHub always was.** A project given `https://<gitea>/<owner>/<name>` and a target that deploys nothing had its `origin` added and a push tried, and only GitHub was ever created on: moustache-rating-app's push found no repository, and the project was finished without one. Where `GITEA_TOKEN` is set and the host answers as a Gitea, the board now creates the repository, private, by the calls the cloud targets' `bootstrap.py push` makes, then pushes `main`. With no token, the line that says the push failed says to create it or set `GITEA_TOKEN`.

**A fleet never casts off onto a remote nothing was pushed to.** Cast off and Continue the build publish an `origin` that has never been pushed to first, and refuse with what the forge said where it is still not there. moustache-rating-app's three captains spent an hour on their first claim, each a push to a repository that did not exist.

**A refused claim says what the forge answered.** The captains said "a forge that cannot be reached, not a race" of a forge that answered every push with *Repository not found*. A claim refused because `origin` does not exist now says so and how to make it; any other refusal carries git's own reason.

**Catch-up:** `slipwai migrate` brings the new `claims.py`; restart a running fleet to pick it up. The board's changes need nothing beyond upgrading slipwai.

**A slice is no longer parked in the second it asks for its merge, and a park about a merged slice clears
itself from the harbour's own answer.** A slice's merge requests are numbered from nought at every run, and
an answer already in the harbour log under that number is the earlier asking's. The guard for that compared
against the new request's time, which a request did not have until its line was written, so it never held:
the captain was handed an hours-old refusal at once, ran the slice again to resolve nothing, and parked it as
out of runs while the harbourmaster was gating and granting the merge it had just asked for. The request is
now stamped when it is made. And the
receipt that clears a park about a merged slice reads the harbourmaster's `granted` as well as the captain's
`merged`, so a slice that is on trunk never waits for a person to say so.

**A slice in flight takes every migration, not only the first.** The files an earlier take had put in a
slice's worktree counted as the slice's own changes from then on, so a second migration left them as they
were: a slice in flight through two migrations ran on the first one's scripts until it merged.

**Catch-up:** `slipwai migrate` carries `scripts/agents/captain.py`, `harbourmaster.py` and `moorings.py`. Nothing to change
in a project.

**A test of the captain no longer fails at random on a slow runner.** The case holding that a park cleared
mid-turn takes the free slot kept its other slice in flight with a twenty-second sleep, and the refill
looks every fifteen: a berth and a session had five seconds to start, and a Windows runner took 5.7. The
slice is now held by a file the case lets go of once it has seen the cleared one start, so the order is
forced rather than raced, and a refill that stopped reading cleared parks still fails it.

**Catch-up:** nothing; it is this repository's own tests.

**A test that hangs fails its CI job in half an hour, and the test that hung no longer can.** Nothing a
project receives changes. The keel's own gate had no time limit on a job, and one test read a captain's
output after ending it at a limit while the sessions it had started still held the pipes; that read never
returned, and a macOS job sat for two hours with trunk's next run queued behind it.

**Catch-up:** nothing; this is the keel's own gate.

**The mender settles up to twelve stops of one merge's rebase, and a merge that outruns them says so.** A
slice far behind trunk stops on the same file once per replayed commit; at four stops the merge was refused
part-way with nothing in the refusal saying the mender had been sent.

**Catch-up:** `slipwai migrate` carries `scripts/agents/conflicts.py` and `harbourmaster.py`. Nothing to change.

**A slice parked on something other than its questions is no longer re-run every turn.** Under `/cruise`
the captain resumed a parked slice as soon as every question it had asked was decided, even when the park
holding it was written afterwards about something else — a merge only a person could grant. The session
re-entered, found nothing to do, parked again, and was resumed again: game-club-manager's three streams
made over a hundred claims each, a paid session every time. The captain now resumes such a slice only when
its newest park was waiting on questions that were still open when it was written, which is the rule the
harbourmaster already cleared those parks by.

**Catch-up:** `slipwai migrate`.

**A question on the Waiting card reads once, in its own words.** A stage's question showed three times —
cut short in the heading, whole underneath, and again as the log line it came from, in field syntax — with
a raw timestamp beside it. The row now carries the question whole, the slice and the id as a tag, the time
as a clock, and the log line folded away. A time written with an offset and microseconds reads as a time.

**Catch-up:** nothing; the board is served from the installed command.

**A gate refusal carries the failure, not what was printed round it.** The lines a refusal quotes from a
failed check leave out a package manager's account of its own exit, rules of dashes, a test runner's tally
and warnings, so the eight lines it carries are the check's own.

**Catch-up:** `slipwai migrate` carries `scripts/agents/harbourmaster.py`. Nothing to change in a project.

**A run no longer stalls on a worktree git refused once, a refusal that names no reason, or a conflict git
hid.** A project's second feature stopped with every remaining slice waiting for a person, for three causes.

- *A slice's worktree is made without an upstream, and tried again where only the branch was made.* Cut
  from `origin/main`, git wrote each new branch an upstream in `.git/config`; with several made at once one
  attempt lost that file, the branch was left with no worktree, and the slice parked for a person on a
  command that works when run again.
- *A refused merge says what the failed check said.* The refusal carried make's line alone, such as
  `make[1]: *** [check-decisions] Error 1`. It now carries the failing target and the check's own last
  lines, so the slice is told which decision, row or file the check named.
- *The harbourmaster's rebase does not use `rerere`.* Where a checkout has it on with `rerere.autoupdate`,
  git staged a conflicted file from a recorded resolution and still stopped, leaving no path unmerged: the
  merge was refused for "files git did not name", and nothing could weave the file or send the mender.

- *Merge attempts are counted per cause.* A slice refused for its capability gates, then for a conflict,
  then for a check, has answered each one; it parks only when the same refusal has come back `attempts`
  times. The runs one slice may have between a person's words still bound the whole.
- *A park answered from the terminal gives the slice its runs back.* `harbourmaster.py --clear` writes its
  `cleared` line `by: person`, and it counts as a person's word as a `told` does. A slice cleared that way
  parked again on its next run as spent.
- *A park about a slice that has merged since clears itself.*
- *Another slice's `code` list follows a file this slice moved.* `check-model` wants every path a block's
  `code` names to exist; a slice that renamed or deleted a file an earlier slice lists could not correct the
  list, and the fleet could not land the correction ahead of the slice. `check-slice-scope` now allows that
  one change to another slice's block: paths gone from the tree leave its `code` list, and paths added to
  it exist.

**Catch-up:** `slipwai migrate` carries `scripts/agents/harbourmaster.py`, `captain.py`, `moorings.py` and
`scripts/check-slice-scope.py`. Nothing to
change in a project. A slice already parked on *a worktree … could not be made* is answered once (say go)
and carries on.

**A run stops waiting on a person for things that were never a person's.** One afternoon of a real run left
104 items under *Waiting on you*, and about three of them were decisions. The rest were these.
- **A slice could not say it was built.** `mark-set` and `demo` had no command, so a session appended them to
  the log by hand, and a harness that judges each action refused a session editing the record it is judged
  by. `python3 scripts/agents/deck_line.py mark-set --slice <id> --mark <mark>` and `… demo --slice <id>
  --verdict <verdict>` write them now, held to the chart's `sets` and the three verdicts; `/sail`, the
  captain's and the watch's briefs, the stop hook and the gate's own refusals name them.
- **A mark is set once.** The gate asked for every `mark-set` again on every run. A mark already in the
  slice's log stands; the `demo` line is still owed by each run, since it is the one that is true of this
  head.
- **A park was lifted that trunk had nothing to do with.** A merge refused on a red trunk cleared every later
  park on that fairway once trunk was green, whatever it was for, so a slice that could not pass its gate
  was dispatched about once a minute and `attempts` bounded nothing. One refusal now clears the one park it
  caused.
- **The usage limit was read as a crash.** `You've hit your 5-hour limit · resets 6:50pm` names none of the
  words the pause looked for, and a limit said as the last line of a turn that ended normally was not
  looked at at all. Five fairways spent their attempts in seconds and parked. Any limit that was hit or
  that says when it resets is a pause until then, with no attempt spent.
- **The mender failed where it had succeeded, and could not start where it was needed.** Every need it
  landed was sent a second mender, which found nothing to do and was recorded as a failure. A landed
  branch was never deleted, and a need was named by its fairway and position alone, so the next hand-back's
  first need met a branch already called that and never started. A landed need is not tried again, its
  branch goes, each need's branch carries its own hand-back's instant, and a feature's mock-ups are a
  shared surface the mender may land.
- **The same note said again was listed again.** A slice's hand-back asking for the same thing — word for
  word, or in other words that share half of them — is one row, the newest, which says how many times it
  was said; answering it answers the earlier ones.
- **Stopping the fleet left a captain waiting ninety minutes.** `fleet stop` signals every process at once,
  a captain gives its claim back only once its last line is on the forge, and the harbourmaster that puts
  it there died on the signal. It now goes on publishing until the captains stopping beside it have left.
- **A berth made before a migration kept a link to where the logs used to be.** A link is held to where it
  goes, made again where that is not the project's logs, checked before every run, and a berth still on the
  old layout is given the new place too, for the rebase that is coming.
- **A need in another fairway's code was nobody's.** The mender may not touch application code, and no
  session of the fairway that owns it was told. A captain now puts an unmet need whose check reads a path
  its fairway owns to that fairway's next session.
- **Two slices that each added a decision were sent back to their berths.** A rebase that stops only on a
  feature's `decisions.md` or `adversary-log.md`, where the commit only added to the end, is carried on by
  the harbourmaster: trunk's file, then what the commit added. An entry that was edited is still a conflict.
- **A story's dates went stale, and a berth's seed reached another berth's database.** `try-it.json` may
  write a date relative to the day it runs — `{today+3}`, `{next-thu}`, `{next-thu+7}` — and `try_it.py seed
  --slice` and `people` run with what their caller exported ahead of `.env.example`.
- **The captain asked for `/drive`.** The command has been `/sail` since the rename and the word stayed in
  the captain's prompt, so a harness that takes slash commands was sent one no project has.

**Catch-up:** `slipwai migrate` brings the command, the gate and the wording. Then, for a slice that is
built and parked for a line it could not write, write the line with `deck_line.py` and start the fleet
again; a story with fixed dates in its `try-it.json` can take the relative ones. Branches named `mend/*`
left by earlier runs are safe to delete once their work is on trunk. One thing no release can do for you: a
print-mode session of a harness that asks whether to trust a workspace can ignore the project's allow-rules
in a workspace nobody has opened interactively; open the project in the harness once and accept its
question.

**A slice can add a dependency without stopping, and a park on something the fleet is already landing clears
itself.** Where a workspace keeps one lock at its root (`package-lock.json`, `pnpm-lock.yaml`, `uv.lock`),
that lock was the host's: a slice that needed a dependency handed it back, the mender landed it, and the slice
waited. The lock is derived from the manifests, so it is the slice's now, written in the same change as its
own service's manifest line. Where two slices' locks conflict in the harbourmaster's rebase, trunk's is taken
and the lock is written again from the merged manifests by its own tool; the gate runs on the result. And a
slice that parks on a need it has already handed to the fleet, with no check of its own, takes that hand-back's
check: the park clears when trunk has it, without a person saying what trunk already says.

**Catch-up:** `slipwai migrate` carries `scripts/agents/lockfiles.py`, `harbourmaster.py`,
`scripts/check-slice-scope.py` and the re-rendered `commands/sail.md`. Nothing to change in a project; a
workspace whose lock is not one of the three named still hands a dependency back as before.

**A stage that ends a moment before its captain ends it no longer parks its slice.** On macOS a signal to a
process group whose only member has exited and not yet been collected is refused, and the captain took the
refusal for a fault: the slice parked on "the captain met PermissionError: Operation not permitted". The
refusal is read as what it means, that the stage is gone.

**Catch-up:** run `slipwai migrate` to carry the corrected captain into a project; nothing else to do.

**An adopted repository's stages go to the agent the board runs on, and say so when they cannot.** `./init`'s
"Hand it to" offered whatever the tree or the environment read first, and every stage after it runs through
the harness picked there — so a board running on Claude could hand the build floor to Cursor, whose handshake
it had never signed in to, and the step stopped on "Authentication required". The menu now offers the agent
the board runs on first, after anything Spec Kit already recorded. Where an agent's handshake is refused for
want of a sign-in, the step says which agent, where to sign in, and — where the project was set up for another
agent than the board's — the `./init --integration` that switches it.

**Grounding says when nothing was chosen.** Record the answer pressed with no answer selected now says so on
the page, before anything is sent, instead of "pick one of the answers on offer".

**Catch-up:** nothing for a new adoption. A project already set up for an agent the board is not signed in to:
`./<delivery>/init --integration <the board's agent>`, or Sign in under it in Settings.

**Adopting a repository whose `.gitignore` matches a delivery path no longer stops half-done.** An older
`.gitignore` with a bare `bin`, `build` or `scripts` rule — the Python template has `bin` — matched a file
the adoption writes, such as the codegraph launcher under `scripts/extensions/codegraph/bin/`, and `git add`
refuses an ignored path it is named. The adoption wrote everything, staged it, and failed before its commit
with a traceback, so `init` never ran. Slipwai now force-adds the files it writes itself, so they are
committed whatever the repository's ignores say; grounding, the strategy decision and the migration
manifest stage their files the same way.

**Catch-up:** nothing for a repository that adopted cleanly. One that stopped at this error: reset it to
the commit before the adoption (`git reset --hard HEAD && git clean -fd` with nothing else uncommitted) and
adopt again.

**Two captains starting at once no longer lose a slice's live session to npm.** An agent launched through
the package runner (`npx`) is fetched into a cache the launches share. Two captains launching the same agent
in the same second met there — `ENOTEMPTY: directory not empty, rename …` — and one slice fell back to print
mode for its whole run: no messages, no interrupt, no pause. Such launches now take turns on a machine until
each has shaken hands, and one that falls over because the runner itself exited is tried once more.

**Catch-up:** run `slipwai migrate` to carry the corrected launch into a project; nothing else to do.

**An agent the board fetched can be signed in to from the board.** On a machine with nothing but the board
and the tools it installed, the first conversation ended with "the agent refused session/prompt:
Authentication required" and there was nowhere to sign in: Claude Code's only sign-in is a command run in a
terminal, the board never told the agent it could run one, so the agent offered none, and the `claude` the
agent carries is not a command on the machine. The board now says so at the handshake. *Settings* shows a
**Sign in** button per way the agent offers; pressing one opens a window running the agent's own sign-in,
which opens the browser, and the page waits and says how it ended. On Linux the page gives the line to run,
now the whole command the agent named rather than `npx` with the arguments. A conversation refused for want
of a sign-in says where to sign in instead of the bare refusal.

The sign-in follows what each agent offers, checked at the handshake of twenty-one of the registry's agents.
A sign-in that names a command is run as one whatever type the agent gave it: Copilot, Auggie, Kilo and Kimi
give none, and were asked to sign in over the protocol, which did nothing. The command is the one that
works for that agent: the one it named where that says more than its arguments (`opencode auth login`, not
`opencode --login`), the launch with the arguments where the named one is no command at all (Qoder's
`node login`, pi's `pi-acp`), and never another agent's (Kilo names `opencode`). An agent that opens no
session until somebody signs in — thirteen of them — is made ready and offered its sign-ins, where it used
to be recorded as one that could not be made ready and passed over by *Auto*; what it said is kept, since
Droid's carries the code to enter. An agent that gives no name of its own is called by the registry's.

**Catch-up:** none. On a machine made ready by an older build, press *Make ready again* in *Settings* once:
the ways to sign in are what the agent said at that handshake.

**On Windows a conversation no longer stops at the first `❌` the agent reads.** The board read an agent's
stream in the platform's own encoding, which on Windows is cp1252, and five bytes of UTF-8 mean nothing in
it. The first file the agent read that held one — a `❌`, a `”` — ended the board's reader mid-turn: the
page showed the session stopped while the agent worked on unseen, and the next thing said was answered
*The session ended with status 1 and said nothing*. The stream is now read as UTF-8 everywhere — the
sketch, the console, and a session over the protocol. Nothing changes on macOS or Linux.

**Catch-up:** nothing; the board is served from the installed command.

**Answer works: a question or a park is answered from a box in its own row.** *Answer* opened the row's Details, whose question was folded again inside, so a person pressed it and saw nothing happen. The box and its Send now sit in the row, aimed at the slice that asked and carrying what it answers; a chart question keeps *Keep the recommendation* beside it.

**Catch-up:** nothing beyond upgrading slipwai.

**An answered card says what was chosen.** A permission or a question answered on the board dimmed its
card and said nothing, which read as a card still waiting. The card now carries the answer — *You: Allow*,
or the words typed — and on a stage card it folds to one quiet line.

**Catch-up:** nothing; the board is served from the installed command.

**The app wears the slipwai mark, not PyInstaller's Python icon.** The Mac app in the disk image and the
Windows app now carry the tug on a tile, made from `assets/brand/slipwai-app-icon.svg` into the
`slipwai.icns` and `slipwai.ico` beside it by `scripts/build-icons.py`, and the executable smoke fails a
build whose app does not carry them. The command keeps no icon, as before.

**Catch-up:** nothing; the app's look, and nothing a project carries.

**The architecture page states a service's purpose once.** Under *Bounded contexts*, `docs/architecture.md`
used to print a service's whole purpose under every context it holds. A service with seven contexts printed
the same paragraph seven times, and that is what conflicted when such a project was migrated. A context now
names only the service it lives in. The purpose stays on the services line at the top of the page, and
beside the context when a service holds just one.

**Catch-up:** `slipwai migrate` rewrites the page. A project that kept its own version during an earlier
conflict gets the *Bounded contexts* list on its next migration.

**A slice in flight takes a migration before its next session.** A slice's worktree met trunk only when the
slice merged, so one already running when `slipwai migrate` landed kept the scripts and the ladder it was cut
with for the rest of its life: after lean-coffee-club's migration on 2026-11-18, the one slice cut afterwards
had the new rules and the four in flight did not, until trunk was merged into each by hand. Now the captain,
before it starts a session in a worktree, merges trunk into it where trunk's `generator` in `project.json`
has moved on from the worktree's, and projects the agent files again. Only a migration is taken, never a
sibling's work. A merge that conflicts is abandoned and said in the captain's output, and the slice runs on
what it has until it merges.

**Catch-up:** `slipwai migrate` carries `scripts/agents/moorings.py` and `captain.py`. Push the migration and
start the fleet again (`make cruise-stop`, `make cruise`): a running captain keeps the code it started with.

**The app's own board finds the tools it installed too.** The fix that put the board's tools on its own path
was made where the command and the login service start a board, and not where the app opened by a
double-click does — which is the board a person on Windows has. *Generate* there still made the project and
answered `[WinError 2] The system cannot find the file specified`. It is now done at the one place every
board is started from.

**Catch-up:** none.

**The board finds the tools it installed when it runs one itself.** On a machine whose only Git was the one
the board installed, *Generate* made the project and then answered `[WinError 2] The system cannot find the
file specified`, and `./init` never started. The tools the board installs are put on the path of the
children it starts, but the board also runs `git` itself, by name — is there a remote, what is committed —
and a bare name is looked for on the board's own path, where its tools were not. They are now on the end of
it from the moment the board starts, and from the moment one is installed, so nothing of the machine's own
is passed over.

**Catch-up:** none.

**A further feature can be handed over on the board.** A project with its first specification now always has
the **Next features** tab on its Voyage window, with ideas waiting or without, and on it **Hand over a
further feature**: say what it is, or attach its document (Markdown or plain text, up to 256 KB), and the
agent the Settings tab names reads it, asks what it needs to, and says when it is one clear idea. **Capture
this idea** then writes `docs/intake/<slug>/` exactly as `/sail` would, and the idea waits for **Continue the
next feature** as before: capturing does not confirm. The conversation runs over the Agent Client Protocol,
reads the project and cannot change it, and is picked up again when the window is reopened. Before this the
first step of a second feature was a terminal, and the button that said so was not drawn until an idea
existed.

**Catch-up:** `slipwai migrate` brings `docs/intake/README.md` and the docs index their new wording; the
board itself needs nothing, since the tab is the app's and not the project's.

**The board installs the coding agent's own command where the machine has none.** On a machine with nothing
but the board and the tools it installed, `./init --integration claude` ended *claude not found*: Spec Kit
looks for the harness's command before it installs an integration, and the agent the board fetches over
`npx` is an adapter in npm's cache that puts no command on any path. The project was left without Spec
Kit's commands and the draft went on without them. The registry now names, for fifteen harnesses, the npm
package that installs the command and the command's name. Where the machine has no such command and has
`npm`, the board installs it under `~/.slipwai/tools/` as the step before `./init`, and every child the
board starts finds it. A machine that has the command is left exactly as it is, and a person's own
terminal is not touched.

An agent the board installed from its archive that is the harness's own command — opencode, Goose, Kimi,
Kiro — is put on that same path, when it is installed and before `./init` for one installed earlier. The
board kept it under `~/.slipwai/agents/`, launched it by its whole path, and put it on no path, so on a
machine whose only opencode was the board's, `./init` could not find it.

**Catch-up:** none.

**The Voyage window keeps itself current from one poll, and says what waits on you in one place.** The page
asks `/live.json` every few seconds and swaps only the bands that changed — Needs a look, the work, what the
streams asked, the feedback points, What to expect, the Fleet tab and the Decisions count — never closing a
card a person has open or a box they are typing in. Behind it the board reads a project once and keeps the
read for about two seconds for every poll and window, drops it on any action a person takes, asks the
project's clearance script once a read rather than twice, and asks the login shell once for the board's
life: one poll cycle went from about two seconds of server time to about a quarter of one, and to a few
milliseconds while the read is kept. `/now.json` and `/work.json` are gone.

*Waiting on you* is one list in two groups — holding work up (a slice parked on you, a stage's card, the
button the run waits on, a log nobody can read) and when you have time (a capability ready to see, a
feedback proposal to confirm) — read by the strip, which opens on both groups, the Work tab's count and the
Waiting on you column alike. A note nobody has read and a slice paused until a set time are not counted. The
Now strip is *Needs a look*: only a slice stuck on a task, going in circles or gone quiet, a refused merge,
and a red trunk, each linked to where to look, and one line when nothing is wrong. The work has a Cards /
Compact switch, remembered per browser. The Fleet tab is the machinery: sessions in use and who takes the
next, today's tokens against the budget, trunk, a row per process, the settings and Stop; what the streams
asked of you moved under the work.

**Catch-up:** nothing; the board is the app's, and an existing project's next Voyage window has it.

**The board's chrome, polished.** Buttons share one radius, and only a status chip is a pill. The ready
hand-over button no longer glows; the strip and its colour say it. Titles carry their weight in size, not
boldness. Each question on the start form keeps its help text to the width of its field. The Board's
*Start something* card lists all three doors. The question box on the Voyage pushes the page up when it
opens, so nothing sits under it. Found by an audit against the unslop signs, by Damir Sokolovsky.

**Catch-up:** nothing; the board is served from the installed command.

**The draft follows `./init` when the brief carried the document.** The board queued the draft only
where a document was given in the PRD field; a brief with its own requirements document generated, ran
`./init`, and stopped there, which the first live run through the first page showed. The board now reads
whether `generate` wrote `docs/prd.md`, whichever door it came in by, and drafts after `./init` when it did.

**Catch-up:** a project generated from a brief that stopped after `./init`: `make draft`.

**Hand-over from a brief is a confirmation, not a questionnaire.** A person who has just finished a brief
on the first page has answered everything in plain words, and the start page met them with its seventeen
questions. Now it reads the brief and says, in a few lines, what it will make: the project named for the
sketch, a browser app where the brief drew surfaces, who signs in from *Who runs it*, the service's purpose
from the brief's first paragraph, the agent from the Settings tab, and for the builder's own choices the
smallest start — one service on this machine, a real store in one file, nothing to install. One button
makes it; *Change something* opens the whole form, prefilled. The start page reached from its own tab is
unchanged.

**Catch-up:** nothing; the board is served from the installed command.

**The brief can be read as a document.** The first page writes `prd.md`, `people.md` and `domain.md` as it
goes, and showed them only as counts and open lines. Under the brief's check there are now links to read
each as a document — headings, lists, bold and code rendered, the way a drafted specification is read on
the voyage — with the way back to the brief; the hand-over's confirm page carries the same link. Nothing
is followed or run, and only a sketch's own folder is read.

**Catch-up:** nothing; the board is served from the installed command.

**The start page gives a brief's shape only to a target the keel deploys.** A brief's *Who runs it* lines
were passed as `--shape` whatever the target, and `generate` refused a shape for a project that goes nowhere,
so a hand-over to a local-only project stopped at the first press. The shape now rides along only where the
target is a managed one.

**Catch-up:** nothing.

**The brief says who runs it, and the first build is sized from that.** Two lines under `## Who runs it`
in the requirements document — who uses it, staff or customers, and what an afternoon without it is, an
annoyance or an emergency — in the person's words and none of ours. The first page works them out from
what was said and drawn and writes them `(proposed)`, which the check shows amber; where it cannot tell it
asks the two questions in plain words, one at a time. A staff tool whose outage is an annoyance starts as
a skiff, one environment on the smallest compute; anything else as a liner. The start page passes
`--shape` from the lines; a brief without them starts small, as before. `slipwai brief check` gains the
line *runs for*.

**Catch-up:** nothing; a brief folder made before this has no such lines and starts small as it did.

**The captain agent, the board's cards and the captain's own reads work on Windows.** The captain-agent stream
had only run on macOS and Linux. On Windows it failed in several places:

- **The captain's agent never started** (`[WinError 2]`). Its command was split as POSIX splits it, which
  drops a Windows path's backslashes. It is now split as a slice's agent command already was.
- **The board's slice and captain cards crashed.** They formatted dates with `%-d`, which Windows refuses.
- **The captain was refused its own events.** The check for what lies under its run folder appended a
  `/`, and a Windows path has none.
- **A process probe killed what it asked about.** `drive.alive` used `os.kill(pid, 0)`, which Windows
  treats as a Ctrl-C. It now asks the process handle, as `fleet.alive` already did.
- **Ending an agent left what it started running.** A tree is now ended with `taskkill /T`.
- **A print-mode harness installed by npm would not start.** It is a `.cmd` shim, which a bare name does not
  find. It is now looked up on PATH first, on Windows only.
- **The pruner's `git check-ignore` read `target\r`.** Its input and output are now NUL-separated.

macOS and Linux run exactly as before.

**Catch-up:** `slipwai migrate` carries the changed `scripts/agents/` files, `scripts/check-dispatch.py` and
`scripts/backing-services.py`.

**A captain agent's orders, asks and pauses do what they say.** Fixes from a review of the whole captain-agent
build, each proved through the real captain program with a stand-in captain:
- **An order whose words hold ordinary punctuation is no longer refused.** The captain session's policy read
  the whole command for `;`, `$`, a backtick and the like, so a `--why` quoting a failure or a price was
  refused and the event went to the rule. It now reads the command as a shell would: anything inside single
  quotes is words, and what a shell would run as more than the one order is refused, with the rule that
  refused it in the `noted` line. The captain's brief and prompt say to single-quote every prose value.
- **A captain's `ask` reaches a person.** It is listed under *Waiting on you*, holding work up, in every run —
  no skipper answers a captain — drawn once in the captain's window with its options and a box, and the
  answer is put to the captain naming the ask it answers.
- **A captain's pause holds from the moment it is given**, as a person's does, so a slice whose turn a bound
  ended is not run again until it is resumed; a person's hold still outranks it.
- **Words a captain acted on are read.** The `told` a person's words to the stream became gets a `read`
  receipt, tied to it by its inbox id, so it no longer parks the stream as unanswered an hour later.
- **A captain may allow a slice a read inside the project from a berth of its own**, as the rule always said;
  measured against the berth, it could allow none.
- **What a captain reads, and lets be read, is decided on the real path.** A link is what it leads to, case
  is no disguise, and the conversation key, environment and key files, `.slipwai/` and `.git/` are read by
  nobody through a captain; a slice may be allowed one plain file of the project, and the captain's own
  session reads only the project. Its policy judges any request carrying a command as a command, decides on
  everything the session already said of a tool call, refuses an order command with its own environment,
  folder or extra words, and names the keys of any request shape it did not expect in the `noted` line.
- **Only words answer words.** A person's message to the stream is read when the captain says something,
  asks, or routes it on — not because it paused a slice on the same event.
- **A slice a captain paused before it started is listed and said**, with who holds it and why.
- **Smaller.** A stuck slice's park carries the needs the captain named. A `start` or a stuck slice's `park`
  says on its result whether it was carried out, and *What it decided today* says so. `SLIPWAI_CAPTAIN` in
  the environment changing what `harbour.json` would give is said once, on the stream's output and beside its
  events for the board — never in the deck log. `orders.py` writes an unsigned order only in the
  evals' own project. *Interrupt now* on a captain's queued message keeps it the captain's. A project's first
  decision appears on an open board. The console's model is told it answers questions and is no part of
  the fleet. A pause or stop in the deck's own words says whose it was. An answer from a parked slice's card
  is the answer on its park's row. A question no slice owns is answered to its stream's captain. A long
  *Tell every captain* is kept whole, and turns said in one second draw in the order they were said.

**Catch-up:** run `slipwai migrate`, which carries the new scripts and brief; a project migrated by this build must be
opened with this build, since another build with the same version string may not know its deck kinds.

**A captain's output reads as lines, not JSON.** A captain whose sessions run in print mode has their event
stream in its output file, so the *Captain output* pane of its window was a wall of JSON events: two
megabytes of it for one slice. Each event is now said the way a stage's card says it — what the session
wrote, ran and said — and the harness's own plumbing is left out. The captain's own lines are as they were.

**Catch-up:** nothing; the board reads the captain's output file as it is, and is served from the installed command.

**The app verifies HTTPS on a new Windows.** On a Windows nobody had browsed on yet, every fetch the board
made failed with `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`: the language index
could not be read, Node could not be installed, and with no Node the settings page said *nothing this
machine can launch yet*. Windows fetches most of its certificate roots only when a Windows program first
needs one, and Python does not ask. The app and the executable now carry Mozilla's roots (the `certifi`
package, pinned in the build) and trust them beside the machine's own, so a root an organisation installed
for its proxy still counts. A keel installed with pip is unchanged and has no new dependency.

**Catch-up:** nothing; install the new build.

**Every change now says what it asks of a project that already exists.** A migration's catch-up page reads
each change's **Catch-up:** line. Six changes in the 2.1 entry had none, so the page said "its author wrote
no catch-up paragraph", which leaves the reader guessing what it costs. `make check-release` now refuses a
change note without the line. A change that costs nothing says so with `**Catch-up:** nothing; <why>`.

**Catch-up:** nothing; a rule for the keel's own changelog.

**A crossing from version 1 moves that version's run files instead of leaving them to be committed.**
Version 1 ignored what its cruise wrote a name at a time — `.specify/cruise-run.log`,
`.specify/cruise-stream.jsonl`, `.specify/cruise-watch.cursor`, `specs/cruise-checkpoint.md` and five more —
and 2.1's `.gitignore` has one line, for `.slipwai/run/`. The files stayed where they were, no longer
ignored, and a `git add -A` while resolving the crossing's merge committed them: fifty-five thousand lines
of run log in one project. The crossing now moves each one git does not track to `.slipwai/run/v1/`, before
anybody is asked to resolve anything, and the catch-up page names what went where. Nothing is written over:
a file already at the new place is left and named. Until they have moved they never make a tree dirty and
are never staged with the projections.

**Catch-up:** `slipwai migrate` moves any that a project which has already crossed still has. Where a
crossing committed them, take them out yourself: `git rm --cached .specify/cruise-run.log
.specify/cruise-stream.jsonl .specify/cruise-watch.cursor specs/cruise-checkpoint.md`, commit, then migrate.

**The decision log a person can read.** A decision entry was written by agents for agents — a question citing
requirement and decision numbers, options a paragraph each, a decision reading `(a).` — and a product owner
could not tell from it what had been decided.
- **One plain sentence.** The entry gains `**In short:**`: one sentence a product owner reads without the
  specification open, saying what the product now does, with no requirement, decision or event ids and no file
  names. Whoever decides writes it at the time; `/cruise` and the skipper's brief say so, and the shape the owner
  brief shows has it. `make check-decisions` asks it of every entry written since the rule, and refuses one that
  leans on a requirement, decision or example id as the records write them, a backticked name or a path.
- **Only new entries are held.** `slipwai migrate` writes `.specify/decisions-in-short.json` once, into a project
  that already has decisions (on trunk or in any berth), with the instant it brought the rule in and the slices
  already in flight then. The gate holds only entries whose `When` is at or after it from other slices, so the
  entries a project already has pass as they did; a `When` it cannot read is reported as that. A project made
  under the rule never gets the file, and every entry it writes is held.
- **A card per decision.** The board leads each decision with its sentence — with its question, for an entry
  written before the rule — then the options with the chosen one marked and the recommended one named, who
  decided, how sure, what would change it, and its status; the entry as written is behind "Why, in full".
- **The Decisions tab opens on what nobody has read**, least sure first, then the rest, each grouped by
  capability and then slice, with filters for stream, slice, who decided and status kept in the address. The
  count on the tab is the unread, which is what the decision ceiling counts; "awaiting your confirmation" is a
  status and a filter. The tab is a band of the page's one poll: a decision landing appears without a reload,
  and a card a person has open stays open.
- **Confirm** keeps a record beside the logs (`decisions-confirmed.json`) and writes the read receipt; it edits
  and commits nothing in the project. **Change this** opens the Feedback box with the decision quoted and its
  slice as the context — from a slice's window, the Voyage window's box, with the context in the address.
- **Each slice's window** has a Decisions tab beside "Where it is" and "Example map".
- A person's own answer written straight into the record (`Decided by: human`) is shown as theirs; only a
  deck line's answer was before.

**Catch-up:** run `slipwai migrate` and commit what it writes; it records `.specify/decisions-in-short.json`
once, so your existing decisions keep passing `make check-decisions` and every decision written after it says
what was decided in one sentence. A slice already in flight on its branch picks up the new command pages when
it next takes trunk.

**The Decisions tab counts and leads with what is worth a person's eye.** manda's tab said *319 to review* over 518 essays drawn open, 218,000 pixels with a thousand buttons. The count is now the unread decisions taken with medium or low confidence; they come first, each as one line with Confirm, Change this and Mark read, the options and the whole entry under one fold. The unread high-confidence calls are folded beneath with **Mark all read** in one press, and what is read is folded under that.

**Catch-up:** nothing beyond upgrading slipwai.

**A window whose project was deleted goes back to the harbour.** It answered every request with
`[Errno 2] No such file or directory` until the board was restarted.

**Catch-up:** nothing; the board is served from the installed command.

**Nobody is asked to accept a demo by default: the hand's verdict is the acceptance, and the film is an
opportunity to say what it showed.** `.specify/cruise.json` has a new setting, `demos`: `hand`, the
default, or `person`. Under `hand` the hand's `accepted` at a capability's walk accepts the capability —
`python3 scripts/agents/deck_line.py accepted --capability <name> --by sail-demo-hand` writes the line —
its slices read as done, nothing is listed as waiting on a person for it and nothing parks. The film on the
Voyage tab offers **Say what it showed**, which opens the Feedback box with the capability on it, and no
Accept or Not yet. Under `person` the board is as it was: `deck_line.py demo-due` makes a capability due,
the film says *Ready for you*, and the Feedback card offers Accept and Not yet; an `accepted` line the hand
wrote is the last reading before a person's and closes nothing. A verdict of `behaviour` or
`implementation` re-enters the ladder or becomes a task under either, as before.

Before this, nothing wrote `demo-due` or `accepted` at all — `deck_line.py` wrote only `mark-set` and
`demo` — so a capability the hand had accepted was never accepted anywhere: `capabilities.py` listed it as
owed a demo for good, and the Voyage tab's last stage said no capability had been demoed. Both lines now
have a door, and both are refused unless the capability is whole and its gates record says `Cleared:`.
`deck_line.py` writes only the hand's acceptance (and `demo-due` only under `person`); a person's is written
by the board when they press Accept, so no session can accept as a person. Under `hand`,
`capabilities.py --due` says nothing is owed a person and lists what still owes the hand's line. The setting
is on the board's **Settings**, **Who answers** tab, as *A capability's demo*, beside the other stops, and
`/cruise-settings demos=person` sets it in the agent. The demo stop is the one place that says how an
acceptance is written; the hand protocol, the cruise page, the stops table, the hand's brief, the captain's
line table and the board guide point to it.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/` and command pages. A project with no
`demos` in its `.specify/cruise.json` reads as `hand`; set `demos=person` with `/cruise-settings` to keep a
person accepting each capability. Nothing to run per capability: under `hand`, a whole, cleared capability
whose `demo-log.md` ends on the hand's `accepted`, or whose every slice has a register row naming
`accepted-by: sail-demo-hand`, reads as accepted where no `accepted` line exists.

**Each dev build of main now has its own version number.** Every build published from main used to say
`2.1.0.dev0`, though each was different code. Each now carries the number of commits since the last release,
for example `2.1.0.dev52`. Every new build sorts above the last and below the release itself. This lets
catch-up tell which builds a migration crossed, and lets the app tell when a project was written by a newer
dev build than the app.

**Catch-up:** nothing; install the next dev build.

**slipwai as an app.** The release carries `Slipwai.app` in a disk image for macOS; the Windows app is built
and held back until a generated project's gate passes on Windows. Both are unsigned for now. Opened, the app moves itself to Applications if you agree, keeps the board running each time
you log in, and opens it. A new *This machine* card on Settings shows what the board's routes need here
(Git, Make, Python, Node, and each language's tools), and installs Git, Python or Node only where the
machine has none or only one too old; a good copy is always used as it is. The PRD and codebase pages say at the top when something is missing. On a Mac, Settings
can also add the app's `slipwai` to terminals you open, as one marked line in your shell's profile,
and take it out again. The Board tab
says when a newer slipwai is out. The command line is unchanged.

**Fixed:** every standalone executable had shipped without the keel modules that only a language imports,
so it could not load a language.

**Catch-up:** nothing.

**A draft that drafted nothing says so, and can be run again.** One agent read AGENTS.md's first step —
check the harness, `make agents`, start a new session — as an order to stop, ended its turn cleanly with no
specification, and the stage said the specification was there to read. Every stage is now told that the
board started it after `./init` projected everything and that it does the work here; the guidance says the
same of a dispatched session. The draft stage checks that `specs/<feature>/spec.md` exists before calling
itself done. A project with a document and no specification is drafted the moment the board sees it,
once — nobody holds a draft off — and a draft that drafts nothing leaves *Draft the specification* on the
Voyage, which the wait strip names.

**Catch-up:** nothing; the board is served from the installed command.

**The button reads Draw the storyboard.** It draws the surfaces and storyboards them, and the storyboard is
what a person opens and gives a verdict on, so the button is named for what they get. The wait strip says
the same.

**Catch-up:** nothing; the board is served from the installed command.

**A slice's session is held open, and what is said to a slice reaches it.** Over the Agent Client Protocol a
slice's session was one prompt: the agent started, read the slice cold, ran the ladder and was closed, and a
retry started another one that read it cold again. What a person said to a slice was a line in its stream's
deck log that nothing delivered.
- **One session, many prompts.** The slice's driver stays up between turns: the captain's retry is the next
  prompt into the same session, and a turn ending is not the driver ending. A driver that is up and idle is
  not a stalled session and is not watched for silence.
- **Saved and loaded.** When the driver closes — the slice merges, parks, is paused or stopped — the session's
  id is kept beside its conversation, and the next driver loads it where the agent can, a fresh session
  otherwise. A slice whose newest stage is a review, an attack or the hand's walk starts fresh: those read
  the slice with no memory of building it.
- **The conversation files.** `.slipwai/run/talk/<stream>/<slice>/`: an `inbox/` a message is dropped into
  whole, a `thread.jsonl` the driver alone writes, and receipts folded from the two — queued, delivered,
  answered with the reply, not delivered with why, delivered and not addressed, withdrawn. `slipwai.talk`
  reads them for the board and writes a person's message (`send`); the pages move onto it next.
- **Send or interrupt.** A message waits for the turn under way and is the next prompt; an interrupt cancels
  the turn first. A turn cancelled for a message costs the slice no attempt. A message to a slice nobody is
  driving waits for its next run; one a person sends a slice parked on a question is the answer to the park,
  as a `told` from the board was.
- **Pause, resume, stop, one slice.** Pause lets the turn finish, keeps the session and gives the slot back;
  stop ends it now and puts the slice back in the queue with a `stopped` line naming who and why, its branch
  and berth as they were.
- **What the agent does is on the board**: its tool calls as they finish, its plan, and its last sentence,
  in the slice's activity log; what it asked mid-turn and the answer, on its thread.
- **Held for the merge.** From a slice's merge request to its answer nothing is delivered to it, and the
  receipt says so: a refusal takes the message back to the berth with the slice, and the slice's own gate is
  read again before the merge is asked for where a message's turn committed; a merge that lands answers it
  not delivered. A message's turn is bounded by the stage's time from its delivery; the captain's own turn
  still only by the deck lines and commits it writes, so an agent busy on tools and writing neither is ended.
- **Every message is signed, for its slice.** The board and the fleet sign what they send; a file that is not
  signed for the slice it sits in, or that was handled already, is refused with a receipt saying so, and a
  delivered message is fenced off from the rest of the prompt. A stop by a person holds the slice, across
  restarts, until a person resumes it; nobody else's resume lifts it. A message to a paused, stopped or
  merged slice says why it waits, or that it never will.
- **The protocol is the default for a new project.** `sessions` in `.specify/cruise.json` gains `auto`, which
  a newly generated project is written with: over the protocol where the registry marks the harness's launch
  proven and this machine can make it, print mode elsewhere, said in one line when it falls back. An agent
  that cannot be started at all puts that slice in print mode, said, at no attempt's cost. `print` and
  `protocol` mean what they did, and a file that says nothing is print mode, as before. In print mode a
  slice's messages are handed to it in the prompt of its next run, with no interrupt.
- **Known limit: a person's stop and pause stay on this machine.** They are on the slice's thread, which is
  in the run folder and does not travel, and a stream taken over by another machine does not see them.
  Written into the deck log they would travel, but the resume that lifts them is dropped in an inbox here
  and would not, so the hold would land somewhere nobody could lift it; that waits for the inbox to travel.

**Catch-up:** run `slipwai migrate`, which brings the new driver, `talk.py`, the captain and `auto`. Migrating
switches no project: a project's sessions stay in print mode, whether its `cruise.json` says `print` or says
nothing. To take the protocol where the harness's launch is proven — today two harnesses in the registry
are — and print mode for every other, choose it on the board's settings card under *A captain's session*,
or run `python3 scripts/agents/cruise.py --set sessions=auto`.

**The captain agent's four decisions can be evaluated against recorded moments, and the score is advice.**
`make evals` puts each case under `evals/captain/cases/` to the captain through the project's own harness,
several times, and reports for each decision how often the agent gave an order a person would accept, gave a
plainly wrong order, gave an order nobody foresaw, or gave nothing within its bound. It also reports how often
the agent agreed with itself and what each run cost, beside what always giving the same order or saying
nothing would score. It scores the order, never the wording, and an accepted order with another order beside
it is not right. `make evals-rescore` judges a saved run again after labels change, and calls no agent. Of the
41 cases, 30 were cut from two recorded fleets and 11 are synthetic, made up for moments the fleets never
had. Each one is unsigned until a person confirms it. Nothing gates on the score (`docs/captain-evals.md`).

**Catch-up:** nothing; the evals are the keel repository's own, and a project carries none of them.

**A slice's window has its example map.** The examples a slice is built and demoed against were a file on
its branch that nobody on the board was shown. A slice's window now has two tabs, *Where it is* (what it
showed before) and *Example map*, drawn from the slice's own `examples.md`: the story across the top, a
column a rule with its examples under it, and the questions last. An example is a button that opens in place
on its Given, When and Then, and says *Proven by a test* once `tasks.md`'s `## Examples proven` names it
beside a test. A question is red while open and faded once its line says what answered it. A line under the
story counts it all: `11 rules · 16 examples · 4 questions, 1 open · 14 of 16 proven`.
- **Read from where the slice is.** Its `slice/<id>` branch while it is in flight, trunk's working tree once
  that branch is merged, and read again only when the branch or the files move.
- **The tab is in the address**, so a reload keeps it, and the window's poll swaps the map only when the
  file changed, with the examples a person opened opened again and the row of rules where they scrolled it.
- **A done slice has a window too**, linked from its card at its map. A card in flight says the counts under
  its Examples step: `11 rules · 16 examples · 1 question open`.
- **A file that strays from the shape is a partial map**, never an error: a rule with no example yet still
  shows, a scenario written as a list keeps its words, and a slice with no file says it has no map yet.

- **Cheap on the board's poll.** A card in flight reads its map with the branch head the card already
  resolved, and a done slice from trunk, so the map adds no git process to a poll; only an open window asks
  git, once a poll.
- **Known limit:** in flight the map is read off the slice's branch, so a map its session has written in the
  berth and not yet committed shows once it is committed.

**Catch-up:** nothing to run: the window and the card are the board's, and read the files a slice already
writes.

**`slipwai upgrade` lists each installed extension against what is published, and a migration names an
elected extension whose copy in the project is not the installed package.** Nothing said either. `upgrade
--check` reported the keel and each language, and listed every extension as a language it could not upgrade;
`slipwai extension` had no verb that compared. One project ran `ux-gates` 1.0.0 for a day after 1.0.1 had
fixed the path its CI job calls. `upgrade` now ends with an `extensions:` section — `ux-gates 1.0.0 → 1.0.1
available: slipwai extension install ux-gates`, or `(newest published)` — and its `languages:` section holds
languages only. It moves no extension itself. A project's `scripts/extensions/<key>/` is brought forward by
`slipwai migrate`, which merges what the installed package changed; the catch-up page now has a section
naming each elected extension whose copy still differs afterwards, with both versions, the files, and the
`diff -r` that shows how — and one elected here that is not installed on this machine. No file of a
project's is rewritten to make the two agree: a difference is a change somebody made there, and theirs to
keep or drop.

**Catch-up:** `slipwai upgrade --check`, then `slipwai extension install <key>` for each extension it shows
behind, then `slipwai migrate` in each project that elected it.

**Feedback's New scope opens the hand-over conversation.** Confirming a feedback item as **New scope** on the
board used to write its words straight under `docs/intake/`, with nobody asking whether they were one feature
and no way to send a document along. It now opens **Hand over a further feature** on the **Next features**
tab with the item's words as your first: the same conversation with the project's agent, over the Agent
Client Protocol, with the same limits, and a document attached as to any other turn. The item stays a
proposal until **Capture this idea**, and is then recorded as having become that idea, as before
(`became: docs/intake/<slug>`). One hand-over is open at a time, so a second item waits for the first.

**Catch-up:** nothing; the door is the board's, and an item already confirmed as new scope keeps the idea it
became.

**The first merge gives a new remote its trunk.** The harbourmaster pushed a merge only where the remote
already had trunk, so a project given a remote on the board — an empty repository on the forge — merged on
this machine indefinitely: nothing reached the repository and its CI never ran, without anybody being told.
The first merge now pushes trunk there and moves the local branch with it, and every merge after pushes as
before. Where the forge cannot be asked although there is a remote, the refusal says to create the
repository or sign `gh` in, rather than to add a remote that is already there.

**A brief naming a cloud whose package is not installed is still read as naming it.** The places a brief
can say were read off the installed targets alone, so on a machine without that target's package the line
read as not said and the build started on this machine with no word about why. The clouds the carried
quickstarts start on count too, and the hand-over says the target is what is missing. The first page asks
for "your own cloud account (which one?)" rather than offering two by name.

**Catch-up:** a project whose remote never got trunk: its next merge pushes it, or `git push -u origin main`
now.

**The first page reads the way people read it: a name, then what it is, then a document if they have
one.** The big box under the name was for a finished document, and a description typed there landed as the
sketch's `prd.md` and then waited for the person to say something more, so it read as ignored. The box is
now the first thing the person says, and the conversation begins from it as soon as the page opens; a
document they already have goes in through the file button, lands as `prd.md`, and the session reads it
first in the same way, or recognises one pasted into the box. The door also wears the board's clothes: a
labelled field, a button in the board's style with the chosen file's name beside it, and the sketches to
pick up again as chips under their own heading.

**Catch-up:** nothing; the board is served from the installed command.

**A park written before needs were records no longer stops its captain, and a log nobody can read is
waiting on you.** A park whose `needs` were sentences, as they were before each need became `{"what", "by"}`,
is read as needs only a person can tick; writing one is still refused. Before, the captain refused the
whole log at that line and exited at every relight, and the board drew the stream with nothing waiting —
recap's library sat like that for twelve days behind LB10's park. Now any deck log the board cannot fold is
listed under *Waiting on you* as *Repair a log*, naming the line that broke, and `slipwai fleet` lists it
the same way.

**Mark every one shown as read no longer fails on your own answers.** A decision you answered was drawn
unread on the Decisions tab — counted in its badge, shown under *Unread* and sent with *Mark every one shown
as read*, which then said `nothing to mark read`. It is drawn read, as the log already held it.

**A build with every slice merged says it is built, and says what it has not been shown.** The voyage held
the Slices stage at *stopped until you act* over notes and old questions once every slice had merged, the
Fleet headline called a stream with nothing left in it *stalled* because a person's read receipts came
after its last merge, and the Accepted stage read *every capability demoed* over a run with no `accepted`
line at all. Now Slices is done once every slice has merged (an open park still holds it), the headline
reads *Built: every stream has merged what it claimed*, and Accepted says no capability has been through
its gates or demoed yet, and that `/sail` is what takes each one there.

**A slice with a try-it story cannot merge until the story ran green, or says what keeps it dark.** The
captain's `seeded` check ran after the turn, and a turn that had merged was counted as done before the check
was reached, so recap merged five slices whose stories never seeded, two of which never could. The
harbourmaster now refuses that merge, as something the berth can fix: seed the story with
`try_it.py seed --slice <id>`, or, where it is dark until a shared need lands, hand the need back as what
keeps it dark — `fleet.py tell <fairway> <message> --slice <id> --dark --need '<what>'` — and ask again. Only
that hand-back counts: one about anything else, as recap's LB13 merged on, does not let a dark story through.
`fleet.py tell` also takes its message after the options now, as `sail.md` has always spelled it.

**Try it signs a declared person in by the name their realm stores.** In a realm with
`registrationEmailAsUsername`, a person declared as `ines` is stored under her email, so every story signed in
as `ines` was refused `invalid_grant`, and the next start looked her up by the short name, found nobody, and
stopped on a 409 creating her again. Try it now uses the email where the realm makes it the username, and the
card shows that name.

**Try it starts what a project's stories connect to.** A project lists the processes to run beside its apps
in `docker/try-it/alongside.json`, each a `name`, a `run` command and the `answers` address Try it waits on,
such as a stub of a server a story connects to. Try it starts them before the apps and stops them with the
apps. recap's six stories that connect an Audiobookshelf server answered `serverUnreachable` on every run
until its stub was listed there.

**Catch-up:** `slipwai migrate` brings the toolkit's reader to an existing project, so its captains read the
older parks; the board's part arrives with the upgrade itself.

**The board's controls work from the downloaded app.** The Fleet tab's answers and settings, the clearance
gate the agent asks for, and the adoption steps started a project's own script with the running program —
which, in the standalone app, is `slipwai` itself, so every press ended in its usage error. They now start
it with the project's `python3`, as the fleet and Try it already did (`python.exe` on Windows), and the
adoption steps that run `slipwai` start the app itself where it is one.

**Catch-up:** nothing; the board is served from the installed command.

**The glossary names the run folder.** `GLOSSARY.md` gave the deck and harbour logs' old places under
`.slipwai/logs/`. Since 2.1 they live under `.slipwai/run/logs/`.

**Catch-up:** nothing; the glossary is the keel's own.

**Agreeing to an extension's guard, or taking the agreement back, no longer leaves the gate red.** An
extension's block in `AGENTS.md` can say whether its guard is agreed to here, and
`python3 scripts/extensions/guards.py --elect <key>` and `--remove <key>` changed the agreement without
rewriting that block, so `make check-extensions` failed until somebody ran `make agents`. Answering *yes*
at the question `make agents` asks did the same. Both commands now bring what follows from the agreement up
to date before they return: the harness's row, the guidance of the extension named (its `project` hook is
fired for it alone), and the copy of that guidance a harness such as Gemini CLI reads. They print what
they brought up to date. A `project` hook that crashes or runs over its budget does not undo the agreement
or fail the command: it is named, and `make agents` runs it again.

**Catch-up:** `slipwai migrate` brings the scripts. If you agreed to a guard and `make check-extensions`
has been red since, run `make agents` once.

**Agreeing to one extension's guard no longer withdraws the others.** `guards.py --elect <key>` wrote the
registry from the keys it was given and nothing else, so a second agreement silently removed the first,
and `./init --extension <key>` on a project that already had an agreement did the same. `--elect` now adds
to what is agreed, and `./init` asks only about the extensions it was given. Taking an agreement back is
its own command: `python3 scripts/extensions/guards.py --remove <key>`.

**Catch-up:** `slipwai migrate` brings the script, and `.slipwai/guards.json` is read as it is. If you
agreed to more than one extension's guards and only the last one fires, run
`python3 scripts/extensions/guards.py --elect <key>` once for each of the others.

**The contract page says which harness holds which guard, and an extension is told at `init` and
`project`.** Only Claude Code runs a guard before a tool call; Cursor and Gemini CLI hold `before-stop` and
nothing else, because the harness registry records no pre-tool hook for either whose shape was read, and
slipwai does not write a hook file from a guess. That was true before and nothing said it, so an
extension's guidance could promise a refusal that never came. `docs/extensions.md` now carries the table,
a hook at `init` or `project` receives `SLIPWAI_GUARDS_HELD` (a JSON object: each installed harness and
the moments that hold there), and `python3 scripts/extensions/guard_harness.py --held` prints the same.

**Catch-up:** `slipwai migrate` brings the scripts; nothing else for a project. An extension author whose
guidance mentions a guard reads `SLIPWAI_GUARDS_HELD` and says the rule is advice on a harness that is not
listed for that guard.

**A guard that an extension gained on an upgrade is now said, with the command that agrees to it.** A guard
was only ever offered at `./init`, so a project that elected an extension before it had a guard was never
asked, and the guard never fired. `slipwai migrate` now prints a line for each elected extension with a
guard nobody has agreed to, and writes it on the catch-up page. `make agents` prints the same line every
run, and asks at a terminal. Neither agrees for you: with no terminal, `.slipwai/guards.json` is left
exactly as it was. A guard whose declaration changed since you agreed to it is said in the same way, and
the one you agreed to goes on firing until you agree again.

**Catch-up:** `slipwai migrate`, then read its last lines or run `make agents`. For each extension named,
`python3 scripts/extensions/guards.py --elect <key>` agrees; doing nothing leaves the guard off. An
extension author does nothing: declare the guard in `extension.json` and never write the registry.

**A `before-search` guard is handed the search, and not only the word searched for.** It used to receive
`SLIPWAI_QUERY` and nothing else, so it could not tell a search of `specs/` from a search of the source, a
`Glob` from a `Grep`, a shell command from a pattern, or one session from another. It now reads one JSON
object on its stdin: the tool, the pattern, the path, the glob and file type, the shell command, the
session's directory, and the session and sub-agent that made the call. A field the search did not name is
absent rather than empty. `docs/extensions.md` lists the fields, and a test holds that list to the code.
Every tool-call guard also receives the `SLIPWAI_TOOL` the contract already promised, and `SLIPWAI_POINT`.
A shell command too long to be passed as an argument used to reach no guard at all; it now reaches one.

**Catch-up:** `slipwai migrate` brings the scripts. A guard written against `SLIPWAI_QUERY` needs no
change: that variable carries what it carried, cut at 16,000 characters. An extension author who wants the
rest reads the event from stdin.

**A guard can be told when its extension's own tools are used.** A guard that must refuse *until this
session has asked the index* could not know that a session had asked: an ask over MCP is a tool call that
reached no guard. A guard can now declare `"sees": ["mcp__<server>__.*"]`, and slipwai runs it with
`SLIPWAI_POINT=tool-use` and a small JSON event on stdin when one of those tools is about to be used. The
guard is told which tool and whose call, never the call's arguments, and it cannot refuse there: the exit
code is discarded. `sees` is limited to one MCP server's tools per entry and 8 entries, so no extension can
put a guard in front of every tool call. On Claude Code the matcher for it is written into
`.claude/settings.json` from the guards a person agreed to.

**Catch-up:** `slipwai migrate` brings the scripts; nothing else for a project whose guards declare no
`sees`. An extension author adds `sees` to the guard in `extension.json`; a project that already agreed to
that guard is told it changed and agrees again with `python3 scripts/extensions/guards.py --elect <key>`.

**The hand-over says which existing surfaces an idea seems to touch.** The agent in **Hand over a further
feature** is now asked to name the screens or other surfaces the project already has that the idea seems to
change. What it names is saved with the idea as `docs/intake/<slug>/surfaces.json` and shown under the idea on
the **Next features** tab as *Seems to touch (a suggestion)*. It is a hint and says so in itself
(`"authoritative": false`): nobody checked it against the app, nothing acts on it yet, and the storyboard
stage is free to start from it and end somewhere else. An agent that names none leaves no file.

**Catch-up:** `slipwai migrate` brings `docs/intake/README.md` its description of the file; ideas captured
before this have no hint, and need none.

**The hand-over ticks every extension this machine has.** The page a brief is made from kept no question
on it, and the dev tooling — `./init`'s own menu, which the brief cannot answer — was elected silently as
nothing: a project made from a brief had no code index and no screen gates however many were installed.
The confirm page now carries the Dev tooling rows, all ticked, to untick before pressing *Make it*.

**Catch-up:** nothing; the board is served from the installed command.

**The hand-over warns where a document names requirement ids the project already specifies.** When a
document attached on the **Next features** tab names ids that a specification under `specs/` already lists —
`FR-003`, `SC-001` and the like — the card lists them beside **Capture this idea**, each with the document it
is in and the specification that holds it, and says so again when the idea is captured. It is a match on the
ids only, and the warning says that: the board does not compare what the two say, and two features can both
number from one. Nothing is refused. With no ids in the document, no match, or no specification, nothing is
said.

**Catch-up:** nothing; the warning is the board's and reads the specifications a project already has.

**With no agent to launch, the hand-over captures a raw idea instead of nothing.** Where the board can launch
no agent, **Hand over a further feature** used to say so and stop: the words and the document went nowhere.
The card now says before you type that there will be no conversation, keeps what you say and attach, and
offers **Capture as an idea, not discussed**. The idea is written under `docs/intake/<slug>/` as any other,
with a `not-discussed` file beside its brief; the **Next features** tab lists it as *not discussed with an
agent*; and `/assess` is told what that means — nobody asked whether it is one feature or what is being asked
for, so the assessment asks first, and answers `needs-clarification` rather than guessing its way to a `go`.
`make assess` says so as it starts. Where an agent can be launched nothing changes: the conversation is the
only way in, and there is no button that skips it.

**Catch-up:** `slipwai migrate` brings `commands/assess.md`, `scripts/agents/assess.py` and
`docs/intake/README.md` their new wording; an idea captured before this has no mark and is read as discussed.

**Slices stop being refused for files they never wrote, and a hand-back the fleet cannot tick gets a Done
button.** A project the board started left what `./init` wrote uncommitted, so every berth installed Spec Kit
again and `check-slice-scope` refused every slice for it; the board now commits it as one change, as an
adopted repository already did. The generated `.gitignore` names `__pycache__/` and the event model's
`package-lock.json`, which the gates and `make model` write in every berth. A slice may write
`specs/<feature>/people/`, which `/sail` already told it to, and on the event-modelling profile the
re-rendered `chart.yaml`, which `check-chart` holds to the model as `check-drawio` holds the canvas. A need
marked for the fleet with no check is refused when written and read as a person's when it already was, so it
can be ticked; and the console says a need's `by` is who ticks it, not who does it.

**Catch-up:** `slipwai migrate`, then commit Spec Kit's untracked files under `.specify/` on `main` if the
board started the project.

**A fleet taking or releasing a fairway no longer fails `make verify` on trunk.** The split's `held_by`
column is filled in from the claim refs. `make check-rendered` used to check it against those refs, which
change whenever a captain takes or gives back a fairway. So trunk went red mid-run, and the only fix was to
commit a machine's name. The check now leaves `held_by` alone. `make decisions` still writes it from the
refs, and a name typed in by hand is still overwritten at the next fold.

**Catch-up:** `slipwai migrate` carries the new `scripts/render-fairways.py` and the Makefile's help line.

**A slice's chip on the board says what the slice is doing now.** Three things made it say otherwise, all
seen in one afternoon of a real run.
- **The task count moved in jumps** (`0/13`, then `13/13`), because `tasks.md` is ticked a batch at a time.
  A task is now also counted from the slice's own commit that names it (`GN2 T004: …`), as it lands, and
  `/sail` and the shipwright's brief ask for that subject and for each tick to be committed as its delegate
  reports.
- **`Merging` meant any merge request ever made.** The chip now reads the harbour's answer: `Merge
  requested`, `Merging` once granted, `Merge refused` with the reason on the opened card, `Held · trunk
  red`, and the slice's own stage again once it has committed since a refusal.
- **`Implementing` stayed up through other work.** A stage a session left open is not believed past a later
  line of the slice's log; a gate refusal being mended says `Fixing gate refusal`; implementing after a
  review says `Review fixes`; and a list ticked to the end with nothing open says `Tasks done`.

The captain's ranking of slices is unchanged.

**Catch-up:** nothing to do — the board changes arrive with the app, and the wording with `slipwai migrate`.

**A checkout whose hooks path names its own `.githooks` in full is now treated as set up.** Some tools write
`core.hooksPath` as an absolute path. `make crossing` read that as somebody else's hooks and asked you to
chain them. In a slice's worktree, that absolute path also pointed at the main checkout's hooks rather than
the worktree's own. `make hooks`, `make crossing --fix-hooks` and `slipwai migrate` now rewrite it as
`.githooks`. A path to any other folder, such as husky's or lefthook's, is still left alone.

**Catch-up:** `slipwai migrate`, then `make hooks` once in each checkout.

**`slipwai hooks` says where a point's script is not in the package.** `extension list` and `extension check`
have said "not in the package, so it never runs" of a declared hook whose file the package does not ship;
`slipwai hooks` still listed that extension on the point as though it ran. It now names the script beside the
extension, in the same words, so the two listings cannot be read as disagreeing.

**Catch-up:** nothing; it is what a listing prints. Where it names a script, install a release of that
extension that ships it: `slipwai extension install <key>`.

**The fast suite no longer hangs when it is started with a standard input nobody closes.** The interview's
order test patches every question the interview asks and counts which were asked; the design prompt
("Everything else: a folder") was not in its list, so that one question read the real standard input. At
a terminal or under `/dev/null` that is end-of-file and the prompt answers "none"; started with a
socket for its standard input it waited forever, which looked like a suite that took all night. The list is
complete now, and says why it has to be.

**Catch-up:** nothing; a test in the keel's own suite.

**A slice costs less to run.** One lean-coffee-club slice read 113 million tokens of its own conversation to
write 224 thousand, because a single session carried it from its example map to its merge and was resumed the
next morning where it stopped. Now every run of the ladder the fleet dispatches is a session of its own, and
a slice is worked in parts: the session ends its turn once the tasks are written and again once the review's
findings are closed, and the next part starts at once in a new session that reads the slice from its files.
Those handovers cost no attempt. A person's own `/sail` runs through as before.

**A slice is walked twice at most.** `walks` in `harbour.json`, two where it names none: the walk, and one
more to see what it sent back put right. After that, a finding that is not critical is fixed or written into
the careen as a task, and the verdict is recorded with `deck_line.py demo --verdict accepted --stowed <n>`.
A third walk is opened only by saying what is critical: `benchmark.py start <dir> demo critical="…"`.

**A pre-launch product is read once per capability, not once per slice.** `open` — what a pre-launch product
merges under — ran converge, the gaps trace, the design review and the hand's walk on every slice, and
attacked a slice that widened authorisation, identity or money, because its merges are visible. They are
visible to nobody: the product has no users yet. Those readings now wait for the capability in every release
mode. A project whose merges do reach somebody at once asks for them with `"readings": "slice"` in
`harbour.json`, and even then a slice that only shows — a view over events other slices write — waits for the
capability.

**The fleet lands a hand-back that names a local service's file.** A slice that needs something under
`docker/` — a client in the local sign-in realm, a database's init script — hands it back as a need, and the
mender now takes it as it takes `.env.example` and `docs/`. And the pages say what the scope gate always
allowed: the manifest and lock of the service that owns a slice are the slice's to change.

**The walk and the delegated gaps trace run on the `fast` role** in a new project's `.specify/models.json`.

**A merged slice's containers and its local branch go with its worktree.**

**Catch-up:** `slipwai migrate` carries the scripts and pages. An existing `.specify/models.json` is the
project's own and keeps its roles: to move the two stages, set `"demo-hand": "fast"` and
`"gaps-lookout": "fast"` under `stages`. Add `"walks": <n>` to `harbour.json` only to change the two, and
`"readings": "slice"` only to keep every slice read. A pre-launch project stops reading each slice at its
next `/sail` with nothing to do.

**A locked Continue the build stays shown.** The session card's poll hid it again whenever it could not be pressed, after the strip had shown it disabled with its reason, so the live board showed the reason and the unlock button but not the step they unlock.

**A launch held by an earlier feature's changed storyboard carries that storyboard's verdict.** The Screens tab draws the verdict of the feature in hand only, so the lock said to approve 002's storyboard again over a page whose one Approve was 003's, given already and disabled. The lock line now links that storyboard and draws its Approve and Disapprove.

**Catch-up:** nothing beyond upgrading slipwai.

**The folder the board looks at is chosen, not typed.** The Board tab's *Looking at* box opens the
machine's own folder dialog, the same control the interview and the adoption tab already use, and the
folder picked moves the window there at once. Where the machine has no dialog the box is typed and
*Look here* moves it, as before.

**Catch-up:** nothing; the board is served from the installed command.

**`make agents` rewrites a drifted extension block in `AGENTS.md` for every elected extension, so the fix
`check-extensions` names is one.** The gate said "run `make agents` or `slipwai migrate`", and for an
extension that attaches nothing to the `project` hook point neither rewrote the block — only running the
extension's whole `init` again did. `codegraph` 1.0.0 is one such. `scripts/extensions/project.py` still
fires the point first; then, where an elected extension's block still differs from the `GUIDANCE` its
`init.py` declares, it writes the block from that text, in place. The extension's set-up is not run again,
and nothing outside its own markers is touched. The gate's message now names the file the block is held
against.

**Catch-up:** `slipwai migrate` carries the new `scripts/extensions/project.py` and runs it; a project whose
gate is red on a drifted block before then runs `make agents` after migrating and commits `AGENTS.md`.

**A migration no longer stops on `project.json` because its keys are in another order.** A project that
crossed from version 1 holds its manifest sorted, and the factory writes its own in the order it assembles
it, so git read every line as changed by both sides and each later `slipwai migrate` stopped on a conflict
whose only real difference was `generator.updatedWith`. `migrate` now merges `project.json` as the record it
is: a key only one side changed is taken, a key the project added (a `releaseMode`, say) is kept, and the
result is written in the order the project's copy already has. Where it was the only conflict the migration
is the one merge commit it always should have been. A key both sides gave different values is still a
conflict, left exactly as git leaves it. `slipwai replay` writes its `project.json` in the project's key order
too, so a merge made by hand meets a difference only where an answer differs.

**Catch-up:** nothing; the next `slipwai migrate` merges `project.json` this way, whatever order it is in.

**A merge no longer fails on an extension that installs a skill.** The harbourmaster runs the gate in a
scratch worktree and links into it what Git ignores under `tools/`. An extension that is a skill, such as
unslop or UI/UX Pro Max, installs under `skills/`, which was not linked, so `check-extensions` failed at
every merge while passing in the slice's own berth, and no slice of a project with one elected could reach
trunk. Both folders are linked now.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/harbourmaster.py` into the project. Stop
the fleet and cast off again so the harbourmaster starts from it.

**A merge is refused when the gate skipped part of itself.** The harbourmaster granted a merge on `make verify`'s exit code alone, and a gate that ran nothing still exits 0: every one of recap's slices with a screen merged over `render gate(s) SKIPPED, not passed`, for fifteen days, while 22 of its screens ran 91px off a phone. A gate whose output says `SKIPPED, not passed` is now refused, as something the berth can fix. The scratch worktree the merge is gated in also gets what extensions installed under `tools/` and Git ignores, so an installed kit is no longer *not installed in this checkout* there.

**A capability's last slice merges only once its gates have cleared.** The capability gates — converge, gaps, design review, adversary, mutation and the walk — were due *after* the last merge under every release mode but `keystone`, and nothing owned *after*: the captain dispatches slices, found none left, and exited. recap merged all 34 of its slices, the board said *Built*, and none of its eight capabilities was ever gated; when a person finally ran them on one, they found 34 findings, two HIGH. The harbourmaster now refuses the merge that would make a capability whole until its `gates.md` says `Cleared:` on that slice's branch, in every release mode, and `/sail` runs them there. The board says *Merged, not yet gated* rather than *Built* while a whole capability is owed its gates.

**A merge parks when trunk's CI cannot be read, unless `harbour.json` says `ci: off`.** A forge that could not be asked — no remote, `gh` missing or refused — read as *unverified*, and only red stopped a merge: recap had no remote for fifteen days and every merge was granted `ci=unverified` over a CI workflow that would have failed from its first commit. Such a merge is now refused for a person, naming why the forge could not be asked, and clears itself the first pass it can. A project with no CI says `"ci": "off"` and merges as before.

**And two that only a second checkout could see.** `check-decisions` refuses an absolute path, or one that climbs out of the project, in *Written to* or *Evidence* — recap's LB9 named its recordings by a path on the machine that walked it. The integration job's container checkout names its workspace `safe.directory`, which git otherwise refuses as dubious ownership when the container runs as root.

**Catch-up:** `slipwai migrate` brings the toolkit's harbourmaster, `capabilities.py` and `check-decisions.py` to an existing project. A project with no remote adds one, or sets `"ci": "off"` in `harbour.json`, before its next merge.

**`slipwai migrate` no longer refuses a project over the run state it is about to move.** A 2.0 project can
have untracked `.slipwai/console/`, `.slipwai/stages/` and `.pid` files that the old ignore list missed.
`migrate` counted them as uncommitted changes and refused to start, even though moving them into
`.slipwai/run/` is part of what it does. Untracked files under `.slipwai/` no longer count. A new committed
record such as `hooks.json`, a changed tracked file, and anything outside `.slipwai/` still do.

**Catch-up:** nothing; it is the installed `slipwai` that runs `migrate`.

**`slipwai migrate` commits its own ignore rewrite, and never commits the run's state.** Two things went
wrong migrating a project a second time:

- A migration that stopped at a conflict rewrote `.gitignore` but did not stage it. Resolving the conflict
  left the rewrite behind, and the next `migrate` refused it as uncommitted. A clean migration with nothing
  to re-derive did the same. The rewrite is now staged where it is made, so whichever commit follows carries
  it.
- The projections commit staged everything, including run state left at the old place under `.slipwai/` in
  the rare case a newer copy was already in `.slipwai/run/`. One project's commit held six activity logs and
  nothing else. Anything under `.slipwai/` that is not a committed record is now taken back out before the
  commit.

**Catch-up:** nothing; it is the installed `slipwai` that runs `migrate`. A project that already committed
run state under `.slipwai/` can drop it with `git rm -r --cached .slipwai/<name>`.

**A further feature that is modelled and waiting for Continue the build now says so, ahead of an earlier
feature's stopped fleet.** The strip's *Now* line took the first stage that was working or waiting, so once a
project's second feature had a fleet stopped on a park, a third feature, approved, modelled and needing only
its chart, read *Now: slices — stopped until you act … Next: make cruise*, and the button that moved the
project went unmentioned. While the feature in hand is not split, the slices and acceptance stages speak for
the features before it: the *Now* line names the feature in hand's own next stage, and says the earlier
features' stop after it, as *Meanwhile*.

The chart's context question, the one posted with `"slice": "chart"` *so nothing waits on it*, no longer
says that the chart *waits for it*. Its card says the chart goes ahead on the recommendation, and asks for a
correction only where the recommendation is wrong.

**Continue the build is never hidden while it is the next step.** Where the board holds it back, it stays in
its row, disabled, with the reason under it and a link to where that is undone. manda's third feature showed
only *Open spec.md*, because drawing it had changed two pages the second feature's verdict covered and the
launch was held until that storyboard was approved again; the reason was only ever said to a press of the
hidden button. The reason now names the pages that changed.

**Catch-up:** nothing to do beyond upgrading slipwai; the board's changes reach every project.

**No test of the board asks the machine running it for its tools any more, whichever suite starts the
board.** One board fixture had been given a described machine; three other suites started boards of their
own and still asked the runner's `git`, `node`, `python` and `make`. The described machine now stands in
for every board a suite starts, from the one module all of those suites already import, and a test starts
a board with no fixture at all and fails if the real machine is what answered. The four suites also start
and stop their boards through one helper: stopped, its thread seen out, then closed.

**Catch-up:** nothing; it is this repository's own tests.

**The app on Windows no longer opens a blank terminal for what it starts.** The app is a windowed program,
and Windows gives a console program started by one a console of its own, and shows it: every agent session
and every `git` opened a terminal window that stayed blank, because its output goes down a pipe to the
board. It looked stuck, and closing it ended the session. The app's children are now started with no
window. A window somebody asked for — the sign-in, *Open a terminal here* — still opens, and `slipwai` run
from a terminal is unchanged, as is everything on macOS and Linux.

**Catch-up:** none.

**A pre-launch slice is no longer walked and attacked because other pages still said so.** The ladder
stopped reading each slice under the `open` release mode, and `AGENTS.md`, the tasks template, the converge
hook, the first-feature guide and three lines of `/sail` went on saying that under `open` a slice is converged,
walked by the hand and attacked before its push. lean-coffee-club's sessions quoted them: after the change
every slice was still walked and attacked "because the product is pre-launch in release mode `open`". Each
now says what the ladder says — only where `harbour.json` has `"readings": "slice"`. `/sail` also says what
the `demo` line is where nobody walks the slice: `accepted`, with no `--by`, once every example is under
`## Examples proven`. And the two-walk rule names the capability, and a slice only where slices are read.

**Catch-up:** `slipwai migrate` carries the pages, the template and `AGENTS.md`. A slice already in flight has
a `tasks.md` written from the old template: where it says a walk, a `Reviewed:` line or a converge is owed
"under the `open` release mode", that is no longer owed, and the slice's next `/sail` reads `readings` again.

**The first page stops saying "Nothing drawn yet" under a prototype it has drawn.** The line stayed under
the prototype for a conversation that began with nothing drawn, until the page was reloaded.

**Catch-up:** nothing; the board is served from the installed command.

**The fleet no longer says it is waiting on you when nobody has anything to do.** lean-coffee-club's board
said *12 things waiting on you* over nine notes, two merges waiting for trunk's CI and one question.

- A merge the harbourmaster refuses only because trunk is red is now a pause: the park carries
  `waiting: green-trunk` and the cause `trunk`, every reader lists it under *paused, nothing for you to do*,
  and the harbourmaster asks for the merge again when trunk turns, as it always did.
- A usage limit met while a slice is back in its berth resolving a refused merge is a pause with its time on
  it, as it already was at a slice's first run. It was read as a run that failed: the stream parked on
  "`/sail` exited 1" for a person and its captain left, while the streams beside it started again at the reset.
- A merge request is answered only by an answer written after it, where its id has been asked before. A
  slice's requests are numbered from nought at every run, so a slice refused one evening was told the same
  refusal the next morning, in the second it asked, while the harbourmaster gated and merged it: the stream
  parked for a person on a slice that was on trunk, and its worktree and containers were left.
- `slipwai fleet`, the fleet's headline and the agent inbox count only what holds something up. A note a slice
  left that needs nothing on trunk, and decisions under the ceiling, are listed under *left for you to read,
  holding nothing up*, which is what the board's page has always said of them.

**Catch-up:** `slipwai migrate` carries `scripts/agents/captain.py` and `logs.py`; start the fleet again.

**The Voyage's two "Continue the build" buttons no longer share an id.** The strip's button and the one on
the *Made* card were both `id="launch"`, so the poll showed and hid only the first, and the card's could
stay on the page after the build had been continued.

**Catch-up:** nothing; the board is served from the installed command.

**A Pages deploy that fails no longer turns trunk red.** The event-model workflow publishes the model's
page to GitHub Pages. In a repository where Pages is not turned on, that deploy gets a 404. The failed job
used to fail the whole run, so the harbourmaster read trunk as red and refused every merge, over a
repository setting that no agent may change. The deploy job now has `continue-on-error: true`: it still
runs, and still shows as failed, but the run is judged on the job that renders and checks the model.

**Catch-up:** `slipwai migrate` rewrites `.github/workflows/event-model.yml`. To publish the page, turn
Pages on: Settings > Pages > Source: GitHub Actions.

**A fairway parked on an overdue message says who wrote it.** The park used to call every late message "a
message from a person". That included a slice's own note asking a person for something, which sent people
looking for a message they had never written. It now says whether it waits on a person's message, on the
fairway's own notes, or on both.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/captain.py`.

**Every press on the board says it was heard, and what came of it.** An answer sent in under a second looked like nothing had happened: the page then reloaded, which on a large project took thirty-eight seconds with the old page standing as it was. A press that sends something now marks its button pressed at once, a status line at the foot of the window says *Working…* and then the board's own answer or why it was refused, and says *Updating the page…* while a reload is under way. `alert()` says its words in that line instead of blocking the window.

**Catch-up:** nothing beyond upgrading slipwai.

**A project on a Homebrew or recent Debian Python runs its scripts from the board.** Where `python3` refuses
pip (PEP 668), `./init` puts PyYAML in `.delivery-tools/venv` and tells a person to put it first on their
`PATH`; what the board starts in that project — its steps, the agents' sessions, Try it, the fleet's reads
and the terminal on Windows — now has it first, so the project's scripts find PyYAML instead of stopping at
their first `import yaml`.

**Catch-up:** nothing.

**A prototype that does not run says so, and can be played at full width.** On the first page a session could
draw a prototype, say "tap through it on the right", and leave a white box: one name a browser page may not
declare at the top of a script (`function top`) and the browser drops the whole script without a word. The
page now says under the prototype what failed and on which line — a script that would not parse or that threw,
or a page that loaded and drew nothing — with one button that says it to the session in your conversation.
Nothing is said to the session until you press it. The sketch's instructions tell the session to keep its
script out of the page's globals. Under the prototype there is also *Show it full width*, which the browser
remembers, and *Open the prototype in a full window*. Typing in the conversation and pressing Enter now takes
you to what you just said, wherever you had scrolled.

**Catch-up:** nothing to do; a sketch already drawn gains all of this the next time its page is opened.

**The prototype travels with the brief.** The first page's prototype — the page a person clicked through
and approved — was left behind at hand-over: the project got the surfaces, which are state inventories in
words, and the storyboard framed those, so it looked nothing like what was approved. Hand-over now
carries the prototype into the brief as `prototype/index.html`, it lands at `docs/design/prototype/`, the
surfaces stage embeds it first and draws to match it, and the brief's check and the confirm page both say
it goes.

**Catch-up:** nothing for a project; a brief handed over before this is re-handed with the prototype by
copying `prototype/index.html` into `docs/design/prototype/`.

**`slipwai migrate` no longer brings back options a project never chose because of what a build left.**
The pruner counted any file on disk matching an option's patterns as that option installed. A Java service's
`target/` matched the SQLite and external-identity patterns after one `make verify`, so the replay kept their
blocks. lean-coffee-club was then offered a SQLite driver, an Auth0 environment and a customers realm, and
`.env.example` conflicted. A path git ignores is no longer counted.

**Catch-up:** none. The next `slipwai migrate` reads the project correctly.

**PyPI now lists which Python versions slipwai runs on.** The package now declares Python 3.11 to 3.15 as
classifiers, so the README's Python badge shows them instead of "missing".

**Catch-up:** nothing; it is the package's metadata, and a project carries none of it.

**A project's `make check-python` and the fleet's preflight now ask for Python 3.11, as the gate scripts do.**
Both said 3.10, so a machine whose `python3` was 3.10 passed the check and then failed inside the first gate
script that imports `datetime.UTC` or `tomllib`. It is now told up front to put a newer `python3` first on
`PATH`.

**Catch-up:** `slipwai migrate` in a generated project brings the new check; nothing else changes.

**The Azure staff-service quickstart starts a project again.** Handing a brief over to *in our own Azure
account, for staff* stopped with `--framework spring is not implemented for java, which can be given quarkus,
spring-boot`: the carried quickstart answered `framework spring`, and the `java-spring` package calls its
framework `spring-boot`. The quickstart and its page say `spring-boot`, and the check over the carried
quickstarts no longer assumes a framework is spelled the way its package is named, which is what let it ship.

**Catch-up:** nothing to do. A quickstart you saved yourself was written from what you chose and is unaffected.

**Approving a storyboard again keeps every state the earlier verdict named and the page still draws.** A state approved under a decision, or drawn under a heading the reader does not see, was dropped by a re-approval after a withdrawal: manda's 002 lost S56's *Changed in another window*, and trunk went red on `check-surfaces` for a split that delivers it. A state a redraw took off the page stays off.

**Catch-up:** nothing beyond upgrading slipwai.

**Whether a slice opens a flag now follows from where the product is.** Before this change, every project
with a target opened a flag from its first slice, including one nobody used yet. lean-coffee-club's first
two slices both stalled on flags no user needed.

`project.json` now records `state`:

- **pre-launch**: no production yet, or one only the team sees. Merges are open: visible at once, and no
  flag is opened.
- **pilot**: known pilot users. Merges use keystone mode: each capability's entry point lands with its last
  slice, and no flag is opened.
- **live**: real users. Merges are flagged, as before.

The release stage, `/cruise`'s stops, `AGENTS.md` and `check-slice-scope` all read the state from
`scripts/agents/release_state.py`. A new project starts at `pre-launch`. A person moves the state, with an
ADR:

```
slipwai release-state <state> --why '<reason>'
```

The same move is available as `python3 scripts/agents/release_state.py --set <state> --why '<reason>'`. A
pilot product names each capability's entry in `specs/<feature>/keystones.yaml`, beside the chart.

**A project with no state recorded merges flagged, as it always has.** A migration never guesses the state.
The cruise setting `release: flagged | park` now applies only to a live product.

**Catch-up:** run `slipwai release-state` in the project. It prints `state: unrecorded` and the mode the
project now merges under. Record the real state with `slipwai release-state <state> --why '<reason>'`, and
commit `project.json` and the new ADR together. If the product is pre-launch, `slipwai release-state` lists
every flag that mode does not need. Strip each one in a change of its own, together with its reads and its
off-path tests. A slice still in flight that opened a flag drops it when it next merges `main`.

**A release says when git cannot answer, instead of packing the directory.** In a git repository a release
holds what `HEAD` tracks; outside one the directory is walked. Where git was not installed, or refused the
checkout — "dubious ownership" in a container or on a CI runner with a mounted checkout is the common one —
that read as "outside one", and the release was packed from the working directory without a word: whatever
the clone held, under a digest nobody could reproduce. Now, where there is a `.git` at or above the package
and git is missing or refuses, `package release` and `package register` refuse, quoting git's own line and
naming the fix (`git config --global --add safe.directory <path>`, or install git). A directory in no
repository is walked as it always was.

**Catch-up:** nothing; a release that was built from a checkout git answers for is the same file. Where a
release job now refuses, run the command the refusal names before it.

**`slipwai release-state` writes the product's state on the line a migration writes it.** It put `state`
after `target`, but the factory writes it after `shape`. The next `slipwai migrate` merged the two
positions and left the key in `project.json` twice, which lean-coffee-club found. It now goes where the
factory puts it.

**Catch-up:** where `project.json` holds `"state"` twice, delete the copy after `"target"`. Both copies say
the same thing, and the last one is what is read.

**`slipwai replay` refuses a project version 1 wrote, and points at `slipwai migrate --check`.** A replay
describes itself as `migrate` without the merge, to look at first, and for a version 1 project it was not:
`migrate` crosses such a project against a base that release rebuilds, and carries its `eventSourced` answer
into the write-model choice. A bare replay did neither, so it offered an event-sourced service back as
state-stored, with a repository, a states migration and the event store deleted — a deletion the migration
never makes, shown to exactly the person careful enough to look first. `replay` now says the upgrade is a
crossing and names `slipwai migrate --check`, which prepares the real one, lists its conflicts and changes
nothing. A project already on version 2 replays as before.

**Catch-up:** nothing; a version 1 project runs `slipwai migrate --check` to look, then `slipwai migrate`.

**Four rules say the same thing everywhere they are stated.** An audit after the per-slice readings fix
found the same fault in other rules: the rung that owns a rule had moved and other pages still stated the old
one, in the agent briefs, `AGENTS.md`, the constitution and tasks templates, two skills and the guides.

- **When a slice is pushed.** Three briefs, both constitution templates, the tasks template and two skills
  said "after demo acceptance". The rule is the ladder's: once every example is proven by a test and the
  review is closed.
- **When a capability's gates run.** About twenty places said "once its last slice has merged". The gates run
  on the last slice's branch, before that slice merges; the harbourmaster refuses the merge until they clear.
- **What a slice does before it is done.** The tasks template still told every slice to run a full attack and
  mutation testing, and two pages still described the version 1 order. A slice records its trigger table and
  attacks nothing; the attack and mutation are the capability's.
- **The check before a push.** `/sail` said to stop and ask the user whenever no flag holds a change back. A
  pre-launch product has no flags, so that read as a stop at every push. It now follows the release mode: no
  question under `open`, the keystone under `keystone`, the flag under `flagged`.

For the keel's own developers, `scripts/rule-copies.py` records every file that restates one of six rules
against a digest of the passage that owns it. Changing the owner, or adding a copy, fails
`tests/test_rule_copies.py` and lists each copy to read again.

**Catch-up:** `slipwai migrate` carries the pages, briefs and templates. A constitution already ratified
keeps its own wording: where Principle V says commits wait until "the actor has accepted the demo", amend it
to "until every example of the slice is proven by a test". A `tasks.md` already written from the old template
may list a full `/adversary` pass and mutation testing under Phase 4: neither is owed by the slice.

**The rest of the rules that were stated two ways now say one thing.**

- **Where a keystone entry is declared.** The *Release constraint* rung said the chart names it under
  `entry:`. `check-slice-scope` reads `specs/<feature>/keystones.yaml`, as `/chart` says, and the rung now
  says so.
- **What a slice may write.** `/sail`'s list ended "Nothing else" and left out the slice's own flag line in
  `infra/service/flags.auto.tfvars`, which the gate allows and the method asks for in the same change as the
  code that reads it. A slice handed that line back and parked. The list and the slice-watch brief name it.
- **Parallel tasks inside a slice.** The tasks template said a slice's Phase 3 has none "by construction",
  which `/sail` itself calls a tasks list that under-reports. It now says what the tasks brief says: `[P]`
  where a task's files are disjoint from its siblings'.
- **Session handovers.** A session a captain dispatches is told to end its turn after `tasks.md` and after
  the review. `AGENTS.md` and `/sail` said never to stop there, and `AGENTS.md` says it wins. Both now name
  the exception.
- **Who accepts a capability.** Four places ended the gates with "then the person's demo". The default is
  `demos: hand`, where the hand's verdict accepts it and nobody is stopped; the first-feature guide still
  showed a per-slice "accept this? [y/n]".
- **The converge hook** said to converge "until it reports converged". The bound is two passes.
- **The harbourmaster's brief** said both that `fix-trunk` is no longer written and to send it; and that the
  telegraph sets each stage's model role, which it does not.
- The workflow page said each task keeps `make verify` green; it is the quick tests, and the full gate runs
  once before the push. `/sail` said "six stages" above a table of seven.

**Catch-up:** `slipwai migrate` carries the pages, briefs and the template.

**The harbourmaster performs the merge, and every page says so.** Its brief said "you are not a merge queue;
people hold the merge", and the ladder's *Merge to main* rung called it "the only one a person holds", while
the harbourmaster had been rebasing, gating and advancing trunk for every slice a captain asked for. The
brief, the rung, the glossary and the reference page now say what happens: a captain asks, the harbourmaster
runs the full gate in its own worktree and lands the merge, one at a time, and chooses none of them. A person
running `/sail` by hand with no fleet does the same steps themselves.

**A scaffolded package can be released twice.** `make release` writes into `dist/` inside the package, and
a release is refused while the package differs from `HEAD` — so the second release was refused over the
first one's output. `slipwai package new` now writes a `.gitignore` holding `dist/` for every kind of
package. For a package scaffolded before, the refusal says that `dist/` is all that differs and gives the
line that ignores it; it is still a refusal, and nothing is ignored or deleted on a publisher's behalf. A
`.gitignore` is a tracked file, so a package that adds one releases it with the rest: no release already
published changes.

**Catch-up:** in a package scaffolded before this, once:
`echo dist/ >> .gitignore && git add .gitignore && git commit -m 'Ignore dist/'`.

**A new project pushed to GitHub starts with a green trunk, even before its cloud is ready.** Two of its own
workflows turned it red from the first push, and while any run on trunk is red the harbourmaster lands
nothing. The `event model` workflow named `actions/upload-artifact@v3` for forges other than GitHub, and
GitHub fails a job for naming that version at all, before any step's `if:` is read; it now names only v4,
on GitHub, and off GitHub the copy of the page is the `pages` branch it already pushed. And `deploy` failed at
the cloud sign-in on every push until `make bootstrap` had written the repository's variables; now, on a
target that says which variable proves the bootstrap ran (Azure's `AZURE_CLIENT_ID`, AWS's
`AWS_DEPLOY_ROLE_ARN`), the deploy, `production.yml` and `rollback.yml` are skipped whole until it is set,
with the reason in the job's name, and deploy as before from the first push after it. A target package
answers this with the new optional `configured` key in its `pipeline`; one that does not gets exactly the
workflows it had.

**The pre-push hook reads slice ids written `MTG-01`.** `check-dispatch` read only ids like `SB7`, so in a
project whose model numbers its slices `MTG-01` it found no plan, said there was no chart and no event model
when there were both, and held nothing. It now reads the hyphenated form where a project's plans use it, and
where plan files exist but name no slice yet it says which files it read.

**Catch-up:** run `slipwai migrate` in a project and commit what it rewrites: it brings the corrected
`event-model.yml`, `deploy.yml`, `production.yml` and `rollback.yml` and the new `scripts/check-dispatch.py`
into the project. Once `check-dispatch` reads your ids it may refuse a push naming a slice no dispatch ledger
accounts for; `make dispatch` before starting a slice is what it asks for.

**The Who answers settings can be read again.** Two rows had grown choices a sentence long, which took the
whole row, pushed the row's name into a narrow column under the buttons and ran under *Ask about this
project*. Each choice is a few words again, what explains it sits under its row, the name keeps a width of
its own and the choices wrap beside it.

**Catch-up:** nothing to do.

**An answer in a sketch or the console never ends in silence.** A turn that had already spoken could end
with nothing on the page, and the conversation had simply stopped: stopped at the time limit, crashed half
way through, ended without a word, or lost by the board's own reader. Each now says what happened:

- stopped at the limit: *This answer was stopped after 60 minutes, before it was finished*;
- the agent ended early: its status, whether the answer was finished, and the last lines it printed that
  were not its stream — which is where an agent says what went wrong;
- it ended well and said nothing: *The session ended without an answer*;
- the board failed while hearing it: what failed, and the agent is stopped rather than left running unseen;
- the Stop button: *Stopped.*

In a sketch, an answer that had begun adds that what it wrote is kept and that `carry on` picks it up.

**A sketch's answer may take an hour**, not fifteen minutes. A document a person brought is reviewed,
corrected and drawn in one answer, and a long one took ten minutes over a single reply.

**Catch-up:** nothing; the board is served from the installed command.

**A sketch says what it is doing while a long reply is written.** A reply arrives one whole block at a time,
and a block can be ten minutes of thinking or a whole prototype typed as one file: the page said *Working…*
for all of it, and read as a conversation that had stopped. On a machine where the board runs the agent as
`claude` alone — one with no Node, so nothing over the protocol — the line under the conversation now says
what is happening, *Thinking…* or *Writing prototype/index.html, 48 KB so far*, and on every machine it says
for how long once the answer has been under way a minute: *· 6 min*.

**Catch-up:** nothing; the board is served from the installed command.

**The first page's session has no MCP servers.** A print session of Claude Code otherwise loads the
person's own — a browser, a code index — and the first live run spent turns trying to open the prototype
in a browser it had been given, when the page beside the conversation already shows it. The session is
started with an empty MCP configuration and the five file tools, and nothing else.

**Catch-up:** nothing; a project is not involved.

**A slice's card says where the slice is, and a capability is filmed once.** A card said a chip and, behind
a click, the board's own facts: a clearance word, a raw timestamp, the files on a branch. `Implementing ·
11/15` read as nearly done with a demo, a review and a merge still ahead, and the line under it was whatever
command the agent had run a second ago.
- **Closed, a card in flight is the ladder.** Six steps — Examples, Plan, Build, Demo, Review, Merge — with
  the one it is on, how long its stage has been open, what is still to come, and the task in hand rather
  than the last command.
- **Opened, it is how the slice got there.** Each step with when it began and how long it took, read off the
  berth's `benchmark.json`; under the step it is on, the last lines of its activity log and the link to its
  live window; and the work the slice has taken so far, by its stages' own time.
- **The columns keep themselves current.** The page's one poll (`/live.json`) redraws them every few seconds and puts back the
  cards a person had open; they were drawn once and stood until something else reloaded the page.
- **The Now strip repaints again.** It shared the id `now` with the passage's sentence, so its poll replaced
  that sentence and never touched the strip. And a slice moving from working to waiting changes the page's
  signature: both were the letter `w`.
- **One film per capability.** The demo hand recorded a file per example: in one project, twenty-nine clips of
  half a second to four, one of them the sign-in page. It films the capability's walk once now —
  `python3 scripts/agents/try_it.py film start|chapter|stop <feature> <capability>` keeps the marks — holding
  each result on screen and saying, per example, who is signed in and what they are about to do. The board
  plays it under *On film* with a chapter per slice and that sentence under the picture, serves it in byte
  ranges so a chapter can be sought, and a slice's card links to its chapter. Clips already recorded stay
  listed where they were. A project gets the new verb and the hand's new brief with `slipwai migrate`.

**Catch-up:** the card, the live columns and the film's player need nothing: they are the board's. For the
hand to film a capability, run `slipwai migrate`, which brings `try_it.py film` and the hand's new brief; a
capability walked before then keeps its clips until it is walked again.

**A slice declares its own flag, and a story that signs in can get a token.** Before this change, a slice
that introduced a flag could not pass. `check-flags` accepts the declaration only in the same change as the
code that reads it, but `check-slice-scope` refused any slice that touched `infra/service/flags.auto.tfvars`.
The slice handed the line back, and the trunk mender could not land it alone. lean-coffee-club's MT1 parked
for a person over it, and SI1 stubbed sign-in round it. A slice branch may now add a key seeded `off`, with
comments and blank lines. It may still remove or change nothing.

The local `app` realm also had no public client, and the `customers` realm's `web` client refused the
password grant. `try_it.py` uses that grant to sign a story's person in, so every story that signed in stayed
dark with `401 invalid_client`. The `app` realm now ships a public `web` client, and both `web` clients allow
the password grant. These are local fixtures only.

**Catch-up:** `slipwai migrate` carries `scripts/check-slice-scope.py`. The realm under
`docker/keycloak/realms/` is the project's own: add the `web` client by hand, or let a slice hand it back.

**A merged slice no longer leaves its folder beside the project.** Each slice is worked in its own worktree,
`<project>-<slice>`, which was removed only in the moment the slice merged and only where git agreed: a
build's output or a screenshot lying in it kept it, and so did a captain stopped a moment early. Three
things change. On merge the worktree goes with whatever it holds that git does not track, and stays only
where tracked files were edited and never committed, saying which. Casting off clears away the worktrees of
slices that have merged, and git's record of ones somebody deleted by hand. And `make cruise-tidy`
(`python3 scripts/agents/fleet.py tidy`) does the same on request and lists every other slice worktree with
what it holds; a slice that has not merged is never removed for you.

**Catch-up:** `slipwai migrate` carries `scripts/agents/moorings.py`, `fleet.py` and the `cruise-tidy` target.
Run `make cruise-tidy` once to clear what earlier runs left.

**`slipwai upgrade --pre` finds main's snapshots again.** Every push to `main` that passes now sends its
numbered snapshot (`2.1.0.dev113` and on) to PyPI, as version 1 did, as well as to the `dev` prerelease.
Since 2.0.0 snapshots went to the prerelease alone, which `upgrade` never reads, so an install on a snapshot
was told 2.0.1 was the newest there was however far main had moved. Releases are untouched: a `.dev` build is
a pre-release to `pip` and `uv`, so an install that never asked for one is never moved onto it.

**Catch-up:** nothing for a generated project. An install made from a checkout (`uv tool install` from a
directory) keeps rebuilding from that directory; to follow the snapshots instead, reinstall once from PyPI
with `uv tool install --force --prerelease allow slipwai`, and `slipwai upgrade` keeps it current after that.

**The Voyage's dock works while a stage card is on the page.** The stage card asked whether `drawTurn` was
there before the line that declared it had run, which in a browser is a throw and not a no, and the page's
script ended there: the dock at the bottom right did nothing when pressed on a project whose draft was
under way or done. The function is declared hoisted, and the suite now refuses any guarded name that is
not. The dock is called *Ask about this project*, which says what it is for.

**Catch-up:** nothing; the board is served from the installed command.

**A stage that has ended can be answered on its card.** A stage run over the Agent Client Protocol that
asked its question in its words, rather than on a card, ended its turn with nobody able to answer it: the
session closed and the card had no box. The *Made* card now carries a reply box once such a stage has
ended, as the first page does. A reply is one more turn of the same session, loaded from where the stage
kept it, its lines on the same receipt; the replayed conversation is kept off it. After the board is
restarted, a project with a kept stage session offers the same box on the most recent one.

**Catch-up:** nothing; the board is served from the installed command.

**A storyboard can be talked about without being approved or disapproved.** Under the Storyboard card on the
Voyage's Screens tab is a conversation with the session that drew it, carried on from its kept session, so it
already holds the research and the review: its turns live, what it is doing and for how long, and Stop. Ask
about a finding, ask to see or change a state — it changes the page there and then — or answer one of its
questions; what you decide is written down by the session where `/mockups` keeps such things (the feature's
`decisions.md`, and the question marked answered where it was asked). Talking never approves: Approve and
Disapprove stay the only verdicts, and stay buttons — refused, with the reason, while something you said to the
drawing is still waiting to be said or answered.

**A verdict stands for the pages it was given on.** `mock-states.md` now records, above each surface, the page
and what it said when the verdict was given. A page that says something else since — changed in a
conversation, by hand, renamed or deleted — no longer carries that verdict: the board says which surfaces, the
buttons come back, and a conversation that changed one takes its block out of the file once. A change to
`storyboard.html`, the flow between the surfaces, withdraws nothing.

**The drawing declares what it left to discuss.** `/mockups`, and the board's own prompt to the drawing, now
ask for two lines at the top of `specs/<feature>/mockups/research.md` — `Blockers open: pending` and
`Questions open: pending` while the review is under way, the counts in figures once it is finished — kept true
as findings and questions are settled. They are read forgivingly (bold, a list marker, a quote, a table, either
case, both on one line; a whole number on a line that begins with the words) and matter only to a board set to
advance by itself; a drawing without them ends well, is shown and can be approved, and `make surfaces` only
notes it. A drawing that leaves no surface page to approve ends short and says so, on either path. Under the
storyboard the board lists what the drawing found — its own count first, then the
Blocker findings and open questions it could read off `review.md`, `review-*.md`, `gaps.md` or `review/`,
collapsed, each with a button that opens the conversation on it, nothing sent — and says so where what it
could read differs from the drawing's count. Only the count decides anything.

**What is said to a stage is kept and said.** Every turn of a conversation with a stage is written beside its
session in the run folder (`stages/<command>/talk.jsonl`), so it can be read after the next stage has started
and after the app restarts. Something said while a stage runs is queued, shown as queued, and said when its
turn ends. After a Stop nothing starts by itself, and a message kept but not said — after a Stop, or a restart
— is shown as not delivered, with Say it now and Discard, wherever it is shown: the stage's card, the
storyboard's conversation and Waiting on you. It is never said unasked, and until it is said or discarded
neither a verdict nor Carry on is taken. A project still on the 2.0 run-folder layout, which git does
not ignore, is told so on the card before anything is typed, and to migrate; it works the moment it has.

**A running stage is visible where its result will appear, and its end is announced.** While the storyboard
is drawn, a card in its place on the Screens tab says what the stage is doing and for how long, and the tab
is marked; the model on the Model tab the same. When the stage ends the card is replaced by the result
without a reload, and *The storyboard is ready to look at* is under Waiting on you.

**`upstream: advance` no longer moves on past anything a person might want to discuss.** On the first real
run, a question asked of a finished storyboard was answered, the reply's end was read as the step ending
well, and the board approved all 49 states past a review with 14 Blockers and started the model. Now anything
a person says to a stage holds the board until they press Carry on or give the storyboard its verdict, and
every message delivered holds it again; the board never approves a storyboard whose drawing declares a Blocker
or a question open, or declares nothing, or whose verdict a changed page has withdrawn; and a later stage's
failure is not erased by talking to an earlier one. It presses past only a step it has a record of ending
well, written in the run folder when the step ends (`steps-ended.json`): a drawing interrupted by a restart is
said as interrupted, and one it did not see end waits for the person once. It never presses the same step for
the same feature twice in a row while nothing has changed. It stops and says why in the stage card and under Waiting
on you. The settings card says so.

**Catch-up:** update the app, and run `slipwai migrate` for the `/mockups` page's paragraphs on the declared
counts and on what a turn of conversation writes down, `make surfaces`'s note of them, and the setting's new
wording in `commands/cruise-settings.md`. The behaviour has changed for a project that set `upstream: advance`:
the board now stops at a storyboard whose drawing declares a Blocker or an open question — or declares nothing,
as every drawing made before this does, until you add the two lines or draw it again — and after you say
anything to a stage, until you approve, disapprove or press Carry on. At `park`, the default, it behaves as
before apart from the conversation, the running cards and the refusals above.

**Start from a PRD and Start from a codebase open at once, whatever the machine's tools take to answer.**
Both pages asked `git`, `make`, `python` and `node` for their versions before they were sent, so on a slow
or cold machine a person looked at an empty tab for as long as the slowest of them took — twelve seconds on
one Windows machine. The pages are now sent first. The line that says what the machine lacks reads
*Checking what this machine has…* until each tool has answered and then says what it always said, or
nothing where the machine has it all; *This machine* on Settings fills in row by row the same way. The
tools are asked once for every open page rather than once per load, and a good answer is kept five
minutes. A tool that says nothing for fifteen seconds is reported as not having answered, with a reload to
ask it again, rather than as missing.

**Catch-up:** nothing; it is the board's own pages, and the app has them as soon as it is updated.

**`check-model` no longer fails an event that was already in the log when its naming rules arrived.**
`event-is-not-crud` and `event-is-not-negative` came with version 2 and were asked of every event in the
model. A project crossing from version 1 with `WorkspaceCreated` or `DocumentNotReceived` already written
could only comply by renaming a stored event, which nothing can do, so `make verify` stayed red.

The crossing now writes `.specify/event-names-from.json`, once: the events of the slices that are
`implemented` when it runs. Both checkers pass exactly those names on exactly those two rules, and hold
every event named afterwards to both. An event of a slice that is only modelled or planned is not listed,
because it has not been written and can still be renamed. A project made with version 2 has no such file
and no exemption. A file that is not a list of names fails the gate and says what it should hold. The
catch-up page lists the names kept.

**Catch-up:** `slipwai migrate`; a project crossing from version 1 gets the file with the crossing. A project
that already crossed runs `slipwai migrate` for the corrected gate, then writes the file once by hand and
commits it — `{"events": ["WorkspaceCreated", "DocumentNotReceived"]}`, naming only the events of
`implemented` slices that `make check-model` refuses — because the crossing that would have written it is
behind it.

**A further feature is drawn into the product's storyboard, in the app's own look, and you are asked only
about what is new.** The mock-up stage drew each feature alone: a second feature got a storyboard holding
only its own screens, in a look made up for it, and a project with a built app and no storyboard — one that
crossed from version 1 — had no storyboard of what exists at all. The stage now starts from a list of what
the project has (`python3 scripts/agents/existing.py <feature>`: earlier features' mock-ups, the browser
app's committed previews, routes and stylesheets, the event model's screens, `docs/design.md`), and the
storyboard shows the flow as it stands with the new feature in it. Built screens are framed from the real
thing, never redrawn. New and changed screens link the app's own stylesheet and sit in its shell;
`docs/design/` still wins where you handed a direction over, and a look is proposed only where a project
has neither. Every surface is marked built, changed or new: the board's Storyboard card shows the three
apart, **Approve storyboard** marks the changed and new states only, and `check-surfaces` asks nothing of a
built surface. The storyboard stays one per feature; the newest one is the whole flow.

**Catch-up:** `slipwai migrate` carries the new `commands/mockups.md`, `skills/storyboard/SKILL.md`,
`scripts/check-surfaces.py`, `scripts/agents/surfaces.py` and `scripts/agents/existing.py`. Storyboards
already approved are read as before: a storyboard that marks nothing has every page put up for a verdict,
as it always did. For a project with a built app and no storyboard, run `/mockups <feature>` on its next
feature.

**A screen known only from a route is shown as built with no picture, and nothing is invented about how it
looks.** The mock-up stage takes a preview, an implemented screen in the event model, a design-review
photograph or a route as evidence that a surface is built, in that order. A route proves that the screen
exists and shows nothing of it. The list the stage starts from (`python3 scripts/agents/existing.py
<feature>`) now says *built, no picture* for such a surface, and the storyboard draws it as a plain box
that carries its route: `data-surface="built" data-picture="none"`. The board's Storyboard card counts it
with the built surfaces and marks it *(no picture)*. `python3 scripts/agents/existing.py <feature> --check`
refuses a box that frames a page or holds a drawn form, table, list or image, and the drawing stage runs
the same check when it ends. The check reads markup only; whether a box's label says more than is known is
left to the reader.

**Catch-up:** `slipwai migrate` carries the new `commands/mockups.md`, `skills/storyboard/SKILL.md`,
`scripts/agents/surfaces.py` and `scripts/agents/existing.py`. Storyboards on disk need no change. To give
a surface a picture, commit a preview of it under the browser app's `screens/` directory.

**A further feature that adds and changes no screen no longer stops the mock-up stage.** Such a feature
ended "nothing to approve" with a non-zero exit, and you wrote `surfaces: none` by hand before it could
move. The stage now writes `specs/<feature>/mockups/mock-states.md` as `surfaces: none` itself, with the
reason, and exits 0. It does this only on positive grounds: the drawing's `research.md` says `Surfaces:
none` with a reason, no requirement line of the specification asks for something that a person or another
system meets, no slice of the feature names a surface or carries a `ui` frame, and nothing is drawn or
judged. The file says that the stage recorded it and on which grounds. When one of the grounds is missing,
the stage stops as before and says which one. A drawing that drew nothing and said nothing is still a
failure. The reading of the specification is by word, so a requirement such as "the job reports failures
to the log" stops the stage; `/mockups <feature>` in the agent settles it.

**Catch-up:** `slipwai migrate` carries the new `commands/mockups.md`, `scripts/agents/surfaces.py` and
`scripts/agents/no_surface.py`. A feature that you already marked `surfaces: none` needs no change. To draw
a surface for a feature that the stage recorded as having none, delete its `mock-states.md` and run
`/mockups <feature>`.

**A screen you approved for an earlier feature and have not built yet is shown as planned, not as built.**
A further feature's storyboard framed such a screen as built, with a sentence in its cell saying that it
was not. It now has a word of its own: `data-surface="planned"`, beside `built`, `changed` and `new`. The
list the mock-up stage starts from (`python3 scripts/agents/existing.py <feature>`) says which word each
surface takes, under *What each surface is*: planned is a surface with a state that you approved and with
no preview, no implemented screen in the event model, no design-review photograph and no route. The board's
Storyboard card shows a **Planned** chip, **Approve storyboard** still marks the changed and new states
only, and `check-surfaces` refuses a slice that names a planned surface, because the earlier feature
delivers it. A storyboard that uses three words reads as it did.

**Catch-up:** `slipwai migrate` carries the new `commands/mockups.md`, `skills/storyboard/SKILL.md`,
`scripts/check-surfaces.py`, `scripts/agents/surfaces.py` and `scripts/agents/existing.py`. Storyboards on
disk need no change. To have an earlier feature's unbuilt screens marked planned in a storyboard that
frames them as built, run `/mockups <feature>` again on the newer feature.

**The storyboard stage starts from the surfaces the hand-over conversation suggested.** When you hand over a
further feature on the board, the agent you talk to may name the existing surfaces it thinks the idea touches,
and the board keeps them with the idea as `docs/intake/<slug>/surfaces.json`. Until now nothing read that
file. The list of what exists that `/mockups` reads first (`specs/<feature>/mockups/existing.md`) now has a
*Suggested by the hand-over* section. Each suggested name that is a surface of the project is marked
`suggested, start here`, and each name no surface answers to is listed as `suggested, no such surface found`,
for the drawing to decide whether it is a new surface or a wrong name. A name is matched by the name alone,
ignoring case, punctuation and spacing, against what a surface is called or a route that reaches it. Nothing
is guessed. The page says it is a suggestion the drawing may change, and the file is read and never edited.

A feature is traced to its idea through the `feature` that `docs/intake/<slug>/specified.json` records. A
hint that is missing, malformed or larger than 64 KB is ignored with one line saying why. At most twelve
names of eighty characters are read, with control characters and backticks removed, and no name is used as a
path.

One verdict can change, and only towards stopping. Where the hand-over suggested surfaces and the drawing
says the feature has none (`Surfaces: none — <why>`), the stage no longer records `surfaces: none` on that
line alone. It stops and says the two disagree, unless `research.md` also says `Suggested surfaces: not
touched — <why>`; then the record names the suggestion and the answer. A feature with no hint ends as it
did before.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/surface_hint.py`, `existing.py`,
`surfaces.py`, `no_surface.py`, `commands/mockups.md` and `skills/storyboard/SKILL.md`. Ideas and
storyboards on disk need no change; run `python3 scripts/agents/existing.py <feature> --write` to see the
suggestion for a feature already handed over.

**The rule for how much of a large app a further feature's storyboard frames is written down exactly.** The
rule itself has not changed: the storyboard frames what the feature touches and its neighbours, and names
the rest of the flow as linked boxes. `commands/mockups.md` and the `storyboard` skill now say what a
neighbour is. It is a surface one step either side of a touched one, by one navigation in the app, or by
the slice before and after in the event model where a surface is not built. A neighbour's neighbour is not
framed. The drawing lists what it framed under `## Framed` in `research.md`, so that you can hold the
storyboard to the list. `python3 scripts/agents/existing.py <feature> --check` prints a note when a changed
surface has no original framed beside it. It refuses no storyboard for the number of frames, because no
file records which screen leads to which.

**Catch-up:** `slipwai migrate` carries the new `commands/mockups.md`, `skills/storyboard/SKILL.md` and
`scripts/agents/existing.py`. Storyboards on disk need no change.

**A further feature's storyboard waiting on your verdict now says so, everywhere the board speaks.** Once a
second or later feature had any drawing, the strip counted every feature's verdicts as this one's: a project
whose earlier storyboard was approved read "44 of 44 states approved", ticked the storyboard done, and its
*Now* line sent the person to cast off the fleet instead of to the one button that moved the project. The
strip now counts only the feature in hand, so the storyboard reads *drawn: waiting on your verdict* and the
*Now* line names the place: the Screens tab, under Storyboard, Approve storyboard or Disapprove.

Around it: the Voyage card carries a **Review the storyboard** button that opens that tab, and no longer shows
*Model it next* while the storyboard waits; the drawing's own card says **waiting on you** with a link,
rather than `done`, when the drawing ended well and stopped for the verdict. The drawing session ends every
turn that stops for the verdict with a fixed *Waiting on you* block, and no longer tells a person to mark
each state `approved`, `parked` or `n/a` — the board has one verdict for the whole storyboard, and a person
sent to look for per-state controls found nothing to press.

**Catch-up:** `slipwai migrate` brings the new `commands/mockups.md` into a project; the board's changes
need nothing beyond upgrading slipwai.

**Two messages sent in the same second no longer take each other's place.** A message's id was the second it
was sent and three random bytes, and the file it is written to is named by that id. Two messages that drew
the same three bytes in one second were one file: the second replaced the first where it was still waiting,
and was dropped as a replay where the first had already been handled. Nothing said so. It was rare for a
person typing and not for a script: a thread of 450 messages sent in one second lost one about once in 170
runs, which is how it was found, as a test that failed now and then. An id now carries eight random bytes,
and is drawn again where a waiting or handled message of that conversation already has it.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/talk.py`. Messages already sent keep the ids
they have.

**A slice and a captain each have a window to be talked to in, and everything said from the board goes to an
inbox.** A slice's window has its conversation beside *Where it is* and *Example map*: what you said with its
receipt (queued, held at its merge, delivered, answered, not delivered with **Send again**, delivered and not
addressed), **Send** after the turn under way, **Interrupt** where its session can take one (print mode says
why it cannot), **Interrupt now** and **Withdraw** on a queued message, and **Pause**, **Resume** and **Stop**
with what each does. A card carries a marker and the last thing said until its window has shown it, and opened
it has the last message, a one-line quick send and **Open its window**. Above the tabs, a button for each
stream's captain opens its window — its slices, what it decided today, its conversation — beside **Tell every
captain** and **Ask about this project**. `/tell`, the MCP `tell` tool (which now takes a `slice`), confirmed
feedback and an answer to a question place a signed message in the slice's or the captain's inbox and answer
with its id; the board writes no deck line for anything said. A product question waits on a person only where
the project says a person answers them, and a slice a person paused is listed under *When you have time*.

A message is aimed at the slice a park or question is about, and the row it was sent from shows the answer,
where it stands and **Change my answer** instead of a second box. The board's POST routes refuse a request from
another site.

**Catch-up:** run `slipwai migrate`. On a project with no captain agent, what you say to a slice — an answer on
a parked slice's card, a park's row or its group's button — reaches it as before, now through the slice's
inbox, and is shown as sent until the captain reads it. What you say to a whole stream (Tell every captain,
Tell this captain, the MCP `tell` without a slice, a question no slice asked) is read only once the project's
captain reads its own inbox, which `migrate` brings; until then the row says it is sent and nothing has read it.

**The keel's suite no longer depends on what the app has installed on the machine running it.** Two tests
failed on any Mac where the app had chosen an agent or installed a tool under `~/.slipwai/tools`: one
expected the login shell's `PATH` alone, and the other expected no agent at all. Both now stand in for the
machine's settings and installed tools, so they pass the same way locally as in CI.

**Catch-up:** nothing; tests in the keel's own suite.

**Opening a newly installed app opens the board it installed, not the one it replaced.** The board runs as
a login service, so dragging a new `Slipwai.app` over the old one left the board running the old file from
the Trash, and opening the new app opened that. Every answer the board gives now names the file it was
started from, and the app, finding a board started from its own path but from a file no longer there,
reloads the service before it opens the page. A board too old to say is reloaded the same way on a Mac. A
board from another path, such as a `slipwai` of your own, is left alone. On Windows, placing the new
`slipwai-board.exe` moves the running one aside instead of failing to overwrite it, and the board it was
running is stopped and started again from the new file.

**Catch-up:** nothing; how the app starts, and nothing a project carries.

**The board creates the repository it was given and pushes the project there.** For a target that deploys
nothing, the repository typed on the board was only added as `origin`: nothing created it on GitHub and
nothing pushed, so the fleet's first merge was refused against a forge with no such repository. Now, once
`./init`'s work is committed, the board creates the repository where it is missing — private, as the cloud
targets' bootstrap does — and pushes `main`. *Add the remote* on the Voyage page does the same at once.
What cannot be done (no `gh`, no rights to create it) is said on the card, and the project is made anyway.

**Catch-up:** a project given a remote that does not exist yet: `gh repo create <owner/name> --private`,
then `git push -u origin main`.

**An open board window shows a storyboard that was rebuilt, without a reload by hand.** The window reloads
itself when the files its page is made of change, and it read the storyboard's pages by name only. A
conversation with the storyboard that rebuilt `storyboard.html`, redrew a page or closed the review's
Blockers left every name as it was, so the window went on showing the first drawing while the stage said the
storyboard was ready. The page now also reads when the mock-up pages, `research.md` and `review.md` were last
written. It holds the reload while a turn of conversation is still writing, in this window or another one,
and reloads once when that turn ends; it still never reloads over words somebody is typing.

**Catch-up:** nothing; the window is the app's, not the project's.

**A stream's captain can be an agent again, with the program underneath it.** The agent chooses; the program
checks and does. Which cleared slice starts next, whether a slice that missed its gate runs again and with
what words or parks and why, what to do about a slice that is stuck, what someone said to the stream, what a
slice's session asks mid-turn, and a red trunk each wake the captain's agent with an event file
(`.slipwai/run/events/<stream>/`) holding the facts and the orders it may give. It acts only through
`python3 scripts/agents/orders.py`, which signs each order with a key only the captain's session is handed;
the program checks every order again — clearance and the free slots as they are when the order is done, a
person's hold, the merge — does it or refuses it, and writes why. Where the agent is silent past its bound,
orders something not allowed, or cannot be run, the program makes that one choice by the rule it always used,
says so, and tries the agent again at the next event: a stream always runs on the program alone, and the
program's loop never waits on its captain. **The captain is an agent only over the Agent Client Protocol**,
held open with a policy that lets it read and run the project's own `orders.py` and nothing else; a captain
run headless could not be confined, so there is none — where the harness has no proven launch over the
protocol the stream runs on the program alone and says so ("no captain agent: this harness has no proven
protocol launch"). **No slice runs without limit**: between a person's words to it, a slice has at most
`2 × attempts + 1` runs that cost an attempt, counted at every dispatch from its `dispatched` deck lines,
whoever asked — five at the default two.
`agents/drive-captain.md` is its brief, rewritten for the role. `slipwai.captain_decisions` reads back what
each captain decided, for the board. Whether a slice is stuck is now one fold, `stuck.py`, shared by the
board's card and the captain.

**It does not answer a slice's questions unless a project says so.** A question a slice's session asks
mid-turn is declined as it always was, and goes down the deck log's `question` path — the skipper under
`/cruise`, a person otherwise. `"answers": true` in `harbour.json`'s `captain` lets the captain answer; then
every answer, and every refusal with words in it, is written into the stream's log as a `decision` by the
captain for a person to review. **The program cannot tell an operational question from a product one**, and
under `/cruise` the ceiling on unreviewed decisions forces nothing, so nothing else bounds what it answers:
that is why it is off. The captain still rules on a permission a slice asks outside its berth: a read inside
the project, and nothing else.

**What it costs.** Each event is one turn of the project's harness: a choice of the next slice when more may
start than there are slots, each missed gate, each new warning on a slice, each message to the stream, each
question a slice asks where answering is on. `captain.per_hour` (30 by default) is
the most a stream's captain is woken in an hour, after which the stream runs on its rules alone until the
hour has passed, and says so. Each closing record carries how long the decision took.

**A stream hears a person with or without an agent.** What is said to a stream itself, in its captain's
conversation, is read by the captain program every turn and written into the deck log as the stream's
`told`, carrying the message's id, so the harbourmaster clears a park on it exactly as it did on the line the
board used to write; a resume sent to the stream ("try now") lifts a pause the same way. A person's word to
a slice answers the park about that slice — its own, or the stream's where it names the slice. A person's
word waiting is a reason to light a captain: the harbourmaster's plan gives such a stream a session even while
it is parked, and the captain's first act is to read it. A second answer to a question, before the captain has
carried the first, replaces it; after, it reaches the slice as an ordinary message.

**When the agent fails, the stream says so and carries on.** Where the captain's own machinery fails, the
stream runs on the program alone for the rest of that run: every event still open is closed by the rule, a
message the captain had not answered is marked unaddressed, `captain.json` beside its events says
`"agent": false` with why and when, and the deck log gets one `noted` line. `noted` is a new deck kind: what
the program says about its captain — that it failed, or that its session was refused commands (one line an
event, counted) — for a person to read; nothing waits on it, so it never parks a stream, and it never counts
as a slice's progress, so it never keeps a silent stage alive. The agent is tried again when the captain is
next started. The board says so: the stream's button on the captains strip and its captain's window say it is
running on the program alone, and why, and the window lists the `noted` lines as news.

**A held slice is in sight.** A slice paused or stopped by a person, or paused by its captain, says on its card
who holds it and since when — a person's pause from the moment it is heard — and a slice its captain paused
is listed under *When you have time* beside the ones a person paused, since no timer and no rule lifts it. A
captain's park of a stuck slice is written with the cause `other`; it was written with a cause no reader
takes, which ended the captain's turn. A message over 1 MB is refused when it is sent, saying so.

Also: a person's pause or stop now stands through anyone else's stop until a person resumes it; a message
already handled keeps its receipt after the conversation key is made again, and a queued one says the key
changed, with its text; the key's file mode is not asked on Windows; a resume with nothing held is done
without a failure; the reaper reads `ps` in the C locale and checks its captain by identity; a stop of the
fleet is never taken for a fault and carried on past; a file in the run folder — nested past any parser, of
the wrong types, a link, or a pipe — is never what stops or hangs a captain; and a slice that merges while a
person's pause stands is no longer left paused; and a conversation's thread longer than one read (8 MB) is
read to its end, so a pause written last is never missed.

**Catch-up:** update the app first, then run `slipwai migrate`, then restart the harbourmaster (stop the fleet
and start it again): the deck log gains the kinds `dispatched` and `noted`, which a board, a `slipwai` command
or a harbourmaster from before this upgrade refuses to read, so a stream's log would read as broken to them.
What already guards it: once `migrate` has recorded this release in `project.json`, the project's own
`fleet.py` refuses a start, a relight or a tell asked by an older app (`app_too_old`, which reads the
`SLIPWAI_APP_VERSION` the app passes), and an older app's board says on every page that it is older and
changes nothing. Neither covers a harbourmaster already running from before the upgrade, which keeps the old
reader until it is restarted, nor a `slipwai` command from an older install run at a terminal, which passes
no version; those two are on you. The captain agent is off in an existing project until you turn it on: add `"captain":
{"agent": true, "bound": 60}` to `harbour.json` (`"answers": true` to let it answer a slice's questions,
`"per_hour"` to change its ceiling) and restart the fleet; it runs only where your harness has a proven launch
over the Agent Client Protocol. A newly generated project has it on. A `harbour.json` written by an earlier
build of this may carry `headless_bound`; it is read by nothing now and can be removed. `SLIPWAI_CAPTAIN=off` in the fleet's environment turns it off whatever the file
says, and `SLIPWAI_CAPTAIN=1` on through the project's own harness. Three things change with the agent off as
well, and need nothing from you: a person's pause or stop now holds a slice through anyone else's stop; what a
person says to a stream through the board is read by its captain program, which is lit to read it even while
the stream is parked; and a slice that has had `2 × attempts + 1` runs since a person last spoke to it parks
for a person rather than run again, across restarts and cleared parks alike.

**A further feature's slice moves along its card as it is built.** There is one chart per project, written
under the first feature, and the board read every slice's example map, plan, tasks and stage record under
that feature. A slice of a later feature keeps them under its own, so its card showed `Examples` through the
whole build while its own lines said it was implementing and being reviewed. The board now finds a slice's
files under whichever feature holds them.

**Catch-up:** nothing; the board is the app's, not the project's.

**A storyboard drawing has an hour, not fifteen minutes, and the board reads the same number the project
does.** A further feature with ten stories and twenty surfaces spent ten of its fifteen minutes on research,
was ended while its pages were still being written, and left twenty screens, no storyboard and no review,
reported as a drawing that stopped short. The ceiling is there to end a session that is lost, so it is now
sixty minutes for a first drawing and thirty for a redraw, scaled by the telegraph as before. A drawing the
board runs took none of this from `harbour.json`: it was ended at a fixed nine hundred seconds whatever the
file said, and was never told how long it had. It now reads the `surfaces` and `surfaces-redraw` rows as
`make surfaces` does, tells the session its minutes, and shows them on the stage's clock. A drawing that was
ended says that what it drew is kept and that saying what is left in the storyboard's conversation carries it
on; a drawing carried on that way has a first drawing's ceiling again.

**Catch-up:** `slipwai migrate` carries `scripts/agents/drawing_budget.py`, `surfaces.py` and
`commands/mockups.md`. A project that wants its old ceiling writes
`"surfaces": {"minutes": 15}` and `"surfaces-redraw": {"minutes": 10}` under `stages` in `harbour.json`.

**Casting off pushes the plan first, so a slice finds itself in its own worktree.** The launch that charts
and splits a feature commits in the project's checkout and pushes nothing, and each slice's worktree is cut
from the remote trunk. A fleet cast off straight after a launch claimed three slices whose worktrees had no
model entry, no chart row, no storyboard and no split for them. `make cruise` now publishes before it lights
anything: a checkout on the trunk branch that is only ahead of the remote is pushed, and the line says how
many commits went. Where that cannot be done — the push is refused, or the checkout and the remote have both
moved and the commits only here change a chart or the model — nothing is cast off and the line says what to
do. A checkout that is merely behind the remote is left alone, as the fleet's own merges leave it.

**Catch-up:** `slipwai migrate` carries `scripts/agents/published.py`, `fleet.py` and `commands/launch.md`.
A project with a launch committed and not pushed: `git push`, or cast off again once migrated.

**The fleet lands what a slice hands back, wherever a slice may not write it.** The mender took a need only
where its file was one of six places: `.gitignore`, `.env.example`, `docs/`, `packages/`, `design-system/` and
`docker/`. Anything else a slice handed back was nobody's: the slice may not write it, the mender might not,
and it stood on the board for a person. lean-coffee-club had sixteen such needs open after two days, among
them a compose file's environment line, each fairway's `careen.md`, a flag's declaration and a service's build
file. That list was never meant as the whole of it.

A need's change may now land anywhere, but for four things:

- a gate, what runs one, or what decides what an agent may do: `scripts/`, `tools/`, the `Makefile`,
  `harbour.json`, `project.json`, `.specify/`, `.slipwai/`, `.githooks/`, `.github/`, `agents/`, `commands/`
  and `skills/` — as before, with one exception, `skills/run-the-app/`, which is the project's own record of
  how its app is run;
- the cloud under `infra/`, which stays a person's, other than a flag's declaration in
  `infra/service/flags.auto.tfvars`;
- a slice's own folder under `specs/<feature>/slices/`;
- source and tests, which are a slice's work and not a hand-back.

A need still has to carry a `check` naming the file, and be written for the fleet (`by: fleet`), or for a
person while `/cruise` is on.

**Catch-up:** `slipwai migrate` carries `scripts/agents/mender.py` and the brief; start the fleet again. Needs
already on the board are taken at the harbourmaster's next pass.

**The Voyage's model can be panned and zoomed without a reload.** Opened on any tab but Model, the page built draw.io's viewer into a hidden canvas; the viewer waits to draw until its tab is shown, and the board's script read its graph at once, threw, and never wired dragging, the wheel, the arrow keys or the zoom, fit and full-screen buttons. The picture appeared when the tab opened, and nothing on it answered until a reload landed on the Model tab. The controls now wait for the viewer to say it has drawn.

**Catch-up:** nothing beyond upgrading slipwai.

**The board's three doors are named for where you start.** *Start from an idea* is the conversation that
draws a prototype and writes the brief; *Start from a PRD* is the form that takes a requirements
document or a brief; *Start from a codebase* installs the method around code that exists. They sit in the
bar in that order, which is the order a person arrives. *Describe a product*, *Start a project* and *Adopt
a repository* were three verbs that did not say which one was yours.

**Catch-up:** nothing; the board is served from the installed command.

**The board's token tile counts what the agents spent, and says what it is counting.** *Tokens today* summed
a `tokens` field on deck-log lines that nothing ever wrote. It read 0 all day while lean-coffee-club's three
slices worked, and the harbourmaster's day budget never moved for the same reason. Both now read each
stage's usage from its slice's `benchmark.json`, on trunk and in every berth, and count a stage once. A stage
counts on the day it ended.

The tile is now **Work tokens today**: uncached input plus output, which is the unit the day's budget is set
in. Work tokens are the pace the fleet is held to, not what the day cost. Sessions also re-read tens of
millions of cached tokens a day, and models are priced differently. So under the figure, the tile shows each
model's day: output, uncached input, read from cache and written to cache. Where `harbour.json` has
`prices` for every model that ran, it adds an estimate in money:

```json
"prices": {"<model>": {"input": 3, "output": 15, "cache_read": 0.3, "cache_creation": 3.75}}
```

Each price is per million tokens. None is shipped, because prices change and differ by account.

**Catch-up:** `slipwai migrate` carries `scripts/agents/spend.py` and the harbourmaster that reads it. To see
an estimate, add `prices` to `harbour.json`.

**Installing a tool from the board shows that it is doing something.** The card said *Fetching…* and then
nothing until the end, and sixty megabytes of Git on a slow line was a minute of one unchanging line. It now
names the step under way — asking the publisher, downloading, checking, unpacking, finishing — with a bar
that fills as the download comes, *Downloading: 23 of 60 MB*, and how long a step that cannot be counted has
been running. An install is followed after the page is reloaded or opened in a second window, where the
card used to say *is being installed now* and stop. One that fails stays on the page with its reason, and
the button comes back; reloading on every ending took the reason away.

**Git on Windows installs where its archive cannot be deleted at once.** Windows refused to delete the
PortableGit archive a moment after it had unpacked itself, and that was reported as the install failing:
Git sat unpacked and unrecorded. The archive is tried again for a few seconds and then left; the install
stands.

**A tool the board has just installed is found without starting the board again.** After installing Node,
Settings went on saying *there is no `npx` on PATH: install Node*, and a sketch or console went on running
without it, because the board read its tools once when it started.

**Catch-up:** nothing; install the new build.

**The board adds the repository you type as `origin` whatever the target, and asks where trunk's CI is
read before the fleet sails.** The harbourmaster refuses every merge it cannot check against the forge, so
a project with no remote built its slices and merged none. Only a target that deploys was ever handed the
repository from the board's form, so for every other target the URL went nowhere. Now it is added as
`origin`, and where none was given, Cast off and Continue the build stop on a card with two answers: add
the remote, or say the project has no CI (`"ci": "off"` in `harbour.json`, merged unverified and said so).

**Catch-up:** none for a project with a remote. Without one, the board asks the next time the fleet is
cast off.

**A red trunk, and what the trunk mender did about it, are on the board.** The Voyage shows a band above its
tabs whenever trunk is red: at which commit, since when, which jobs failed, that no merge is granted until it
is green, and what is being done about it — the mender's attempt in flight and how long it has run, a fix
that landed and waits on CI, or the mender's attempts spent and a person deciding. It says *Trunk is green
again* for a while once a mended trunk passes, and nothing otherwise. The Fleet tab has a Trunk card with each
attempt (when, commit, branch, outcome, why), what the attempt in flight is doing, the mender's own last
answer rendered as a document, and the CI run's link where the run carries one. The mender's output is read
from its tail, and only when it has changed. A trunk the harbour parked for a person is listed under *Waiting
on you* and counted, linking to the band; trunk going green is the only thing that clears that park, so the
band says so rather than offering a button. A slice whose merge a red trunk holds says on its card that it is
waiting for trunk to be green.

**Catch-up:** nothing; the board is served from the installed command and reads the logs the fleet already writes.

**Try it never says `ready` over a process it did not start.** A stop signalled only the process groups it had
recorded, and a service or web server that left its group, or was started by a run whose record was lost,
outlived every stop: each later start could not bind, the old process answered the health check, and Try it
reported `ready` over old code. A stop and a start now free Try it's ports of anything still running in its
workspace, and a start refuses, by pid, a port that something else holds.

**Try it reads a story's answer as JSON only where the service says so, and turns on the flags the settings
declare.** A story that fetched a recap's speech failed with a codec error on the WAV it asked for; it is an
answer with nothing to keep now. A flag declared uncommented in `.env.example` is lit in Try it as a flag the
browser asks for is, so a capability with no screen is tried like the rest.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/try_it.py` to an existing project.

**A story step can wait for what a worker writes.** A step that reads something a sweep writes after an earlier
step — a recap, its speech, a transcript — says `"wait": <seconds>` in `try-it.json`, and Try it asks it again
each second while the answer is a 4xx, until the time is up. recap's catch-up stories asked for a recap and
then for its speech at once, and whenever the seed outran the sweep the speech was a 404 and four stories
failed on a machine that was merely quick. A step with no `wait` is asked once, as before.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/try_it.py` and the ladder's page; add `"wait"` to a story step only where it reads what a worker writes later.

**A conversation's turns fit their column.** A tool row is one line that does not wrap, and the log's
column grew to its length, so every turn after a long command was cut off at the card's edge. The column
is the log's width now, and the long line is shortened with an ellipsis as it always meant to be. The
head of a conversation keeps its name on one line and shortens the agent's name instead of wrapping both.

**Catch-up:** nothing; the board is served from the installed command.

**The Voyage window draws in under a second once warm.** It took thirteen seconds on its own and thirty-eight beside its polls: every request parsed every decision record in every checkout (6,407 parses on manda) and read every slice's benchmark record three times (some 24,000 opens), almost none of which had changed. A file's reading is now kept until the file changes (`file_memo`), so after the first draw the window is drawn from what changed since.

A read of the project past its two seconds is answered at once and made again behind the request, rather than waited on by whichever request found it old: on manda that wait was seven seconds. A person's own action still drops it, so what they did is never answered from before it, and nothing older than a minute is answered.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/spend.py`; the board's changes need nothing beyond upgrading slipwai.

**The way to the voyage is on the page after a generate.** *Generate* opens the voyage in another tab when
the project is made, and a browser only lets a page open a tab for a few seconds after the click that
asked. A generate takes longer, so the tab was refused without a word and the run went on where nobody was
looking. The page now carries a link to the voyage under what the generate said, and says whether the tab
opened.

**Catch-up:** none.

**Waiting on you is an inbox: one compact row per thing, and one button that finishes it.** manda's list held thirty-eight cards of seven hundred pixels each, with their steps and checklists open, and three of them needed the person. Each row is now a title, one line of why, where it came from, and its button; the card it was is under *Details*, with the box to answer in. The sections are what a person does with them, each finished in one press: **Needs your judgement** (a chart question is kept as recommended in one press), **The harness can do these** (*Land it*, or *Land all with the mender*; *Mark done* where it is on trunk already), **Needs your hands** (a thing on this machine, or a need only a person can tick), and **Tidy up** (probably done, obsolete, notes, and decisions to read, with *Mark all read* and *Raise the limit*). Three counts head it: what needs you, what the harness can do, what is left to tidy.

**Catch-up:** nothing beyond upgrading slipwai.

**What waits on you is said where you will see it.** The Voyage and the first page each put a strip under
their title the moment something waits on a person — the specification ready to read and draw, a storyboard
to approve, a question on a card, a slice parked on you, the brief ready to hand over — with the way to it
beside the words, and the count on the tab's title and on the installed board's badge. A switch in the
corner, *Tell me when it waits on me*, asks the browser once and from then on a wait that begins while you
are in another window is a notification; off until you throw it, and never asked for on your behalf.

**Catch-up:** nothing; the board is served from the installed command.

**Slices running abreast on Windows no longer park because a sibling's berth was being made at the same
moment.** Git on Windows can read another worktree's half-written admin folder and refuse with `failed to
read .git/worktrees/…/commondir`, and the captain then parked the slice as having no berth. It now waits a
moment and tries again, up to four times, and parks only if git still refuses. macOS and Linux are unchanged.

**Catch-up:** none.

**Projects on Windows, through Git Bash.** A generated project runs the same `./init`, Makefile and
scripts on Windows as on a Mac, under the bash that comes with Git for Windows. The board counts Git only
where it carries bash, and installs PortableGit where it does not; it installs GNU Make, checksum-checked,
and gives bash a `python3`. It starts a project's scripts through bash and finds every program on its
children's `PATH`, and the *This machine* card offers *Open a terminal here* in place of the note about WSL.
A generated project carries a `.gitattributes` that keeps its scripts at LF on a Windows checkout, `./init`
asks Spec Kit for its sh scripts under Git's bash, and Try it, the moorings and the harbourmaster stop
processes and link folders in ways Windows allows. Nothing changes on macOS or Linux: every file a project
runs there is held to its bytes, or to a recorded reason, by a new fence.

**Catch-up:** `slipwai migrate` adds the `.gitattributes`.

**The Windows app shows that it is opening.** Opened from a download, the app showed a blank terminal that
closed again, then nothing, and the board's page a good while later. The app is one file that unpacks
itself before it runs, twice on a first launch, and then waited fifteen seconds for a board that Windows
starts only at the next sign-in. It now shows the slipwai mark from the moment it is opened, with a line
under it — *Installing slipwai...*, *Starting the board...* — until the page opens; the blank terminal,
which was PowerShell writing the Start menu shortcut, is no longer shown; and the fifteen seconds are gone.
The picture is for a double-click alone: the board at sign-in and every `slipwai` an agent runs open
without it. Nothing changes on macOS or Linux.

**Catch-up:** nothing; install the new build. The Startup file and the `slipwai` wrappers are written
again by the app's next launch.

**The protocol's tests run on Windows, and a drive's variable keeps a Windows path whole.** `SLIPWAI_ACP`
was split the POSIX way, which read a path's backslashes as escapes and dropped them. The stub agent the
suite drives speaks in forward slashes on every platform, a fake `npx` is one Windows can find, and a mode
bit is only asked about where one exists. *Auto* on the Settings tab tells a package row from a binary by
the launcher's stem, so `npx.CMD` is `npx`; a stage's tool line spells its path with forward slashes.

**Catch-up:** nothing a project runs changes on a POSIX machine.

**Two windows on one conversation see the same turn.** A page polled only while it believed the agent was
busy, so a turn started from another window never showed, the box stayed open, and a message sent into it
was refused with an error bubble each time. The first page and the console now poll quietly while idle,
and a message that lands during another window's turn is answered as a wait rather than a refusal: the
box greys, says *Answering…*, and the turn appears as it goes. The agent's words render their little
markdown — bold, code, bullets — as nodes, never as HTML, instead of as raw asterisks.

**Catch-up:** nothing; the board is served from the installed command.

**The harbourmaster no longer blames another machine for its own earlier push.** On a harbour of one
machine, its log could fill with "refs/slipwai/wip/accounts moved under this pass … which is another machine
holding slice/AC2" on every pass. The push was guarded by this machine's own copy of the ref, which can go
missing or fall behind while the forge still holds what this machine pushed. Now, when the forge's commit is
one the branch holds, or held before a rebase, the push goes ahead. Only commits this machine has never seen
are named as another machine's.

**Catch-up:** `slipwai migrate` carries the new `scripts/agents/travel.py`.

**The Voyage leads with your next step.** Under the strip, one box says what to do as a verb (*Give the storyboard its verdict*, *Continue the build*, *Unlock Continue the build*), where the stage stands, the button that does it, why it is locked where it is, and the next two stages with what each will do. Running is said as running, with nothing to press. The strip rings the stage you are on and draws an earlier feature's stages dashed. A person who had approved a storyboard read the old page, whose one run-on line listed parks, questions, notes and decisions, and could not say what to press.

**Waiting on you is the first thing on the Work tab, in the order attention goes.** It sat under ninety-six done slices, eighteen thousand pixels down. Questions come first, then *Needs your judgement*, then *The harness can do these*, then *Probably done* and *Obsolete*, each of which clears with one press (*Confirm all*, *Dismiss all*).

**Have the mender try again.** A hand-back's edits are landed by the trunk mender, which gives up after its attempts, and nothing could start it again: manda's second feature had eleven, each telling a person to edit CSS on trunk by hand. The button writes a `mend-again` line, the harbourmaster receipts it once, and the mender's attempts at that hand-back count from there. The card's first step is now the button, and the edit by hand is the fallback.

**Catch-up:** `slipwai migrate` brings the new `harbourmaster.py`, `mender.py` and `logs.py`; restart a running fleet to pick them up. The board's changes need nothing beyond upgrading slipwai.

## 2.0.1 — PATCH

**An adopted repository's storyboard can be approved again.** Once an adoption had its first specification, the strategy's checkpoint card was drawn where the progress strip goes, and the voyage page wires its buttons only when the strip is there: Approve storyboard, Disapprove, Draw the surfaces, Model again and Stop did nothing when pressed. The checkpoint now stands above the strip, and every button works.

## 2.0.0 — MINOR

**A park is a record, not a paragraph.** A `parked` line may now carry a `cause` (one of `limit`, `host`,
`question`, `demo`, `gate`, `silence`, `exit`, `ceiling`, `trunk`, `budget`), an `until` after which it lifts
by itself, a list of `needs` the fleet or a person ticks, and a `then` saying what happens once they are met.
Every old park still reads, as `other`. The harbour log gains `need-met`, the receipt for one ticked need.
The board, the captain and the harbourmaster learn to write and read these in the slices that follow.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/logs.py` into the project.

**The Fleet tab draws the voyage as a timeline.** One row per slot per stream, a bar for every session
from its claim to the line that ended it, a dashed bar for every pause with the time it lifts, a thin bar for
every park on you, and marks where the harness refused the fleet, where you cleared a park by hand, where
now is, and when an open pause lifts. A dropdown sets how many hours fill the window — 4, 8, 24, or the whole
voyage — and the track scrolls under fixed row names. `/timeline.json` serves the same fold. The published
copy draws the whole voyage with nothing to press.

**Catch-up:** nothing; the fold and the page are the keel's.

**Paused is a state wherever a park used to be read as waiting on you.** `clearance.py` answers `paused`
for a slice, or a whole stream, held by a park that lifts by itself, with the time it lifts; the Voyage tab's
work columns put such a slice in *Queued* with `Paused · lifts 21:40` on its chip; `slipwai fleet` and the
agent's `inbox` tool lead with the fleet's one sentence, count only what waits on you, and list the paused
slices apart.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/clearance.py`.

**Pause and Need are in the glossary, and the Fleet tab's design is in the repository.** The plan's
vocabulary gains the two words the fleet-status work added, the deck log's row names `need-done` and the park
record, and `docs/mockups/fleet-tab.html` is the agreed artboard as a still, beside the ledger mock-up it
replaces as the board's reference. `docs/fleet-status-plan.md` says what landed.

**Catch-up:** nothing.

**The Fleet tab's words are the ones a person would use.** "Nothing is running and nothing needs you",
"paused, nothing for you to do", "ticks itself when…", "Then, on its own:", "I have landed it, carry on",
"something becomes startable", and the harbourmaster's receipts read "its time came: …" and "needs met: 5
of 5". No wording changed what anything does.

**Catch-up:** `slipwai upgrade` carries the harbourmaster's and captain's new wording.

**A migration no longer offers to delete the PRD and design material you handed over at generate time.**
The replay wrote only what the recorded answers regenerate, and the scaffold commit held `docs/prd.md`, the
files under `docs/design/` and `.slipwai/quickstart.json` beside the factory's, so git read the factory's side
as having deleted them and a clean merge took the deletion. The replay now carries those files from the base
commit as they were there, and lists them in `docs/README.md` as generate did, so the merge sees the factory
leaving them alone and keeps whatever the project has made of them since.

**Catch-up:** if a migration already took the deletion, `git checkout <commit before it> -- docs/prd.md
docs/design .slipwai/quickstart.json` brings them back; commit them and the next migration leaves them alone.

**The captain's log, a slice's live window and the specification lead back to the voyage, not the board.**
Every page off the board's tab bar carried the same "The board ↗" link, so a window opened from the voyage
offered a way past it to the board and none to the voyage it came from. Those pages now carry "← The voyage",
in the same window, and the seat on the address keeps it this project's voyage. The voyage's own home still
carries the one link to the board.

**A bar too narrow to read on the live window or the Fleet timeline says its whole label when hovered.**
A sub-agent that ran a few seconds was a sliver with one letter in it, and the only way to read it was to
wait for the browser's own tooltip. Hovered, a live-window bar now widens to its words, and a timeline bar
shows its title over itself at once. A sub-agent with no task of its own is also named once by its role,
with only the model under it, instead of the same role on both lines.

**A park with needs is headed by the first of them, not by the first sentence of its paragraph.**
recap's three host parks each opened with the slice's rungs — *LB6 is planned and tasked (plan, tasks,
Designed line committed on slice/LB6) and waits at the implementation rung on a host change…* — and the
move they asked for came 300 characters later. The group card's title is now the first need and how many
more there are, *context: catch-up on LB6, LB7, LB8, LB9, LB10 in docs/event-model/model.yaml and 4 more*,
with the paragraph kept whole in the drawer under it. The typecheck gate is green again: the ten errors the
feedback, try-it and recap-day work left on main are cleared.

**A sub-agent the harness runs in the background has a lane as long as its work, not a sliver.**
The harness answered each delegating call the second it was made, so the window read `done` in the same
second as `start` and drew LB8's four implementing sub-agents as one-letter slivers while they wrote a
hundred and thirty lines between them, and the person reading it saw very little implementing going on.
A `done` that soon after its `start`, before the harness has named the sub-agent, is now the launch, and
the harness's own stop event — `SubagentStop`, a new hook — writes the `done` that ends the lane under the
sub-agent's own name. A log with no stop line, written before the hook existed, ends a launched sub-agent
at its last line once it has gone quiet, and keeps one still writing as running.

**A session the harness refused to run is told from one that ran and failed.** The headless session's
last `result` is kept, and a session limit, a rate limit or an overloaded answer reads as a refusal with the
time it lifts: the named reset time in the named zone, or fifteen minutes where none is given, or an hour
for a session limit whose time could not be read, said as a guess. The captain acts on this in the next slice.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/harness.py`.

**Asking whether the try-it app is still running no longer sends a Ctrl-C to the console on Windows.**
The Try it card and the toolkit's `try_it.py` asked with `os.kill(pid, 0)`, which on Windows is
`CTRL_C_EVENT` to every process sharing the console: the board asking after the app interrupted the session
that asked, and the gate's own suite with it. Both ask through the process handle now, as the fleet already
asks after a captain.

**On Windows, git output is read as UTF-8, a session's result line is decoded before it is parsed, and
the session-limit reset is placed in its named zone.** A decisions heading's em dash and a quickstart's
title came back as mojibake from `git show` decoded in the console's code page, so sibling branches' decision
numbers were handed out twice and the Try it card lost its titles. A result line with one byte in the
console's encoding was dropped whole by `json.loads`, so a refusal to run read as three failed runs. And
`zoneinfo` has no database on Windows, so `resets 9:40pm (Europe/London)` paused an hour out: the gate's
tooling now carries `tzdata`. The captain's output is read with its `\r\n` folded, and the timeline's day
tick no longer uses a glibc-only `strftime` flag.

**The plan's progress script and the two other history readers decode git as UTF-8, and a captain on Windows
says its line whatever character is in it.** On Windows a pipe is read on a thread, and a commit message with
one byte cp1252 has not got — the `←` in a body here — killed that thread and left the output `None`, so the
progress gate fell over on every Windows run. And a captain whose words carried the harness's replacement
mark ended in a traceback at `print`; its streams replace what the console cannot show.

**A session limit pauses a slice instead of spending its attempts.** When the harness refuses to run a
session — a session limit, a rate limit, an overloaded answer — the captain no longer runs the slice twice
more in a second and parks it as "`/sail` exited 1". It writes one park with `cause: limit` and the time the
limit lifts, spends no attempt, and says `paused at LB3 until 21:40`. A captain lit while its stream is
paused says `is paused until 21:40` and runs nothing. Every other park the captain writes now carries its
cause too: `gate`, `demo`, `silence`, `exit`, `question`, `ceiling` or `trunk`.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/captain.py`. The harbourmaster learns to
clear a pause when its time comes in the next slice; until then `/cruise-tell` clears one as it clears any park.

**A pause lifts by itself when its time comes.** The harbourmaster writes the `cleared` receipt for any
park whose `until` has passed, on the pass after the time, and lights the captain on the same pass. A person's
`/cruise-tell` still clears one early. `fleet relight` and `fleet list` say `paused until 21:40, so not lit`
for a stream waiting on the harness, instead of `parked`, which read as waiting on you.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/harbourmaster.py` and `fleet.py`.

**A session that stops for a change on trunk writes what it needs, not only why.** The drive brief now asks
a session that parks for the host to write `cause: host`, one need per thing that has to change on trunk —
each with a `text` or `make` check the harbourmaster can run, or `by: person` where only you can tell — and
`then`, one sentence on what the fleet does once they are met. A park written the old way still stands.

**Catch-up:** `slipwai upgrade` carries the new `agents/drive-captain.md`; run `make agents` where the
project projects its briefs.

**The harbourmaster ticks a park's needs against trunk, and clears the park when the last one lands.** On
every pass it reads each open park's `needs`: a `text` check is a file on trunk holding a string, read with
`git show` so a berth's uncommitted edit never counts; a `make` check is a `check-*` target (or one listed
under `checks` in `harbour.json`) passing in a worktree at trunk, bounded by `wait_bound` and run once per
trunk commit. Each tick is a `need-met` receipt in the harbour log. A need only a person can tell is ticked
from the board, which writes a `need-done` deck line. When every need has its receipt the park is cleared
with nobody asked.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/harbourmaster.py` and `logs.py`.

**The board folds parks by what they wait on.** `slipwai fleet` and the board's JSON now carry `groups`:
every park on one session limit is one row, paused until the time it lifts; every park on the same change to
trunk is one checklist with the slices standing on it and the ticks the harbourmaster has written. A stream
whose parks all lift by themselves is `paused`, not `waiting on you`, and the `counts` under the headline say
how many slices are running, queued, paused, parked on a person and merged. A park written before parks had
a cause is listed on its own, as before.

**Catch-up:** nothing; the fold is the keel's.

**The board shows each process, why it left, and what would start it.** A captain now writes
`.slipwai/running/captain-<fairway>.exit` on its way out, with the last line it said. `slipwai fleet` and the
board's JSON carry `processes`: the harbourmaster and one row per stream, each `running`, `exited` or
`not lit`, with the captain's own word on its exit and one sentence on what starts it again — a park cleared,
a pause ending at a time, a slice becoming startable. A restart that lights two captains for a second each
is now visible as exactly that.

**Catch-up:** `slipwai upgrade` carries the new `scripts/agents/captain.py` and `fleet.py`.

**The Fleet tab opens on one sentence: what the fleet is doing, what it needs from you, and when it moves
again.** Under it, each process — the harbourmaster and a captain per stream — with its own word on why it
left and what would start it, and the counts. *Waiting on you* is now grouped by what it waits on: every
slice parked on one change to trunk is one checklist, with the ticks the harbourmaster has written, a Done
button for the needs only you can tell, the sentence on what the fleet does next, and one button that
answers all of them. A session limit shows in the headline as paused, with the time it lifts, and a button
to try sooner. Every park is still there in one line each, and the streams table and the last lines follow.

**Catch-up:** nothing; the page is the keel's.

**`make check-try` holds every slice's `try-it.json` to what it would need to seed, with no app running.**
Every story parses into the shape the Demo rung describes; every `as` names a person a realm or a
`specs/<feature>/people/` file declares; every `open` path starts with a route the browser app mounts; every
`given` event is one the model types. On recap's second day 22 of 22 stories failed at their first call —
seven as people nobody had declared, the rest on screens two unbuilt hubs would mount — and nothing had said
so before the merge. `verify` runs it.

**Catch-up:** `slipwai migrate` brings `scripts/check-try.py` and the `verify` line. A project whose stories
already name people nobody declared goes red at `check-try` on the first `make verify` after, and the
refusal prints the names: write each under `specs/<feature>/people/` and run `make verify` again. Never
soften the gate; the next migration brings it back.

**Four words: observable, feedback point, given, seeded.** The glossary gains them, the Demo rung says one
thing — examples proven by tests, people declared, the story seeded green, the `seeded` line written, then
the review — and the capability gates' docstring says why the showing is per slice and the readings per
capability. A merge is an engineering event; a feedback point is a product one, and the two are never
assumed to coincide.

**Catch-up:** `slipwai migrate` brings the ladder's words; `make agents` projects them.

**The people a story signs in as are the feature's to declare.** `specs/<feature>/people/<username>.json` —
`{"username", "name", "password", "realm"}`, with `email` and `roles` where needed — joins the cumulative
artifacts a slice may write; the realm file under `docker/` stays the host's. Try it reads them beside the
realm's users and creates the ones its throwaway sign-in server lacks; `try_it.py people --apply` does the
same for a berth's. A file doubling a realm user, or missing a field, is refused by `check-try` by name.

**Catch-up:** `slipwai migrate` brings `try_it.py` and the ladder's words; run `make agents`. Stories that
name people nobody declared fail `check-try` until the files are written — which is the point.

**A story that fails to seed is a stop at the Demo rung, in every release mode.** `try_it.py seed --slice
<id> --api <url>` writes a `seeded` deck line — the steps that answered, the commit, the givens — when every
step answers, and nothing on a refusal. The captain holds a slice with a `try-it.json` to that line as it
holds it to its `mark-set` lines: a turn that wrote none parks with `cause: gate` and a need `check-try` can
tick. *One the service refuses is fixed here* is checked rather than said.

**Catch-up:** `slipwai upgrade` carries `logs.py` and `captain.py`; run `make agents`. A slice in flight at
the upgrade owes a `seeded` line at its next turn.

**A hand-back that names a shared surface is a need, not a note.** A `told` may carry `needs` in the park's
shape — `what`, `by`, `check` — written with `fleet.py tell <fairway> --need '<what>' --check
text:<path>:<has>|make:<target>`. The harbourmaster ticks each against trunk as it ticks a park's, with a
`need-met` receipt per item and a `told-met` once all are met; the Fleet and bridge pages group it under
*Waiting on you* with its ticks, and offer Done only once trunk has it. recap's 59 notes held the four things
that darkened every story, dismissable.

**Catch-up:** `slipwai upgrade` carries the scripts; `make agents` the briefs. Old told lines stay notes.

**A story may be given its inputs.** `try-it.json` gains `given`: events to append to named streams before
the steps run, for marks the slice steers by whose setters are not built. They go through the service's seed
door — `make seed-<service> FILE=…`, which a language package provides and the generated Makefile writes
where its tooling answers `seed` — never through an HTTP route. `check-try` validates each against the
model's event and its attributes and refuses one this slice itself sets; the card marks such records *given,
not made*.

**Catch-up:** the door comes with the TypeScript package's next release (`slipwai language upgrade
typescript`, then `slipwai migrate`); until then a story's `given` is validated and not applied, and Try it
says *no seed door yet*. The standard profile has no `given`; a story on it that carries one is refused.

**A view or an automation has clearance when one mark it steers by is set, and a mark its story gives is not
waited on.** `make chart` carries each slice's `pattern` and `actor` onto the chart; `clearance.py` reads
them. A `state-view` or `automation` folds whatever exists, so it is cleared on its first setter rather than
its last, and the sentence says which marks are set, given and unset. A `state-change` and a `translation`
still wait for every mark. recap's library view steered by fifteen and sat at row 17 of 34.

**Catch-up:** nothing to write; `make chart` regenerates the chart with `pattern` on it, and `check-chart`
asks for that regeneration once.

**`clearance.py --feedback` ranks the observables by what delaying a person's judgement costs.** An
observable — a view, an automation, an actor-facing translation — scores by the agent-made decisions it
would let a person test (weighted by confidence), times the unmerged slices steering by its marks, times the
commitment points ahead of it, over what it costs to surface (a `given` is cheap, a producer is dear), every
term printed with its sources. `--order` says what each row is *seen through* and where an observable sits
below rows that add nothing a person can judge; the split's rules ask for observables in that order; the
Voyage tab shows the next three.

**Catch-up:** a project's existing order is not rewritten; `--feedback` and `--order` say what the next
`/story-splitting` would propose and the person decides. Under `/cruise` with `decide: recommended-first`
the next split run records the reorder as a decision, citing the scores.

**Try it follows trunk, and the demo is handed it.** After a granted merge the harbourmaster refreshes a
running Try it, keeping its data and seeding the new slice's story; the `/sail` merge rung says `make
try-update` in the same breath as the push. The demo stop's *thing the actor uses* is Try it's URL with the
capability's links where it is running, and the hand walks there rather than starting an app of its own.

**Catch-up:** `slipwai migrate` brings the harbourmaster and the ladder's words; `make agents` projects the
hand's brief. A Try it already running keeps its data; `make try-update` moves it to trunk once by hand.

**The Try it card says what is new to try and what merged dark.** *New to try* lists the slices whose story
seeded, each with its links first and its quickstart under a disclosure; *Merged but dark* lists the rest
with the step that refused and what it said, or that the story has not run. Every link into the app carries
the slice, who the person is signed in as and trunk's commit, so what they type afterwards lands with its
context. A record the story gave rather than made says so.

**Catch-up:** nothing in the project; the card is the keel's and reads `state.json` as it stands. A card on
an older `state.json` with no `seeded` list shows every new slice as dark until the next `make try-update`.

**A berth in the way says to fix it and then answer the park.** The message ended "and the slice is carried on", but nothing re-checks the berth and a slice with an open park is skipped, so moving the berth alone did nothing, and saying go without moving it parked the slice again. It now says to check the branch out in it, then answer the park.

**A slice's berth is brought up to date before every run, Spec Kit's skills included.** The captain used to furnish a berth once, when it made it, so a toolkit upgrade that reached the slice through a rebase left the berth's ignored agent projection behind and `check-agents` refused the slice; and nothing ever copied in Spec Kit's `speckit-*` skills, so `check-speckit` refused it too. Both parked the slice for a person to run a command a session may not. Now the projection runs before each session in a berth, and every skill the project's checkout has and the berth lacks is copied in.

**Restarting the board no longer stops the fleet it cast off.** The login service had launchd (and systemd) end every process the board ever started whenever the board stopped, detached or not, so each restart or upgrade of the board stopped every captain mid-slice. The launchd agent now says `AbandonProcessGroup` and the systemd unit `KillMode=process`; run `slipwai bridge install` once to write the new file.

**A decision log you can read, and read receipts against it.** The Voyage tab has a Decisions tab: every decision the project took, newest first, each shown as its question, the decision, and, behind one click, the options, why, what it was read against, confidence and what would reverse it. It combines each checkout's `decisions.md` (trunk and every berth, so a slice still in flight shows its decisions too), the deck log's `decision` lines, and the `question` lines your own answers replied to. It opens on the unread ones and filters by slice. Mark read writes the same `read` receipt the decision ceiling counts, so reading here is what lets a stream parked at its ceiling go on; decisions taken before the fleet existed keep theirs in `.slipwai/logs/decisions-read.json`. The "decisions nobody has read" row under Waiting on you links to the log.

**`slipwai package new --kind language` writes a package the loader can read, and points at commands that
exist.** Its backend row has the `targets` a row needs and its module builds a `Backend` with its family, so the
loader's refusal is the one line naming every member still to answer — the worklist — rather than a
`TypeError`; the README and module say `slipwai package check .` where they named a `conformance` verb there
is not; `--kind`'s help names targets; and the scaffolded CI runs conformance against the keel's `main` as well
as the published keel, every night, as the package's contract test.

**Catch-up:** nothing for an existing package; a package scaffolded before this can take the new
`.github/workflows/verify.yml` from a fresh `slipwai package new` beside it.

**A package's matrix runs with no managed target installed.** The matrix plans no production image where no
target is installed to deploy one to, and the run read that plan back as malformed — so every package CI
that installed no target ended its tag run on `backend <key> has no image, or more than one` before it
generated a row. A plan may now carry no image for a backend, and still not two.

**Catch-up:** nothing; a package's next CI run against the keel's `main` picks it up.

**A slice whose park is cleared while its siblings run takes the next free slot.** The captain carried on claimed slices only where a turn began, and refilled a free slot only with slices nobody had claimed, so a park cleared mid-turn waited until every slice in flight had ended: hr-test-2 ran two slots of three for an hour with nine cleared slices waiting, and every unclaimed slice was steering by marks those nine set. The refill now takes cleared claims first, nearest its merge first, as a turn's start does. The board and `clearance.py` also read the harbourmaster's `cleared` receipt, so a cleared slice no longer shows as "parked on its own".

**A park reads "waiting on you", not "waiting on harbourmaster".** The harbourmaster only writes the receipt once a person has answered, so naming it blamed the wrong party for a wait only a person can end. The board, the MCP inbox and `inbox.py` all say it now.

**The drawer under a park shows that slice's own lines, without heartbeats.** It showed the last twenty lines of the whole stream, which with three slices running were other slices' heartbeats, each reading "still going", so a parked slice looked as if it were running. A park of the whole fairway shows the stream's lines, without heartbeats.

**A browser's sign-in carries a subject.** Keycloak 25 moved `sub` into the `basic` client scope, and the `customers` realm's browser client listed its scopes without it, so every token it issued had no `sub` and a service keyed on it refused every signed-in request. The realm now lists `basic`; Try it adds it to its own sign-in server for a project whose realm predates this, and that project's own realm needs the same one-word fix.

**A slice card on the voyage is its number, its title and how far it has got, and the rest opens on a click.** A slice at work carries a chip naming its rung — Example mapping, Planning, `Implementing · 14/22`, Review, Demo, Merging — read off its branch's artifacts and its stream's log by the same rungs the captain ranks slices by, and a queued slice says `Queued` with its rung. Its stream, clearance, reason, artifacts, last line and last commit, and for a slice waiting on a person the park, its questions and the answer box, are inside the card, opened in place. A slice is called what the model names it — the name its drawio caption carries — for any slice-shaped id, so `L04` has a title as well as `S10`.

**A slice the captain claims again after it parked is no longer listed as waiting on you.** A park was open until the harbourmaster wrote its receipt, but the captain resumes a slice whose questions are all decided without one, so hr-test-2's L13 sat under *Waiting on you* for hours while it was being worked, and the board left it out of the slices in flight. A later `claimed` of the same slice now closes its park on the board, in `inbox.py` and in the toolkit's `logs.py`, as `clearance` already had it. A park of the whole fairway still waits for its receipt.

**A claimed slice no session is on is queued, not working.** A fairway runs only as many slices at once as the harbour gives it, and every other claimed slice waits for a slot writing nothing. The voyage drew them all as working; now a slice is working only while a line naming it is inside the stall bound, and the rest stand in a Queued column, dashed on the model. The board's stream table says which slices are queued beside the ones at work, and so does `slipwai fleet`.

**A state-stored service gets no `seed-<service>` target.** A given is an event appended to a log, and a
service on the state rung keeps none, so the languages ship no seed script there; the Makefile wrote the target
anyway, and Try it ran it and reported a broken door rather than none.

**Catch-up:** `slipwai migrate`; the target leaves a state-stored service's Makefile.

**A storyboard of the mock-ups you handed over can be approved.** Where a person hands mock-ups over in
`docs/design/`, the drawing stage storyboards them rather than redrawing them, so its storyboard embeds pages that
are not beside it. The board read only the pages beside the storyboard as surfaces: it offered Approve, refused
it, and then sent the person round to Draw the surfaces for a drawing that was done. The surfaces are now the pages
beside the storyboard, or else the pages inside the project it embeds or links — one reading, shared by the
drawing stage, the board's strip and the verdict — and a storyboard with no page at all to show is nothing drawn:
the stage says so, the Storyboard card says there is nothing to approve instead of offering buttons, and the
board offers the drawing again. `/mockups` says what a surface page holds, and where the board finds one.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/surfaces.py` and `commands/mockups.md`.

**The live activity log is ignored by Git.** `.slipwai/activity/`, where each slice's activity is written for the board's Now strip, is now in the project's `.gitignore` with the rest of the run state. Before, it was an untracked folder, and `slipwai migrate` refused to run until it was moved.

**An adoption drafts its first specification from the board, and each of its steps runs once.** The draft
read `docs/prd.md` and `commands/draft.md` from the repository root, where an adopted one has neither, so
it stopped; it reads them from the delivery folder now. While a step runs the voyage offers nothing to press,
and it draws the next step itself when the run ends, instead of leaving a stale button that ran it again.

**An adoption made on the board elects the dev tooling a generated project is offered.** The Adopt page and
the voyage's Run ./init step ask which installed extensions to add, as the new-project form does, and pass
them to `./adopt/init` as `--extension`: its own menu reads a terminal the board's child has none of, so an
adoption from the board elected nothing and said nothing about it.

**Once the strategy is decided, the board takes every step that needs nobody on its own.** The build floor, `smoke`, the new home and the parity list ask a person nothing, and each had its own button; now deciding starts them, one after another, until the step that is now needs a person — the PRD, at the constitution — or one ends without the tree showing it done, which says why and offers the button again. And the board's `./init` commits what it installs as one change: left uncommitted, as it was, generating the new home refused the tree every time, because `add-service` will not run over files nobody committed. The gate's baseline is committed for the same reason when its first run is red, as an old repository's usually is; and a first run with nothing to hold writes an empty one, where before it wrote none and the board waited at `/verify` for good.

**The board no longer stops at an adoption step only the agent can take.** After the strategy was decided, the voyage reached "the build floor, in the agent" and had nothing to press. Each such step — the build floor, `smoke`, the parity list, the module map, the risk register — now has *Hand it to the agent*, which starts a headless session (`scripts/agents/step.py`) that reads the strategy's playbook, takes that step, commits it with its `Legacy-change:` trailer and stops. A build pinned as it is (a strangler fig beside the old code, a rewrite, leave it) is done once each old application records the one command that builds it in its container, `commands.build`, rather than by moving an Ant build to Maven, which the strategy throws away. And a strategy decided on the board records its reason as `why` when `/ground` did not, so the gate no longer holds the decision at `open`.

**An adopted repository's voyage shows the adoption's own steps.** Until its first specification exists, the
voyage of an adopted repository shows where the adoption stands in place of a generated project's strip, read
off the tree as `slipwai adopt --next` reads it: `./init`, the survey's candidates, `/ground`, `/verify`, the
root Makefile, the strategy, the constitution and the first specification. From there the strip takes over, as
the two flows are one. The `./init` card it lands with says "Adopted", not "Made".

**An adoption puts the method under `adopt/` by default, not `delivery/`.** The adoption tab's "Where the
method's files go" and `slipwai adopt --delivery` both default to `adopt`. A repository adopted before keeps
the directory its `project.json` records; `--delivery delivery` still puts a new one where it used to go.

**An adoption made on the board is carried forward on the board.** The voyage of an adopted repository takes
each step it can itself, on the step that is now:

- `./adopt/init`, where the adoption left it, run for the agent picked;
- `/ground`'s questions, one row of the map at a time, with the evidence and each rung's meaning shown first
  and *I don't know* always on offer. Each answer is written where the record keeps it — the rung in the
  person's words, or the release path, a schema's or the infrastructure's home, the release mode or why the
  work is happening — refreshed, and committed with the files it rewrote. A row the tree reads is only asked
  whether the reading is right, and never held at today's rung;
- the gate, started once the last row is answered, with its first baseline committed when it is green;
- the strategy, the five on offer with the recommendation picked, written as the accepted ADR the gate reads;
- the constitution and the first specification, drafted by `make draft` from the first feature in the
  person's words.

From the first specification on, the voyage's own strip and Continue the build carry it, as for a generated
project. A row answered *I don't know* stays `unrecorded` and is marked asked, so `adopt --next` moves past it
and `/sail` still asks about it before a slice that touches it.

**An adoption made on the board carries on, as a generated project does.** The adoption tab asks which coding
agent the repository is handed to. Once the adoption is committed, the board looks at that repository, starts
`./adopt/init` for that agent in the background, and opens its voyage. Before, the page printed the report and
stopped there.

**The board decides a strategy by asking every line it cannot start without.** Picking a strategy on an
adoption's voyage shows only that strategy's questions — the risk owner and review date for leaving it; the
freeze, where the new home lives, how much moves and the checkpoint for a strangler fig; for a rewrite, its case
for one cut-over, who decides it and how it rolls back — and the ADR it commits carries each answer as its line,
so nothing after it has to guess. A new home's stack is proposed from the survey (the old language, a browser app
where the old one served pages, Postgres where there is a database) and can be changed; a language this machine
has no package for is said with the command that installs it. Picking a rewrite offers the strangler fig that
reaches the same place one capability at a time.

**The convergence map has a Build row, and the programme brings any build up to the floor.** The row reads
the build floor off the tree — `undeclared` while committed jars or an Ant build remain, `declared` until every
compile target is stated and every lockfile committed, `pinned` until nothing built is tracked and CI runs the gate,
`reproducible`, and `inventoried` once every application records an `sbom` command — and `check-convergence` holds
it there. The programme's build steps are no longer only for Ant: an application with no stated compile target, and
a Java target no current JDK accepts (naming the newest JDK that still can, and the `--release 8` stepping stone),
come first whatever the strategy. `/ground` asks whether the reading is right.

**The draft, the mock-ups and `/sail` place a feature where the decided strategy says.** In an adopted
repository the drafting session reads the strategy and its playbook first: the constitution carries the
strategy's clause, the feature is specified where the strategy lands it — the new home under a strangler fig or
a rewrite, never the old stack — a line in the PRD that contradicts the strategy is overridden and quoted beside
the ADR line that overrides it, and every specification ends with `## Strategy fit` (where it lands, how it
becomes visible, and the fields its strategy names). The mock-ups take the new home's look where the feature
lands there, and `/sail`'s plan stage holds a slice to each of the four strategies' rules.

**The board drafts an adoption's first specification from a PRD you name, or from four answers.** One box
for "the first feature" got one word, and the drafting session rightly refused to invent a product from it.
The step now takes the path of a PRD you already have, copied into the repository, or asks who it is for,
what it must do, how you will know it is done and what is fixed, and writes those as the PRD.

**Each captain has a window of its own on the board.** The Streams card has an **Open log ↗** link on every
row. It opens that fairway's whole history in one timeline: its deck log, and the harbour's answers to it
beside what they answer, so a merge request shows its grant or refusal and where the time went. A second tab
shows what the captain process printed, which until now only a terminal could show. Both follow new lines as
they are written, and the window lists what is waiting on you from that captain, with a box to answer it.

**Catch-up:** nothing to do. `slipwai bridge --serve` has the window as soon as slipwai is upgraded.

**`browsers` bounds something.** It was on the telegraph and the board and nothing read it. A captain now tells every session it starts its share, `SLIPWAI_BROWSERS` (`browsers` over `boilers`, never below one), and the trunk its work is measured against, `SLIPWAI_TRUNK`, for an extension that drives a browser to read as its defaults — the ux-gates extension does. A value a person set already stands.

**Several slices testing at once no longer each ask for the whole machine.** A captain with more than one boiler tells every session it starts its share of the cores, `SLIPWAI_TEST_WORKERS` (cores ÷ `boilers`), and the react-vite app's test configuration reads it into vitest's `maxWorkers`; a language package's own test configuration does the same for its deployables. hr-test-2 at three berths on eighteen cores sat at a load of eighty, a 20-second test run took 280, and a guard check that outran the tool timeout was polled with `pgrep vitest` for minutes — which also matched the sibling slice's runs. The implementer's brief now says to wait on its own run and never on a test runner by name. A value a person set already stands.

**Catch-up.** `slipwai migrate` brings the web app's configuration; the service's comes with the TypeScript package's next release.

**Each slice leaves the data a person needs to see it.** At its Demo rung a slice with a service now writes `try-it.json` beside its `quickstart.md`: the records its story needs, as the calls a browser would make, as a fixture user, with what an answer returned filling a later call. `make try` loads every slice's through the API — so a seeded record is one the app would have accepted — and the Try it card links each record it made, which is the only way into an app that has no list of them yet. One the service refuses is named on the card with what it said.

**Feedback from the board, back into the work.** After using the built app, a person says what it showed them from the Voyage tab: from the new Feedback card, from Try it's "What did using it show?", or from any slice's card, with that slice, trunk's commit and the page attached. Each message is kept as `docs/feedback/NNNN-<slug>.md`, and the board starts `make triage`, a headless session on any harness that splits it into items and proposes a route for each: a defect, a change to what was specified, new scope, something already planned, or a design note. Nothing moves until the person confirms, routes it differently, or drops it. Confirming hands the item to what already exists: new scope becomes an intake idea, a note goes under `## From feedback` in `docs/design.md`, and a defect, change or planned item is told to the slice's captain as `by: feedback`, which answers no park. A change to a slice still in flight asks whether to park it now or leave it until it merges. A capability waiting for its demo now has Accept and "Not yet: say why" on the card, and both are told to its stream as the person's verdict. `slipwai migrate` brings in `scripts/agents/triage.py`, `commands/triage.md` and the `make triage` target.

**`slipwai install` installs a target as readily as a language.** It asks the index what each name is and hands
it to that kind's own verb, so `slipwai install aws typescript` installs both — where it refused `aws is a
target, not a language` and named the command to type instead. A package's CI puts its siblings beside it with
this verb, so a language proved against a cloud can now take the cloud's released target package from the
chandlery.

**Catch-up:** nothing; `slipwai target install` is unchanged.

**Decisions clear only a park that was waiting on them.** The harbourmaster cleared any park of a slice whose questions were all decided, so a slice that had its answers and then parked on something else — waiting for another slice to reach trunk — was cleared two seconds later and run again too soon. A park is cleared by decisions now only where one of the slice's questions was still open when it was written.

**The strategy playbooks no longer say the method enforces what it does not.** Outside *How the method
carries it*, a sentence that claimed a check, a refusal or a field the method does not have now says what the team
or the agent does instead, or that the method does not check it yet; the map's rung names match the map.

**The strategy playbooks say what the method does, and what it does not do yet.** Each playbook's *How the
method carries it* describes the board, the draft, the gate and the programme as they now work, and closes with a
short list of what is not built. A strangler fig past its checkpoint is offered what it can change — a new
checkpoint, `End: partial`, or stopping — rather than a switch to itself.

**The PRD for an adoption's draft is chosen with the machine's file dialog.** The board's folder chooser
asks for a file where the answer is one, and the draft step's PRD field is that button rather than a path to type.

**Signing in brings a person back to the page they were on.** Keycloak returns the browser to the app's root, so opening a link to a record, being asked to sign in and doing so landed on the home page with the record gone. Every sign-in now carries the page it started from in OAuth's own `state`, set once in the manager `UsersProvider` gives the provider, so a screen that calls `auth.signinRedirect()` itself gets it too; the callback returns only to a path on the app's own origin, never to an address `state` names elsewhere.

**A standard project has a database: the standard profile asks `persistence` like the modelled one, and defaults
to Postgres.** A standard service was already on the state rung, the one that keeps current state, and every
language answers that rung with a repository port and memory, SQLite and PostgreSQL adapters — but the axis was
the modelled profile's alone, so a standard project could not have a store at all, and `--persistence postgres`
with `--profile standard` was refused. It is asked now, with Postgres preselected; `make verify` still needs no
Docker. And a quickstart answer for an axis your chosen profile does not ask is left out and said, rather than
ending the run on a refusal of a question nobody was asked.

**Catch-up:** nothing for an existing project: `migrate` replays the answers `project.json` recorded, and a
standard service recorded without one stays storeless. `/add-service` or a new project gets the question.

**The gate refuses what a decided strategy forbids, before it happens.** In an adopted repository
`check-convergence` now fails a feature specified before its strategy's new home exists (or, for a rewrite in a
new repository, specified in the old one), a commit that changes the code that was here after a strangler fig or a
rewrite was decided without a `Legacy-change: security|bugfix|seam|quick-win|build|characterise` trailer, a system
left as it is past its review date, and a capability the retirement ledger says *moved* with no *shadowed* row
before it. The ledger gains a table of transitional pieces — proxy rules, includes, bridges — and the programme is
not finished while one is live. A `"layout": "modular"` holds the boundaries between contexts in code that was
here without the layer rules, and the import gate runs through the ratchet there, so existing violations are a
baseline. The ratchet names the missing tool, not the directory the command ran in.

**Each strategy paces the programme its own way, and the board holds a strategy to its checkpoint.** In
place, a security fix comes ahead of ladder order and the platform moves one compatible combination per slice
(the runtime with the framework, ORM and namespace that must move with it); a strangler fig whose new home is
inside the deployable brings the old platform up as in place does; a system left as it is has its security floor
scheduled rather than only recorded. A rewrite gets the new-home step a strangler fig has, and a strangler fig
grown inside gets its modules-declared step. The voyage shows a strangler fig's or a rewrite's checkpoint, or a
left system's review, for the length of the programme, and once the date has passed puts the decision again:
carry on with a new date, switch to a strangler fig, or stop.

**An adopted repository is given a playbook for each change strategy.** `docs/strategies/` holds one per
strategy — leave it, in place, strangler fig, rewrite — saying what the decided one means for every step after it:
where a new feature is built, what the specification and the mock-ups show, what the gate refuses and the order of
the work. Beside them are the build floor every strategy starts with, and the target shape the system is moving
towards. `docs/change-strategy.md` now chooses between four strategies rather than three, and separates how traffic
moves from how much of the system moves.

**A strategy is decided with the lines its playbook cannot start without, and a modular monolith is a shape, not
a strategy.** Four strategies remain: leave it, in place, strangler fig and rewrite. An accepted ADR that names one
still decides, and now also says which of its required lines it is missing — where a new home lives, the target
shape, the freeze, and for a rewrite its case for one cut-over — and `check-convergence` says so. An ADR that decided
`modular-monolith` reads as a strangler fig whose new home is `inside` and whose target is modules in one deployable.
A system left as it is counts as finished only while its `Review:` date is ahead of it.

**An adoption takes its strategy's own steps before the first feature, and the board generates the new home.**
After the decision, the sequence on the voyage and in `slipwai adopt --next` now has the build floor and `smoke`
first, whatever the strategy, then what that strategy needs: for a strangler fig beside the old code or a rewrite,
the new home generated on the stack its ADR records — which the board does itself, `add-service` and
`add-frontend` each committed — or for a rewrite in a new repository the new project generated, after which the
voyage hands over to it; modules declared for a strangler fig grown inside; the behaviour to keep, `parity.md`,
where everything moves; and a risk register where the system is left. An ADR missing a line its strategy needs
keeps the decision as the step to take.

**The structure page leaves the method's own folder out, whatever it is called.** Only a folder named
`delivery/` was kept out of an application's module table, so a repository adopted under `adopt/` listed it
as code and `adopt --refresh` rewrote `survey/structure.md` every time.

**A Finder `.DS_Store` in the keel's `assets/` no longer breaks `generate`.** The walker every reader of the asset trees goes through already left out Python's `__pycache__`; a macOS checkout that has been opened in a Finder window carries a binary `.DS_Store` beside the toolkit's scripts, and reading it as text stopped `generate`, the conformance suite and fifty of the keel's own tests with a `UnicodeDecodeError`. It is left out the same way.

**Catch-up:** nothing. This is the keel's own tree and reaches no generated project.

**A slice's chip names the stage it is on, not the last one to leave a file.** The voyage read a slice's stage off what stages leave behind — `tasks.md`, `review.md`, a demo or merge line — and those move when a stage ends, so a slice through its tasks said `Implementing · 18/18` through its whole demo and review: twenty-seven minutes on hr-test-2's L18. The board now reads the stage its berth has open in `benchmark.json`, which `benchmark.py start` writes the moment a stage begins: `Demo`, `Review`, `Attack review`, `Mutation testing`. Between stages the evidence speaks, as before, and the order the captain carries slices on in is unchanged.

**The Voyage window has a console for asking the harbourmaster.** A button at the bottom-right of every tab opens a chat panel: ask why a fairway is waiting on you, what the fleet is doing, or what happened in the last hour, and a read-only session of your coding agent answers from the project's logs and the board's own fold of them. It can read and search files and nothing else — it cannot change a log, grant a request or clear a park, and it names the control on the board that does. The conversation is kept by the session, so a reload shows it again; `New conversation` starts another.

It needs Claude Code (`claude`) on the `PATH` of the shell that started the board, and says so where it is not. Each question is one agent call.

**Catch-up:** nothing in the project: the console is the board's, which is the keel's. Restart a running `slipwai bridge` after `slipwai upgrade` to get it.

**The board's console finds `claude` when the board was started at login.** Started by launchd, the board has
launchd's bare `PATH` and no `SHELL`, so the console looked for `claude` there, did not find it, and said there was
no `claude` on this machine. It now asks the account's login shell for its environment, once a conversation,
looks `claude` up on that `PATH` and runs it with that environment.

**Watch it work.** The demo hand records each example it walks in a browser, one WebM per example under `.slipwai/walks/<feature>/<slice>/` in the main checkout (`python3 scripts/agents/try_it.py walks` prints where), and the Try it card lists them by slice to open and watch. They are what a person sees before they have time to use the thing, and not evidence: the demo log still cites its screenshots.

**`/clearance` and `/claim` ask from the session what a person used to ask from a shell, and the guides show the slash command wherever a person types the step.** `/clearance` runs `scripts/agents/clearance.py` and reads back which slices may start and what each blocked one waits on. `/claim <fairway>` takes a fairway's claim for this machine, `/claim release <fairway>` gives it back, and `/claim` alone says who holds each. Both read and report; a refused claim is repeated, never forced.

The guides and the generated README now show `/verify`, `/verify <gate>`, `/cruise-status`, `/cruise-status <fairway>`, `/clearance`, `/claim`, `/draft`, `/cruise-settings` and `/add-service` where they used to show `make verify`, `slipwai fleet`, `python3 scripts/agents/…` or a terminal `make cruise-tell` as a step to type. A `make` target that a command, a stage or the board runs is still named as what runs underneath. `make test-docs` reads a `> /command` line in a transcript as a command typed into the agent: it runs what the command runs, holds the page's output to it, and holds the command's own page to running it.

**Catch-up:** `slipwai migrate` brings `commands/clearance.md` and `commands/claim.md`; run `make agents` so the harness projects them.

**The keel ships no browser app: a language package ships each frontend, and may ship frontends alone.**
`react-vite` moved into the TypeScript language package, and a language's `language.json` now declares the
frontends it ships in a `frontends` block — label, capabilities, what each feature adds, owns and depends on,
the files carrying a marked region, the styled baseline — which the keel and a project's pruner both read, so the
keel names no frontend and no file inside one. A package may ship services, browser apps or both: a
frontend-only family has `"backends": {}` and answers `browser_apps`, `npm_workspace`, `shared_code` and
`formatter`, and its browser app can be generated beside any backend outside the npm workspace. `--frontend`
offers what the installed languages ship, the first of them by default, and `none` where nothing does; a
frontend nobody ships is refused naming the language that would. `add-frontend` takes `--frontend` for a
project's first browser app. The contract is `docs/frontend-protocol.md`; conformance checks every frontend a
package ships, and `slipwai package new --kind language --parts frontend` scaffolds one that loads and generates.

**Catch-up:** `slipwai language upgrade typescript` before generating with `--frontend react-vite`; an existing
project's browser app is unchanged, and `slipwai migrate` gives its `scripts/backing-services.py` the frontend's
rows in place of the keel's.

**Folders on the board are chosen, not typed.** The interview's "Output parent" and the adoption tab's
repository open this machine's folder dialog, as the brief's folder already did, and the field shows the folder
it chose. Where the machine
has no such dialog, the field is typed as before. The dialog says which folder it is asking for, in words picked
from a fixed list by the field's name.

**A generated browser app's shell is a page, not a skeleton with a stray button.** Sign-in used to render in a bare `<header>` above the app, outside the styled shell, so the button sat unstyled in the corner with the real header pushed below it. The account controls now land in the shell's own header, at its right edge, through an empty `#app-account` slot the shell carries — `App` still needs no auth provider. Nav links are quiet until pointed at and mark the current page, and the footer says the project's name rather than describing the skeleton. The one thicker line is a `--mark-width` token, and the nav and account rules sit below the element rules they would otherwise be flagged against. `docs/design.md`'s *Keep the shell* now says the nav and footer are the project's to fill in.

**Catch-up:** `slipwai migrate` merges `App.tsx`, `base.css`, `tokens.css` and `auth/users.tsx`. A project that customised `App.tsx` conflicts at its nav links: keep your links, make them `NavLink` (with `end` on `/`), and keep `<div id="app-account" className="app-account" />` inside the header. If `tokens.css` is yours, add `--mark-width: 2px`.

**The claimed slice furthest along is carried on first.** When a captain has more claimed slices than slots, it ranks them by how far each got — a merge asked for, a demo, a review run, then the plan's artifacts on its branch — and the one nearest its merge takes the first slot. They went in claim order, and a slice one step from its merge request sat idle behind slices still planning.

**The browser app's dev server listens where it is told.** `vite.config.ts` reads its port from the app's own variable — `WEB_PORT`, or `WEB_PORT_<NAME>` for a second app — and is still pinned, with a clash still an error, on the port it was generated with otherwise. Try it is what tells it.

**Try it: the voyage's work, running, from one button.** The Voyage tab linked to `localhost:5173` whether or not anything answered, and `make demo` started an app nobody could use: the slices' flags off, the containerised service never told who may sign in, an empty database, and an agent's leftover stack already holding the ports. `make try` — and the **Try it** card that replaces the link — runs trunk's newest merge in a worktree of its own (`<project>-try`), on ports and containers of its own beside the fleet, with every flag the code reads switched on, the app on the host so a browser and the service agree on the sign-in server's address, and the local realm's users listed to sign in as. `make try-update` moves it to the newest merge keeping its data, `make try-fresh` starts its data over, `make try-stop` stops it; the card shows each, which flags are on with a switch for each, how far trunk has moved, and the merged slices' quickstart steps as what to try. The app outlives the board, as the fleet does. A project from before this has the old link until `slipwai migrate`.

**Try it says who to be for each example.** The card's example records are grouped under the person each slice's story signs in as, with their username and password beside the name; the fixture users no story uses are listed after them, for trying a refusal; each "what to try" entry says who to sign in as; and every link into the app opens in one tab, so the sign-in an app keeps per tab carries from one link to the next.

**Try it opens the seed door on Windows.** It handed `make` the given events' file as a Windows path, and the
shell `make` runs read each backslash as an escape, so the door was given a file that was not there and every
story with a `given` failed before its first step. And when a project has no door yet, Try it no longer promises
a TypeScript file whatever the service's language.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/try_it.py`.

**`/verify` runs the project's gates from the session and reads the result back.** It runs `make -k verify`, so one run names every gate that fails and not just the first, then says the verdict, quotes each failing gate's own line and what it asks for, and says what was skipped rather than passed. It reads and does not repair, and never edits a gate or a pinned record to make one pass.

The guides now lead with the slash commands wherever a person types the step — `/cruise`, `/cruise-status`, `/cruise-watch`, `/cruise-tell`, `/cruise-stop`, `/verify` — and no longer show a `make` target that `/sail` or the board runs for itself (`make arrive`, `make chart`, `make model`) as something to type. The generated README says `/cruise-stop`.

**Catch-up:** `slipwai migrate` brings `commands/verify.md`; run `make agents` so the harness projects it.

**In an adopted repository, `/verify` is where a red test suite is quarantined.** It says what quarantining
means — the failures listed are recorded as known, any new one still fails — and runs `make ratchet-tighten`
only when the person says to, so the decision is theirs and written down. `slipwai adopt`, its `--next` steps and
the adoption guides point there instead of at `make ratchet-tighten`, and say what the root `Makefile` include
gives — the gate from the root — rather than that `make verify` is one word.

**Catch-up:** `slipwai migrate` brings the new `commands/verify.md` and `docs/adoption.md`.

**The Voyage tab's bands are tabs.** The progress strip, what the board is running and what to expect stay at the top, and everything below them sits in its own tab: Work, Try it & feedback, Screens, Model, Fleet (showing how many things are waiting on you) and Next features. A band with nothing in it has no tab. The tab you had open is remembered in this browser and in the address, and a link into another tab, such as the strip's "Waiting on you", opens that tab first.

**The Waiting on you card is grouped by what a person has to do, and each row opens on its first sentence.** Everything waiting sat in one list of identical `stream · kind · long text` lines, so a question to answer looked like a note to dismiss. The card now opens with a one-line count and groups the rows as *Needs an answer* (questions and parks), *Read and mark read* (unread decisions) and *Notes* (a `told`, cleared with Done). Each row leads with its first sentence and the stream's name as a tag; the full text and the stream's lines are in the drawer as before. Nothing is asked of a person that a stream or the merge step can do itself.

**What each slice is doing, live.** The Voyage tab opens on a **Now** strip: a row per working slice with its stage, the sub-agent on it and its model, how long it has been at it, the last thing the slice said, and how long it has been quiet — the slice a person should look at first at the top. A working slice's card carries the same in one line, and its id opens a window of its own: a lane per sub-agent over the last hour, the feed in plain words, and what it has handed back. Four warnings say when to step in: a task far past the slice's usual, the same command failing three times running, nothing for eight minutes, and two slices waiting at once.

It is read from one log per slice, `.slipwai/activity/<fairway>/<slice>.jsonl` in the main checkout, never from a harness's transcript. `scripts/agents/session.py` writes it from the hooks it already answers — a sub-agent's brief as it starts and its commit as it ends, each command by the description its agent gave it, a command that failed — and `benchmark.py` a line as each stage opens and closes. What only the session can say, it says itself: `session.py say "<sentence>"` as it moves on and `session.py waiting "<on what>"` before a long wait, which is a command and so the same on every harness. Claude Code gets the whole set (`PreToolUse`/`PostToolUse` on Agent, `PostToolUseFailure`, `SubagentStart`); a harness whose hooks the registry has not verified gets the stage lines and the session's own sentences.

**Catch-up:** `slipwai migrate`. A slice session the captain starts after it writes the log; one already running shows "no activity log yet" until its next stage.

**Decision numbers, headless sessions and their servers work on Windows.** Reserving decision numbers locked with `fcntl`, which Windows does not have, so `ids.py` would not even import there; it now takes `msvcrt`'s lock on Windows. A session that has finished is ended with its whole process tree on Windows too (`taskkill /T`), where before only the session went and the servers it started kept running. Session logs show a file relative to the project whichever slash the path was written with. A stream's `because` in a model is written quoted in every example and hint, because a comma in an unquoted flow value starts a new key and the model stops parsing. And after a release candidate, the next release is still the candidate's number: a fix after `2.0.0rc1` is on its way to `2.0.0`, not `2.0.1`.

## 2.0.0rc1 — MAJOR

**A place a project is deployed to is a package now, the way a language and an extension already are.**
`slipwai package new --kind target <name>` writes one that this keel reads on the first try: a `target.json`
the catalog takes its row from, a `TARGET` object answering the target protocol, both stacks — the account's
and the service's — and the two scripts that apply them. `slipwai package check` runs a conformance profile
of its own over it: the declaration, the protocol, that both stacks are made of files the package actually
ships, and the same version rule every other kind is held to. A channel can list it, `slipwai search --kind
target` finds it, and `slipwai package release` and `register` build and publish it, all through the code
paths the other two kinds already used.

This is the protocol, not the clouds: `aws` and `azure` are still in the keel and still work exactly as they
did. What this buys today is that somebody can write a target package and have the keel tell them, locally
and without an account, whether it is one.

**Catch-up:** nothing. No project changes, and every existing package of either other kind is read as it
was.

**`import-surface.txt` now promises each kind of package its own list, and the gate reads a target package
against the target's.** The file carries a section per kind — `[language]`, `[target]` — and each has the
same ceiling of twenty: the number is about how far into the keel any one package may reach, not a budget
shared out between kinds. Nothing a language was promised has changed, and a list with no section header in
it still means exactly what it meant, which is the language's.

`check-structure` walks `packages/*/slipwai_target_*/` beside the language packages it already walked, and
refuses a target that imports a keel module the target section does not list — in both directions, as the
language surface is held: a line naming a module the keel has not got still fails the gate whichever section
somebody wrote it in.

The target section holds one line, `slipwai.target_protocol`. That is the module a target package has to
import to export a `TARGET` at all, and a line here cannot be withdrawn, so the rest of what a cloud needs
arrives when a cloud is a package and has been seen to need it.

**Catch-up:** nothing for a project. A language package maintainer need change nothing — the list a language
is held to is the same twenty modules it was.

**`slipwai target install` puts a cloud on the machine, and `slipwai target list|remove|check` are the rest
of the verb.** A target arrives the four ways the other two kinds do — a name looked up in the chandlery, a
package directory, a release file, or a git URL — and `--target <name>` offers it from the moment it lands.

The install is a stage, an **admission** and a rename, and the admission is what makes it a target's rather
than an extension's: the package's Python is imported and asked for `TARGET`, and a managed target is held
to every member the protocol requires. A cloud that cannot be imported, or that answers `shapes` with files
it does not ship, would otherwise be found out at `make bootstrap` — partway through an apply, with half a
stack already created in somebody's account. Nothing lands half-way: staged under a hidden name the loader
skips, admitted, then renamed into place.

**Catch-up:** nothing yet. A project generated before a target was installed does not offer it until
`slipwai migrate` is run in it, which is what the verb says when the install finishes.

**A target package in the package directory is loaded, and what it offers joins the menus.** A cloud is
found by the same walk that finds a language, read for its `target.json` without importing anything, and
imported for its `TARGET` only when a project is actually being written. Its row joins `targets`, the keel
answers it offers gain it among the targets they are offered under, what it provisions each of them as is
recorded against it, and the answers that are its own — a cloud's identity service, say — are declared into
the catalogue the way a language declares its frameworks.

A refused target is refused alone and in one line, so a second cloud installed beside a broken one still
generates projects, and the two faults that cannot be known on the publisher's machine — an axis or option
this keel does not declare, and a name something already holds — are said here rather than there.

**Catch-up:** nothing. A keel with no target package installed offers exactly what it offered before.

**AWS and Azure are packages now, and the keel names neither.** `slipwai target install aws` is what puts
AWS on a machine; until it is run, `slipwai generate` offers `none` and `existing` and nothing else, and the
answers only a cloud can provision — Cognito, Entra ID, Auth0, managed Postgres — are not in the menu
because nothing there could provision them.

Everything a project going to a cloud is given travels with that cloud: both stacks, the scripts that
bootstrap and deploy, the deployment drawing and the production decision record, the tools `./init` checks
for, the parts of the pipeline that are its own, the words its README section is written round, and what
`add-service` says afterwards. The keel keeps the shape around them — one apply at a time, apply then smoke,
production behind `AUTO_PROMOTE`, a rollback that re-applies the release before — so a third place to deploy
to is a package somebody publishes rather than a branch somebody adds to `generate`.

**Catch-up:** a project already generated on either cloud is unchanged and needs nothing. A keel upgraded
past this release will not generate another one until the package is installed: `slipwai target install aws`
or `slipwai target install azure`. `slipwai target list` says what is there.

**The keel names no place a project is deployed to, and a gate says so.** The last mentions of a cloud in
`src/slipwai/` were defaults, examples and prose — a matrix row planned against a cloud by name, a list of
managed-Postgres products, a docstring whose example was somebody's identity service — and each is now read
off the catalogue or said in words that are not a product's.

Eight lines still name a cloud, and none of them is a destination: a CI system or an infrastructure file
read off a repository being adopted, the format of a leaked access key, words people say about hosting, a
JDK distribution's image name. Each is listed with the reason taking the name out would make it worse, and
anything else fails the gate.

**Catch-up:** nothing. Nothing a project carries changed.

**`check-structure` now refuses a keel module that names a target package, exactly as it already refused one
that names a language.** An absolute import of a `slipwai_target_*` module anywhere in `src/slipwai/` fails
the gate, and anywhere means anywhere — a deferred import inside a function is still the keel knowing a
cloud, and it is the shape somebody reaches for when the top of a file is being watched.

Both rules are read off the one table the gate walks the packages by, so a kind of package the keel may not
name is refused the day it is declared rather than the day somebody remembers to add a branch for it.

**Catch-up:** nothing. No keel module names one today, so this changes no behaviour; it stops one from
starting to.

**Two machines can no longer run a captain for the same fairway.** A fairway is now claimed by a git ref,
`refs/slipwai/claims/<fairway>`, taken by a push that a second taker cannot win — which is an atomic
compare-and-swap on every forge there is, with nothing of ours running and no server to keep up. A captain
takes it before it writes a single line, and the machine that cannot take it is told **who holds it and
since when** instead of quietly appending to the same deck log through a second worktree. That was a merge
conflict in the one file the whole design promises will never have one, and where one side forced the ref
it was lines nobody could tell were missing.

Nothing is ever deleted: the ref is a chain of commits whose author is the machine and whose message says
`held` or `released`, so `git log refs/slipwai/claims/ordering` still answers *who had this fairway last
Tuesday*. A harbour with no `origin` takes the same claim locally, through the same compare-and-swap made
smaller, and says that it is local to this machine.

**You can take a fairway by hand, the same way:**

```sh
python3 scripts/agents/claims.py                     # who holds what
python3 scripts/agents/claims.py --take ordering     # and --release when you are done
```

**`held_by` in `story-split.md` is now rendered from those refs and written by nothing.** There were two
answers to *who holds this fairway* — a name somebody typed in that table, and a running process with a pid
file — and a third would have been worse than either. `make decisions` folds the column from the refs,
`make check-rendered` refuses a split whose cells say anything else, and a harbour with no forge renders
`—` and says why, because a claim no other machine can see routes nobody.

**Catch-up:** `slipwai upgrade` brings `scripts/agents/claims.py`. Take `held_by` out of your own hands:
run `make decisions` once and commit what it writes, or `make check-rendered` will refuse the names that
are in there now.

**The logs now actually travel between machines, and so does the work that is still in flight.** Both the
captain and the harbourmaster have run `git fetch origin refs/slipwai/logs/*` on every pass since the loop
existed, and nothing anywhere ever *wrote* those refs — the fetch was ceremony, a second machine saw none
of the first's lines, and getting one machine's log onto another was somebody with `scp`. The
harbourmaster now writes them.

**One ref per writer, and nothing is ever merged into one file.** A deck log's writer is whichever captain
holds that fairway, so it travels as `refs/slipwai/logs/<fairway>`; a harbour log's writer is that
machine's harbourmaster, so it travels as `refs/slipwai/logs/harbour/<machine>`. Each has exactly one
writer and neither can conflict. **A push that is not an append is refused by name**, because a log whose
ref holds lines the local file does not is a log that is about to drop them with nothing saying which —
and that is the one failure in this design you cannot recover from. The same rule holds on the way in, so
a ref and a file that disagree about their shared past leave each other alone rather than one quietly
winning.

**A claim now lapses, and the half-finished slice comes with it.** A captain killed outright never
released its claim, so a closed laptop parked a fairway until somebody ran `claims.py --release` on a
machine that might be switched off. A claim held by a machine nothing has been heard from for its lease is
now taken over — and because a captain holds no credential and a slice branch lived only on the machine
that built it, the harbourmaster also pushes each fairway's in-flight branch every pass as
`refs/slipwai/wip/<fairway>`. The taking captain brings that branch into its own berth and re-dispatches
`/sail`, which enters at the first incomplete stage: a machine four rungs into a slice is carried on from
rung five rather than started again. A lease without the branch was rejected outright, because a takeover
that silently discards four rungs of work is worse than a fairway that stays held.

**The lease is derived, not chosen.** It is twice the longest stage budget, so a captain that writes
nothing for `stage_bound` ends that stage itself before any lease could reach it — the guarantee falls out
rather than being asserted — and it moves with the telegraph for free, because every stage budget is
scaled by the position you ring. Liveness is judged on the later of the pushed log and the local one, so
more evidence of life only ever makes a lease *less* likely to fire.

**A new deck-log line says where a stream changed hands:** `taken-over`, carrying the slice and the
machine it came from. It is the one thing in a fairway's history a later reader cannot work out from any
other line — two machines' work in one chain, with nothing saying where the join is.

**See what has travelled:**

```sh
python3 scripts/agents/travel.py     # every log ref, and every in-flight branch
```

**Catch-up:** `slipwai upgrade` brings `scripts/agents/travel.py`. Nothing to run and nothing to change: a
harbour with no `origin` goes on exactly as before, and one with a forge starts pushing on its
harbourmaster's next pass.

**The harbour log is one file per machine now, folded into one history on read.** "One writer per harbour"
is unambiguous with one machine and means nothing with three: three harbourmasters appending to
`.slipwai/logs/harbour.jsonl` is the same conflict in the same shared file that the deck logs were split up
to avoid, and electing one of them would need an election — and the elected one could not push another
machine's in-flight work anyway, because berths are local. So each machine writes
`.slipwai/logs/harbour/<machine>.jsonl` and every reader folds the lot by the instant each line records.
The single writer is removed rather than elected. Your existing `harbour.jsonl` is left exactly where it is
and read alongside the new ones, because a migration that moves a log is one that can lose a line.

**The merge is the one thing that genuinely needs a decider, and a ref is the decider.** A harbourmaster
takes `refs/slipwai/merge` before it rebases and gives it back afterwards — the same compare-and-swap a
captain uses to claim a fairway, so two machines never rebase onto one trunk at once and the one that loses
the race waits rather than racing. A machine still waiting when `wait_bound` runs out says which machine
has been merging and since when, and names the command that frees a ref a dead machine left behind.

**Catch-up:** nothing to run. `slipwai upgrade` brings the scripts; the first pass each machine makes
writes its own log, and the board shows all of them together from then on.

**A berth's database is named after its machine as well as itself.** `app_orca` is now
`app_<machine>_orca`, so two people whose harbours point at one database server cannot allocate the same
database — which they could before, silently, with the failure arriving as a migration that dropped
somebody else's table. Nothing has to be configured to stop it; the collision is gone from the arithmetic
rather than refused by a check.

Ports are unchanged and deliberately so: a port is reachable from one machine, so two machines' blocks are
not in the same space at all and putting the machine into them would waste the arithmetic that makes a
block safe. `collisions()` now compares ports within a machine and databases across all of them, so handing
it two machines' berths is the check that the machine in the name does what it is there for.

**Catch-up:** a berth that already exists keeps the database it has until you remake it — `slipwai berth
remove <name>` then `add` — and nothing forces you to, because a harbour alone on its database server was
never colliding with anything.

**`slipwai package plugin <directory>` writes a Claude Code plugin, so `/sail` can be installed without
generating anything.** Until now the delivery material was files in a generated project — `commands/`,
`skills/`, `agents/` — and reaching it meant having a project to reach it in. The verb renders the same
material into `.claude-plugin/plugin.json` and the three directories beside it, and a person with nothing
but a checkout of their own code installs it and has the loop. `--profile event-modelling` renders the
modelled catalogue instead of the standard one.

**The plugin is rendered, never kept, so the two routes cannot say different things.** Every file comes out
of the same function `./init` calls for the same path: `commands/sail.md` is `command_files`' answer, the
agent types are `agent_files`', and the skills are the toolkit's own. There is no second copy of a command
anywhere, which is what the slice was for — two install routes each carrying their own `sail.md` would be
two live answers to what `/sail` says.

**Two things a plugin cannot carry, and it says which.** The four skills written around a language's own
code — `domain-driven-design`, `event-sourcing`, `hexagonal-architecture`, `testing` — are left out whole,
because their prose is built from example markers a *language package* answers and a plugin is rendered
with no project to ask. And `skills/run-the-app`, which names a project's own applications. Everything else
in the catalogue ships, unpruned: a project withholds a skill its answers say it cannot use, and a plugin
has no answers to withhold on.

**The hooks run only where there is a project to run them in.** `hooks/hooks.json` carries the same points
and the same verbs as a generated project's `.claude/settings.json`, so there is still one control plane —
but a plugin is installed once and used in every directory a person opens, most of which are not projects.
Each command therefore runs `scripts/agents/session.py` only where that file is; where it is, the script's
own exit status is what the harness sees, so a guard that refuses a tool call still refuses it.

**Catch-up:** nothing. An existing project keeps writing the same files from the same functions; the plugin
is a second door to them, not a change to what is behind it.

**`slipwai mcp` serves the read side as MCP tools, so the agent can ask the harbour what is waiting.** Until
now the board was something a person read in a terminal beside their agent, which meant the agent found out
what was blocked by having somebody copy a board from one window into another. Six tools now answer it
directly: `fleet` (the board), `stream` (one fairway's deck log), `inbox` (only what is waiting on a
person), `clearance`, `check-chart`, and `tell`.

**`tell` is the only one that changes anything, and it is the write the bridge already allows.** It goes
through the same function the page does, so the `told` line an agent writes into a stream's deck log is the
line a person typing into the bridge would have written — same fields, same file, read by that fairway's
captain at its next boundary. Nothing here allocates a berth, rings the telegraph or writes the harbour
log; those are the harbourmaster's and a second route to them would be a second control plane.

**The answers are the same fold, not a second one.** `fleet` is literally what `slipwai fleet` prints and
`stream` is what `slipwai fleet <stream>` prints. `clearance` and `check-chart` run the project's *own*
scripts rather than reimplementing them, so a project whose gates have moved on gets its gates' answer and
not the keel's memory of it. A gate that fails comes back as an error result carrying what it said, which
is the thing the model has to read.

**It needs nothing installed.** Newline-delimited JSON-RPC on stdin and stdout, written against the
standard library, the way the bridge is three routes of `http.server` and nothing else. A harness starts it
as a child process: `slipwai mcp --root <project>`.

**Catch-up:** add the server to your harness's MCP configuration — `slipwai package plugin` writes that
configuration for Claude Code. A directory that is not a harbour is told so by name rather than drawn as an
empty board.

**`slipwai package harness <directory> --harness <key>` lays the same material where a harness that is not
Claude Code reads it.** Claude Code gets a plugin, which is its own mechanism and nobody else's; every other
harness installs material by having files in the right places, and `registry.json` already declares where
those are for thirty-six of them. The verb writes the skills, the commands and the agent types at that
harness's own paths, in its own command extension and its own argument placeholder, and writes its
project-scoped MCP configuration pointing at `slipwai mcp`.

**One renderer, one row per harness.** There is no per-harness code anywhere: every answer comes out of the
registry row, so a thirty-seventh harness is a row and nothing else. A test walks all thirty-six, renders
each, and holds every file it produced to a path that harness's own row declares.

**Codex reads commands from `.codex/prompts` now.** Its row said it had no commands directory, so every
command reached it through the commands-as-skills fallback. The row now names the directory, which means
`./init` installs `/sail` there too — the same change, in one place, reaching both routes. A Codex project
written before this keeps what it has; re-running `./init` moves it.

**What a harness cannot be given, it is told it cannot be given.** Gemini's commands are TOML and Goose's
are YAML, which `./init` renders inside a project where there is one spelling and not two; Hermes reads its
skills from the person's home rather than the project; twenty-nine harnesses have no project MCP file
anybody has verified. Each of those is a line the verb prints, naming what the harness reaches it by
instead, rather than a file quietly missing.

**Catch-up:** `./init --integration codex` or `make agents` moves an existing Codex project's commands into
`.codex/prompts`. Nothing else changes for any other harness.

**`docs/reference/install-routes.md` says which of the three ways of installing the delivery material is
supported: `./init` in a project slipwai generated or adopted.** The Claude Code plugin and the per-harness
material are conveniences, and each says so on its own part of the page rather than in one caveat at the
top. When a convenience disagrees with a generated project, the generated project is right and the
convenience is the bug.

**The reason is where the gates already are.** `make verify`, `make test-docs` and the conformance suite
all run against generated projects. Nothing drives a slice through an installed plugin, and nothing can
prove per-harness material without the harness — `registry.json` still records `proven: false` for every
one of the thirty-six.

**The page says what each convenience cannot carry**, which is the part a person needs before they pick
one: a plugin has no project to ask for a language, so the four skills written around a language's code are
not in it; a harness whose commands are TOML gets none, because `./init` renders those inside a project
where a stage's model resolves.

**And a gate keeps the page honest both ways.** `tests/test_install_routes.py` holds the page to the routes
the keel actually has — a route it does not name fails, and so does one it names that does not exist — and
holds each convenience to being *rendered from* the supported route rather than maintained beside it. Both
verbs print the page, so somebody using a convenience is told it is one.

**Catch-up:** nothing to do. If you install by a route other than `./init`, read the page before you file a
difference as a bug.

**The captain and the harbourmaster are agent types now, with briefs of their own.** `agents/` shipped
eleven types and every one of them was a delegate *inside* a slice — the shipwright, the quartermaster, the
lookout. The two roles the glossary defines as *running* the loop had no brief at all, because they were a
Python programme. `agents/drive-captain.md` and `agents/harbour-harbourmaster.md` are what is left when the
programme goes: a loop narrated by Python is not native to a harness, and a loop a persona drives is.

**Each says what it may not do, which is the half that matters.** The captain holds no credential and asks
for anything outside its berth with a `request` line; it never merges to trunk; it never writes
`.slipwai/logs/harbour.jsonl` or another fairway's deck log; it does not decide a product question. The
harbourmaster is the only writer of the harbour log, never writes a captain's, drives no slice, and **is not
a merge queue** — the glossary's own words.

**The captain's log vocabulary is the keel's, not a paraphrase of it.** Every deck-log kind the keel has is
in the brief with the fields it carries, held by a test against `logs.DECK_KINDS`, because a captain that
invents a kind writes lines the board refuses to fold and then believes it reported something.

Both are projected into every harness's own agent location by the same projection as the other eleven, and
both travel in `slipwai package plugin` — so a session that has the material has the two roles that know
what to do with it, rather than a persona somebody has to remember to paste in.

**Catch-up:** `slipwai migrate` writes the two new files into `agents/` and re-projects them. Nothing you
have is replaced.

**The way you start a project here can be written down once and given a name.** A quickstart is one file
holding the languages a project wants installed, one answer per axis, and the extensions it elects.
`slipwai quickstart save <name> --suits '<a sentence>'` writes what the project you are standing in
actually has; `slipwai quickstart show <name>` says in plain words what it would do before it does any of
it; and `slipwai generate <project> --quickstart <name>` gives those answers to a new one. A name is looked
up in `~/.slipwai/quickstarts`, and a path is read where it is, so a team's own can live beside their
repository.

Every answer it gives is a flag you could have typed, and a flag you do type wins: the generation prints
each one it filled in, so the transcript shows what was chosen on your behalf. A quickstart names its
packages by range rather than by the version that happened to be installed the day it was saved, and one
that names a package this machine has not got is refused with the command that installs it.

**Catch-up:** nothing. An existing project gains nothing and loses nothing; stand in one and run
`slipwai quickstart save` to turn it into the way you start the next.

**`slipwai generate` now offers your quickstarts before it asks anything about languages or storage.** The
first question is *start from one of these?*, and each row is the sentence that quickstart says about the
product it suits — not the packages it names, because the person this helps most is the one who has never
heard of a chandlery. Choosing one answers the foundation, the target, the language, the browser framework
and every axis at once, and prints each answer against the flag that would have given it, so you can see
what was chosen on your behalf.

Declining is one keystroke: the first row is "ask me every question", it is the default, and there is
deliberately no default quickstart. If you have never saved one, nothing is asked at all and the interview
is exactly as it was. A quickstart whose packages this machine has not got is shown as not ready, with the
command that installs them, rather than quietly left out of the list.

A project generated from a quickstart carries `.slipwai/quickstart.json`, and its `./init` elects that
quickstart's extensions from it instead of showing the extension menu — `./init --extension <key>` still
wins, and still adds one later.

**Catch-up:** nothing.

**A quickstart is a package now, so an organisation can publish its own.** `kind: quickstart` goes through
the chandlery beside the languages and the extensions: `slipwai search --kind quickstart` lists what is
published, `slipwai show <name>` says what one would install and elect, and `slipwai quickstart install
<name>` fetches it — after which `slipwai generate <project> --quickstart <name>` works with nothing else
set up. The publisher's verbs are the ones they already know: `slipwai package new --kind quickstart`,
`package check`, `package release` and `package register`.

`package check` on a quickstart runs no conformance suite, because there is no code in one. It answers the
two things that matter instead: that the document reads, and that every package it names is named by a
**range** rather than by one version. A quickstart that pinned `==1.2.3` is refused — published, it would
hold every team that installed it to the afternoon it was written, and the first thing anyone would do is
edit the file, at which point it has stopped being a shared decision.

**Catch-up:** nothing. `slipwai search --kind quickstart` shows whether anyone has published one where you
are looking.

**The question about letting an extension refuse a tool call is asked once per quickstart, not once per
project.** If the quickstart you generated from already records a yes for a guard, `./init` allows it and
asks you nothing: you answered that when you wrote the quickstart. If an extension has *gained* a guard
since, you are asked about that one, named on its own, and the agreement you already gave stands whatever
you say about the new one.

A project generated from no quickstart is asked about everything, exactly as before, and silence is still
no: `./init` run with nobody at a terminal agrees to nothing new.

**Catch-up:** nothing. `python3 scripts/extensions/guards.py --elect <keys>` still allows an extension's
guards by hand in a project that is already set up.

**There is a worked quickstart to copy, called `typescript-ui`.** TypeScript on both sides, Event
Modeling, a React browser app, Postgres, and `codegraph`, `uipro` and `ux-gates` elected. It is in
[docs/reference/typescript-ui](../docs/reference/typescript-ui/), with the reasoning beside it, and it can
be installed from a checkout or published to a channel like any other package.

**It is an example and not a default.** Nothing installs it, nothing offers it until you do, and
`slipwai generate` still opens with *ask me every question*. A default quickstart would be a default set of
third-party extensions chosen for every project anybody generates, and this keel does not choose those. Run
`slipwai quickstart show typescript-ui` before using it: it prints every answer it would give, including
that it carries an agreement for `codegraph` to refuse a search.

**Catch-up:** nothing. `slipwai quickstart install docs/reference/typescript-ui` from a checkout, then
`slipwai generate bookings --quickstart typescript-ui`.

**There are five more worked quickstarts to copy, one per shape of project.** `laptop-trial` (Python,
SQLite in a file, nothing to install or log into), `aws-customer-product` (Python and React on AWS, Postgres,
two Cognito pools), `azure-staff-service` (Java on Spring in an Azure subscription, Entra ID, no public
sign-up), `existing-platform-service` (Go joining a platform somebody else owns and provisioning nothing) and
`internal-tool` (TypeScript either side under the standard profile). Each is a directory under
[docs/reference](../docs/reference/) with the reasoning beside it, and each installs from a checkout or
publishes to a channel like any other package.

**They are examples to copy, and not defaults.** Nothing installs them, nothing offers them until you do, and
`slipwai generate` still opens with *ask me every question*. Five quickstarts shipped as defaults would be
five sets of answers chosen for every project anybody generates, which is the thing 13.5 declined to do with
one. Run `slipwai quickstart show <name>` before using one: it prints every answer it would give, and every
one of those answers is a flag you could have typed instead.

**The gate is the part that lasts.** `tests/test_shipped_quickstarts.py` holds every directory shipped here
to parsing through the keel's own reader, carrying a `suits`, naming its packages by range rather than by
pin, and naming only answers the catalogue offers — under the profile that asks for them and the target that
can carry them. `internal-tool` is the case that proves the last clause: under `standard` neither
`write-model` nor `persistence` is a question, so it names neither, and a quickstart that named one anyway
would be offered in the menu and refused at generation.

**Catch-up:** nothing. `slipwai quickstart install docs/reference/<name>` from a checkout, then
`slipwai generate <project> --quickstart <name>`. The two cloud ones need their target first —
`slipwai target install aws` or `slipwai target install azure` — because a quickstart names languages and
extensions and cannot name a target, so neither is greyed out in the interview on a machine without it.

**`slipwai` typed on its own now opens the board instead of printing a usage message.** The verb that needs
no argument is the one that shows you where you are: your fleet, folded from the logs, in a page. In a
directory that is no project it opens anyway — empty, with the two things you can start from there, so
somebody who has just installed this and knows nothing else has somewhere to go. `slipwai --help` is what
prints the verbs now, and every one of them is reachable exactly as it was.

Run from a script it is unchanged. A standard input that is not a terminal, and `--no-browser`, print the
same usage message they always did: a tool run without a person has nobody to show a page to, and a server
it could not see would be worse than the list it expected.

**Catch-up:** nothing. `slipwai fleet` and `slipwai bridge` are the same commands they were.

**A project can now be generated from the board.** The interview `slipwai generate` asks in a terminal is a
page on the board as well: the same questions, in the same order, with the same options and the same
refusals, because both faces read `catalog.json` rather than writing the questions down. Answer the ones
that decide the others — where it goes to production, which language — and the rest are asked again from the
catalogue, so the page never offers a combination the generator would turn down.

What it is held to is not that the two descriptions agree. A gate drives the terminal interview with every
question answered by its default, generates the same project from the board, and compares the two trees file
for file; a default the page disagreed with would show up as a different file. Generation itself is still
the verb — the board runs `slipwai generate` with the flags your answers come to, so there is one path into
a written project and not two.

**Catch-up:** nothing. `slipwai generate` in a terminal is unchanged.

**The board can adopt a repository you already have, and it shows you the list first.** Point it at a
directory and it reads the tree: every directory that builds, with the file that gave it away, where CI
runs, where the schema is versioned, how a change reaches production today. Under that is the thing a
terminal cannot do well — every path adoption would add, and every file of yours it would add to, named
before a single byte is written. Nothing happens until you press Adopt.

Looking is a read and leaves the repository exactly as it was; a directory that is not a clean Git
repository without a `project.json` is refused where the list would have been, as the verb refuses it, and
before the tree is surveyed rather than after. Adopting runs `slipwai adopt` itself, so what lands is the
one commit that command has always made.

**Catch-up:** nothing. `slipwai adopt` in a terminal is unchanged.

**The board is one page whatever started it.** The fleet, starting a project and adopting a repository are
three tabs of one server on one port, each with a URL you can keep and come back to. `slipwai bridge` opens
it at the board, `slipwai fleet --page` does the same without giving up the printed board it has always had,
and `slipwai` on its own opens it as it did before.

**And none of them starts a second one.** A verb run while a board is already serving opens a tab on that
board instead of binding a rival on another port — two servers each sure they were the board was a real way
to end up looking at a stale page and not knowing it. The published read-only copy has no tab bar, because
it is one file and a link to a route it does not carry would be the two copies disagreeing.

**Catch-up:** nothing, with one thing worth knowing: `slipwai bridge` now opens your browser as well as
serving. Where there is no browser to open — a server, a container — it serves exactly as before and prints
the URL.

**The board has a Packages tab: what this copy has, what the chandlery offers, and a button that installs
one.** Languages, extensions, targets and quickstarts, a table each, with the installed ones first and a
version against every row — so finding out that a package exists no longer means knowing that `slipwai
search` exists. A row whose newer release is published says so beside the one you have.

**It installs through the verbs and not around them.** Pressing Install calls the same function `slipwai
language install` and `slipwai extension install` call, so a package is staged, hashed and admitted the one
way, and what the page prints is what the terminal would have. A channel that cannot be read is said above
the rows rather than instead of them: what is installed here is still listed, because a short listing that
does not say it is short is how somebody concludes a package does not exist when a mirror was down.

**A publisher is accepted on the page, deliberately.** An extension, a target or a quickstart from a
publisher this machine has not accepted carries a tick-box naming them, and the install is refused until it
is ticked — the same question `--accept-publisher` asks in the terminal, asked where the person already is.
A language's row has no box, because nothing on the language path asks.

**Catch-up:** nothing. `slipwai` or `slipwai bridge` opens the board; the tab is on it. The published
read-only copy has no tab bar and does not serve the route, which is unchanged: it is a file on a Pages
site, and a page offering to install something onto the machine serving it would be the two copies
disagreeing about what they are.

**The board installs as an app.** Chrome and Edge now offer to install it — there is a button beside the
theme toggle, and the browser's own offer in the address bar — and an installed board opens in its own
window from the dock or the Start menu, with no address bar and nothing to type. For somebody who never
wanted a terminal, that is the difference between a tool they can open and a command they have to remember.

**It cannot start the server, and it says so rather than failing like one.** The board is a server on your
own machine and installing a window did not install that, so when nothing is listening the installed window
gets a page saying exactly that, with the one word that starts it — instead of the browser's own connection
error, which tells a person who does not open terminals nothing they can act on. That page is the only thing
kept offline: everything else goes to the network every time, because a dashboard is a fold of files that
change under it and a cached board would be the one view that is a memory rather than a reading.

**Catch-up:** nothing. Open the board and press Install, or use your browser's own install control. The
published read-only copy is unchanged and offers none of this: it is a file on a Pages site, and an offer to
install a board that is not yours would be the two copies disagreeing about what they are.

**A fifth slice status, `observed`: what the code already does, and the model did not design.** A
repository the method was installed around was designed — just not here. Its order handler, its status
columns and its jobs are somebody's design, and a model that records them as `implemented` claims the
method authored them. `observed` is the honest word for them.

It carries `code` and `gwt` that point at what is already there, and they must exist: a slice claiming to
record real behaviour with nothing to point at is a guess wearing a status field.

It is exempt from `model-matches-code`, and that is why it is confined to a service `project.json` records
`"generated": false`. Nothing the keel did not write contains `OrderPlaced` until a slice raises it — the
names in an `observed` slice are business facts somebody read *off* the code, not identifiers in it. On a
generated service that exemption would be a way of never being asked whether the model and the tree still
agree, so `check-model` refuses it there by name: if it is built it is `implemented`, and if it is not
built yet it is `planned`.

It is on the timeline and it is not work. A later slice may `reads` what it sets — that is the join, and
the reason the model is global rather than one per feature — but `/sail` never offers one. Its marks are
set by the code existing, so anything steering by them is cleared the moment the chart is drawn, and no
captain is sent to build what already ships. The move from `observed` to `implemented` is a slice of work,
not an edit to a field.

**Catch-up:** nothing. The status is new, so no existing model uses it.

**A cross-service `reads` from a state-stored service is refused until that service says how it
publishes.** On the `state` rung an event is modelled always and emitted only where something reads it.
Within one service that reader is reached by a call the use case makes — the `pcr` frame — and no message
is sent at all. The moment the reader is *another* service, there is no log for it to subscribe to: the
event is raised in process, lost on the one failure that matters, and the model names a mark nobody can
consume.

`check-model` now says so, naming the producing service rather than the slice that noticed, because it is
the producer's rung that has to move. It is cleared by recording how that service publishes, on its own
deployable in `project.json`:

```json
"billing": { "kind": "service", "eventSourced": false, "publishes": "outbox" }
```

`outbox` is the events written to an outbox table in the same transaction as the state write, which is
what T023 builds. `bus` and `cdc` are there because a project that already publishes some other way should
name that one: a second mechanism beside a working one is what this rule is trying not to cause. The field
is absent on every service the keel generates, and stays absent until something reads the event — nothing
asks for it at `./init`, because until then it has no answer.

Not asked on the event-sourced rung, where the log is the publication, and invisible to `make chart`: the
rendered chart of a model is the same whichever rung either of its slices is on.

**Catch-up:** nothing, unless `make check-model` now refuses a model it passed before — in which case the
refusal names the service, and the answer is the `publishes` line above once that service has the outbox.

**Adoption stops selling Event Modeling and event sourcing as one thing.** `docs/change-strategy.md`'s *Be
honest about the event model* opened by saying the generated method carries the two as a bundle, which is
exactly the claim phase 15 exists to retire. It now says the sharpened rule — the model is the same on
every rung, and the rung is a separate decision taken per service and recorded in `project.json` as
`eventSourced` — and it names the honest answer for a capability that has just moved out of a legacy
system: rung 2 of the ladder, in-process events, `--write-model state`, no genesis event, with the data
arriving by change data capture or an outbox. A genesis event is named under `--write-model events` and
only there, because it is the thing that makes a log's first entry honest rather than backfilled.

**`/strangle` asks for the freeze before the first capability moves.** A strangler fig grows beside a
system that is standing still; one that keeps gaining features is a side-car that drifts, and the
retirement ledger cannot show it. So the command now asks for the agreement — no new features in the legacy
system, bug fixes only, no schema changes — recorded on the strategy ADR as `Freeze: agreed — <who, when>`,
or recorded as `Freeze: absent — <what is done instead>` where nobody will agree to one, which is an answer
and not a failure. `/strangle` says where it stands today, refuses the first capability on silence, and
invents neither answer. `/strangle`'s *Decide the new home* now asks the rung too, before `add-service`
runs.

**A wrapped application's rung is recorded only by a person.** `slipwai adopt --confirm <name>
--write-model events` records it, with `confirmed` provenance, and `/ground` asks for it — but only of the
candidates whose own dependency manifests name an event store, which the survey now reads per buildable
directory and proposes on the candidate. A candidate the survey proposed `events` for and somebody
confirmed in silence records nothing, and `eventSourced` stays false: a log nobody vouched for is a guess
wearing a fact's clothes. `/survey`'s event-model section now says the code that was already here is an
external system *or* a state-stored service of this project, by whether anybody has modelled its behaviour
or only read what it emits.

**No persistence row joins the convergence map.** Every row on that map has one top every repository should
climb to, and a rung has none — a service that honestly is field updates is finished at `state`. The map
stays nine rows; `project.json` is the rung's record, per deployable.

**Catch-up:** nothing to run. `/survey` rewrites the pages from the record, and a repository that has
already adopted gains the questions on its next one.

**A language family can supply the browser app now, instead of the keel being the only place one can come
from.** A family that answers `npm_workspace` may also answer `browser_apps`: which browser apps it writes,
by the name `--frontend` is typed as, each one the directory its material is copied from. The keel reads the
material through that record wherever it comes from, so a frontend is no longer a directory the keel knows
the path of — and a family's own wins a name the keel also carries, because the family ships the workspace
lock that resolves the app it ships.

This is the contract, not the move: `react-vite` is still inside the keel, still the default, and generates
exactly the project it generated before. What it buys today is that somebody publishing a language package
can ship a browser app with it and find out locally whether the keel can read it — a family that reaches
outside its own directory for one, lists a record under a name it does not answer to, or offers a browser app
without declaring the workspace that holds it is refused at load, naming the package.

**Catch-up:** nothing. No project changes, and a language package that answers nothing new loads as it did.

**The order your slices run in is now something the split proposes and you confirm, rather than something
the ids happened to spell.** The order of `chart.yaml`'s `slices` block has always been the order every
captain takes them in — the ready set is in it, and so are the merges inside a fairway — but nothing ever
said so, and on the event-modelling profile the renderer sorted the rows by id, so a project whose billing
slices sorted above its ordering ones ran them in that order for no reason anybody had given.

The split now has an `## Order` step. `python3 scripts/agents/clearance.py --order` prints every slice in
the order the chart currently holds with what that position is read off — what holds it, how many siblings
steer by what it sets, and where it falls in its capability — and the stage puts an order to you with a
reason per row, the way `/chart` proposes fairways and marks. Three things are not preferences and are held
as rules: nothing goes above what sets the marks it steers by, a capability's slices stay together, and the
walking skeleton goes first. Under `/cruise` it is an ordinary decision, taken here under
`decide: recommended-first` and delegated under `decide: skipper-always`.

On the event-modelling profile the order now comes from `model.yaml`'s own list order, which is what the
split agreed, and `make check-chart` refuses a chart whose rows are in another order than the model's. The
same rows in two orders are two answers to what runs first, so a reordered model is drift now, where the
renderer's own documentation used to say it was not.

**Catch-up:** run `make chart` once on an event-modelling project, then commit the result. Your chart's
rows are in id order from the old renderer, and the gate now reads that as disagreeing with the model
wherever the model lists them differently. On the standard profile nothing changes until your next split,
which will propose an order instead of writing one in passing.

**You can say which stream goes first, and change your mind while the run is going.** A project with more
fairways than berths has always had some of them waiting, and which ones were lit was wherever each
fairway's first slice happened to fall in the chart. Now the order of `chart.yaml`'s `fairways` block is
the priority: the fairways at the top are the ones whose captains are lit, and when slots are scarce a
ready slice in an earlier fairway takes one ahead of a later fairway's. Inside a single fairway nothing
changes — the split's order is still the whole rule, which is what keeps merges predictable.

`slipwai telegraph --set fairways=billing,ordering` moves a stream up without stopping anything. It moves
the names it holds to the front and leaves every other fairway behind them in the chart's own order, so a
stream is never parked by a setting that forgot to mention it, and a name the chart has not got is refused
while you are still there to see the typo. Ringing a position does not reset it: a run you slowed down at
four o'clock has not changed its mind about which stream matters.

A captain that drops below the lit line finishes the slice it is on, writes a `yielded` line naming the
fairway that displaced it, and exits. It never abandons claimed work: a slice being carried over from an
answered park, or a fix owed to a red trunk, is finished first. The harbourmaster lights the fairway that
came above the line on its next pass, so a reorder takes effect on a run that is already going rather than
needing everything stopped and cast off again. `slipwai fleet relight` does the same by hand.

**Catch-up:** nothing, unless you want it. With no `fairways` in `harbour.json` the order is the chart's,
which is the order your split already agreed. On the event-modelling profile run `make chart` once so the
block is rendered in the model's order rather than alphabetically.

**Languages are packages, and the keel ships none.** Version 1 carried Go, Python, TypeScript, Java,
Spring and Quarkus inside the wheel, so a fix to one was a release of all of them and nobody outside the
repository could add a seventh. Each is its own repository and its own release now, installed from the
chandlery:

```sh
slipwai search              # what there is, of either kind
slipwai install go          # into ~/.slipwai/packages/
slipwai language list       # what you have, and what is offered
```

A package declares what it answers in `language.json` and answers the backend protocol in Python the keel
imports from its own directory. One that cannot load is refused **by itself**, in one line naming the
package, the directory and the fault — the others still load, and a verb still runs.

**Catch-up:** `slipwai migrate` in each project installs the languages that project's services are written
in. Until you run it, nothing changes.

**Extensions are packages too, and the three the keel carried have left it.** `codegraph`, `uipro` and
`ux-gates` lived in `catalog.json`, so every project generated carried the description of three dev tools
whether or not anybody wanted them, and a fourth meant a commit to the keel.

```sh
slipwai extension install codegraph    # or a directory, a release file, or a git URL
slipwai extension list                 # what is installed, and what each attaches to
slipwai hooks                          # the moments an extension may attach to
```

An extension's entry point is held to six obligations, each of them a failure somebody had: idempotent,
non-fatal, marker-fenced projection, a gate for state that can go stale, a recovery command on every
failure path, and merging rather than overwriting what a person hand-edited.
`python -m slipwai.conformance --extension <dir>` runs them against a scratch project.

**Catch-up:** `slipwai extension install <key>` for the ones you used, then `slipwai migrate` in each
project so `./init` offers them.

**One chandlery, several channels, and a publisher's four verbs.** An index lists packages of both kinds,
each entry declaring its kind, its publisher, a signature field, a description and tags — so
`slipwai search postgres` finds whatever will talk to Postgres for you, whichever language it is in.

`SLIPWAI_CHANDLERY` names the channels in order, comma separated: an organisation's own first, the public
one after it. **A name an earlier channel lists is that channel's**, versions and all, so an organisation
publishes its own `python` and it wins with nothing else configured. One channel being unreachable is said
and the rest are still listed; every channel being unreachable is a refusal, because "nothing available"
and "could not ask" are different answers.

Publishing is four commands, and the verb works out which kind of package it is from the manifest:

```sh
slipwai package new <name>                            # a package that already loads, TODOs where decisions go
slipwai package check .                               # the conformance suite its kind is held to
slipwai package release .                             # the file, its digest and its index entry
slipwai package register . --channel <a checkout>     # both, into a channel, and its index rebuilt
slipwai channel new|build|check                       # running a channel, public or private
```

A channel is a directory of JSON and release files served as static files, holding one entry file per
release — so two publishers releasing on one afternoon touch two files and never meet.

**Catch-up:** nothing for a consumer. A publisher: `slipwai package new` writes the whole repository.

**A package's publisher is asked about once.** Installing a package is running somebody else's code: a
language's Python is imported into the keel and an extension's entry point edits your project. The digest
the index publishes proves the file is the file the index listed; it says nothing about who listed it.

Accept a publisher and every later release of theirs installs silently. `slipwai trust list|add|remove`
does it ahead of time, which is what a container image or a CI runner needs. `ROBCOATVG` is seeded as a row
like any other and can be removed.

A release is in one of four states and `slipwai show` says which: `verified`, `unverified`, `unsigned`,
`untrusted`. `unverified` is kept apart from `verified` deliberately — the one thing a signature must never
be used to say is "signed" about a signature nobody looked at.

**Catch-up:** nothing. The first install from a named publisher asks you once.

**The runner is gone and the loop has captains.** Version 1's `/cruise` ran one iteration per checkout and
trusted what the iteration said about itself. It died at iteration two, and the seventeen iterations that
followed ran from interactive sessions and wrote nothing — so the checkpoint said "iteration 2" while
twenty slices merged.

The replacement is not a better runner. It is **no runner**:

- A **captain** per stream claims the next slice its clearance allows, dispatches the ladder, watches the
  log, and asks for the merge. It watches the *log* and not the process: a stage that has written nothing
  for its budget is ended and parked, with the reason, because a process that is alive and writing nothing
  looks identical from outside to one working hard.
- A **harbourmaster** carries the handful of lines streams need from each other, allocates workspaces, and
  holds the credentials. A captain asks it for a push, a merge, a deploy, a flag change or a publish; what
  it will never do is a closed list checked against the request's own text, and **both outcomes are
  written**, because a refusal that left no line is one somebody waits on for ever.
- `/cruise` starts them and exits. Nothing you type holds the state of a run.

A hook never costs a rung. The captain's controls depend on none of them — it reads the last line itself,
diffs the controlled files, owns the waits — so an extension that fails is a `hook` line and not a failed
stage.

**Catch-up:** `slipwai migrate`. `make cruise`, `make cruise-status` and `make cruise-stop` keep their
names and mean the new thing.

**Status is folded from lines, never stored.** The rule the whole of version 2 rests on: *a slice that
wrote no line made no progress.* A line is written by the thing that did the work at the moment it did it,
and nothing keeps a second copy of what happened.

Two logs, and the split between them is about writers: a stream's captain writes its own **deck log** and
nothing else, so no two processes ever append to one file; the **harbour log** has exactly one writer, so
the shared one never conflicts. Every line carries the format it was written in, and a reader that meets a
newer one refuses it and names the upgrade rather than guessing which fields moved.

`slipwai fleet` folds the board out of them and keeps nothing of its own. It tells a **stalled** stream
from a **finished** one — the pair that look identical in a status field, since neither is writing
anything — and where the log says nothing, the board says nothing: a stream with no lines is `not started`,
not `0%`, and a number nobody wrote is a dash, not a zero.

`slipwai bridge` is the same board as a page you can answer from. A question from a stream is a line in
that stream's log, and typing the answer on the page writes it there — so a person answers from one seat
instead of finding the right terminal.

**Catch-up:** `slipwai migrate`.

**The delivery loop has rungs, and four of them are new.** Before anything is built, a feature is charted,
its screens are drawn and approved, and the marks each slice sets and steers by are written down. After it
is built, it is reviewed and reshaped before the adversary sees it.

What falls out of the chart is the thing version 1 could not do: **a sibling unblocks a slice by having
planned, not by having merged.** A mark is set at the setting slice's first stage, in its own worktree, and
that is what clears the slice waiting on it — so streams run beside each other instead of queueing behind
every merge.

Other things a run is now held to:

- **A demo is of a capability**, not of a slice and never of a release flag. Accepting one says the work is
  right; whether the business wants it live is a separate decision and stays one.
- **Every stage has a budget**, in minutes and in tokens. A stage that reaches it does not keep going and
  does not hand its leftovers to the next slice: it **stows** into the stream's careen and says the number,
  because a budget hit every time is a budget that is wrong. Anything above the severity bar parks for a
  person instead, and nothing CRITICAL is ever stowed.
- **Messages have receipts and waits have bounds.** A message a person sent that nothing answered inside
  the bound stops the stream, and a backlog of unread decisions does too. The experiment reached 125
  decisions with 105 never reviewed, which is not a record of judgement.
- **An event is a file and the index is generated**, and the composition root's wiring comes from the
  chart — so two slices adding an event, or wiring a use case, merge without a conflict.
- **One gate is fast and one is full.** The per-increment gate leaves out what shells out or stands up a
  server, and the rule holds in generated projects as well as here.

**Catch-up:** `slipwai migrate` writes the new commands, gates and documents into an existing project.

**One lever sets every number a run is held to.** A run has a dozen numbers that all mean "go slower" in
different units, and changing one position to another by hand is eight edits that anybody in a hurry gets
some of.

```sh
slipwai telegraph                     # where it is, and every number under it
slipwai telegraph slow-ahead          # the whole group together
slipwai telegraph --set boilers=2     # one, and the board then says "slow-ahead, adjusted"
```

Five positions, fastest first: `full-ahead`, `half-ahead`, `slow-ahead`, `dead-slow`, `stop`. Ringing one
resets everything, which is what makes a hurried adjustment safe. `adjusted` is said rather than a new
position being invented, because a board reporting a position its numbers do not match is a board that is
lying.

When the day's budget is spent the harbourmaster steps the position down **one notch**, writing what it
stepped to and why. Never straight to `stop`: a run that stops dead loses whatever was in flight, and a run
that slows keeps finishing what it started.

In the experiment none of these numbers existed. 104 hours and hundreds of millions of input tokens on one
slice, and the only signals were a person noticing and the bill arriving.

**Catch-up:** `slipwai migrate` writes `harbour.json` with the defaults.

**New verbs, and the ones that moved.** `slipwai --help` lists them all; these are the ones that are new
or that mean something different:

| Verb | What it does |
| --- | --- |
| `search`, `show` | Find a package before you install it. Version 1 had no way to ask |
| `install`, `language …` | The chandlery's client: install, upgrade, remove, list |
| `extension …`, `hooks` | The other kind of package, and the moments one may attach to |
| `package …`, `channel …` | A publisher's side, and running a channel |
| `trust …` | Which publishers this machine installs from |
| `telegraph` | Every number a run is held to, under one lever |
| `fleet`, `bridge` | What every stream is doing, in the terminal or as a page |
| `adopt` | Installs the method around a repository this factory did not make — **with no language installed**, whatever that repository is written in |

`slipwai adopt` ends in `slipwai converge`, which is the verb that needs a language for each service it is
bringing up to generated.

**Catch-up:** nothing; they are new.

**What the keel is, and what it is held to.** Version 2's own source has an architecture with a gate on it:
seven tiers, no upward imports, no cycles, and a 350-line budget per module. A language package may import
exactly twenty of the keel's modules and `check-structure` refuses a twenty-first, so the surface a package
depends on is a decision rather than whatever happened to be reachable.

The keel ships with **no dependency**. Everything here is the standard library: the index client, the
release packer, the conformance suite, the board, the bridge's server.

The toolkit a project gets is written once and copied, never kept as a starter: a change under `assets/`
reaches every combination the moment it is generated. Anything a generated project runs is a toolkit
script, because a generated project has no slipwai to import — and the two modules both runtimes genuinely
need are carried into the toolkit from one source with a gate that refuses a copy that has drifted.

**Catch-up:** nothing. This is the factory's own shape.

**A package is now proved with whatever it is proved through beside it.** `java`, `java-spring` and
`java-quarkus` were red, and had been since their CI was added, each saying exactly why:

```
language java-spring (…): requires java >=1.0,<2; java is not loaded
java declares no backend of its own, and no backend of family java is loaded
beside it in …: a family is checked with a framework beside it
```

The reusable workflow checks one repository into `$PWD` and points conformance at `$PWD`, so a framework met
its own family missing and a family met no framework to be checked through. The suite was right both times;
nothing put the sibling there.

It does now, before conformance, into `$PWD` — `SLIPWAI_LANGUAGES` names the one directory the keel looks
in, so the sibling lands beside the checkout and the checkout stays the copy under test. **A framework's
family is worked out from its own `requires`** and needs no configuration. **A family names a framework**,
through a new `beside` input, because which of its frameworks proves it is the publisher's choice.

**Catch-up:** `java-spring` and `java-quarkus` need nothing — the next push fixes them. `java` needs one
line in its own `verify.yml`, beside `package:`:

```yaml
      beside: java-spring
```

**Every published package runs conformance on each push, and the matrix on `main`.** Ten repositories: six
languages, three extensions and the template `slipwai package new` copies. Three of them were red, four had
no workflow at all and read green while running nothing, and the matrix had never run anywhere.

What switching it on found, all of it in the keel:

- a package was never put beside what proves it, so a framework met its own family missing
- `--accept-publisher` was passed to a language install, which has no such flag
- installing *into* the checkout's directory was refused by the very state it was fixing
- the default chandlery index pointed at a path that has never served one
- the matrix's runner had no toolchain to build a generated project with
- an image builder a package names itself ended the run in `KeyError` rather than a skip
- three of the six obligations an extension is held to were wrong about the messages they read

**Catch-up:** nothing for a project. A package you publish yourself gains three declarations in its own
`verify.yml` — `toolchains`, `beside` and the `matrix` line — which `slipwai package new` now writes.

**The keel's reusable workflow takes a keel that is not on PyPI yet.** `keel` was a version number, so
every caller that left it empty installed `slipwai` — which is version 1 while version 2 is unpublished,
and version 1 has none of the verbs the caller needs. That failed three different ways in one morning: the
channel's own check, a package's conformance, and the publish job.

A bare version is still one on PyPI. Anything else is passed to pip as it stands, so
`git+https://github.com/owner/repo@main` works. Empty installs `slipwai`, which is where every package
ends up once the version it needs is published.

**Catch-up:** nothing. A package that pinned a version keeps working.

**The generated-variant matrix is opt-in, and there was no way to opt in.** The keel's reusable workflow
took a `matrix` input and the workflow `slipwai package new` writes passed nothing, so
`gh workflow run ... -f matrix=true` had nowhere to land — and the obvious guess, dispatching
`package.yml`, is a 404 because a reusable workflow is not dispatchable.

A package's `verify.yml` takes the input now and passes it through, off by default so a push never starts
containers. The command is written in the workflow rather than left to be remembered:

```sh
gh workflow run verify.yml -R <owner>/<repo> -f matrix=true
```

**Catch-up:** an existing package adds the input to its own workflow, or regenerates it.

**A package's generated-variant matrix now runs on `main` and on a tag, without being asked.** It was
opt-in everywhere, and the only way to opt in was a person typing `gh workflow run verify.yml -f
matrix=true` — which is the same as off. Not one package had ever run it.

This is the two-gate split a project already has for itself, applied to a package: a pull request gets
conformance, which is the fast half and the one an author runs over and over; `main` and a tag get every
generated variant of every backend as well, each held to its own native gate, because that is the
integration point.

The dispatch input stays, for a change somebody wants matrixed before it reaches `main`.

**Catch-up:** a published package's `.github/workflows/verify.yml` is its own file and does not update
itself. Replace its `matrix:` line with the one `slipwai package new` now writes:

```yaml
      matrix: ${{ inputs.matrix || github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/tags/v') }}
```

**Three faults a real run found, in the chart the event-modelling profile writes.** The first project
generated with version 2 and driven through a captain turn found all three in ten minutes:

- The renderer wrote `fairways: {}` for a project with one service and a web app, because `service` is
  optional on a slice while there is nothing to decide — and `check-chart` then refused the chart the
  renderer had just written, for naming fairways it had not got. The only *service* owns a slice that
  names none; a web app never does.
- The renderer dropped a slice it could not read and reported "0 slices" as a success. It names them now
  and writes no chart.
- The model schema had no `capability` field, and `check-chart` requires one on every slice. Three
  artefacts, two agreeing and one unable to supply it, so an event-modelling project could not produce a
  chart that passed its own gate. A slice names its capability from `planned`.

**Catch-up:** `slipwai migrate`. A model whose slices are `planned` gains a `capability` each — several
slices share one, which is the point: a demo of a single slice is a demo of a form that saves something.

**An extension can now refuse a tool call, and only that.** A hook is never fatal to the rung it runs
around — that rule is what stops an extension becoming a second control plane, and it left one thing
unbuildable: an extension that wants to say *don't grep for that, ask the index* is answering a call that
has not happened yet, not reporting after the fact. Version 1 reached it through one harness's own
`PreToolUse` hook, so it worked on Claude Code and silently did nothing everywhere else.

So there is a second closed set beside `hooks`, with three moments: `session`, `before-search`,
`after-delegate`. A guard that **exits 2** stops that one tool call and what it printed goes back to the
agent, which then does something else. Everything else a guard does — a crash, a timeout, any other exit
code — is a hook's behaviour: said, and the call goes ahead. **No guard can end a rung**, and `hooks`'s rule
is untouched.

```sh
slipwai hooks        # both sets now, and which may refuse
```

**A guard is agreed to, not just elected.** Electing an extension runs its hooks; a guard also refuses
things a person asked for, so `./init` asks once, over `/dev/tty`, saying what each extension would be able
to stop. **Silence is no** — a scripted or CI `./init` is never asked and allows nothing, which is the only
safe direction for that question. An extension that declares a guard nobody agreed to fires none.

Declared in `extension.json` beside `hooks`, in the same two forms:

```json
"guards": { "before-search": "guards/search.py" }
```

**Catch-up:** `slipwai migrate` adds `scripts/extensions/guards.py` and the `./init` question. Nothing may
refuse anything until somebody answers it.

**`slipwai package version` cuts a package's release.** It assembles `changelog.d/` into the next entry of
`CHANGELOG.md`, writes `VERSION`, and deletes the fragments — which is exactly what the conformance suite
has always demanded and what nothing could do. `VERSION` was a file to edit by hand, and editing it by hand
is precisely what the suite catches: six packages were released that way and every one of their first CI
runs failed on it.

Cutting and building stay apart. `version` rewrites the working tree and a person runs it, reads the entry,
commits and tags. `release` builds a tarball from whatever the tree says and is what CI runs from the tag —
a CI job that rewrote the changelog would be rewriting the commit its own tag points at.

The first release of a package carries no level, because it was bumped from nothing and "MINOR relative to
nothing" means nothing. `slipwai package new` now ships a `CHANGELOG.md` and a first fragment, so the whole
chain works with no hand edit: new → version → check → release → register.

**Catch-up:** a package that already has a `VERSION` ahead of its changelog runs `slipwai package version`
once to catch the two up.

**A release file lives wherever its publisher hosts it, and the channel holds the entry.** Git keeps every
version of every file for ever, so a channel that stored its own tarballs would grow a copy of every
release anybody ever made — and a contribution would arrive as a binary a reviewer cannot read. The
chandlery that opened with six packages went from 1.2 MB to 16 KB.

An entry's `file` may be any URL: a release asset on the tag that built it, an artifact store, a plain web
server, or a path relative to the index as before. **The digest is what makes somebody else's URL safe to
list.** A publisher can replace the bytes their tag hosts and nobody can stop them; what it costs them is
their own package, because the client refuses bytes that are not the bytes the index named.

`slipwai channel check --fetch` downloads each remotely hosted file and holds it to its digest. The
channel's CI does that on every pull request, which is where a contribution from somebody nobody knows is
actually decided. Without `--fetch` the check reaches no network, so a person checking a channel on a
train is not waiting on a hundred downloads.

**And a tag publishes.** A package's CI, on `v*` and only on `v*`, builds the release, attaches it to the
tag, and opens a pull request to the channel it names. A green run on `main` is a package that works; it
is not a package anybody asked for. Without a token for the channel the release is still built and
attached, and one command registers it — so a fork needs no credential and a package nobody owns can
still be proved.

**Catch-up:** nothing for a consumer. A publisher gets the tag trigger from `slipwai package new`; an
existing package adds `tags: ['v*']` and a `channel:` to its workflow.

**A channel's root was a 404.** It is a static site, and the only thing served at the top of it was the
machine's answer — `slipwai-languages/index.json` — with nothing for a person who opened the URL they were
sent to.

`slipwai channel build` writes `index.html` beside the index now: what the channel serves, one row per
package with its newest version and the one command that installs it, and the four commands for publishing
to it. Generated from the same entries as the index, so a release that changes one changes the other and
neither is edited by hand.

No script and no fetch. A page that read its own JSON at load would be blank wherever script is off, for a
list that is already known when the page is written.

**Catch-up:** `slipwai channel build` in a channel that already exists.

**The fleet stops adding to a red build.** The gate before a merge is the project's own `make verify`; CI
runs `make ci`, which adds `audit` and `test-integration`. So trunk could go red from a check `verify` never
ran, and nothing noticed while every fairway kept merging onto it.

Before granting any merge the harbourmaster reads trunk's most recent **completed** CI runs. Green, it
proceeds and the `granted` line says so. Red, it refuses, and **no fairway is granted a merge until trunk is
green** — the queue drains the moment it is. A trunk that was red and is green again is written once as
`trunk-green`, so the log says when the queue reopened.

**Every workflow of the newest commit has to be green.** One passing while another fails is a red trunk, and
reading only the first run would call it green — which is the failure this exists to stop.

**A forge it cannot reach reads *could not verify*, never *green*.** The merge still goes ahead, because a
harbour with no forge has to keep working, and the `granted` line records `ci: unverified` so nobody reads
it later as a run that was checked. `gh` is what asks by default; `harbour.json`'s `ci` takes a command for
another forge, with `{trunk}` and `{limit}` filled in, and `ci: "off"` says not to ask.

**The fix goes to the captain that broke it, not to a person.** The harbourmaster wrote the `merged` line
for the commit that went red, so it knows the fairway and the slice: `fix-trunk` names them, and that
captain takes the fix at its next turn ahead of any new slice. Every other captain keeps building, and that
work is not wasted — a sibling is cleared by a mark being set, not by a merge. A red trunk that no `merged`
line accounts for — a direct push, or a red older than any merge — parks for a person at once, because
guessing who broke it would send a captain to rewrite somebody else's work.

**Catch-up:** `slipwai migrate` is not needed. A harbour with `gh` installed and a GitHub remote starts
reading trunk on its next pass; anything else reads *unverified* until `harbour.json`'s `ci` names a command.

**A stream's own log, read from the board.** `slipwai fleet` answers *is anything stuck*, and the moment
the answer is yes the next question is always the same one — what has this stream actually been doing —
which the board cannot answer, because the answer is forty lines of one file and the board is one row.

`slipwai fleet <stream>` prints it in the terminal, and each row on the bridge opens a drawer holding the
same thing. Every line is said rather than printed: `set OrderPlaced`, not
`{"kind": "mark-set", "mark": "OrderPlaced"}`. A kind it has no sentence for is still shown, with its
fields, because the log grows and a reader meeting an unfamiliar line should see that there was one.

A log that goes bad part way keeps what came before it and says where it broke — a log that breaks at line
90 has 89 lines somebody still wants, and the whole reason for looking at one stream is that something has
gone wrong with it.

**Catch-up:** nothing; both read logs a project already writes.

**The run drawn on the event model, in two bands.** The browsable page badges every slice with
`model.yaml`'s `status` — written by a person at plan time, and the field that failed: MANDA's model said
`planned` for eight slices that were built and merged, because nobody went back.

So the page now shows that badge **and**, beside it, what the logs say happened: not started, claimed,
marks set, demoed, merged, parked. Written by nobody, folded at render time, and never written back. A
slice badged `implemented` with `not started` next to it is that same drift, drawn on the page where
somebody would see it.

`make run-state` writes the fold; `make model` runs it first. Absent, the page renders exactly as before —
an overlay that was required would be a model nobody could draw before driving it. It never touches
`model.drawio`, which is committed and held current by a gate, so a heartbeat would dirty the tree.

**Also:** `.slipwai/`'s run state is gitignored at last — the logs, the pid files, the harbourmaster's
cursor, the berth records and this fold. `logs.py` has said they were ignored since slice 5.13 and nothing
ignored them. The election record, the controlled `hooks.json` and a project's own `packages/` stay
committed, each for its own reason.

**Catch-up:** `slipwai migrate`.

**The loop is tested end to end, in a project the keel generates.** Every other suite proves one link.
This one drives the chain: generate, write a two-stream model, render the chart, run its gate, run a
captain with a stand-in for `/sail`, carry the lines with the harbourmaster, and read the board back.

It holds the claim version 2 rests on — **a sibling is cleared by a mark being set, with nothing merged** —
which nothing else in the suite would notice the loss of.

**And it found a fifth fault.** The harbourmaster's cursor outlived its log: after a reset, a fresh clone
or a rotated log, the cursor sat past the end and that stream was never carried again, for ever, while
every pass reported that it ran. A log shorter than its cursor is now read from the start and said.

**Catch-up:** `slipwai migrate`.

**slipwai has a mark: a little tug whose funnel puffs a spark.** A tug is the boat that moves the big one,
which is the whole of what this does. The spark is a substitution rather than an addition — the puff a
funnel makes, made of something other than coal — because a circuit board would have said the same thing
in the way everybody else says it.

It works in one colour first: the porthole and the funnel's band are knocked out rather than painted, so
the mark holds as a favicon and anywhere `currentColor` is all there is. It sits top right of the bridge
and is that page's icon.

**And the bridge has a theme toggle** — Auto, Light, Dark. Three states, because two can only mean "the
system's, or the other one", which is the setting people cannot put back. Radios and `:has()`, so the
published copy keeps it with no script at all; the script only remembers the choice.

**Catch-up:** nothing.

**Seven guards and ten hook points, fired from one script the captain owns.** Version 1 reached three of a
harness's own moments by having the keel write `scripts/agents/cruise.py <verb>` straight into
`.claude/settings.json`. So the control-file refusal — *a stage never edits a gate* — and the compaction
protocol were behaviours of **one harness**: they worked on Claude Code and were absent on the other
thirty-five, with nothing saying so. That is the failure both closed sets exist to end, and this is the
change that ends it.

`scripts/agents/session.py` is now the one place a harness's moments arrive. It runs the keel's own answer
and then whatever an extension declared at that point, so an extension says `before-write` once instead of
learning thirty-six spellings.

**The guards went from three to seven.** The three were the three `codegraph` needed; the four new ones are
the *shapes* they left out, each with something firing it:

- `before-write` — a path about to be written. The control-file refusal lives here now.
- `before-command` — a shell command about to run. The same refusal through the door `before-write` cannot
  see: `make verify` rewritten by a `sed` is rewritten all the same.
- `before-fetch` — a URL about to be read. Egress is its own shape; what a guard is handed is a host.
- `before-stop` — a session about to end. Refusing it carries the turn on.

Three shapes are deliberately **not** there: nothing around a rung (that is `hooks.py`, and a guard there
would let every extension end a stage), nothing that can change what a call does rather than whether it
happens, and nothing after a write — a refusal after the fact is a report, which is a hook.

**The hook points went from seven to ten.** `after-merge`, because `before-merge` had no partner and a gate
that passed on a rebased branch is not the same event as a slice being on trunk; and `before-compact` and
`after-compact`, which are the two runner verbs, now points rather than rows.

**The hold is folded from the log.** `before-stop` holds a turn whose stage has written no deck-log line
since the session opened, and lets go after three — version 1 held against a checkpoint file that had to be
remembered to be written. *A stage that wrote no line made no progress* is the loop's rule and this is the
cheap half of enforcing it; the captain's gate is the dear half, and parks.

**Catch-up:** `slipwai migrate` writes `scripts/agents/session.py` and rewrites the harness hook rows. A
project generated before this keeps working — the old rows name a script that is still there — but the new
points fire only once it has migrated.

**A captain now runs the real `/sail`.** It fell back to `scripts/agents/sail.py`, which is the *settings
reader* for `/sail` — handed a slice and a fairway it prints its table and exits 0 — and the first real run
this loop ever did was reported through on the strength of it. It starts a headless session of the installed
harness instead, and asks it for `/sail <slice> fairway=<name>`.

Which harness, and what it is asked, come from `scripts/agents/registry.json`'s `headless` column, which
carried the answer all along and which nothing but the runner read. A harness whose print mode resolves this
project's slash commands is asked `/sail`; every other is asked to read `commands/sail.md` and follow it,
which needs nothing of a harness beyond reading a file.

**No harness here is a park that says which of the three things is wrong**: one is installed and its binary
is missing, one is installed and the registry records no way to run it headless, or one is on PATH and
`./init` never ran for it — that last is named with the `./init` that would add it, and is deliberately not
driven, because a harness with no projected commands or delegate types ends a session having done nothing.

`SLIPWAI_SAIL` still replaces the whole command and still takes `<slice> <fairway>`.

**Catch-up:** nothing, on a project whose `./init` has run. One that has never been initialised now says so
by name instead of parking on a mark nobody wrote.

**Two points the keel promised and nothing called.** `after-merge` was added with 7.7b and fired by nothing;
`after-delegate` was declared in 6.1d and had no caller at all. Both now have one — the harbourmaster fires
`after-merge` once the slice is on trunk and pushed, and `scripts/agents/session.py` answers `after-delegate`
on the harness's post-tool event — and a gate holds the rule from here.

That rule is the one both closed sets exist for, and it had never been turned on itself. A point nobody
fires is the worst kind of broken thing here: an extension declares it, passes conformance, is elected, and
then never runs. The keel refuses a point an extension *invents* for exactly that reason, and a point the
keel declares and never calls is the same failure with the keel's name on it.

The gate found a third thing, which is recorded rather than fixed: **`init` and `project` are still run by
convention**, an extension's `init.py` executed by name and its `project_guidance()` called by name, so one
that declared a different script at either point would be ignored. That is the convention-not-declaration
failure `hooks.py` opens by describing, and closing it means deciding whether `init.py` becomes the point's
default declaration — a change to a closed set, and slice 6.1e. The test names the two and holds the
exemption to its size, so a third cannot be added quietly.

**The runner is gone.** `scripts/agents/cruise.py` was 1,658 lines that held the state of a run — a pid, a
checkpoint, a feed, a raw event stream, a watch cursor, two inbox files, a stop file — and re-invoked the
ladder in a fresh session each time. It died at iteration two, after which seventeen iterations ran from
interactive sessions and it knew about none of them. What replaced it is not a better runner. It is **no
runner**: the state is in the append-only logs, a captain per stream reads them, and the thing you type
starts processes and exits.

What is left of the file is 208 lines of **settings** — the answers a run gives at `/sail`'s stops, which
outlived the loop because they were never the loop's. The shape is `sail.py`'s, which does the same job for
the ladder's own settings. A verb it no longer has is refused by name, saying where that verb went.

**The seat commands read the logs now.**

- `scripts/agents/fleet.py watch` prints every stream's lines as they are written. The runner's `watch` read
  the runner's own output, so it could only ever see one machine — and when the runner died it went on
  printing nothing, which is what it printed when all was well.
- `scripts/agents/fleet.py tell <stream> <message>` writes a `told` line into that stream's deck log, which
  its captain reads at its next boundary and answers with a `read`. Nothing has to be running: a `told` is a
  line in a log, not a signal to a process, so one written while the fleet is stopped is read by whatever is
  lit next. The stream is required and the command refuses without one, naming the streams there are —
  `--everyone` is the deliberate broadcast.

**Nine settings and nine files went with it.** `stuck_after`, `max_iterations`, `max_hours` and
`poll_minutes` were budgets on a loop; what bounds a run now is the telegraph, which is one lever. The
checkpoint, the stop file, the pid, the feed, the stream, the cursor, the kept last message and the two
inbox files are no longer written or ignored.

**`commands/cruise.md` says what it now is.** Typed, it casts off and takes the watch seat. Dispatched by a
captain, it is the rules for `/sail`'s stops when nobody is at the wheel — the stop table, the skipper, the
hand, the bosun, the records — which is unchanged and is the part that mattered. What went from it is the
iteration contract: there are no four last lines, because a captain reads what a stage *wrote* rather than
what it *said* at the end.

**Catch-up:** `slipwai migrate` rewrites the six `/cruise` commands, the Makefile targets and
`.gitignore`, and takes the four dead settings out of `.specify/cruise.json`. A project that has not
migrated keeps a `cruise.py` whose verbs are gone; the new one tells you where each went.

**`wait_bound` is now a bound on the harbour going quiet, not on how long you have been waiting.** A
captain asking for a merge waits on the far side of a fetch, a rebase and your project's whole `make
verify` — all of which are a different length on a different machine — so a clock started at the request
was measuring your gate rather than the harbourmaster's health, and a fairway could be parked with
"the harbourmaster did not answer" while the merge it is naming was being gated at that moment. Any new
line in the harbour log now restarts the bound. What still parks a fairway is a harbour that has stopped
writing altogether, which is the failure the bound exists for.

**Catch-up:** nothing. `harbour.json`'s comment and `slipwai telegraph` describe the setting the new way
the next time either is written; the number itself is unchanged at every telegraph position.

**A captain no longer takes `/sail`'s word that a slice is done.** In the first real run `/sail` printed a
help message, exited 0, and the captain wrote `claimed`, then asked the harbourmaster to merge, and reported
the slice through its gate — with no `mark-set` and no `demo` written anywhere. A slice is now through its
gate only when the log holds a `mark-set` for every mark the chart says it `sets`, plus a `demo`, **all
written during that turn**; anything else parks and names what is missing. A slice that publishes no mark
still passes on its demo alone — one rule, not a special case.

**A demo sent back is a retry, not a park.** The person who sent it back is present and has just written
notes, so `/sail` is dispatched again and re-enters at the demo rung. `attempts` in `harbour.json` bounds
it — a new telegraph number, 3 at `full-ahead` down to 0 at `stop` — and when it is spent the fairway parks
naming the verdict and the count.

Three things that had to be true first:

- **`verdict` is a closed set**: `accepted`, `behaviour` or `implementation`, the same three
  `check-decisions.py` already holds the demo log to. Refused on the way in and on the way out.
- **`make check-chart` requires `sets` and `steers_by` once the split has run.** An empty list is an answer;
  an absent key is refused. It read them with `or []`, so a slice that left the key out took a demo-only
  gate by omission.
- **`slipwai telegraph --set delegate=story` and `--set cycle=rule` work.** Both are words — how much of a
  slice one delegate is handed, and how many failing tests a cycle opens with — and both were described and
  parsed as numbers, so the only values either takes were refused and `--set cycle=3` was accepted.

**Catch-up:** `slipwai migrate` adds `attempts` to `harbour.json`; without it a captain retries twice, which
is `half-ahead`'s number. A standard-profile chart written before this needs `sets: []` and `steers_by: []`
spelled out on any slice that left them off — `make check-chart` names each one.

**A slice accepted at its demo now reaches trunk, with no person in the path.** The harbourmaster wrote
`granted`, `granted` was read by nothing, and no `merged` line was written by anything — so the board said
`merged: 0` for ever while slices were being accepted. It performs the merge now.

A granted merge rebases the slice branch onto trunk **in a scratch worktree of the harbourmaster's own**,
runs the project's `make verify` there, advances trunk, and answers with the commit; the captain writes
`merged` against it in its own log. One merge at a time, in the order they were asked, so each gate runs on
a trunk that already holds the one before it.

What happens when it does not work is the part worth reading:

- **A conflict is `git rebase --abort` and a refusal naming the paths.** Nothing is left half-done, and the
  captain resolves it in its own berth — where the context is — and asks again, bounded by `attempts`. The
  harbourmaster stays credentials-and-gate only, because it is the one thing in a harbour with push rights.
- **A failed gate is a refusal with the failing check**, and the slice branch is untouched.
- **A refusal says whether a berth could fix it.** A conflict and a red gate are work on code; a missing
  branch is not. A captain reads that rather than driving a slice four more times to be told the same thing.
- **Trunk is moved by a push where there is a remote**, so nobody's working tree is touched. With no remote
  it is the local ref — and where your own checkout is sitting on trunk, that is a fast-forward when it is
  clean and a refusal naming your uncommitted changes when it is not.
- **An answer that never comes parks the fairway** at `wait_bound`, rather than waiting for ever.

**Catch-up:** nothing. A captain that asks for a merge is answered by the harbourmaster `make cruise` already
starts.

**The fork has its own release machinery again.** `make release` assembles `changelog.d/` into
`CHANGELOG.md`'s next entry, writes `VERSION`, commits and tags — in that order, and nothing is written
until everything can be, so a release cannot get as far as the tag and leave a changelog that is wrong.

The version is derived rather than typed: each fragment claims `PATCH`, `MINOR` or `MAJOR`, the entry's
level is the highest of them, and the release is the last one bumped by that. `make check-release` runs in
`make verify`, so a branch whose fragment claims more than `VERSION` does is red before it merges rather
than at the release.

`CHANGELOG.md` and `changelog.d/` are back in the wheel, the sdist and the executable, because
`slipwai upgrade` prints the entries between the version you had and the one you got and an installed keel
has no checkout to read them from.

**Catch-up:** nothing; this is the factory's own machinery.

**`slipwai migrate` crosses a version 1 project, and says what the crossing costs.** The verb kept its
name and does a different job: it reads which factory made the project, installs *that* release of slipwai
into a throwaway environment and regenerates the base there — version 2 carries none of version 1's
generator — installs the languages the project's services need, applies the declared rename table to the
base, and merges three ways against your working tree.

```sh
slipwai migrate --check          # the whole crossing prepared, and nothing written
slipwai migrate                  # one merge commit; `git reset --hard ORIG_HEAD` undoes it
slipwai migrate --with-claims    # rename open claims too, and leave each to rebase
slipwai migrate --no-install     # refuse, naming the install line, rather than install a language
```

It runs on `main`, on a clean tree, so that everything uncommitted afterwards is the migration's. A claim
branch ahead of trunk is named and refused unless `--with-claims` is given; one checked out in another
worktree is refused either way. Nothing is pushed.

**Work in flight crosses as data and is never rewritten.** Decision and adversary ids are frozen where
they are and go on resolving, ADRs keep their paths and numbers, and nothing is renumbered. Flags keep
their values and gain the `hoisted` date the strike rule counts from. Words a person said that no version
1 iteration finished acting on arrive as unanswered messages, each keeping the instant it was said, and a
run that stopped arrives as a park with its reason. Slice status is reconciled upward from trunk's own
merges only: a slice trunk cannot prove shipped keeps the status the model recorded, because unproven is
unknown rather than unstarted.

**What the merge cannot do is written down rather than left out.** `.slipwai/catch-up.md` opens with the
fairways the crossing proposed, counted — *N proposed, M slices in `unplaced`* — and nothing can be
claimed in a proposed fairway until a person confirms it. The page lists every rename once, the base that
was installed, the release mode and product state to correct, and anything a conflict stopped. `/catch-up`
stays red while a fairway is still proposed. Re-running the crossing is safe: every migrated log line
carries a key, so a second run recognises what the first wrote instead of saying the person's words twice.

**What the undo reaches, and what it does not.** `git reset --hard ORIG_HEAD` takes back the merge and the
commit after it, and nothing is pushed — but the deck logs it seeded are append-only and ignored by Git, so
a reset leaves those lines where they are (the keys above are what make the next run read them correctly).
A language the crossing installed stays installed. With `--with-claims`, each claim branch is moved to a
rename commit of its own, which resetting `main` does not move back. And a rename is substituted as text
only in the files that *declare* the thing renamed — a target in a Makefile, a command, a skill — because a
row carries a bare word, and the same characters are ordinary prose everywhere else in somebody's
repository; a reference anywhere else is left as written and listed on the catch-up page.

**Catch-up:** `slipwai migrate` in each version 1 project, once per project. Read
`docs/whats-new.md` in the factory first for what it costs and what it cannot undo.

**A keel release is refused when a published package fails against it.** The keel's own gate proves the
conformance suite works and each package proves itself against a pinned keel, and neither asks the question
a release has to answer: *does this keel still work with what is already out there?*

`backstop.yml` runs on a tag, weekly, and on request. It installs the keel from the checkout rather than
from the registry — the point is the version nobody has published yet — then every package the channel
lists, and runs each one's conformance suite. The list comes from the chandlery rather than from the
workflow, because a list in a file is wrong the day somebody publishes a seventh.

A run that checked nothing refuses the release rather than passing. A matrix job skipped because nothing
was listed is a green that means "nothing was checked", and a tag protected by that is not protected.

**Catch-up:** nothing. It is this repository's own CI.

**`slipwai upgrade` tells you what you got.** It prints the changelog entries between the version you had
and the version you landed on, there and then, rather than a number and a link. Crossing from 1.x to 2.x
gets its own page: what version 2 is in five lines, and the one command that moves a project across.

A release whose entry this copy does not carry is said to be unknown rather than printed as nothing.

**Catch-up:** nothing. It happens on your next upgrade.

**`make verify` is green on a repository nobody has written a line in, which for four stages of `/sail` it
was not.** A generated project shipped a model table naming `mockups`, `chart`, `review` and `merge`, and
its own `check-agents` called all four typos — so the first gate anyone ran failed on a project they had
not touched. The two lists are now held in step by the keel's suite rather than kept separately.

The five pages of the guide are now run rather than read: `make test-docs` generates a project, drives the
interview question by question, and asks every command the first three pages print, in the order they print
them. It found six wrong lines that had shipped — two commands that do not exist, three outputs nothing
prints, and a board row that said `2 working` where the board never says that. All six are corrected, and a
command added to one of those pages now fails the gate until something checks it.

**Catch-up:** `slipwai migrate` rewrites `.specify/models.json`. A project that has not migrated can also
just delete the four rows its own `make check-agents` names.

**`/sail` says what its argument narrows, and the guide leads with the form without one.** Bare `/sail`
takes the ready slices of every fairway nobody holds and goes on to the next without being invoked again —
that is what *Ready-set selection* has always said, and the command's own page never said it, so every
example anybody had seen passed a single slice id.

`commands/sail.md` now opens with the four forms and what each one narrows: bare, `fairway=<name>`, a
feature, and one slice id. `docs/guide/first-feature.md` leads with `/sail` and shows the others as the
ways to pin one; `docs/guide/a-second-person.md` gains the paragraph about two people taking different work
without agreeing anything, which was the page's whole subject and had no command in it.

`make test-docs` gained a check with them: a `key=value` a page writes after a `/command` must be an
argument that command's own `argument-hint` has. `/sail lane=booking` now fails the gate by name.

**Catch-up:** `slipwai migrate` rewrites `commands/sail.md`. Nothing behaves differently — the ready-set
rules are unchanged; what changed is that the command says what they are.

**Five skills for extending slipwai itself.** They are under `maintainer/skills/`: `add-language`,
`add-framework`, `add-extension`, `add-target` and `add-backing-service`. `make skills` copies them into `.claude/skills/`
beside the toolkit's, and not into a generated project — a project is not extending slipwai, and five
skills about doing so would be five wrong turns in it.

Each is prose around the verbs rather than a second copy of them: where `slipwai package new` writes a
file, the skill says so and moves on. Each ends on the mistake people actually make rather than on a
summary of what was just read.

**Catch-up:** nothing. They are for this repository's contributors.

**A crossing reads a backing-service block by its marker, not by the file it sits in.** The factory's own
file and a project's replacement for it both carry `# backing-service:<feature>:begin`, so one block
implemented twice is a fact the migration can simply see — and now does. A file the offering adds whose
every block this project already implements somewhere else is not taken, and is listed on the catch-up
page with the file that already holds it.

This is the general form of the fault that made a crossing restore a deleted stack. A factory *rename*
arrives as an addition, not a change: the offered path is one the project has never had, so there is no
deletion to conflict with and nothing to resolve. The rename table saves the ordinary case by moving the
project's own file to the new name first; this saves the case where the project's answer was never the
factory's file under any name.

**A crossing now reads the project's stacks when it has finished**, and says what it found. A generated
project's gate runs with no provider plugins and no cloud credential by design, so until now the first
thing to read those files for real was the deploy. The structural reading needs nothing installed — a name
two files of one stack both declare refuses the whole stack — and `tofu validate` adds to it wherever a
tool is installed and initialised. It never refuses: the merge is already committed, and a crossing that
failed over a stack it is not allowed to touch would be the worse answer.

**Pruning deletes a file it empties.** A marked file whose every region was dropped was written back as
zero bytes and stayed there for ever — invisible in a diff, carried through every replay, renamed along
with everything else.

**A crossing no longer dates flags it cannot date.** It used to stamp `# hoisted: <today>` onto every line
of every `flags.auto.tfvars`, flags that were off included. To hoist a flag is to turn it on for real
actors, so that is a claim about a product that never happened, written into a file a person owns — and
`check-flags` counts its thirty-day strike window from that date without looking at the value, so a
stamped off flag is reported a month later as having been on everywhere. The flags that are on and
undated are named on the catch-up page instead, for the person who knows when each went on.

**Catch-up:** nothing. If an earlier crossing stamped your flags, the dates are still there and still
wrong: delete the ones that were never true.

**A `check` hook has the minutes a gate takes.** A hook that named no budget had 30 seconds at every point,
and ux-gates' `check` hook runs its render gates over every screen: in hr-test-2 they took minutes, and the
hook was ended every time though every shard passed. A `check` hook now defaults to 600 seconds; other points
keep 30, and a declared `budget` still wins.

**A cloud you have not installed no longer takes the language with it.** A language package declares the
targets it has deployment answers for, and every published language names both clouds. The merge used to
refuse any package naming a target this installation had no row for — so installing `python` and no cloud
package left `slipwai list` offering `--language {}`, and `slipwai generate --target none`, which deploys
nowhere and needs no cloud at all, refused outright. All six published languages were unusable until both
cloud packages were installed.

An answer the catalogue cannot reach is now pruned from the backend's row and the rest of the package
merges: `--target` offers what is actually installed, a default pointing at a pruned option goes with it,
and nothing else about the package changes. This is what the keel already did one level up — an option no
installed target offers is dropped, which is why `auth0` sits in `catalog.json` and not in the merged
catalogue until a cloud that offers it arrives — so the two levels now agree.

The pruning is never silent. `slipwai list` names, under each installed language, what it answers that is
out of reach here and the command that shows the targets. An axis the keel does not declare is still a
refusal, because the keel declares every axis there is and one it has not got is a mistake in the package
rather than a gap in what is installed.

**Catch-up:** nothing to do. A project already generated is unaffected; a package that merged before still
merges, and one that was refused for naming an absent cloud now loads with that answer unavailable.

**A fairway in a multi-context service now owns its context's code in every language, and the gate that
refuses a slice for crossing that boundary works again.** `make chart` wrote each fairway's `owns` as
`<service>/src/<context>/**` — where a TypeScript service keeps a context, and nowhere a Go, Java, Python
or Rust one does. On every other language that pattern matched no file.

**It failed by passing, which is why it lasted.** `check-slice-scope` refuses a path another fairway owns,
and a path no fairway claims is nobody's to refuse — so with nothing owned, nothing was refused. A slice
branch could edit another fairway's code and the gate reported the branch in scope, which is the same thing
it says when the branch really is in scope, and nothing told the two apart. `check-chart` stayed green
throughout, because the chart was internally consistent; it just described directories that did not exist.

**The chart now says what `check-imports` has always said.** That gate finds a context by looking for its
name among a path's directory parts, at whatever depth the language keeps it; two files deciding where a
context lives, by different rules, was the defect and the `src/` was the symptom. A chart writes
`<service>/**/<context>/**`, and the matcher reads `**` as zero or more whole segments — so one pattern
covers `apps/x/billing/`, `apps/x/src/billing/` and `apps/x/internal/billing/`, and still refuses to see
`billings/` as `billing/`.

**Catch-up:** run `make chart` and commit the result. Every project migrated before this carries a chart
whose `owns` paths name directories that are not there, and `make check-chart` holds the committed chart to
what the renderer would write — so it will refuse the stale one until it is re-rendered. Read the new paths
before committing them: the fairway rule starts refusing things the moment they are right, and a slice
branch that was quietly out of scope will say so.

**`slipwai migrate` no longer writes anything under `infra/`.** Those files describe resources that
already exist — a Terraform resource address is state, not a name — and which of them are real is not
something a factory can know. Your stack now crosses exactly as it is, and what this version would have
changed there is listed in `.slipwai/catch-up.md` for you to take deliberately, `tofu plan` first.

This was learned from a crossing that re-added a factory Terraform file under its version 2 name, into a
project that had deleted it months earlier and written its own beside it. Nothing caught it: the rename
means the base and the offering share a path the project has never had, so "we deleted this" reads as
"the factory added a file". The next deploy stopped on a duplicate local value, which is the harmless end
of what that class of change can do — the same merge could as easily have proposed replacing a user pool.

**Catch-up:** nothing. A project already crossed keeps whatever the earlier crossing wrote; if that
included factory `infra/` files you had deleted, delete them again and the next crossing leaves them gone.

**Under `/cruise`, the skipper answers a slice's product questions, and a person sees only what it cannot decide.** A captain-dispatched session is told it is cruising and with which `decide`, so it puts an open question to `sail-decide-skipper` rather than parking it. A run that still stops on questions gets one skipper round from the captain before anything is parked, and is run again on the decisions as a retry. On a restart, every slice already parked on questions has them put to the skipper, once each, and is resumed when they are all decided; the harbourmaster clears such a park on the `decision` lines alone. A question the skipper answers `unavailable` stays parked for a person. A park of one slice that has gone past the wait bound no longer forces its siblings' boundary.

**A decision is read against what the project already does, and the record says which authority answered.**
`/cruise` named three things a question could be settled by without spending a delegate: the standing
entries, the specification, the constitution. All three are documents this method owns.

A generated project ten slices in, and an adopted repository on its first day, both hold conventions that
none of them names — how this codebase already publishes, how one handler reaches the next, how a migration
is named. A decision taken without those is how a codebase ends up with two ways of doing one thing, each
defensible on its own. So the project's own grain is the fourth authority, the host may settle a question it
answers, and the procedure says where to find it: `docs/architecture.md` and the code itself in a generated
project, `structure.md` and the survey in an adopted one.

Every decision entry's **Why** now carries `Read against:` — which of the four answered, or `the method's
default` where none did. It is a clause inside the field rather than a tenth bullet, so an entry already
written is still the right shape, and `make check-decisions` asks for it.

**Catch-up:** `slipwai migrate` brings the command and the gate. An entry written before this has no
`Read against:` and the gate will name it; add the clause, or say `the method's default` where that is the
honest answer.

**A disapproved storyboard is drawn again, from your reason.** Disapproving used to start nothing, and the
Draw the surfaces button had gone with the first drawing, so a run stopped at a person's no with no way on.
Now Disapprove starts `make surfaces` for that feature at once. The session is told it is a redraw
(`SLIPWAI_REDRAW=1`), so it redraws every surface and the storyboard in place answering the reason, rather
than reviewing its own rejected drafts as if a person had handed them over. Once it lands, the old verdicts
move to `specs/<feature>/mockups/disapproved.md` and the new storyboard waits on a verdict of its own. A
disapproved storyboard also brings the Draw button back, to retry a redraw that failed.

**The board shows a drawing it did not start.** `make surfaces` writes `.slipwai/surfaces.pid` the way
`make model-next` writes its own, so a board restarted mid-draw, or a redraw run from the terminal, shows the
storyboard as working rather than waiting on buttons that are locked.

**Catch-up:** `slipwai migrate` brings the corrected `scripts/agents/surfaces.py` and `commands/mockups.md`.
A storyboard already disapproved shows the Draw button again once the board is restarted.

**A Continue the build that failed can be pressed again.** The board remembered pressing it for as long as it
ran, whether `make launch` went through or not, so a failed launch hid the button for good, left no chart for
Cast off the fleet to appear from, and answered a press with "nothing to continue from here: a
specification ... is what the build continues from" — about a project that had one. A launch that exits
non-zero now brings the button back, unless a fleet is running in the project anyway. A launch that went
through is still pressed once only, which is what stops a second fleet.

**The refusal says why.** Pressing Continue the build when it cannot go now names the reason that holds:
the build already being continued, another step running on the board or in the project, nothing modelled
yet on the event-modelling profile, a step that failed, or a feature already charted.

**A model that failed has a Model again button.** On the event-modelling profile, approving the storyboard
starts `make model-next` once and locks the verdict, so a model step that failed — or an approval given while
the board was busy — left only a chip saying to go to the agent. Model again appears while the storyboard is
approved, nothing is modelled and nothing is running, and starts the model step from the board.

**Catch-up:** none. Restart the board, and a launch or a model that failed before shows its button again.

**The fleet now runs a fairway's ready slices at the same time, each in a worktree of its own.** A person who
typed `/sail fairway=<name>` had every ready slice fanned out, because rule 6 of *Ready-set selection* says to
run them concurrently. The fleet, given the same fairway, dispatched one slice per turn — so a split with a
walking skeleton and twenty-two independent slices behind it ran those twenty-two one after another. Now a
captain starts every slice that is ready and that the slice graph lets run together. Each slice runs in
`../<project>-<id>` on `slice/<id>`, with its own session, stage bound, retries and gate, and its own merge
request. As each one merges or parks, the next ready slice starts in the space it left. Merges still go one at
a time through the harbourmaster, so every slice is rebased and gated on the trunk the last one left.

**Ready now includes the slice graph's `depends_on`.** Clearance used to read marks alone. A split whose
slices steer by no mark but depend on a walking skeleton was offered all at once while the skeleton was still
being planned. `clearance.py` now reads `depends_on` where `/sail` says the graph is: each slice's entry in
`docs/event-model/model.yaml`, or `## Slice graph` in the split. A slice whose dependency has not merged reads
`blocked` and names it. The split's `parallel_ok_with` decides which ready slices may run side by side. A
slice it does not mention may run beside any other, as the page has always said.

**`boilers` now counts slice sessions across every fairway, not captains.** The harbourmaster shares them out
on every pass, and it writes the result as a `slots` line per fairway in the harbour log. Every fairway with
work gets one session before any fairway gets a second. Spare sessions then go by your fairway order, then by
the slice whose merge unblocks the most, then by the fairway with the most ready slices. A fairway waiting on
a merge answer starts nothing new, and no running slice is ever stopped to make room. A new setting,
`abreast`, caps how many slices one fairway runs at once. It defaults to 3 and is never more than `boilers`:

```sh
slipwai telegraph --set abreast=1     # one slice at a time in every fairway: the fleet as it was
```

**A park can now hold one slice and leave its siblings running.** A `parked` line that names a `slice` holds
that slice only. A park that names no slice still holds the whole fairway. A stop ends every slice in flight
and writes a `stopped` line for each one. The next captain lit carries all of them on, not only the last one
claimed. The board's slice column lists every slice in flight.

**Catch-up:** `slipwai upgrade` brings the new `scripts/agents/abreast.py` and `moorings.py` and the changed
captain, harbourmaster, clearance and fleet scripts. Check that `chart.yaml` and the slice graph are
committed, because a slice running abreast works in a worktree made from what is committed. To keep one slice
at a time, run `slipwai telegraph --set abreast=1`.

**`slipwai language install java` installs Java.** It did not: it brought the family and its default
framework, and the loader refused what it could not read — *family java's prune_rows name `spring-web`,
which is not a feature the pruner knows*. Asking for `java-spring` instead failed the same way on
`quarkus-rest`. Only naming both at once ever worked, and nothing said so.

A family's `prune_rows` are the family's, and may name a feature that any of its backends declares — and a
feature arrives with the backend declaring it. So a family whose frameworks are separate packages cannot be
loaded one framework at a time. Installing a family now brings every framework of it the index offers,
whichever half was asked for, and says which came along. Java is the only family with more than one
framework package today, so this changes nothing anywhere else.

**A session that has finished no longer keeps the stage waiting.** A Claude Code print session could write its
final `result` line, with every background task it started reported back, and then never exit: the MCP
servers it had started stayed attached, so `make surfaces` (or model, draft, launch, assess, or the captain's
`/sail`) waited for ever until a person killed the session. The stage then read the kill's exit 143 as a
failure and skipped what comes after a drawing. Every script that starts a headless session now runs it
through one helper in `scripts/agents/harness.py`. The helper passes the output through line by line as
before, and notices when the session has said it is finished with no task still out. If the session is still
there 30 seconds later, the helper stops it and every server it started, and the stage carries on with what
the session reported: 0 for a successful result, 1 for anything else. A harness that does not write
stream-json runs exactly as it did.

**Catch-up:** `slipwai migrate` brings the corrected `scripts/agents/harness.py`, `surfaces.py`, `model.py`,
`draft.py`, `launch.py`, `assess.py` and `captain.py`. Nothing else changes.

**A further feature is handed to `/sail`, assessed, and specified only after a yes and a go.** The words of the request, or a document that session can read, are written under `docs/intake/`. Spec Kit's assess extension decides whether the idea deserves a specification. A person confirms it is a new feature first; under `/cruise` that question goes to the skipper. The voyage page shows what is waiting and can continue the earliest one.

**Catch-up:** `slipwai migrate` brings the commands and leaves `.slipwai/intake-cleanup.json`, a proposal that moves nothing until `/catch-up` confirms a row and `python3 scripts/apply-intake.py` is run. `docs/prd.md` and existing specifications stay where they are.

**A further feature stays on the profile the project already has.** `/sail`, `/draft` and assess tell Spec Kit to specify on `project.json`'s profile — event-modelling or standard — and on the one preset already enabled for it. `make check-speckit` fails when that preset is missing or the other profile's preset is enabled.

**Catch-up:** `slipwai migrate` brings the command pages and `scripts/check-speckit.py`.

**A listing of languages lists languages.** The chandlery has carried four kinds of package since version 2,
and the reader every language listing goes through asked for all of them — so a target came back as a
language. `slipwai list` offered a cloud under **Languages**, and the board's Language menu offered it too,
each with `slipwai language install <name>` beside it. The filter meant to keep a family's own row is
`family == name`, and a target's manifest names no family at all, so it passed.

**The command that was offered then failed in the worst available way.** It fetched the package, staged it,
and refused it for having no `language.json` — naming a temporary directory, at somebody who had pasted the
command the tool itself printed. The kind is known from the index before anything is fetched, so that is
where it is refused now: *`<name>` is an extension, not a language: `slipwai extension install <name>`*.

**And an empty shelf is no longer blamed on your keel.** The Packages tab said "no channel offers one this
keel can load" wherever a table was empty — including where the channel simply lists none of that kind,
which is the usual case for extensions today. Three states, three sentences: no channel could be read, the
channel lists none yet, or the channel lists some and this keel can load none of them.

**Catch-up:** nothing.

**A fairway parked because trunk was red now asks again once trunk is green.** The refusal said the queue
drains the moment trunk is green, but nothing drained it: the captain parked, and a parked fairway is never
relit, so every fairway that asked to merge during a red build waited for a person after the build was
fixed. A merge refused only because trunk was red now carries `waiting: "green-trunk"`. On any pass where
trunk is no longer red, the harbourmaster writes a `cleared` receipt for each park that refusal caused, and
the fairway asks for its merge again.

**A push that loses a race to trunk is gated again, not refused.** If someone else pushed to trunk between
the harbourmaster's fetch and its push, the forge refused the push, and the fairway parked behind a slice
that had passed its gate. The harbourmaster now fetches, rebases and gates the slice again on the new trunk,
up to three more times, all while it still holds the merge ref. A trunk that moves under every attempt is
refused as something a captain can ask for again, not as a park.

**The merge ref has a lease, so a dead machine no longer stops every merge.** `refs/slipwai/merge` had no
lease. A machine killed in the middle of a merge held it until the hour's wait ran out, and then the
fairway that asked was parked. The lease is half of `wait_bound`, which is half an hour by default. The
holder renews the ref while its gate runs, so a long `make verify` never lapses. A holder that has not
renewed within the lease is taken over, and the harbour log says so in a new `merge-taken-over` line naming
the machine it was taken from. Trunk is moved only if this machine still holds the ref once its gate is
over.

**Catch-up:** `slipwai migrate` brings the corrected `scripts/agents/harbourmaster.py`, `claims.py` and
`logs.py`. A fairway already parked by a red trunk is cleared on the harbourmaster's first pass after the
upgrade if the refusal it parked on was written by the new harbourmaster; one parked before that is cleared
with `python3 scripts/agents/harbourmaster.py --clear <fairway> --parked <timestamp> --what 'merge again'`.

**A merge's answer says where its time went.** Every `granted` and `refused` line for a merge now carries
`waited_s` (how long the request sat before the harbourmaster took it up), `lock_s` (how long it waited on
`refs/slipwai/merge` for another machine's merge), `gate_s` (how long `make verify` ran on the rebased
branch) and `attempt` (which try at that slice this was). Integration that feels slow can now be read off the
harbour log: a long queue, a busy merge ref, a long gate, or a slice going round the berth again and again.
A refused merge also names its `slice`.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/harbourmaster.py`. Lines written before it carry
no timings, and nothing reads them as zero.

**The first push of a branch is judged against trunk, not the whole history.** Git's `pre-push` reports
forty zeros for a branch the remote has never seen. The dispatch gate treated that as every commit
reachable from here, so a project with any pre-ledger history could not push a new branch at all — the
refusal named commits already on trunk. The range is now the same one `make check-dispatch` already uses
with no arguments: trunk, up to the branch being pushed.

**Catch-up:** nothing. The next push uses the corrected range; nothing already in the repository has to
be rewritten.

**A note for the host can be put away from the board.** A session's `For the host: …` note is a `told` that
no decision or claim answers, so it stayed under *Waiting on you* until somebody wrote a `read` receipt by
hand. Each message row now has **Done**, which writes that receipt (`POST /dismiss`); a dismissal naming a
message the log does not hold is refused.

**A parked stream is left alone until somebody answers it, and telling it something is the answer.** Four
faults met on one run, and between them they parked every stream and held it there:

- **A captain no longer ends a stage that is committing.** The watch read only the deck log, and the
  implement rung commits an example at a time and writes no deck line until its mark, so a slice that
  committed fourteen times in ninety minutes was ended as having made no progress. A commit on the slice's
  branch now counts, because it is evidence in git rather than the agent's account of itself.
- **A stage that parks itself keeps its reason.** The captain then parked it again with what the gate missed
  (no `demo`, a mark not set), which is true of every stage that stops early and put a second park, hiding
  the first, at the top of the log.
- **A message to a parked stream clears the park.** The board's answer box and `/cruise-tell` write a
  `told` line, and nothing turned it into the `cleared` receipt a park is answered by, so a stream told
  `go` stayed parked. The harbourmaster now writes that receipt, with the message as the answer, for every
  open park the message came after.
- **A parked stream is not relit.** The harbourmaster lit a captain for it every fifteen seconds; the
  captain read the park, said so and exited, so a parked stream's log filled with the same line. It is lit
  again on the pass after its park is cleared.

**Catch-up:** none for the project. A stream parked before this upgrade is cleared by telling it something
after the upgrade, or with `harbourmaster.py --clear` as before.

**A product requirements document carries the files it stands on into the project.** `--prd` copied one
document's text to `docs/prd.md` and nothing else, so a PRD that embedded the wireframes somebody drew and
cited a brand sheet landed as a *Look and feel* section pointing at nothing — and the mock-up stage, whose
whole job is not inventing screens, had a direction it could read about but not see.

Two things travel now, both into `docs/design/`:

- **What the document itself names.** Its relative links and images are resolved against the directory it
  was read from, copied in, and the links rewritten to where they landed — a file carried in under a name
  the document still spells the old way is a file nobody finds.
- **`--design <dir>`**, a folder handed over whole, for the material the PRD happens not to link: a
  stylesheet, a competitor teardown, screenshots.

`commands/mockups.md` reads the directory before it draws a surface and is told to **follow a direction
somebody already settled rather than invent one**, naming the file each decision came from. The docs index
lists what arrived under *Handed over*, by name — a PNG has no first line to read, and material that is
there and unlisted is material the next reader does not know they have.

**Nothing outside the document's own directory travels.** A link to `../../.ssh/id_rsa`, a symlink out of
the tree, an absolute path: each is left exactly as it is rather than followed. A PRD is a file somebody
was handed, and a generate that copied whatever it pointed at would read anything its author could name.
A handed-over tree is bounded at 200 files and 50MB, so a home directory pointed at by mistake is a
refusal naming the size rather than a generate that appears to hang.

**An answer taken away takes its state-move blocks with it.** The internal/external identity rename of
2026-10-08 added `moved {}` blocks to five stack files so that the first apply after the rename moves state
instead of destroying it. They were written after each file's `backing-service:…:end` marker, which put them
outside the answer they belong to — so `./init --auth none` emptied the region and left behind state moves
for resources the pruned stack no longer defines.

`tofu validate` accepts them, which is why nothing had noticed: a `moved` block whose source is gone is a
no-op. What it is not is honest — a file that should be empty was carrying thirteen blocks about resources
the project had just said it did not want. They are inside their regions now, on both clouds, for the
internal, external and Auth0 answers.

**A quickstart that needs a cloud says so before you choose it, not after.** A quickstart answers
`target: aws`, and a target is a package like any other — but the check that greys an unusable quickstart
out of the interview read `languages` and `extensions` only. So a cloud quickstart was offered as usable on
a machine with no cloud installed, chosen, and then refused by the generator several questions later. The
menu now reads the target answer too, and names `slipwai target install <name>` beside it. The keel's own
`none` and `existing` are in the catalogue everywhere and are never missing.

**And each missing package is fetched by its own verb.** The refusal used to put every name behind
`slipwai install`, which is `language install` — so an extension's name arrived attached to the wrong
command, and a person pasting it was told their extension is not a language. Languages, extensions and
targets each get their own line now.

**Catch-up:** nothing.

**A slice waiting on you takes its answer on its own card.** On the voyage, a red card opens on the park that holds the slice and each of its open questions, with a box to answer in. What is sent is a `told` naming the slice, so it clears that slice's park and no sibling's, and the captain records it as the answer to the slice's questions when it carries the slice on. The page does not reload while an answer is being typed.

**A context boundary is tested three ways, and a shared noun no longer settles it.** The context step on
both profiles asked one question — does any word mean two things? — and a product whose host, player,
organiser and trust record all say *listing* and mean the same listing came out as one fairway, 39 slices
long, with two of its three berths empty because fan-out cannot cross a fairway. Now the candidates are the
slices that write one stream (the stories that change one Key Entity, on the standard profile), a stream
is never split across contexts, and every seam between two candidates is tested for language, change and
flow, with the evidence written down as a table before a person is asked. One vocabulary with one reason to
change is still one context, and the proposal now says why. On the event profile `make seams` lays the
evidence out from the model, and `make check-model` refuses a stream written from two contexts.

**Catch-up:** `slipwai upgrade` brings the step, the script and the Makefile target; a model already at
`modelled` with one context is not re-opened, but `make seams` will show what the one-question rule missed.

**A slice run abreast is not charged with the run's own files.** `check-slice-scope` counts untracked files
as the slice's change, and a project made before its `.gitignore` named `.slipwai/preflight.json` and
`.slipwai/logs.unread-*/` saw every berth go red on files `make preflight` and the berth's linking had
written. Untracked run state under `.slipwai/` — the same names the generated `.gitignore` carries — is no
longer read as the slice's. Anything else untracked still is. A slice's own dispatch ledger file and the
feature's `decisions.md` were already allowed.

**A slice already on trunk is never driven again.** A session may ask for its own merge, and in hr-test-2
one did: the captain then judged the run by its gate, found no mark set that turn, and drove a slice that was
already on trunk three more times before parking on it. A `merged` line, or a `granted` merge answering a
`request` in the fairway's own log, now ends the slice — checked before the claim, after every run and before
the captain asks for a merge of its own — and a grant found this way is written as the fairway's `merged`
line, so the claim closes rather than being resumed by the next captain.

**A slice's dispatch line travels in the slice's own pull request, and starting or merging a slice records
itself.** From one `/sail` run with five slices in flight on a trunk that only moves through pull requests:

- `make dispatch` writes each slice its own ledger file, `.slipwai/dispatch/<feature>/<slice>.jsonl`, into
  the slice's worktree as well as here where the worktree exists, and `check-slice-scope` lets a
  `slice/<id>` branch commit its own file and no other. A line no longer has to reach trunk in a records
  pull request before the slice that names it can pass `check-dispatch`, and five branches no longer append
  to one file that conflicts at its last line.
- `make dispatch` writes the `claimed` deck-log line for every slice it starts, and takes
  `DISPATCH_FLAGS="--slice <id>[,<id>]"` to start only the slices `/sail <slice-id>` names, saying
  clearance's reason for any named slice that may not start.
- Clearance counts a slice with a `dispatched` or `taken-here` ledger line as running even with no `claimed`
  line, and reads a slice as done when a first-parent merge on trunk names its `slice/<id>` branch — the
  subject a forge writes for a pull request, which survives the branch being deleted — so nobody writes
  `merged` lines by hand. A claim for the `prepare` band is spent once the slice's marks are set, so a
  prepared slice waiting for its implementation slot holds none.
- `disk_floor_gb` in `harbour.json` holds every slot while the checkout's disk has less free than that, and
  says how to free it.
- `check-speckit` names the integration to repair instead of `<integration>`, and says that a new worktree
  needs `make agents` first. `sail-slice-watch` says a delegate that cannot start one of its own hands the
  fresh-context diff review back to the host rather than looking for a tool it has not got.

**Catch-up:** `slipwai upgrade`, then `make agents`. Lines already in `.slipwai/dispatch/<feature>.jsonl`
keep counting; nothing moves them.

**A slice on the voyage is named.** The work columns showed `S10` and a clearance line. They now read `S10 = Appoint a moderator`, the short description from the split's Value column. The slice graph's next cell is a dependency, and it is not used as the name.

**Catch-up:** restart the board and reload the voyage. The names are already in the split; a board that is running does not re-read its own code.

**A slice run abreast starts in a berth that has what its session needs.** A worktree is the committed
tree and nothing else, so a slice's first sessions in hr-test-2 exited 1 three times in six seconds: the
harness passed `--mcp-config .mcp.json`, and the branch had been cut before the file was committed. The MCP
file is now passed by the project's absolute path. A berth is also given the projected commands and
delegates under `.claude/` — without which `/drive` is not a command — and a link to the project's `.env`.
A berth whose `.slipwai/logs` a session had already written into keeps those lines at
`.slipwai/logs.unread-<time>` and is linked to the shared log, where before every later line missed the
gate.

**Catch-up:** `slipwai migrate` (or `slipwai replay` and a merge, on 2.x) brings the corrected
`scripts/agents/harness.py`, `registry.json` and `moorings.py`. A fairway parked by this, with "`/sail`
exited 1", is cleared with `/cruise-tell` or `harbourmaster.py --clear` once they are in.

**A slice the captain runs in its own berth can pass `check-dispatch`.** The captain wrote `claimed` before it
started the slice's session, so clearance read the slice as running, and `make dispatch` refused to write the
ledger line for it — every commit on the slice was then refused as work no dispatch accounts for. The captain now
writes the slice's line into its berth and commits it on `slice/<id>`, and `make dispatch` in a session the
captain started writes the line for that slice rather than refusing it. Request (`R3`) and question (`Q7`) ids in
a commit subject are no longer read as slices.

**A stage's name now says who runs it, and that is how you can tell it has a delegate at all.** `/sail`'s
ladder has twenty-one stages and ten of them are sent to a fresh context with a scope the harness enforces;
the other eleven stay with you. Nothing in the name said which was which. `writes` and `commands` said it,
two columns further along, in a table nobody reads at three in the morning — and the only part of it a
person editing `.specify/models.json` ever sees is the key.

So every delegable stage is named for its purpose and then for the crew member who does it, and every stage
that stays on the host keeps the work's own name:

| Was | Is | Its delegate |
|---|---|---|
| `gaps` | `gaps-lookout` | reports what is missing and touches nothing |
| `tasks` | `tasks-quartermaster` | issues the stores in order |
| `implement` | `implement-shipwright` | builds to a plan that is already complete |
| `converge` | `converge-navigator` | says whether the course was held |
| `review` | `review-mate` | reads the work and signs nothing off |
| `adversary` | `adversary-privateer` | attacks under letters of marque, never repairs |
| `mutation` | `mutation-shipworm` | bores holes on purpose to see whether the hull leaks |
| `skipper` | `decide-skipper` | decides one product question as the owner would |
| `hand` | `demo-hand` | runs the demo as the actor |
| `bosun` | `unblock-bosun` | gets a blocked run moving |

The types in `agents/` take the same names (`sail-implement-shipwright`), and the whole-slice delegate is
`sail-slice-watch`. The purpose leads rather than the crew member, for two reasons: a delegate reads its own
job in the first word of its name, and the name a stage had before is still the start of the name it has now
— so `/sail`'s rungs still match the words the method uses for them.

Rung titles are untouched. **Implementation** is still **Implementation**; a title names the work and the key
now names who does it. The commands are untouched too: `/gaps`, `/adversary` and `/mutation` are what you
type, and Spec Kit still owns the plan, tasks and implement commands the ladder runs.

**Catch-up:** nothing you must do. A `.specify/models.json` still keyed `implement` is read under that name
and says so, `scripts/agents/models.py --set implement=fast` resolves to the new key, and a benchmark record
written before today is counted as the stage it was. `slipwai migrate` rewrites the table and the agent
files; the roles you mapped survive it, as every edit to a generated file does.

**A slice in flight is carried on whatever stopped its captain.** A captain killed, stopped or rebooted and
relit on the same machine took its own claim back, found no park and no takeover, stepped past the slice it
had claimed and said *nothing to start* for ever. A slice claimed and not merged is now resumed whenever it
is not parked, unless another captain on the same machine is working it at that moment.

**`fleet stop` ends the running stage and writes `stopped`.** The captain had no handler for the signal, so
it died where it stood: its `/sail` went on running with nothing watching it, the claim stayed taken and the
log said nothing. Now the stage's whole process group is ended, a `stopped` line names the slice, the claim
is given back once that line has travelled, and `fleet stop` says this instead of promising a boundary. The
board shows such a stream as `stopped` rather than, after a while, `stalled`.

**A dead harbourmaster is started again.** Nothing restarted one while any captain was alive, so a captain
waiting on a merge sat out the wait bound and parked a slice that had passed its gate. Each captain now
checks at the top of its turn and while it waits on an answer. Where the harbourmaster's pid file names a
process that has gone, the captain starts a new one and says so. It holds a lock while it does, so that
two captains start only one. A harbourmaster with no pid file, which is one a person started by hand, is
never doubled.

**A run that falls over is retried before it parks.** A missed mark, no demo, a stage ended because its log
went quiet and a `/sail` that exited non-zero all parked on the first run. Only a demo sent back was
retried. They now all count against `attempts`. Each retry is told why the last run did not close, in its
prompt and in `SLIPWAI_RETRY`. When `attempts` is spent, the park gives the last reason and how many runs it
took.

**Catch-up:** none needed. Fairways stuck on *nothing to start* with a slice claimed and not merged pick it up
on their next turn once this version is installed.

**A storyboard on the voyage keeps its formatting.** The window's seat is part of the mock-up's address, so the stylesheet, the script and the next frame load from the project that window is looking at. A query on the frame was dropped by every one of those.

**Catch-up:** nothing. The next voyage this board serves is the new page.

**A storyboard on the voyage now shows its styles and its screens when it links `docs/design/`.** The
mock-up stage is told to follow what the project was handed under `docs/design/`, so a storyboard often
links that stylesheet and those drawings, and its specification, by their place on disk
(`../../../docs/design/mockups/styles.css`, `../spec.md`). The board served the storyboard one directory
shallower than it sits, so every one of those links missed: no styles, empty frames. A mock-up is now served
at its own path in the project, under the window's seat (`/mockups/by/<seat>/specs/<feature>/mockups/…`),
and that route also serves the feature's `spec.md` and anything under `docs/design/`. The rest of the
project stays refused. The older `/mockups/<feature>/<name>` addresses still work.

**Catch-up:** none for the project. Restart a running `slipwai bridge --serve` after upgrading.

**The eleven agent briefs are assets now, and the scope they are held to is still generated.** Each type's
standing brief was a Python string literal, so `agents.py` reached its 350-line budget and was cut at a
paragraph boundary: `cruise_agents.py` exists because three more briefs would not fit, and the bosun's words
have been living in a file named for the cruise, where nobody reading about the bosun would look. They are
`assets/toolkit/agents/sail-*.md` now — one file per type, beside the skills and the commands, edited like
any other prose this repository ships.

What did not move is the frontmatter. `name`, `stage`, `writes` and `commands` are still generated from
`stage_models.STAGES`, because they are the scope every harness projection enforces: a brief that wrote
`writes: none` for itself could disagree with the table, and the harness would enforce whichever it was
handed. A brief that names one of those four fields is refused rather than merged.

This is also the first templated asset the keel has — everything else under `assets/` is copied byte for
byte — so it comes with the gate for that. A brief interpolates eleven named values and no others
(`{{make}}`, the paths the `/cruise` delegates read, two passages the ladder owns), the substitution is a
closed set rather than `str.format` so that a `${VAR}` or a JSON example in a brief is never an escaping
question for the person writing it, and `make verify` holds both directions: every token an asset names is
provided, and every value provided is named by some asset. An unresolved `{{make}}` shipped into somebody's
repository would read as a typo in the method, in a file that is valid markdown either way.

Nothing a project receives changed. The eleven generated files are byte-for-byte what they were, proved
against digests taken from the generator at the commit before the move and kept in
`tests/fixtures/agent-briefs.sha256`.

**Catch-up:** nothing. `agents/sail-*.md` in a generated project is the same text it was; regenerate or
not, as you like.

**A delegate's standing brief now names the skills its stage reads.** The implementer is sent to `tdd`,
`testing` and `refactoring` before its first RED, and to the skills that shape the code it writes; the
reviewers to `acceptance-review`, `test-design-reviewer` and `hexagonal-architecture`; the lookout and the
privateer to the same skills the `/gaps` and `/adversary` commands already named; the bosun to the hexagon it
stubs behind and the ADR shape it writes. Until now only the demo hand and the skipper named one, and the
other briefs restated a digest of the discipline instead — a fresh context read the digest and never opened
the skill. A skill the catalogue withholds from projects without its capability is named *where shipped* — including
in the quartermaster's styling passage, which a project with no browser app received with two names it had no
skill for — and the keel's suite holds every name a brief uses, as rendered, to a skill the toolkit has.

**Catch-up:** `slipwai migrate` brings the briefs.

**A project that elected no extension is no longer handed one extension's tool name.**
`scripts/agents/registry.json` is the keel's catalogue of coding agents and it travels into every generated
project. Claude Code's headless row carried `--allowedTools 'Bash,Skill,Agent,WebFetch,WebSearch,mcp__codegraph__*'`,
so every project ran its sessions under an allow-list naming the code index whether it had elected the
index or not — and a reader finding it there had every reason to think the keel brought it.

An `extension.json` now declares `tools` beside `hooks` and `guards`: the names a headless session must be
allowed to call to reach that extension, as a list of strings in the harness's own spelling. The generator
writes them to `scripts/extensions/available-tools.json` the way it already writes the other two,
`hooks.py --elect` records the elected ones in `.slipwai/hooks.json`, and a harness row says where they go
with a `{tools}` placeholder **inside** the allow-list it already has — a second `--allowedTools` flag is
not a merge on every harness that has one. A row with no placeholder is left exactly as recorded rather
than handed a flag nobody has checked it accepts.

Nothing is validated against a harness. A tool pattern is the harness's spelling, and a keel that checked
them would be a keel that has to be released before an extension can use a tool it invented. What is held
is the shape, and `tests/test_extension_reach.py` holds the registry to carrying no extension's name in any
value a session runs under — `permissions`, `command`, `env` and the rest, as against a `source` or a
`projectMcpReason`, which are dated evidence and stay as recorded.

**The keel says *the code index* for the thing.** Twenty-nine notes in the registry and the architecture
view's own prose named the product where they meant the capability. The product is still named where the
keel is naming a file format or quoting what a file says wrote it: `slipwai survey` opens
`.codegraph/codegraph.db` if it is there, the way it reads `.git`, and `./init --extension codegraph` is
still the command a refusal gives you.

**Catch-up:** a project that elected codegraph before this generates the identical session command, because
the election now supplies the name the registry used to. One that elected nothing loses a tool name from
its allow-list that nothing in it could reach.

**`slipwai migrate` works in an installed copy.** It applies the committed rename table to a version 1
project, and read that table from beside the keel — where the wheel, the source distribution and the
executable had never carried it. In a checkout the file is at the repository root and every gate was
green; everywhere else the verb ended in a `FileNotFoundError` naming a path inside the installed package.
All three distributions carry it now, and a copy that somehow has not got it refuses in one line saying
nothing has been changed, rather than raising a traceback at somebody halfway through a migration.

**What a distribution carries is now said once.** `assets.BUNDLED` names it, and `tests/test_bundled.py`
holds the wheel, the source distribution and the executable's spec to that list — the gate that was missing,
since the one thing no checkout can notice is a file it has and an installed copy does not.

**Catch-up:** `slipwai upgrade`, or reinstall, if `migrate` ended in a traceback for you.

**`slipwai list` stops calling an installed target a language.** The four kinds of package share one
directory and are told apart by the manifest each carries; the installed half of the Languages listing read
every directory in it, so a target installed beside a language appeared under **Languages**, with its
version, as though a project could be generated in it.

The offered half had the same fault from the other end and was fixed first — this is the half on disk, and
the two are now the same rule: a language is a directory holding a `language.json`.

**Catch-up:** nothing.

**Approve or disapprove a storyboard from the voyage.** Approving marks every drawn state approved and starts the next step: the model on an event-modelling project, the chart on a standard one. Disapproving parks the states, asks why, and leaves the storyboard where it is. Either press locks both buttons, and a locked button looks locked. A model session that is still running stays on the voyage after the board restarts; that window has not got the lines from before.

**Catch-up:** `slipwai migrate` brings `make model-next`. Until then, approving on an event-modelling project says the target is missing.

**The voyage tells "something wants you" from "everything has stopped".** The Slices step is amber, with `!`, while something waits on a person and slices are still at work — a park on one slice, a question, a note for the host, decisions past the ceiling — and red only when nothing is at work until a person acts. Its line names what wants you rather than counting it.

**The two identity questions are now `Internal authentication` and `External authentication`.** They were
*Staff* and *Customer*, which read as a guess about who uses the product: plenty of projects authenticate
operators, partners or agents rather than staff, and plenty have members or citizens rather than customers.
Internal and external say the thing that actually differs — which side of the organisation the account is on
— and that is the distinction the two axes have always been about.

Everything the keel says follows: the interview's two questions, every option's description, the generated
`README.md` and the cloud architecture pages, the Keycloak notes, `.env.example`, and the browser app's own
comments.

**The two cloud stacks are renamed too, and this is the part to read before you deploy.** A terraform
resource address is state, not a name: `aws_cognito_user_pool.staff` becoming `.internal` is, to terraform,
one resource destroyed and another created — which for a user pool is every account in it gone. So every
renamed address ships with a `moved` block, which tells `tofu plan` to move the state instead. The files are
renamed with them: `cognito_staff.tf` → `cognito_internal.tf`, `cognito_customers.tf` →
`cognito_external.tf`, `entra_staff.tf` → `entra_internal.tf`.

**What did not change.** The axis keys are still `auth` and `users`, the capabilities are still `auth-*` and
`users-*`, the Keycloak realms are still `app` and `customers`, and `OIDC_*` / `USERS_OIDC_*` are untouched.
Those are identifiers a running service and a generated project already read, and renaming one is a
migration rather than a rename.

**Catch-up — do not apply before you have read a plan.** On a project with an AWS or Azure stack that has
already been applied:

```sh
slipwai migrate          # brings the renamed files and their `moved` blocks in
cd infra/service && tofu plan
```

**Read that plan and do not apply until it says no resource will be destroyed.** The `moved` blocks are
what make it say that; a plan that still shows a destroy means one address was missed, and applying it would
take the pool, the app registration or the connection with it. Report the address and nothing is lost.

Your `*.tfvars` need the two renamed variables: `staff_callback_urls` is `internal_callback_urls`,
`customer_callback_urls` is `external_callback_urls`, and the `auth0_` forms of both the same way. A
variable is not state, so that is a rename and not a migration — but `tofu plan` refuses an undeclared one,
which is the gate that stops you missing it.

A project with no cloud target has nothing to do.

**A whole capability now gets six readings in one Capability gates rung, and a slice keeps only what it can answer alone.**
The rung replaces the *Mutation gate*. It runs when a capability's last slice has merged and before the
person's demo, in this order:

1. converge over the capability's whole diff, against the specification and every slice's tasks
2. `/gaps` over that diff
3. the design review from screenshots
4. one `/adversary` pass, only where a slice widened a trigger
5. `/mutation`
6. `sail-demo-hand` walking every example of every slice

**Convergence no longer runs per slice.** It asks whether the code does what the specification requires, and
that has its answer only once the slices sharing a requirement are all built. Its two-pass limit, its
re-open rules, the clean-tree rule and the "close the class, not the instance" rule govern the capability
gate unchanged.

**No slice is attacked.** The *Adversary* rung is now *Attack surface*. It writes the slice's trigger table
(identity and money rows added) under a heading ending `trigger record`, and `make check-decisions` accepts
that as the slice's row. The capability is attacked only where at least one slice widened a trigger, or with
`--full`. Otherwise the gate writes a skip naming the tables it relied on, and the skip clears the gate.
**The full pass the slice closing a feature's split used to take is gone.**

**What stays per slice is scoped to what the slice added or changed.** Screen design covers only its own
screens and the elements it changes. The review reads the diff against the merge base, and its findings point
only at added or changed lines. Anything about untouched code is noted for the capability or stowed, never
fixed in the slice, and the reshape refactors only the slice's own lines. The *Demo* rung no longer opens a
browser. Each example is recorded under `## Examples proven` in `tasks.md` against the test that proves it,
and that record gates the push.

The record is `specs/<feature>/capabilities/<capability>/gates.md`. It holds `## Convergence`, `Reviewed:`
lines and a final `Cleared:` line. `scripts/agents/capabilities.py --gates` lists capabilities owed their
gates, and `--due` lists a demo only once they clear. Findings and open convergence tasks at or above the bar
are fixed in a follow-up slice in the same fairway before the demo. Those below it go to the careen.

**Under the `open` release mode**, where a merge reaches the actor at once, converge, the gaps trace, the design
review and the hand's walk run per slice as well. A slice that widened authorisation, identity or money is
attacked before its push, because anything not covered would be live rather than dark. The capability's
converge, adversary pass and mutation still run. Under `keystone` the gates run on the capability's last slice
before its merge.

**Catch-up:** `slipwai migrate` brings the ladder in `commands/sail.md`, `commands/adversary.md`,
`commands/gaps.md`, the hand, lookout, privateer, navigator, mate, slice-watch and quartermaster briefs,
`.specify/extensions.yml`, `scripts/agents/capabilities.py`, `scripts/check-decisions.py` and the tasks
template. Then run `make agents` so the harness gets the new command and brief text. A slice already past
implementation finishes the old way. From the next slice on, skip its convergence, record its examples
proven, and write its adversary row as a trigger record. A capability whose last slice merged before you
upgraded owes its gates before its demo: run `python3 scripts/agents/capabilities.py --gates` to see which.

**The catch-up notes now open with the way from a merge to a project your coding agent can work in, whether
or not the migration stopped at conflicts.** A migration that stopped at conflicts used to leave the rest of
the way — `slipwai migrate` again, `make agents`, a new agent session — in a report that scrolled off, so a
project could be merged with its agent still running the old ladder and only a failing `check-agents` to
say so. `.slipwai/catch-up.md` now opens with *First: set the project up* on every migration, the crossing
from version 1 included. It names the files the merge stopped at and walks seven steps in order: resolve
each file (take the factory's side of `commands/sail.md` and the other generated pages, then re-apply your
own edits), commit, `slipwai migrate` again, `make agents`, `make check-agents`, start a new session, and
confirm with `make crossing` and `make verify`. A clean migration did the first four steps itself, and the
section says where to start. The stop report points at the section rather than repeating it, and `/catch-up`
will not go on while a merge is in progress or `check-agents` fails.

**A catch-up page is archived, never deleted or overwritten.** The page used to be thrown away when the work
was done and overwritten by the next migration, losing the one record of what that upgrade asked. Now each
page ends naming its own archive path, `.slipwai/catch-up/archive/<from>-to-<to>-<UTC time>.md`. `/catch-up`
moves it there when the work is done. Before writing a new page, `slipwai migrate` moves whatever page it
finds there too, the crossing from version 1 included. A page from before this change is named from the
versions in its title and the time it was last written. A page already archived is never archived twice, and
an archived page is never overwritten: a different page under the same name takes the next free suffix. The
archive stays on the machine and is git-ignored, like the page.

**Catch-up:** `slipwai migrate` brings the new `/catch-up` page and the `.gitignore` line for
`.slipwai/catch-up/`. A `.slipwai/catch-up.md` left by an earlier upgrade is moved into the archive by that
same migration, so there is nothing to do by hand.

Step 4 of that section says `make agents` installs a coding agent the project has moved to since `./init`,
where that agent names itself in its environment, and that `./init --integration <agent>` is for the case it
could not tell — rather than sending everyone to `./init`.

**Four faults that only CI could see, and one of them was a real bug on Windows.** The keel's gate had been
red on every push for a day while it was green on a laptop every time — which is the failure mode the two
gates exist to prevent, so each is now checked where it broke.

- **`fleet list` and a second `fleet start` killed what they asked about on Windows.** `os.kill(pid, 0)` is
  a signal on Unix and `TerminateProcess` on Windows, where the signal number is the exit code and 0 is as
  fatal as any other. So the liveness check ended every process it was asked about and then reported that
  nothing was running. Windows is asked through the process handle now, and a test that starts a real
  process and asks twice runs on every platform.
- **The harbourmaster could not merge in a repository with no `user.name`.** A rebase that replays a commit
  writes one, and writing one needs a committer. It now says exactly that, with the `git config` that fixes
  it, instead of relaying nine lines of git's advice inside a refusal about something else.
- **PyYAML was never pinned.** Four tests read workflow YAML and three more read a chart or a model; they
  passed on a laptop that happened to have it and errored in CI. It is in `requirements-dev.txt`, and
  `make test` puts the pinned tooling on the path beside `src`.
- **`make model` needs a Chromium that will start.** The renderer's own sandbox cannot initialise on a
  runner, so `make test-docs` now *skips that one command with the reason* rather than failing — and CI
  passes `MERMAID_PUPPETEER_CONFIG` so it is checked rather than skipped.

**Catch-up:** `slipwai migrate` carries the Windows fix into a project's `scripts/agents/fleet.py`. On
Windows, `slipwai fleet` was reporting a run it had just stopped.

**The specification is clarified and checked, and a slice is analysed before it is implemented.** After `/speckit-specify`, `/sail` runs `/speckit-clarify`. It then runs `/speckit-checklist` and the read-only find-gaps survey in parallel against the clarified specification; after both return, the host runs the find-gaps conversation and writes confirmed answers back. After tasks, and before implementation, it runs `/speckit-analyze`: a read of the spec, the plan and the tasks, writing nothing. A finding goes back to the plan or the tasks. `/speckit-taskstoissues` is not part of the loop.

**Catch-up:** `slipwai migrate` brings the command pages, the workflow page and `docs/intake/README.md`.

**A decision can be marked read from the board, and a person's own answer is never owed a read.** The
decision ceiling counts decisions with no `read` receipt, and nothing but a hand-written line could make
one: hr-test-2 parked over its ceiling with a board that showed every decision and could take none off.
*Waiting on you* now lists a stream's unread decisions with **Mark read** on each and one for all of them,
which writes the receipt the ceiling counts. A decision the captain recorded as `decided_by: human` —
a person's answer to a park, `decide for me` among them — no longer counts toward the ceiling.

**Slices worked abreast no longer mint the same decision number.** Each delegating session took the next
`D<n>` after the last entry it could see, so two slices came back with D28 to D30 apiece.
`scripts/agents/ids.py reserve decision <count> <slice>` hands out numbers under a lock shared by every
berth, past every number on trunk and on every `slice/*` branch, and `/cruise` now allocates with it.
`check-decisions.py` refuses a number used twice and no longer asks for contiguous, in-order numbering,
which slices merging in their own order could not meet.

**Catch-up:** `slipwai migrate` (or `slipwai replay` and a merge, on 2.x) brings the corrected
`scripts/agents/inbox.py`, `ids.py`, `check-decisions.py` and `commands/cruise.md`. A fairway parked over
the ceiling is let go by marking its decisions read on the board.

**The dispatch ledger lives under `.slipwai/dispatch/`, not in `specs/`.** `make dispatch` now writes
`.slipwai/dispatch/<feature>.jsonl`, committed beside the run's other records, rather than
`specs/<feature>/dispatch-ledger.jsonl`, which sat in the feature's specification as though it were part of
it. A feature folder is what the product is to do; the ledger is evidence about how a run worked it. `/sail`
now also says how the ledger reaches trunk: in the merge that lands the first slice it names, never as a
commit of its own, because a push to `main` may be a deploy and one line of evidence is not a change.
`check-dispatch` and the `pre-push` hook read both homes, so nothing goes red between upgrading and
migrating.
The `pre-push` hook now judges the ledger in the commit being pushed rather than the working tree, so a
ledger written and never committed is refused before the push rather than by CI on a clean checkout.

**Catch-up:** `slipwai migrate` moves every committed `specs/<feature>/dispatch-ledger.jsonl` to
`.slipwai/dispatch/<feature>.jsonl` with `git mv`, in the commit it makes after the merge. Where a file is
already at the new home it is left alone and named in the report; append one to the other and remove the old
one when convenient.

**Everything a run is set to is one box with a tab each, and two of the settings now have a control at
all.** Speed and Fine tune were two cards; who answers at each stop was a third; and the two files the
ladder actually reads had nowhere to be seen — `.specify/sail.json`, how much one implementation delegate
is handed and how many failing tests a cycle opens with, and `.specify/models.json`, which role each stage
runs under. Both were a command typed into an agent by somebody with the board open in front of them.
Asking "what is this run set to" was asking four questions in four places.

The Settings card carries all five: **Speed**, **Fine tune**, **Who answers** (`/cruise-settings`),
**Delegation** (`/sail-settings`) and **Models** (`/model-delegation-settings`). Each panel names the file
it writes. The telegraph's two tabs are the board's own and are always there; the other three appear only
where the project has that file, because a tab offering to set a file that is not there would be a control
that refuses every press.

**Written by the project's own scripts, never by the board** — the rule the stops already followed, now
also for `scripts/agents/sail.py --set` and `scripts/agents/models.py --set`. Each validates against the
same table the board renders from and `make check-agents` holds both files' shape, so there is no second
writer to drift from the project's own checker. Which roles a stage is offered is read from the project
too: `models.py` accepts any role name, so offering one this project has not mapped would be offering a
fall-through dressed up as a choice.

**The tabs are radio buttons and a stylesheet.** The published copy of a board is one file with nothing to
press and therefore no JavaScript, and a box whose tabs only worked on the served copy would be the two
copies disagreeing.

**Three checks an extension is held to were wrong about the thing they were reading.** The three published
extensions had never run conformance — no CI at all — so nothing had said so.

- **`recovers` read line by line.** Every real message is written the other way: the trouble, then
  `Install it:`, then the command, indented. So the first line of every one of them failed and the command
  two lines below was never seen. It reads a message now — a problem line and the lines under it — and a
  problem with nothing after it still fails.
- **`./init` could never be recognised as a remedy.** The pattern had a word boundary before it, and the
  character before `.` in `  ./init --extension uipro` is a space, so `\b\./init` matched nothing. It is the
  one command every extension names.
- **`projects` only excused a stop for a missing tool**, recognised by words like *not found*. The scratch
  project it runs in is deliberately bare, so an extension that acts on a browser app correctly does nothing
  there and says `this project has no browser app for it to design` — no such words, failed for doing the
  right thing. What makes a stop legitimate is that it names the way on, which is what obligation 6 already
  asks of it.

**Catch-up:** nothing. Three packages that were conforming all along now say so.

**`generate` now finishes the project it makes: it runs `./init` in it, and the board lands there.** Until
now both faces stopped at `created: <path>`. The next step — `cd` into it and run `./init`, which installs
Spec Kit, projects the skills and commands into your coding agent, and is the one step that reaches the
network — was a sentence in the guide, and nothing in the new tree works until it has run.

In the terminal, the interview ends by running it, with your standard input, so Spec Kit can ask which agent
it is for. A scripted `slipwai generate` is unchanged: it is left with the next step unless it is given
`--init`, and `--no-init` declines it in the interview.

On the board, the interview now asks one question the terminal cannot ask well — which coding agent, from
the thirty-six the registry knows — and when the project is made the board **attaches to it**: it is that
project's board from that moment, with a card naming what was made and tailing `./init` as it runs. The
run is a child that outlives the request, so the page never hangs waiting for Spec Kit to install.

`./init` runs through a pseudo-terminal, so the card fills line by line as it happens: the script shells
out to pip, to uv and to Spec Kit, every one of which line-buffers to a terminal and block-buffers to a
pipe, and down a pipe the card showed two lines for two minutes and then everything at once. The chip
beside the project's path carries a running clock.

**Every log on the board is a scrolling tail now** — a stream's own log, the event feed, and the two logs
a generate leaves. Each is bounded, opens on its newest line, and scrolls for the rest; the event feed
shows every line the fold carries rather than the last fifteen.

The board's interview asks for the **repository to push to** as well, whatever the target is. `./init` asks
for that one over `/dev/tty` — the terminal, not standard input — and so does the extension menu, so a
child of the board inherited whoever started it: the question printed into the card while the read blocked
on a terminal nobody was looking at. The child now runs in a session of its own, which has no terminal to
reach, so both questions do what they already do for a scripted run: nothing. The answer given here is
handed to `./init` where the target has a pipeline to configure.

The board also gained a **Looking at** card: the directory it is a view of, and a box that points it at
another one. Moving the board no longer means stopping it and starting it again with `--root`, which is
also how you watch a `/sail` or `make cruise` that is already running somewhere else — the board is a fold
of that project's logs, so attaching to it is all there is to it.

**Catch-up:** nothing. This is the factory's own behaviour, not a project's; an existing project's `./init`
is unchanged.

**A project can be started from a product requirements document, and the board takes it to a specification
a person reads before anything is built.** The interview's last question is a file picker on the board and a
path in the terminal; `slipwai generate --prd <file>` copies it into the project as `docs/prd.md`, listed in
the docs index, before the first commit. After `./init`, the board runs `make draft`: one headless session of
the coding agent, with the new `commands/draft.md` as its rules, that ratifies the constitution and writes
the first `specs/<feature>/spec.md` from the document — every call the document does not settle recorded
under its own `## Assumptions` heading — and stops. The board then shows **Continue the build**, which runs
`make launch` (`commands/launch.md`): the chart and the split in a second session answering stops as
`/cruise` does, `/cruise` enabled, and the fleet cast off. Nothing runs unattended until a person has had
the specification in front of them and pressed the button. Both `make draft` and `make launch` are typeable
in a terminal, and `/draft` and `/launch` are commands in every installed harness.

**Catch-up:** `slipwai migrate` carries `commands/draft.md`, `commands/launch.md`,
`scripts/agents/draft.py`, `scripts/agents/launch.py` and the two Makefile targets into an existing project.
A project that already has a PRD puts it at `docs/prd.md` and runs `make draft`.

**`./init` started from the board is given the login shell's environment.** A board started at login has
`PATH=/usr/bin:/bin`, and the `./init` it started with that found neither brew, uv, Spec Kit nor the
cloud's own tools on a machine that had every one of them, then fell through to the system pip and a
Python too old for Spec Kit. The generate child already got the login shell's `PATH` and exports; now the
handover child does too.

**Catch-up:** nothing — rerun `./init` from the board, or in a terminal, where it stopped.

**The board has a Voyage tab: what stage this project is on, read off the tree.** A strip of eight stages —
PRD, init, constitution, specification, event model, chart and split, slices, accepted — each done, working,
waiting on you or still to do, with the file that proves it and the command that moves it. Nothing on it is a
status field anybody typed: a stage is done when the thing that proves it exists, working while the board's
own child or a captain is on it, and waiting when a park or a failed step asks for a person. Under the strip,
the committed `docs/event-model/model.drawio` in draw.io's own read-only viewer with each slice's caption
stroked by where the slice stands, and the slices in four columns folded from the deck logs. A generate
lands here, with `./init` and the draft saying their lines on the same page, and **Continue the build** lives
on the current stage.

Two smaller things with it. Claude Code's print mode writes one JSON event per line, and the card now says
the assistant's words, the tools it reaches for and the result with its cost, rather than the JSON. And
draw.io's viewer is fetched once from viewer.diagrams.net into `~/.slipwai/` and served from there after,
rather than carried in the wheel at four and a half megabytes.

**Catch-up:** nothing. The viewer arrives the first time the tab is opened with a network.

**The Board tab is the landing, and everything live is on the Voyage tab beside the stages and the
model.** The Board now says what directory it is looking at, where that project stands in one line, and
offers the two ways in — start a project, adopt a repository. The streams, the inbox and its answer boxes,
the speed, the fine tune and the last lines moved to Voyage with their controls, under the model and the
work, so how the work is going is read on the page that says what the work is. The published copy is
unchanged: the live cards alone, with nothing to press.

**Mock-ups are on the Voyage too.** Every wireframe the mock-up stage wrote under `specs/<feature>/mockups/`
is shown small, by its own title, with the whole page a click away — served by the board from the project,
with its stylesheet, and nothing outside that directory.

**The model has its own controls, and a slice is called what the split calls it.** The model's bar carries
nudge, zoom, actual size, fit and full screen; the canvas is dragged to pan and wheeled to zoom, and it opens
with the lanes fitted to its height at the left edge rather than the whole timeline squeezed into its width.
A slice card says `S01 · Set up an account`, read off the split's table, rather than the id alone. And where
the split is written and no captain is running — a launch whose fleet never lit, a machine restarted — the
Slices stage says so and a **Cast off the fleet** button runs `make cruise` with its lines on the page.

**Catch-up:** nothing.

**The board proposes the directory it is looking at as the output parent, not the directory its process
happens to hold.** A board started at login holds `/`, so **Start a new project** proposed `/`, and
pressing Generate on any target ended in a traceback from a read-only filesystem. The proposal is now the
board's own root — the harbour it serves, or wherever it was last attached — and the login service is also
started in that directory on all three platforms. `slipwai generate` itself now refuses an output parent it
cannot write in, naming the directory and the flag, instead of tracing back.

**Catch-up:** `slipwai bridge install` again, once, so the service file carries its working directory.
Until then, type the output parent on the form.

**The README's passphrase row says where a target keeps it.** The row that told a person to keep the state
passphrase somewhere now says that a target which can keeps it in the account it bootstrapped and reads it
back, and that the printed copy is for the day that account is gone — which is what the aws and azure
packages do from their next release.

**Catch-up:** nothing; a regenerated README carries the new row.

**GitHub is where slipwai lives and where it is published from.** `ROBCOATVG/slipwai` on GitHub is the
canonical repository; its standard runners are free for a public repository on Linux, macOS and Windows,
which is the three-platform gate this keel promises. A `v*` tag pushed there runs the gate on the tagged
commit, then builds and smokes the wheel and the executable on each platform, then publishes: the wheel and
source distribution to PyPI by trusted publishing, with no token stored anywhere, and a GitHub release for
the tag carrying each platform's executable and its `.sha256`. Nothing is published from a fork, from a pull
request or from `main` without a tag.

The project's links, the presets' `repository` and the upgrade message for the executable now name
GitHub, and the README carries the gate's badge and the Python versions beside the PyPI one.

**Catch-up:** none for a project. A copy of the executable installed earlier is replaced from
`https://github.com/ROBCOATVG/slipwai/releases`.

**Hand over the whole folder your brief is in, and it is sorted for you — on the board as well as in a
terminal.** Carrying what a PRD stands on arrived as two flags and no way to use either from the generate
form, which is where most people start a project.

**Everything else** on the form is a folder picker, and `--brief <dir>` is the same thing typed. Whichever
file in it reads as the requirements document becomes `docs/prd.md`; everything else lands under
`docs/design/`. The document is found three ways, in order of how much each proves: the name a PRD usually
has, a name that says what it is, and the document's own first heading — which survives a file somebody
called `v2-final.md`. A folder with no requirements document in it is an answer rather than a failure: it
is all design material, and the specification is written in the agent the way it always could be. What was
decided is printed, so a wrong guess is visible rather than silent. `--prd` and `--design` still name
either half exactly, and win where both are given.

**A document's links are resolved against the document and contained by the brief**, which are two
different directories and were one. A PRD sitting in `docs/` inside a brief folder may point at
`../wireframes/` and have it carried, and still reach nothing outside the folder handed over.

**`--design` on its own is no longer refused.** `commands/mockups.md` reads `docs/design/` whether or not
a PRD exists, so a brand sheet handed over with the specification written in the agent afterwards is a
direction the mock-up stage follows just the same — the refusal was the keel insisting on a dependency its
own stage does not have.

**On the board the brief is a path, not an upload.** The board binds this machine only and generates on
it, so the folder is already somewhere the verb can read: carrying its bytes up through a browser and
writing them back out would be a copy nobody asked for, with a size limit nobody needs.

**And a quickstart no longer collides with the board's own flags.** `--backend` is the one-word spelling
of `--language` with `--framework`, and the verb refuses the two spellings mixed — so a quickstart filling
in either half for somebody who had typed `--backend` *was* that refusal. The board always passes
`--backend`, which made every quickstart that answers a language fail from it: all six of the ones this
keel carries.

**A project opened in a different coding agent from the one `./init` chose now sets itself up there.** Before,
a project set up under Cursor and opened in Claude Code (or under any harness and opened in another) followed
none of its rules: Claude Code reads `CLAUDE.md`, which only existed where Claude had been installed, and the
commands, skills and delegate types are generated per harness and git ignores them. Now:

- every generated project commits `CLAUDE.md` with its `@AGENTS.md` include, whichever harness was chosen, and
  `make agents` keeps that include in step for every harness that reads one;
- `AGENTS.md` opens with one instruction: if `python3 scripts/agents/harness.py --can-delegate` says this
  harness is not set up, run `make agents` and start a new session;
- `make agents` adds the harness the session runs in where it is not installed, through `specify integration
  install <key>`, so Spec Kit's commands arrive with the project's own. Where Spec Kit will not install it
  beside the others, the line says so and leaves `--force` or `specify integration switch` to you. Either way
  the project's own material is projected into it. `make arrive` and `make preflight` do the same, but only
  where the harness is missing or unprojected. Which harness is running is read from its own session variable
  (Claude Code and Codex set one) and never guessed;
- `make agents` removes a projected command, skill or agent type whose canonical file has gone, but only files
  carrying its stamp. `check-agents` reports such a file as drift;
- `make agents` warns when the slipwai installed here is newer than the one that last wrote the project, and
  names `slipwai migrate`, which is what brings a newer ladder, command or agent type in;
- Cursor is recorded as reading `AGENTS.md` natively (its documentation, read 2026-10-17), so it no longer gets
  extension blocks copied into `.cursor/rules/specify-rules.mdc`.

**Catch-up:** `slipwai migrate`, then `make agents`. Migrate brings `CLAUDE.md`, the new `AGENTS.md` opening,
the projector and the `arrive`/`preflight` targets. Commit `CLAUDE.md`.

**`./init` installs what the target needs, through the target's own hook.** A target package may now answer
`setup`: the project path, from its `scripts`, of a script `./init` runs before anything else production
needs. The keel runs it and reads nothing from it — what a region is, which package manager a tool comes
from, or what a sensible default looks like is the target's to know, never the keel's. `aws` and `azure` ship
`scripts/setup.py`: each installs OpenTofu and its CLI with whatever the machine has (`brew`, `apt`, `dnf`,
`winget`, or the tool's own installer), and settles the region or location with a default on offer. `./init`
installs and signs in `gh` the same way, as the keel's own need; `./init --no-install` only looks. A target
with no hook is checked exactly as before.

**`generate` notices rather than refuses where `./init` will install.** A machine short a tool that the
target's hook puts there is told so and what `./init` will do, and generation goes on. A target without a
hook is still refused, and the refusal now names the `PATH` it searched — a sandbox or an agent's shell with
a trimmed one reads exactly like a machine with nothing on it, and the line is what tells them apart.

**`slipwai package new --kind target` starts a package with a `scripts/setup.py` to fill in.**

**The in-tree copies of `aws` and `azure` are gone.** `packages/aws` and `packages/azure` were byte-for-byte
mirrors of `slipwai-target-aws` and `slipwai-target-azure`, which are where those targets are written and
released from; two sources for one package is how a fix lands in one and not the other. `packages/toy`
stays — it is the suite's fixture, not a published package. The suites that need a cloud skip, as they
always did on a checkout without one; the skiff migration test moved to the aws repository with the script
it exercises.

**Catch-up:** `slipwai migrate` carries each target's `scripts/setup.py` in and rewrites `./init`.

**An implementation delegate's return is a commit, named by its hash — the session integrates that and never
files copied out of a working tree.** `sail-implement-shipwright`'s brief always said to commit each green
increment locally; returns still came back as edited trees, a host copied one sibling's files while its next
rule was RED, and a verification run sampled the mixture and was thrown away. The brief now says the report
opens with `commit <hash>`, or `no commit` and why; *Who runs each stage* says the session takes that commit
(`git cherry-pick`, or a merge from the delegate's worktree) and nothing else; and the `after-delegate` guard
in `scripts/agents/session.py` refuses a shipwright's return that names neither, sending it back for the hash.

**Catch-up:** `slipwai migrate` brings the brief, the paragraph and the guard; `make agents` re-projects the
hook on a harness that fires a post-tool event.

**A project with more than one deployable gets a fast target per deployable, and a mutation sandbox is
never discovered as tests.** `make unit` is one target over every deployable, which is right for the merge
and wrong for the increment: on one project every Go domain increment paid about ninety seconds of Vitest
for a browser suite it had not touched. The generated `Makefile` now writes `unit-<name>` per service and
per browser app, running that application's own fast checks and nothing else; the *Implementation* rung and
`sail-implement-shipwright`'s brief name it as the increment's gate, with `make unit` over all of them
still the slice's before its demo. And the generated `vite.config.ts` excludes `**/.stryker-tmp/**` from
Vitest's discovery, because a `make unit` that started while a mutation run was copying the app found 1,104
test files where there were 514 and failed every copied fixture on ENOENT.

**Catch-up:** `slipwai migrate` rewrites the `Makefile` and merges the Vite config; a project that edited
either resolves the merge as usual.

**Mutation testing runs once per capability, bounded, before the person's demo of it.** Per slice it took
hours apiece — one project's owner took it out of the loop by hand — and measured a fraction of what a person
accepts. The *Mutation gate* rung, *After the hand's verdict*, *What the demo stop has to contain* and
`commands/mutation.md` now say the run is the capability's: when its last slice has merged and before the
demo stop walks it, over every production file the capability's slices changed since the first of them
branched, delegated to `sail-mutation-shipworm` under its `harbour.json` budget. The brief holds the budget
rather than hoping for it — the scope and the likely cost said first, the harness started in the background
with a root-readable log and report, and at the budget its own process tree killed and nothing beside it —
and a capped run leaves a qualified receipt naming what it covered and what it did not, never a score. A
score under the threshold still holds the capability back, and nothing is carried.

**Catch-up:** `slipwai migrate` brings the rung, the sections, the page and the brief. A project that
recorded mutation as N/A per slice records it per capability from the next demo stop on.

**A worktree is checked once before anything is dispatched into it.** One run's delegates discovered the
same environment in series — Go's build cache not writable, then Staticcheck's, then a test refused a local
socket, then the browser harness was missing and a suite crashed while trying to skip, then several delegates
in unindexed checkouts tried the code index route that was not there — a dispatch, a return and a host repair
apiece, none of it about the product. `make preflight` (`scripts/agents/preflight.py`) asks those questions
once, read off `project.json` and the elected extensions: a Python the gate scripts can run on and PyYAML in
it, a localhost socket a test may bind, each deployable's toolchain on PATH and its caches writable, Node's
dependencies installed, the index present where one is elected. One line per check, the fix on a failing
one, a language nobody has a check for said as such rather than passed, and exit 1 on any failure. *Running
ready slices concurrently* runs it in every new worktree before the slice's delegate is dispatched.

**Catch-up:** `slipwai migrate` brings the script, the target and the paragraph.

**A slice is reviewed once, over its whole diff — a delegate's return is spot-checked, never sent to a
reviewer.** The *Review and reshape* rung always said the reviewer reads the slice's whole diff; a run that
also sent every implementation return to a fresh reviewer paid eight reviews and eight fix rounds for nine
pieces of coding and delivered no more for it. The rung, the batch paragraph of *Who runs each stage* and
`sail-review-mate`'s own brief now say the cadence outright: the session that dispatched a delegate verifies
its return against the tree; the reviewer is sent the converged diff once, or — for one story that touches
identity, authority or money, where the slice's brief says so — that story's pinned commit once before the
rest is built on it. `make check-benchmark` warns of a slice whose record holds a third `review` bracket.

**Catch-up:** `slipwai migrate` brings the rung, the paragraph and the brief. Guidance of the project's own
that asks for a review per delegate return, or a dispatch plan per refill, now contradicts the ladder: delete
it, or trim it to what the ladder does not say — the exact-manifest rule and the recorded reason for any
host-imposed delegate limit.

**A stage's token budget counts the work, and the benchmark reads it at every bracket.** `harbour.json`'s
`tokens`, `bunker_per_slice` and `bunker_per_day` were thousands of input tokens, and on a host whose context
is re-read every turn that measured the context and not the work: one 81-minute implement pass recorded
19.67M input against a 1,200k budget, 19.43M of it cache reads, and the console then added the cache reads
again and said 39.1M. The unit is now **work tokens** — uncached input plus output — on every harness:
`scripts/agents/benchmark.py` normalises a Codex read, whose `input_tokens` includes its cache reads, so
`input` means the uncached part as it already did on Claude Code, and reads an older Codex record the same way.
`benchmark.py start` prints the stage's budget and what the slice has spent of its bunker; `end` says *over
budget* on stderr and writes it on the entry when the stage passed either number; the summary line carries
`work` beside `in` and `out`. The *When a stage reaches its budget* section says the lines are the control
under `/sail`, where no captain is ending stages by their silence.

**Catch-up:** `slipwai migrate` brings the script and the section. The numbers in `harbour.json` are not
changed; they were sized for input and are now generous for work, so a project that wants the old pressure
lowers them, and `slipwai telegraph` says what they mean.

**Clearance prints both concurrency numbers and says which bounds what.** `boilers` bounds the slices that
run at once and `fanout` bounds the delegates inside one slice; a run read the first as the second,
dispatched two implementers where it had room for three, and recorded that the harness disagreed with the
configuration. `python3 scripts/agents/clearance.py` now prints a second line — the slots left, the fanout
inside each slice, and the tree they add up to — and its `--json` carries the same under `numbers`. The
ladder's *Count the whole tree* paragraph reads the numbers from there, and extends the idle-slot duty to the
boundaries inside a running slice: a `[P]` task or disjoint-manifest sibling left undispatched while `fanout`
has room has a reason from a short list, said in the stage line.

**Catch-up:** `slipwai migrate` brings the script and the paragraph. Nothing in `harbour.json` changes.

**`make openapi` writes the service's document where it means to.** The recipe passed a path from the
repository root to `npm --workspace apps/service`, which runs the script inside `apps/service`, so the
document was written nowhere the client build reads — in every berth of hr-test-2. It now passes
`$(CURDIR)/apps/service/openapi.json`.

**Only a person's message answers a park, and the decision ceiling waits for a reading.** Every `told`
line used to clear whatever park was open, including a slice's own note to the host, so parks cleared each
other and a fairway parked on nineteen unread decisions was cleared by the next slice's note. The board,
the MCP server and `fleet.py tell` now write `by: person` on a person's message, or `by: session` under a
dispatched session, and only a person's clears a park. While more decisions stand unread than
`decision_ceiling` allows, no message clears a park. The park the captain writes at the ceiling says
`waiting: decision-review` and is cleared once the decisions are read or the ceiling is raised.

**`/sail` schedules in two bands, and clearance says which.** The page said *run every ready slice whose
contract is settled*, and a slice settles its contract by preparing — so a host following the rule waited
on the one thing the wait was stopping, and two cleared slices with HTTP shapes still to decide sat idle
while their example maps, route drafts and gap reviews could all have run. Preparation (the example map,
the contract files, the gaps pass — the stages that write the slice's own `mark-set` lines) now needs
clearance alone; implementation (the plan onward) needs those lines written and no open question. The
`sail-slice-watch` delegate is handed a band — `prepare`, `implement` or `whole` — and returns at its end.

**Clearance is a state with a reason, not a yes.** `scripts/agents/clearance.py` answers for every slice
with one of eight states — `blocked`, `migration-evidence-required`, `awaiting-decision`,
`preparation-ready`, `implementation-ready`, `running`, `awaiting-demo`, `done` — and the sentence that
says why, and with a schedule: which slices start now and in which band, and for every eligible slice that
does not, the reason — no slot, claimed elsewhere, or *claims could not be read*, which starts nothing.
`--json` is still query version 1 — `ready` is there and means what it meant — with `states`, `schedule`,
`slots` and `claims` beside it, so a board built before this reads it as before.

**The ready set is recomputed at every boundary.** A delegate returning, a mark landing, a decision, a demo
verdict, a merge, a refused claim: each refills the free slots from a fresh read, and a host with a slot free
and eligible work waiting owes the reason in the line that names the ready set. A product question is a
`question` line in the deck log (`fairway`, `slice`, `id`, `what`), open until a `decision` carries the same
`id`; under `/sail` it is put to the person while the independent siblings keep running, and the sentence
says which slices the answer unblocks. A demo wait is the slice's own and never a sibling's.

**The captain parks on a question and writes the decision on resume.** Under `/cruise` a session that
ends on an open `question` used to read as *wrote no `mark-set`*, which sent a person to look for a slice
that was never built. The park now carries the question and names `/cruise-tell`; when the answer clears
the park, the captain writes the `decision` line carrying the question's `id` (and `decided_by: human`)
before re-dispatching, so the resumed `/sail` finds it in the log and clearance stops saying *awaiting
decision*.

**Nested agents and browser runs are counted.** A whole-slice delegate carrying `[P]` tasks is `1 + fanout`
agents, so the fan-out asks for up to `boilers × (1 + fanout)`, held to what the harness can actually run.
`browsers` is a new telegraph number — browser-driven test runs at once on this machine, 2 at `full-ahead`
and 1 below — because several worktrees are still one machine's CPU.

**A prerequisite that shipped before marks were logged is not *blocked*.** It is
`migration-evidence-required`, and `clearance.py --baseline-marks` records, once, a `mark-set` line for each
of its marks carrying `provenance: baseline` and what it was read from — distinguishable from an earned
mark by any reader, and refused a second time, exactly as `check-decisions.py --adversary-baseline` is.

**Catch-up:** `slipwai upgrade` carries the new `clearance.py`, `logs.py` and `telegraph.py` into
`scripts/agents/`, and `slipwai migrate` rewrites `commands/sail.md`, `commands/cruise.md` and
`agents/sail-slice-watch.md`. A project whose `harbour.json` predates `browsers` reads as *adjusted* until
`slipwai telegraph <position>` is rung once. A project whose shipped slices predate the mark log runs
`python3 scripts/agents/clearance.py --baseline-marks` once.

**The board asks which extensions to elect, and the answer reaches `./init`.** It asked nothing, and the
omission was invisible rather than visible: `./init`'s extension menu reads `/dev/tty` and **prints nothing
where there is none**, so every `./init` the board has ever run elected nothing — silently, because an
empty capture is indistinguishable from a person checking no boxes. A project generated from the board came
out with no extensions and no sign that any had been offered. The only way to get one was to pick a
quickstart that named it, or to run `./init --extension <key>` afterwards in a terminal.

**Dev tooling** now sits beside the `./init` question on the generate form: one checkbox per extension
installed on this machine, each saying what it is for rather than only its key, and the chosen keys are
passed to `./init` as explicit `--extension` flags — which it never second-guesses. The card's first line
is the whole command, so an election is something a person watches happen. Nothing is checked by default,
and the question is not asked at all where the machine has no extensions installed: a question whose every
answer is unavailable is a question not worth asking, and the keel ships none of them.

`interview_page` is split at the seam its own budget note names — the rows and the page script are now
`interview_form`, leaving the questions and the flags they become, which is the pairing that note defends.

**A package installed from the board can be used without restarting it.** The catalogue is read once when a
process starts, which is right for a command — a verb runs in a process of its own and nothing moves
underneath it — and wrong for the board, which is one process that installs packages into the directory it
read. A language installed from the Packages tab was on disk, listed by that tab, and missing from the
interview's menus until the server was restarted, which is the one thing the person the board is for cannot
do. The board now reads the directory again after an install, so the language is on the next tab you open.

**And a board with no language installed says so instead of going quiet.** Asking the interview's questions
of a catalogue with no backend in it raised a refusal that reached the web server, which closed the
connection without a word — so the first thing somebody saw on the first machine they ever installed this
on, where no language is installed by definition, was a browser saying the page could not be reached. The
tab now says there is nothing to generate with yet and links to the one that installs a language, and no
page on the board can close a connection instead of answering.

**Catch-up:** nothing.

**The board says what a headless session is doing, not only which tool it reached for.** A session redrawing
eleven screens read as a column of `→ Write`, `→ Write`, `→ Bash`. Each line now says what it acted on: the
file, relative to the project, with a run of writes listed under one name; a shell command's own
description; the task a delegate was given, with that delegate's own calls indented beneath it; the page a
browser opened; the workflow by name. A delegate or a shell left running in the background says when it
finishes, the todo list shows as a count and the item in hand, and the harness's own plumbing — finding a
tool, scheduling a wake-up — is left out.

**Catch-up:** nothing to do; the board does this for every step it runs. A board kept running by the login
service is restarted by `slipwai bridge install`.

**The board stops saying a running fleet is waiting on you.** A `told` left *Waiting on you* only when a `read`
receipt named it, and nothing wrote one — so every `go` and `decide for me` a person ever sent stayed there, the
Slices step went red, and it said "make cruise-tell answers a park" while the fleet ran and nothing was parked. A
`told` is now answered by a later `decision`, or — sent while the fairway was parked — by the captain claiming
work again; a note a session leaves for the host while the fairway works still waits for a person. The step also
read a fleet at work as `todo`: it looked for a berth `running`, a state the board never gives. And with the
fleet running, the step says so instead of telling you to cast off.

**A slice run abreast no longer fails `check-slice-scope` on files the run wrote.** `.slipwai/preflight.json`
and `.slipwai/logs.unread-*/` are ignored in every generated project.

**A skill's script no longer stops `make agents`.** The projection read every file under `skills/` as text,
and the `__pycache__/` a skill's own Python leaves behind is not; it is skipped.

**Catch-up:** add `.slipwai/preflight.json` and `.slipwai/logs.unread-*/` to `.gitignore`; `slipwai replay`
and a merge bring the rest.

**A button that is waiting on something slow says so in itself.** Installing a package and generating a
project both reach the network and take their time, and both wrote only to a log a card below the button —
which on a long form is off the bottom of the screen. A press with nothing happening *at the button* reads
as a press that did not land, which is a press somebody makes again. Both now spin and say what they are
doing, and go back to what they said whether the work succeeded, failed, or could not reach the board at
all.

**The preset box says what it is.** *Start from* offered *ask me every question — the interview as it has
always been*, which described the terminal, where that menu decides how many prompts follow. On a form it
read as nonsense: every question is already on the page. It is **Preset** now, the first row is **No
preset**, and the note under it says a preset fills the questions below in and that every answer it fills
stays yours — and that none is picked for you.

**And a quickstart that cannot be carried out here says why before it says what to type.** The line was
the install command followed by *installs what it names*, which told a reader something they knew and left
out the thing they did not: it now names the packages that are missing.

**The board serves a window each, so two projects at once is a thing a person can do.** It kept `root` on
its handler class, so a second window opened on the same board looked wherever the first one had pointed it,
and a generate in one tab moved every other tab with it. A window now carries a seat — minted on its first
load and held in its own address, because a cookie is one per browser and not one per window — and where it
is looking is the seat's. What is *under way* in a project stays keyed by the project: two windows on one
tree share its `./init` and its cast-off, which is what has always stopped a fleet being cast off twice.
`slipwai --root <directory>` reaches the window now too; typed at a board that was already serving, it was
dropped.

**A run is watched in a window of its own.** The Voyage has left the tab bar. The board is where a person
points somewhere, starts a project, adopts a repository and installs a language; a run is the one product
they are watching, which is a thing to leave open on another screen rather than a tab to lose by pressing
Packages. The project's card opens it, named, so it arrives pointed at the right tree, and the window is
titled for the project so two runs are told apart in a dock.

**The strip says what to expect of the stage it is on, and whether that stage stops for you.** A stage that
waits for a person by design looked exactly like one that had hung, and nothing on the page said which it
was. Every stage now carries that sentence — roughly how long, and who it waits on — with the stage being
worked given its own space above the rest.

**The mock-up review is a stage of the strip.** It was running in the ladder and the strip never named it,
so a person waiting on a storyboard was waiting on something the page did not mention. It stands between
the specification and the event model, where `project/ladder.py` has it and for its reason — the screens
are what the modelling conversation is held over — and it is read from the states a person marked in
`specs/<feature>/mockups/mock-states.md`: amber while one is parked, with the count of what is approved. A
stage this profile has not got no longer prints a file the project will never have.

**Who answers at each stop of a run is on the page, and can be changed while it runs.** `/sail` and
`/cruise` were never one switch: `/cruise` runs the same ladder and differs only at the stops, and
`.specify/cruise.json` already answered each separately — `park` on one *is* `/sail` for that stop. The
Voyage shows all four with what each answer means, says in a line which of them this run will stop for you
at, and writes a change through the project's own `scripts/agents/cruise.py`, which is what
`/cruise-settings` runs and what `make check-agents` holds. A captain reads it at its next boundary.

**The specification can be read from the page that asks you to agree to it.** Continue the build is a
person's word that the specification is good to build from, and the page asked for that word while giving
no way to open the file. It is beside the button now, quiet and in its own tab, served as the text the
agent wrote — the keel has no markdown renderer and does not grow one to show somebody a document they are
about to agree to.

**And the fleet can be stopped from the page it is watched on.** `make cruise-stop`, beside Cast off: it
asks rather than kills, so a captain finishes the stage it is on and leaves its worktree, its branch and its
deck log in a state the next cast-off picks up.

**`slipwai bridge install` puts the board on this machine: running, and in your dock.** A
browser will not let an installed page start a server, which is why the window shows "nothing is serving
the board on this machine" whenever nobody has typed the command. The other end of that problem is the one
that can be solved: this writes your own account's login service — a launchd agent on macOS, a systemd user
unit on Linux, a file in the Startup folder on Windows — and starts it, so the board is simply up — then opens the
board so the browser can put it in your dock, which is the half no command may do for you: an installed
page is a person's own gesture. No root, no daemon, no installer, and `slipwai bridge uninstall` removes
the service.

It obeys the one-board rule like everything else here: finding a board already serving, the service ends
rather than binding a rival, and says so at install time rather than leaving you to find out. `slipwai
bridge --serve` is what it runs — serve, open nothing, and do not insist the directory is a project yet,
because a login service starts before there is one and the page attaches anywhere.

**Catch-up:** nothing, and nothing is installed unless you ask for it.

**`slipwai upgrade` on Windows offered a project the release it already had.** The catch-up notes are read
from `CHANGELOG.md`, whose entries are headed `## 2.0.0 — MINOR` — with an em-dash. The file was read in
the machine's locale encoding rather than as UTF-8, so on Windows that heading arrived as
`## 2.0.0 â€" MINOR`, no entry matched, every released version looked unreleased, and the release in flight
was offered a second time on top of the entry already in the changelog.

Nothing was lost and nothing was skipped — the notes were duplicated, not dropped. The read names its
encoding now, and the test that holds it forces a non-UTF-8 locale in a subprocess, so it is proved on
every platform rather than only on the one runner that happened to say so.

**Catch-up:** nothing. Run `slipwai upgrade` again if the last run's notes repeated themselves.

**`/drive` is `/sail`.** One command runs the whole ladder, and the word for it is now the word the rest of
the vocabulary is in: a harbour, fairways, marks, berths, a captain, a telegraph — and a car.

```
/sail                     every ready slice of every fairway nobody holds
/sail fairway=booking     one lane
/sail BOK-01              one slice
```

`/sail` and `/cruise` are a pair, and the pair is the point: somebody is at the wheel, or nobody is.
Everything named for the old word follows it — `commands/sail.md`, `commands/sail-settings.md`,
`.specify/sail.json`, `scripts/agents/sail.py`, the eleven standing briefs (`sail-decide-skipper` and the
rest), and `SLIPWAI_SAIL`, which still replaces the whole command and still takes `<slice> <fairway>`.

The guide page about running unattended was called *Let it sail*, which would now name the mode it is not
about. It is **Let it cruise**, after the command it actually opens with.

There is no alias. A command with two names is two things to keep in step, and the whole of version 2 is a
break anyway — the one release where a rename costs nothing beyond reading this line.

**Catch-up:** `slipwai migrate` writes the renamed files and removes the old ones. A project that scripted
`SLIPWAI_DRIVE` renames the variable; nothing else in a generated project refers to the old name.

**The context answer is always written down, one context included.** A headless `/launch` once charted a
31-slice feature as one fairway with no seam test, no seam table and no decision entry. It wrote "one
context, so one fairway" into the split, and every slice queued behind one captain. The chart's pass one,
and Step 9 of the event model, now always record their answer as the next entry of
`specs/<feature>/decisions.md`. The entry is headed *Which bounded contexts does <feature> touch?* and
carries the seam table under its `Options`. A context of more than twelve slices also gets a `Why not
split:` line that cites, by requirement, the invariant spanning its groups. The count asks for that reason
to be written. It never asks for a split.

**With nobody present, the run proceeds and asks.** A session a script dispatched (`SLIPWAI_STAGE` set) no
longer takes its own proposal as confirmed. It proceeds on it, records it as `Decided by: host (stage
recommendation)` with the new `Status: awaiting human confirmation`, and posts a `question` line carrying the
entry's `D<n>`. The board's *Waiting on you* now shows open questions, so the question appears there. A
person confirms by setting the entry to `confirmed by human <date>`, which `check-decisions` accepts.

**`check-chart` refuses fairways nobody explained.** A chart with fairways and no context decision is
refused, and so is a decision with no seam table, or a fairway over twelve slices with no `Why not split`.
Each refusal says what to write.

**A stream states its invariant.** A stream is one expected-version check, and naming it after the spec's
noun ("one record per leaver") decided the feature's shape before any seam test ran. The model's new
`streams` block gives each stream a `because`, by requirement. `check-model` refuses a state-change slice
at `modelled` or later whose stream has none (`stream-states-its-invariant`). `nine-steps.md` now
interrogates every stream before naming it. It looks first for invariants that span groups of slices, which
keep them on one stream, and treats "one record per X" as uniqueness or a view rather than a boundary.
`scripts/agents/model.py` tells its headless session to run all of Step 9.

**Catch-up:** `slipwai migrate` brings the new gates and pages. After it, `make verify` refuses any feature
whose chart has fairways but no context decision, and any placed stream with no `because`. Before
upgrading a run in flight, add a `## D<n> — Which bounded contexts does <feature> touch?` entry with its
seam table to each charted feature's `decisions.md`, and a `streams:` block to `docs/event-model/model.yaml`.
Each refusal names exactly what is missing.

**After a migration, the crossing report asks for the one chart `make chart` writes.** That command writes
a single `chart.yaml`, into the first feature directory that holds a slice record, and the chart covers
the whole model. The report used to owe a chart for every feature directory, which no project with more
than one feature can satisfy, and the command it named will never write those files. It now asks whether
the feature in flight has its chart.

**Catch-up:** nothing. Run `python3 scripts/check-crossing.py` again; a feature other than the one in
flight no longer owes a chart.

**`slipwai migrate` crosses a version 1 project instead of ending in a traceback.** Two faults, both of
them only reachable on a real repository, and both of them raised after the crossing had already done its
work — which is the worst moment to say nothing useful.

**A project with its own design system.** The style checker resolves every path it returns, and the crossing
replays inside a staging directory under the system temporary directory — which on macOS is reached through
a symlink, `/var` being `/private/var`. So a token file the project imports was "not in the subpath of" the
project it is in, and the verb ended in a `ValueError`. Both sides of that comparison are resolved now, and
the page the crossing writes names the file the way the repository spells it rather than where the disk
keeps it.

**A model table the merge left conflicted.** The crossing carries version 1's model roles over by rewriting
`.specify/models.json`, and read the merged file to do it — including when the three-way merge had left
conflict markers in it, which ended the migration in a `JSONDecodeError` naming no file. A conflicted table
is now a line on the catch-up page saying what was not carried and what to set by hand, the way a conflicted
`project.json` already was: one unreadable file does not take the rest of the settings with it.

**Catch-up:** nothing, beyond running `slipwai migrate` again if it stopped on either of these. It changes
nothing until it reaches the end, so a crossing that ended in a traceback left your repository alone.

**`slipwai search` and `slipwai install` work without being told where the chandlery is.** The default index
was derived from the keel's own forge URL, which produced a path that has never served an index — so every
command that reads the chandlery failed with *it is not a chandlery index* unless `SLIPWAI_INDEX` was set.

```console
$ slipwai search
  go            language  1.0.0  available  backends: go
  typescript    language  1.0.0  available  backends: typescript
  …
```

Where the keel lives and where the chandlery is published are two different things, and deriving one from
the other is what broke it. The default is written out now, and a test refuses one derived from the forge
again.

This is also what stopped the package repositories' CI fetching the family a framework is proved beside.

**Catch-up:** unset `SLIPWAI_INDEX` if you set it to work around this. A private channel still goes in
`SLIPWAI_CHANDLERY`, which is unchanged.

**The plan's gate holds its ticks and no longer its totals, so a slice branch can be green.** Two things of
different natures live in `docs/slipwai-2-plan.md` and only one of them survives concurrency.

A **Status cell** is per slice and disjoint: the branch that lands `10.1` ticks row `10.1` and no other
branch touches it. That is the same shape `check-slice-scope.py` already grants a slice over its own block
of `docs/event-model/model.yaml` — *every other slice's block reads exactly as on `main`* — and it merges
cleanly however many fairways are open.

The **`**Progress:` line** is one shared line every branch rewrites, because its totals count every slice
in the plan. That is exactly the conflict `changelog.d` was created to eliminate. Worse than conflicting,
it made the gate unpassable: a branch carrying one new `Slice-done:` trailer computes a different total
from trunk's, so `progress.py --check` went red, and the only way to green was to edit the one file every
other fairway was also holding.

So the totals stop being gated. They are rendered — like `docs/event-model/model.drawio`, which the host
regenerates after each merge. `make progress` still writes them. What is *held* to the history is the
ticks, which is what the plan is read for.

Found by running five fairways at once and watching every one of them go red on a line none of them was
allowed to own.

**Catch-up:** nothing. `make progress` is unchanged; only what `--check` refuses has narrowed.

**The guide has two map pages: the workflow and the board.** *The workflow* lists every step from a
requirements document to an accepted capability on one page. For each step it says who does it, what
starts it, what file it writes, and whether it stops for a person. It also describes the `upstream`
setting and how a message clears a park. *The board* describes every tab, card and control of
`slipwai bridge --serve`, and the file each control writes. *Let it cruise*, *the deck log and the harbour
log*, and *the fairway, the captain, the harbourmaster* now say what counts as progress for a captain, and
that the harbourmaster writes a park's receipt when a person tells the fairway something.

**Catch-up:** none.

**The hand reads the screens against what the project decided, and a design finding is now a verdict.** The
demo delegate looked at every screen already, but only for four named defects and only as a note: the brief
said a label, a colour or a layout was "never a reason to withhold acceptance". So the one rung that reads
`skills/web-interface-guidelines` was *Design review*, which is the session reviewing what it just built —
and under `/cruise` no person sees the screen before the next slice is built on it.

Where a slice has a screen and the hand reached it in a browser, it now puts each screen into every state it
can be in, screenshots each, and reads the screenshots against the approved mock state, `docs/design.md` and
the constitution's design notes, and `skills/web-interface-guidelines` — the project's own decisions winning
wherever they and a general rule disagree. A finding one of those covers is a `behaviour` verdict re-entering
at *Design review* with the screenshot. Two things are not: a finding the slice's `## Design review` record
already names with the reason it was left, which stands as recorded, and taste none of them speaks to, which
is still a `design:` note for the next slice. Where it could not drive a browser it says the screens were not
read, rather than letting the verdict imply they were.

Nothing else moved: the three verdict words, the demo log's shape and what `check-decisions` holds it to are
unchanged, and the hand still edits nothing.

**Catch-up:** regenerate to get the reworded brief — `slipwai upgrade`, or copy
`agents/sail-demo-hand.md`.

**The loop's memory travels, and `/sail` is what makes it.** `travel.py` has carried the deck logs, the
harbour logs and the in-flight slice branches between machines since it was written — one ref per writer,
nothing ever merged, a push that is not an append refused — and only `captain.py` ever called it. So a
person's `/sail`, a cloud session and a second machine each read the plans out of git and none of the
history, which is a project where nothing has been started: one run saw six slices as unstarted that
another machine had prepared that morning, rebuilt their work on trunk, and left eight worktrees nobody
could reach. `make arrive` lands what other machines wrote and `make depart` pushes what this one
did; the ladder runs the first beside its own `git fetch` and the second at every boundary it already has.
The harbourmaster now calls the same two functions, so the credentialled process and a plain session
cannot travel by two different rules.

**A session is told when it cannot run the method, instead of discovering it.** The delegate types are
derived from `agents/` into each harness's own directory, and git ignores those — correctly, since they
are a second copy of a committed source — so a fresh clone has none and a session there reads a ladder
built on delegates with nothing to call. `scripts/agents/project.py --check` passes on that by design, and
cannot do otherwise: it cannot tell a clone nobody will run `/sail` in from one somebody is about to.
`make preflight` can, because it runs when a slice is about to start, so it now asks two more
questions — are this harness's delegate types projected here, and does this harness have sub-agents at all
— and `scripts/agents/harness.py --can-delegate` answers the second from the registry. Thirty of its
thirty-six rows cannot delegate, so that answer is recorded and never failed; a missing projection is
failed, and names `make agents`.

**What was dispatched is written down at the moment of dispatch.** `make dispatch` records one line
per slice in `.slipwai/dispatch/<feature>.jsonl` — the slot, the worktree and the delegate, or
*taken-here* and *left-named* with the recorded reason this session could not delegate. Committed, unlike
the deck logs, because it is evidence about a commit and the gate that reads it runs on a checkout holding
only what git carries. It will not write a line without a current `preflight --record`, so a run that
skipped the check has nothing to dispatch with rather than a judgement to record.

**The crossing's own catch-up is taken, not asked for.** A slice that shipped before the mark log existed
set nothing in it, so everything steering by its marks reads as blocked for ever —
`clearance.py` calls that `migration-evidence-required` rather than `blocked` for exactly that reason.
`make dispatch` now takes the baseline when it sees that state, re-reads clearance, and records a
`baselined` line in the ledger so the run says what it stood on. Safe to automate for the reason it was
safe to write down: it derives from the done markers already in the tree, stamps every line
`provenance: baseline`, and refuses a second baseline outright, so automating it cannot turn it into a way
past the gate. `make hooks` is the same shape — idempotent, never takes a path somebody else owns — so
`make dispatch` depends on it and every clone, worktree and cloud runner gets it without being asked.

**And one gate holds whoever is driving.** `scripts/check-dispatch.py` reads commit subjects up to their
first colon and refuses two things: a slice-shaped token no chart, event model or `slices/` directory
knows, and a planned slice no dispatch ledger accounts for. It is on `verify` and in a `pre-push` hook
that `make hooks` installs, because every other rule in the method is one a session has to choose to
read — the command page is prose, `verify` runs when something runs it, and the session-start guards reach
three of the registry's thirty-six harnesses. Git reaches all of them. Decision ids (`D49`) and task ids
(`T018`) are excluded by shape, and a project with no plan at all — an adopted repository before its first
chart — is not held.

**The hook path is set by the thing that makes the checkout.** `core.hooksPath` is per-checkout git
config, so it travels with no clone, worktree or cloud runner — which would have left the one rule that
holds whoever is driving installed nowhere, the same shape as the bug it catches. Generation sets it, and
`slipwai migrate` sets it for a project that predates the hook. A path somebody else owns — husky,
lefthook, an adopted repository's own — is reported and never taken.

**And `make crossing` asks what a migration could not carry.** The merge carries the files; it cannot
carry the state those files are about. One project migrated cleanly and twenty minutes later had a chart
covering the first of its two features, eleven slices still `modelled` that were built and merged, a log
ref the design names and nothing had ever created, and no hook path — and had passed every gate it had.
`scripts/check-crossing.py` asks the six questions out loud: a chart per feature, every slice folder named
in one, statuses against trunk, a mark recorded for what already shipped, somewhere for the logs to
travel, and this checkout's hooks. A report by default, `--strict` to fail, because a project mid-crossing
is not a broken project and a command that refused to run is one nobody runs twice.

**Clearance refuses a feature it cannot answer for.** It takes the first feature with a chart, so a
project with two features and one chart answered for the charted one *whatever it was asked about* — and
a `/sail` on the uncharted one read every slice of the other feature as queued or blocked and took that
for *nothing may start*. A named feature with no chart is now `cannot schedule`, naming what is charted;
answering for one feature of several says which it is not about.

**Catch-up:** `slipwai migrate` carries `travel.py`, `preflight.py`, `harness.py`, the new
`scripts/agents/dispatch.py`, `scripts/check-dispatch.py` and `scripts/check-crossing.py`, rewrites
`commands/sail.md`, adds `check-dispatch` to `verify`, and points this checkout at `.githooks`. **Run
`make crossing` after it** for what no command can take for you — a chart per feature, statuses against
trunk. CI holds the push rule for every push a local hook never sees. A project whose
shipped slices predate the ledger will have `check-dispatch` refuse a commit naming one: either the slice
is already merged and the commit is prose about it (no slice-shaped token before the colon), or record
what was dispatched. A feature with no `chart.yaml` is unknown to both gates — `make chart` first, or its
slices read as work no plan knows.

**The matrix no longer plans a row that generation will refuse.** Its store, identity and production rows
were written out for every backend, and every real language implements both stores, Keycloak and a cloud
target — so nothing noticed. A package that implements none of them had four rows planned against it whose
own refusals read *a half-ported version is deliberately not emitted*.

A row is planned only where every answer it names is implemented for that backend and offered under that
target — the same two questions generation already asks before it refuses. A row that cannot generate is
not a failing matrix; it is a matrix written down wrong, and the two look identical in a CI log.

Also: an image builder whose tool a package names itself — `image_builder`'s `tool` is the package's own
word — is skipped with the tool named, rather than ending the run in `KeyError`.

**Catch-up:** nothing. A package that implements fewer options than the published six now gets a shorter
matrix instead of a red one.

**The first drawing of the surfaces is styled.** Plain unstyled wireframes were turned down for having no
style, on two projects out of two, and the redraw that bought cost ten times the drawing. Where
`docs/design/` hands over no direction, the drawing now sets a short one first — a few tokens, one shared
`mockups.css`, only the components the surfaces use — and `research.md` says it is a proposed look for
reviewing the flow, not a brand. Where `docs/design/` has a direction, it is followed as before.

**A storyboard is checked as a sketch, not as the product.** In the mock-up stage each surface is rendered
at most once per pass, in one theme, to catch a broken layout; there is no render-and-tweak loop, no light
and dark pair and no phone-width sweep unless the specification makes mobile primary. The storyboard embeds
or links the surfaces and makes no screenshots or thumbnails. Production-grade visual review still happens
where it always did, before a slice that builds the surface is demonstrated.

**The drawing has a budget, and is ended at it.** Fifteen minutes for a first drawing and ten for a redraw,
scaled by the telegraph's `stage_scale` (a `surfaces` or `surfaces-redraw` row in `harbour.json` overrides
either). The session is told its minutes and when they run out, so it plans to them; at the end of them
`make surfaces` ends it and every delegate it started, keeps what it drew, and says so in one line. Something
drawn is a storyboard to review, so that run exits 0; nothing drawn still exits 1. While it draws, the
board's Storyboard step says how far in it is: *drawing: 6 of about 15 min*.

**A redraw answers its reason and nothing else.** It reuses the design direction and stylesheet it has,
changes only what the reason concerns — a reason about the look is a change to the stylesheet — and is held
to the same checking and budget. A redraw that only restyles now counts as a redraw.

**Catch-up:** `slipwai migrate` brings the new `scripts/agents/surfaces.py`, `scripts/agents/harness.py`,
`commands/mockups.md` and `skills/storyboard/SKILL.md`. Nothing to change in `harbour.json`: the defaults
apply where it has no row for the drawing.

**The event-model stage says it is a modelling conversation, event first.** That is the line under Event model on the voyage, before a slice has been named.

**Catch-up:** nothing. The next voyage this board serves says it.

**Every generated page now describes the rung each service is actually on, and a mixed project's pages
carry both.** The last change made the keel *give* each service the files its write model names. This is the
other half: what the pages then say, which is the half a person and an agent act on. A service handed a
repository port and a versioned state table was no better off while `AGENTS.md` told whoever worked in it
that the event store is a driven port, `docs/architecture.md` promised a replay, and
`docs/event-modeling-to-code.md` showed one table — the first service's — for the whole project.

`docs/event-modeling-to-code.md` is now a section per service. The event-sourced one keeps the table it
had, with a Decider row made explicit; the state-stored one says a load through the repository port, a pure
decide over current state and a save at the version that was read, gives `stream` as the row one
transaction locks, and refuses `guard` and `folds` by name with the reason, so the first slice written
against that service finds out here rather than at a gate. `README.md`, `AGENTS.md`,
`docs/architecture.md`, `docs/whats-included.md`, `docs/gates.md`, the `/gaps`, `/adversary` and
`/constitution-coverage` command pages, `/sail`'s event-model rung and the pull-request template all read
the same way, and the store's own sections say which race their project's Postgres can actually lose — a
`(stream_id, version)` constraint on the log, a save at the version the state was read at on a row.

**Catch-up:** `slipwai migrate` rewrites these pages, and a project whose services are all event-sourced —
which is every modelled project generated before `write-model` existed — gets back what it had, bar two
sentences that stopped being true when the profile stopped deciding the rung. A project on the standard
profile gains nothing here: it has no model and therefore none of these pages.

**A language now answers both rungs, and the suite makes it prove it.** The keel has been giving a
state-stored service the rows under a backend's `state` key since the rung became an axis; what was missing
was the other half — the page that says what a backend owes, and the check that says when it has not paid.

- `write_side_files` and `read_side_files` are contracted with their `state` block: the repository port,
  its adapters per store, and the migration for a versioned state table, keyed by the same features as the
  rows above them, because the rung does not settle which store was chosen.
- `event_store_directory` is now `persistence_directory`. The store on the state rung holds current state,
  so the old name sent a reader of the generated prose looking for a log. Both names are read, the new one
  first, until 2.1 — a package answering only the old one loads, generates and passes its suite.
- `event_model_paths` answers `repository` beside `events`, `domain`, `usecase` and `test`: the port a
  state-stored service loads and saves through. Unanswered, the keel fills it from the decision's own path
  for one MINOR rather than leaving a hole in `docs/event-modeling-to-code.md`.
- `service_files`'s `event` parameter is deprecated. It says the project is on the modelled profile, which
  was all a backend had to go on when Event Modeling and event sourcing were one answer; the write model is
  per service and is `selection.option("write-model")`. The signature does not change.

`slipwai package check` generates the richest profile once more at `--write-model state`, so a `state` block
naming an asset the package never committed is a finding rather than a project with a hole in it, and names
the gap per store where a backend has written no block at all.

**Catch-up:** nothing to do in a project. For a language: rename the one answer, add the `state` rows and the
`repository` path, and run the suite — it names each of the three if you miss one.

**The six worked quickstarts are carried by the keel, so every copy has them.** They were published in
`docs/reference/` — a manifest, the page explaining its answers, and a version each — and they were in no
channel's index and in nobody's `~/.slipwai/quickstarts`, so the only way to meet one was to know the path
to it inside a checkout. `slipwai quickstart list` said *no quickstart is saved here*, the terminal
interview asked nothing at all, and the board's Packages tab showed a Quickstarts table with no rows in it,
on every machine in the world. They are now read from beside the keel, which is where a wheel, a source
distribution and the frozen command can all find them.

So `slipwai quickstart list` names all six, `slipwai quickstart show <name>` and
`slipwai generate <name> --quickstart <name>` take any of them by name with nothing installed first, and
both interviews offer them before their first question — greying out the ones this machine cannot carry
out yet, with the line that fetches what each wants. On the Packages tab they are rows marked `built in`,
each with its own sentence about the product it suits. A quickstart you save under one of those names is
still yours: a saved one wins over a carried one.

**And the board's own interview offers them too.** The page asked every question from the catalogue and had
no row for a quickstart at all; it has one now, in the place the terminal puts it, from the same menu. The
answers a chosen quickstart gives are filled into the questions below it and every one of them is still
yours to change — a quickstart is a default, which is the same thing it has always been at the prompt.

**Catch-up:** nothing. The quickstarts arrive with the keel.

**Whether a service's truth is its log is now that service's own answer.** `project.json` has recorded
`eventSourced` per deployable since it was written, but the keel set it from the profile — so every
service of a modelled project claimed the log and no service of a standard one could, however the product
was actually built. `write-model` became an axis in the last change; this is the keel reading it.
`eventSourced` is now `write-model: events` for the service that was asked, `state` for one that never was,
and `false` for a browser app and for an application the keel did not make — never `events` by detection
alone, because a log nobody vouched for is a guess wearing a fact's clothes.

What a service is *given* follows the same answer. A backend declares its event-store rows as it always
has, and the state-stored rung's rows — the repository port, its adapters, the migration for a versioned
state table — under one `state` key beside them, so a service answered `state` is given those instead. A
backend that has written no `state` block answers such a service with nothing, which `slipwai package check`
is what names.

**Catch-up:** nothing for a project whose services are all on one rung, which is every project generated
before this: the default answers still generate what they generated. `slipwai migrate` rewrites
`project.json` either way, and a mixed project is a thing you can now ask for.

**`make check-model` reads the rung the slice's service is on, so a state-stored service is held to the
write model it actually has.** The gate had one reading of a slice's write side, and it was the
event-sourced one: a planned state change named `stream` *or* `guard`, `folds` was the history a Decider
rehydrates from, and a `live` state-view owed a `liveBudget`. On a service that keeps current state, two of
those describe machinery it was never given and one bounds a fold it does not do. The first slice written
against such a service found that out at a gate, or did not find it out at all.

Both halves of the gate now read `eventSourced` off `project.json` per deployable — `check.py`, which
`make check-model` runs, and `validate.ts`, which the render pipeline runs — and give identical verdicts:

- **`stream` is required at `planned` on both rungs**, and means the row or aggregate one transaction
  locks, with its version, where it meant the stream an append carries an expected version of.
- **`guard` is refused by name** (`guard-needs-a-log`): a boundary drawn over a tag query needs a log to
  query, and the refusal names `stream` as what this service's boundary is instead.
- **`folds` is refused by name** (`folds-need-a-log`): there is nothing to replay, and the refusal says
  what the decision does instead — loads what the service holds, decides, saves at the version it read.
- **`liveBudget` is not asked**, there being no fold to bound. `materialisation` keeps all three words.
- `model-matches-code` is unchanged. An event is a file on either rung.

A service the manifest says nothing about reads as state-stored, which is the `write-model` axis's own
`absent` and the honest reading of a service nobody vouched for.

**Two naming rules, on either rung.** `event-is-not-crud` refuses `Created`, `Updated`, `Deleted`,
`Changed` and `Modified` as the verb of an event — it names what the table did, not what happened, which
Dudycz calls *property sourcing* and which is the way a reverse-engineered model most often goes wrong.
The refusal proposes the shape of a better name. A frame that honestly is a field update — a CMS page, a
setting — says `crud: true` with a `because`, and the `because` is required, because unstated it is the
exemption everything gets. `event-is-not-negative` refuses `OrderNotShipped` for the failure underneath it
(`ShipmentFailed`, with a `reason` attribute), and is written to leave `UserNotified`, `AccountUnlocked`
and `ItemUnpacked` alone. The Good / Bad / Why tables behind both are in
`skills/event-modeling/references/naming.md`.

**The rung stays invisible to the division of work.** `chart.py` names none of the fields that move, and
`tests/test_rung_gate.py` holds it to that: the rendered chart of a two-slice model is the same whichever
rung either slice is on. `docs/event-model/README.md` gains the table saying which three fields those are.

**Catch-up:** a project whose every service is event-sourced is held to exactly what it was, bar the two
naming rules — which are new on both rungs, and which an existing model may fail. A failing name is a
rename of an event the model has, and on the event-sourced rung an event already raised keeps the name it
was raised under: the new name goes on new events.

**Event sourcing is the default and the recommendation, and the prompt now says so.** Phase 15 split the
model from the log so that a product wanting one without the other could be generated at all. Nothing in
that split makes the two rungs equals at the question, and the prose had drifted into presenting them as
if it did. They are not equals, and the reason is not storage: the log is the contract between slices, so
a later slice reads an event without asking the service that wrote it and without the two being planned
together — which is what makes a slice independently deliverable — and a read model nobody thought of is
a replay away rather than a migration, which is what keeps a design reversible after it turns out wrong.

So `--write-model events` is stated as the recommendation wherever the question is asked: the axis's own
prompt and both option labels, `docs/guide/start-here.md`, and `docs/event-model/README.md`. `state` is
named for what it is for — a small supporting domain, a context that honestly is field updates, a service
whose past nobody will ask about — and is to be recorded with its reason, because a rung nobody justified
is the default. The default answer itself has not moved: Enter has always given `events`.

**A state-stored project stops receiving the event-sourcing skill.** `event-sourcing/SKILL.md`,
`event-modeling/SKILL.md` and `global-event-model/SKILL.md` each declared both `event-modelling` and
`event-sourcing`, and `serves()` is any-match, so all three shipped to every modelled project. The
sourcing skill declares `event-sourcing` alone now and the two modelling skills declare `event-modelling`
alone, so a project whose every service keeps current state gets the model and not a guide to rehydrating
a Decider from a log it has not got. A mixed project still gets all three: one service on the log is
enough for the project to carry the capability.

**The `event-modelling` constitution's Principle III is about the rung.** It was *Event-Sourced Core with
the Decider Pattern* and read as though every service were on that rung; it is *The Rung Is Recorded Per
Service, and Event Sourcing Is the Default*. The recommendation is stated as the recommendation, the
exception is named and has to carry a reason, and both rungs' rules are written out — including that a
slice on a state-stored service may name no `guard` and no `folds`, which is what `make check-model`
already refuses, so the constitution and the gate say one thing rather than two. Principle II's *a
command MUST check the event stream* reads *the write model*, which is the rule it always meant.

**The Foundational tasks branch on the rung.** T017, T019 and T022–T027 are the event-sourced rung's, and
each has a state-stored twin beside it: a repository port returning the version it read, a state table
whose `version` column is the concurrency control, an adapter turning a zero-row update into a conflict,
the same shared contract suite, and the same real-store race. T023's twin is the one that is not a
mirror — there is no append-only trigger on a table updated in place, and what goes in its place is the
outbox write in the same transaction as the state write, because the events a state-stored service raises
are lost otherwise on exactly the failure that matters. The plan template names the rung in its own field
rather than assuming it in *Storage*.

**And the modelling skill writes a role catalogue.** `docs/event-model/actors.yaml`, in Phase 1, for
every project: each human role and system actor with what it does and — the part nothing else records —
what it **cannot** do. A slice's `actor` says who acts; there was nowhere to say who may not, and a
negative permission is the first thing both a security pass and an access classification ask for.

**Catch-up:** `slipwai migrate` rewrites the constitution template and the presets. A project whose every
service is event-sourced keeps every obligation it had, with Principle III saying more than it did; one
with a state-stored service gains the rules that service was always subject to and nothing had written
down.

**The board's Slices step turns red only for what actually holds a slice up.** A note one session leaves another (`For L02's captain, from L06's: …`) is no longer listed under *Waiting on you*, and unread decisions below the decision ceiling are listed for reading without turning the step red.

**Open spec shows the specification, not its markup.** The button beside Continue the build served
`specs/<feature>/spec.md` as `text/plain` — a wall of hashes and asterisks in a browser window, which is
the format for a machine. Being asked to say a document is good and handed its source is being asked to
agree to something nobody has shown you.

It is rendered now, in the board's own shell, titled by the document's own first heading. The renderer is
the keel's own and about a hundred lines: no markdown library ships with this, and what has to be rendered
is not the whole of CommonMark but what `/draft` and `/mockups` write — headings, both kinds of list and
their nesting, tables, rules, fenced code, and bold, italic, code and links inside a line. Everything the
document says is text: a tag in the source is shown, never run.

**On the state-stored rung an event is modelled always and published only where something reads it.** The
rung shipped telling every state-stored service to build an outbox in the write's own transaction, which
is real infrastructure erected to notify nobody in exactly the case the rung exists for: a small
supporting domain, a context that is genuinely field updates.

Three things were being carried under one word. An event as **notation** — a fact on the timeline — is how
a slice is found at all, costs nothing at runtime, and belongs on both rungs. An event as **truth** is the
log, which is the other rung by definition. An event as a **published contract** is machinery, and it is
earned by a subscriber: a `reads` from another service, or a read model whose `materialisation` is `async`.

So T023's state twin is now skipped until one of those exists, `docs/event-modeling-to-code.md` says the
same of `evt`, and the `pcr` row says what it always should have: with no stream to subscribe to, two
slices in one state-stored service are linked by a call the use case makes. Principle III carries both
rules. And where the project already publishes somehow — an outbox, a bus, change data capture — the slice
uses that one and records it, rather than adding a second way of doing what the codebase already does.

Nothing changes on the event-sourced rung, and nothing changes about the timeline: every `evt` is still a
fact the model names.

**Catch-up:** nothing. A project that already built an outbox has one that works; this changes what the
next slice is told to build.

**The specification, the storyboard and the event model can advance on their own.** Each of those steps ends at
a stop: the board shows what was made, and a person presses the next step's button or approves the
storyboard. A new stop on the board's Settings card, *The specification, storyboard and model*, switches
that between **stop for me at each**, which is what a project does today and stays the default, and
**advance on their own**. Advancing, the board draws the storyboard once the specification is drafted,
approves the storyboard once it is drawn, models it on an event-modelling project, and continues the build,
each as the step before it ends well. A step that failed, a disapproved storyboard, and anything the board
is already running each stop it as before.

An approval given this way says so: the first line of `mock-states.md` names the setting, so a verdict the
board gave can be told apart from one a person did. It is `upstream` in `.specify/cruise.json`, and
`python3 scripts/agents/cruise.py --set upstream=advance` sets it from a terminal.

The board advances when it is polled, which every open board window does every few seconds; with no window
open it waits until one is.

**Catch-up:** none. A project whose `.specify/cruise.json` has no `upstream` reads it as `park`, and its own
`make check-agents` still passes; setting it writes it in.

**The Voyage keeps itself current, and the stage between a specification and a model has a button.** Two
faults in one window, both found watching a real run stop with nothing to press.

**The page went stale.** Its poll repainted the strip and gave up the moment nothing the board had started
was running — and the stages that move a project on are run in the agent, by a person, which the board is
never told about. Worse, the cards are rendered once: the specification landed under an open window and the
Open spec button, the storyboard, the model and the work were all still drawn from the files that were
there when the window opened. The poll now carries a signature of what the page was built out of, slows to
every eight seconds when nothing is moving rather than stopping, and reloads the window when the signature
says the page is built from different files than the ones it was drawn with.

**Draw the surfaces**, beside Continue the build, runs the half of the mock-up review nobody has to be
present for: `make surfaces` (`scripts/agents/surfaces.py`) starts one headless session with
`commands/mockups.md` as its rules, which researches the surfaces the specification implies, draws a
wireframe for each and storyboards them — and stops there. Nothing is marked approved by a session nobody
was in: the verdicts are what the stage is for, and `/mockups <feature>` in the agent walks a person
through them with the drawings already in front of them. The button is gone once there are drawings,
because what they wait on then is a person. The strip says so too — surfaces drawn and no verdicts written
now reads **Waiting on you** rather than *to do*, which is what it said while a person was the only thing
holding the project up.

**Catch-up:** `slipwai migrate` carries `scripts/agents/surfaces.py`, the `surfaces` Makefile target and
`commands/mockups.md`'s dispatched half into an existing project. The board's own change needs no
migration — but a board kept running by the login service is still serving the code it started with, and
`slipwai bridge install` restarts it.

**The page a reader starts on now shows the two questions it always meant to ask, and says which of them
cannot be walked back.** `docs/guide/start-here.md` showed one interview with one storage question on it —
`Event store` — under a profile prompt whose own paragraph said *the first question is the one that
matters, and it is the only one that is hard to undo.* That was true while choosing Event Modeling chose
the log with it. It is not true now: `Use Event Modeling?` decides whether the workflow is drawn before it
is built and can be answered later, and `Write model` is the storage decision, asked per service, and the
one that cannot be reversed. The transcript shows both questions with the words the interview actually
prints, and the paragraph underneath names the irreversible one.

**A package built before the rung was an axis is read onto the rung it was built for.** Renaming
`event-store` to `persistence` was only half the courtesy. `write-model` has `state` as its `absent`, and
an axis no loaded backend answers falls to its absent — so a language package that knew only `event-store`
would have gone on shipping event-store adapters while every project generated with it recorded
`eventSourced: false`. It is now read as answering `write-model: events`, and only that rung; the
state-stored rows are what a package adds when it is rebuilt on the protocol that has them.

**`/run` describes the store the service was actually given.** Its *Seed it* paragraph was keyed on the
store alone, so a state-stored Postgres service was told to migrate its event store and a state-stored
SQLite one was told that deleting the file deletes the entire truth of the system. It is keyed on the store
*and* the rung now: two services on one store and one rung still say it once, two services on one store and
two rungs say it twice, and `make migrate`'s comment names no rung, because it is one target applying
whichever migrations the rung put there. The `sqlite` block of `.env.example`, `/ready`'s readiness line
and the integration-test comment in the Makefile read the same way.

**Catch-up:** `slipwai migrate` rewrites these pages. A project whose every service is event-sourced gets
back what it had, bar the sentences that stopped being true when the profile stopped deciding the rung. The
`persistence` prompt's SQLite and Postgres labels say what each store is on each rung, and
`assets/targets/{aws,azure}/service/main.tf` stop telling a reader to run `./init --event-store memory`, a
flag that was renamed with the axis.

**Uncommitted changes on trunk no longer stop a voyage.** In a harbour with no remote, a slice that had passed
its full gate was refused at the merge whenever the person's own checkout sat on trunk with any edit in it —
even an edit to a file the slice never touched. The refusal was not one a berth could fix, so the fairway
parked behind finished work and nothing told anyone. The harbourmaster now fast-forwards around the person's
changes, which git does whenever the merge does not touch the same files. Where it would, the checkout is
detached exactly where it stands, with its working tree and index untouched, and trunk moves on anyway. The
`granted` line's `note` says so, and how to get back: commit or stash, then `git switch main`.

**Catch-up:** `slipwai migrate` brings the corrected `scripts/agents/harbourmaster.py`. A fairway already parked
by this refusal is cleared with `python3 scripts/agents/harbourmaster.py --clear <fairway> --parked <timestamp>
--what 'merge again'`.

**The voyage shows the screens a slice has actually rendered.** Photographs written under
`specs/<feature>/slices/<id>/design/` appear on the Voyage page as they land, grouped by slice and labelled
to do, working, waiting on you or done. A feature's mock-ups sit beside them, each picture opens at full
size, and where `project.json` records a browser app the page links it. The page reloads when a photograph
appears or is replaced.

**Catch-up:** nothing. The page reads the photographs the design review already writes.

**The interview asks who signs in to the product, once, instead of asking about internal and external
identity separately.** Two axes carry identity — `auth`, the people who run the product, and `users`, the
people it is for — and a product with a staff console behind one issuer and customers in front of another
genuinely has two answers. Both were nevertheless asked of everybody: two prompts a paragraph apart, worded
alike, each offering the same list of providers. Most projects have one login and one set of people, and
for them that was a question with no right answer — picking the same provider twice looked like a
formality and was in fact a request for two realms.

The question is now *Who signs in to this product?*, with three answers: **everyone**, through one identity
provider, which asks once and settles the external axis; **staff**, people who work here and nobody else,
which asks once and settles the internal one; and **separately**, which is the pair, asked exactly as
before. The provider question that follows is headed in the words the answer earned — "Authentication" for
one set of people, "Internal authentication" and "External authentication" for two. Both faces of the
interview ask it: the terminal and the board.

Nothing downstream learned a new word. `--auth` and `--users` are still the flags, still take the same
answers, and a scripted `slipwai generate` is unchanged; a quickstart still answers both axes and the
question shows which of its three shapes that pair is. What the answer settles, it settles for both — the
axis nobody was asked about is written down as having nobody on it rather than left to a default.

**Catch-up:** nothing. This is the interview only; an existing project's answers are untouched, and
`./init` changes either axis as it always did.

**On Windows, the board no longer interrupts itself when it asks whether a captain is running.** It asked
with `os.kill(pid, 0)`, and signal 0 on Windows is a Ctrl-C to every process on the console — the board,
and whatever started it, ended with a `KeyboardInterrupt` whenever the Voyage checked for a running fleet
or a model session. Both checks now ask Windows through the process handle, as `fleet.py` already did.

**Clearance prints its whole answer when its output is piped on Windows.** The `slots:` line carried a
minus sign and a `≤` that a Windows pipe's encoding has not got, so the print raised after the first line
and every slice line after it was lost — which is what a captain and the board read. It says `-` and `<=`.

**Two runsheets are back**: [generate a new project](docs/guide/runsheet-generate.md) and
[adopt an existing repository](docs/guide/runsheet-adopt.md), every step in order with where to type it
and how you know it worked. The README, the start-here and first-feature guides and what is new now
describe the board's Voyage tab, starting from a requirements document, and the interview's last two
questions.

**Catch-up:** `slipwai migrate` brings the corrected `scripts/agents/clearance.py`. The board's fix needs
nothing; a board kept running by the login service is restarted by `slipwai bridge install`.

**On Windows the catch-up page is UTF-8, and `make dispatch` prints its ledger lines.** `slipwai migrate`
wrote `.slipwai/catch-up.md` in the machine's own encoding, which on Windows is cp1252, while `/catch-up` and
the archive read it as UTF-8 — so the first em dash on the page stopped both. It is written as UTF-8 now.
`make dispatch` printed each worktree after a `→` a Windows console cannot show, and stopped there with the
ledger written and nothing said; it prints `->`.

**Catch-up:** a catch-up page written on Windows before this version may not read; run `slipwai migrate` again
to write it afresh.

## 1.5.1 — PATCH

**The standalone executable starts again.** 1.5.0 was tagged but never published: its release job's smoke test
found that the executable built from it stopped at `ModuleNotFoundError: No module named 'platform'`. slipwai
loads the tool installer (`scripts/install-tools.py`) from its bundled assets at run time, so PyInstaller never
saw the standard-library modules it imports; they are now named in the build, and a test holds that list to the
installer's imports. 1.5.1 is the first release with everything 1.5.0 describes.

## 1.5.0 — MINOR

**What you choose in `slipwai generate` or `slipwai adopt` is installed for you: there is no follow-up install
to run.** Where the answers need a tool the machine lacks, slipwai installs it: Git, Make, uv and Python for the
setup; the toolchain of each language the project builds in (Node, Go, a JDK); a cloud's CLIs under `--target
aws|azure`. It uses the package manager the machine has — Homebrew or MacPorts; apt, dnf, pacman, zypper or apk
through `sudo`; winget, Scoop or Chocolatey — or the publisher's own download where a distribution's package is
too old to build with (Node, Go and the JDK on Linux, uv from its GitHub release). It does this wherever the
questions are answered at a terminal; `--install` asks for it from a script, `--no-install` turns it off, and
`SLIPWAI_NO_INSTALL=1` turns it off everywhere, naming each missing tool instead. The installer is one file,
`scripts/install-tools.py`, which every project now ships and slipwai itself loads, so `./init` on a
teammate's clone installs uv the same way instead of printing the line.

**`generate` and `adopt` ask which coding agent, with nothing preselected.** Spec Kit's own list highlights
GitHub Copilot, and Enter there chose it. `generate` asks among its questions (or uses the agent it runs
inside, or `--integration`); `adopt` (experimental) asks where the tree reads for more than one agent, and
records the answer in the adoption commit.

**Extensions install what they need.** CodeGraph runs its pinned CLI through `npx`, installing Node where it is
missing, and indexes only the project: it no longer runs `codegraph install`, which rewrote every agent's
global config (`~/.claude.json`, `~/.claude/CLAUDE.md`, Cursor's, Codex's, VS Code's). UI/UX Pro Max and the
UX gates, ticked before there is a browser app — an adopted repository whose frontend is still a candidate
(experimental), or a headless project — are recorded and wait, and install themselves once a browser app is
confirmed or added; before, they refused and asked for `slipwai add-frontend` and a second `./init`. The UX
gate installs Playwright's Chromium the first time it has Playwright and no browser. On Windows, where the
checkbox list cannot be drawn, `./init` asks for the extensions as a typed question in the console instead of
skipping the choice silently.

**`slipwai generate` in an empty folder makes that folder the project.** Its name is offered and nothing is nested
beneath it, so the agent started in the same folder finds the project's commands — the first real run made
`slipwai-test/test`, and Claude Code started in `slipwai-test` found none. Elsewhere a new folder is made, as
before, and the closing line says where to start the agent.

**What a Mac ships is accounted for.** A `python3` below 3.10 — Apple's 3.9 — counts as missing and is replaced
through Homebrew's `python`, the formula that links `python3`; Node below 22.13 likewise. `./init`, Spec Kit's
scripts and a generated project's `make verify` are checked under bash 3.2 and GNU Make 3.81, what macOS
ships. On Windows, slipwai's own output is UTF-8 wherever it is redirected: a piped or logged `generate` stopped
with `UnicodeEncodeError` on the first `—`.

**Smaller:** `slipwai adopt --next` (experimental) says `make verify` once the root Makefile includes the
delivery one, not `make -f delivery/Makefile verify`; `slipwai status` and `slipwai --next` answer the same
question instead of printing usage; the event-model check installs PyYAML with uv where pip is missing.

**Catch-up.** `slipwai migrate` brings `scripts/install-tools.py` and the new extension scripts. If CodeGraph was
adopted before this release, its old installer may have written global agent config: review `~/.claude/CLAUDE.md`
(which Claude Code loads in every project) and the MCP entries it added for tools you do not use.

## 1.4.0 — MINOR

**`slipwai generate` runs the project's `./init` as its last step, and every missing tool is named with the
command that installs it on your machine.** Answering the questions at a terminal now ends the way
`slipwai adopt` does: `./init` runs from inside the new project, so Spec Kit and the agent's skills are in
place without a second command. `--integration <agent>` passes the agent through; `--init` asks for the run
from the argument form, which otherwise leaves it as the next step as before; `--no-init` skips it anywhere.

The machine is now detected — macOS, Linux, WSL or Windows, and which of Homebrew, MacPorts, apt, dnf,
pacman, zypper, apk, winget, Scoop or Chocolatey it has — so a production target's refusal says
`brew install opentofu` or `winget install --exact --id OpenTofu.Tofu` beside the install page, and
`./init` without uv or Python says the line that installs uv there. On native Windows, where a `/bin/sh`
script cannot run as it is, `generate` and `adopt` (experimental) run `./init` through Git for Windows' `sh`
when it is installed and otherwise say to use WSL or Git Bash; neither starts `./init` on a machine with no
`python3`, and both name the command that installs it.

**`./init` has uv make PyYAML importable by the `python3` Spec Kit's scripts call, with nothing to
activate.** Spec Kit's scripts need PyYAML on the bare `python3` they take off the PATH. On a Python that
refuses pip outside a venv (PEP 668: Homebrew's on macOS, Debian's and Ubuntu's), `./init` used to build a
venv at `.delivery-tools/venv` and ask you to `export PATH="$PWD/.delivery-tools/venv/bin:$PATH"` before
starting the agent — in every shell, and in no agent session unless it was started from one. It now runs
`uv pip install --python python3`, into that `python3`'s venv if it is a venv's and otherwise `--target`
its user site, which it already reads: uv is what slipwai is installed with, needs no pip on that Python,
and writes a directory rather than the managed environment, so PEP 668 has nothing to refuse and the
system's packages are never touched. Without uv, `./init` says the line that installs it on that machine.
No venv is made, and no `PATH` line is printed.

**Catch-up.** If `./init` gave you the `export PATH=…/.delivery-tools/venv/bin…` line, run `./init` once
more — with no arguments it leaves Spec Kit alone and only repeats this step — then drop that line from
your shell profile and `rm -rf .delivery-tools/venv`.

**`slipwai generate` works in PowerShell, and a generated repository's scripts stay runnable in a Windows
clone.** Every file slipwai reads or writes, and every one the Python scripts a project ships read or write,
is now opened as UTF-8 by name. Before, they took the locale's encoding, which is cp1252 on Windows, so the
first `slipwai generate` there stopped with `UnicodeDecodeError: 'charmap' codec can't decode byte 0x9d`
reading slipwai's own skill files; setting `PYTHONUTF8=1` was the workaround, and is no longer needed. A
test now holds every text-mode `open`, `read_text` and `write_text` to it. Every text file they *write*
is also written with LF (`newline="\n"`): on Windows a write without it turns each line ending into CRLF,
so the pruner `generate` runs left the new project's files, `./init` among them, CRLF on disk.

A generated repository gets a root `.gitattributes`: `* text=auto eol=lf`, with CRLF kept for `.bat` and
`.cmd`. Git for Windows defaults `core.autocrlf` to `true`, which checked every file out with CRLF, and a
`#!/bin/sh` script with CRLF does not run (`/bin/sh^M: bad interpreter`), which made `./init` and the gate
unrunnable under Git Bash and printed an "LF will be replaced by CRLF" warning per file on every commit. An
adopted repository keeps its own root `.gitattributes` untouched and gets one scoped to the delivery
directory (experimental), which decides only for the files under it.

A generated project's `make verify` also runs on native Windows now (from Git Bash, with GNU Make and Node
installed). It failed at one recipe, `check-drawio`, which called `node_modules/.bin/tsx`: npm's POSIX shim,
which a Windows `make` cannot run. The event-model recipes now run tsx's entry point with `node`.

**Catch-up.** `slipwai migrate` brings the `.gitattributes`. In a Windows clone whose files were already
checked out with CRLF, re-check them out once so they take it: with a clean tree,
`git rm -r --cached -q . && git reset --hard`.

## 1.3.0 — MINOR

**`slipwai adopt` refuses an unclean tree, a directory that is not a Git repository, or one already holding a
`project.json` before it surveys anything or asks anything — not after.** The check ran as `adopt` began
writing, which is the right place for it to be enforced but the wrong place to find out: on a repository of
twelve thousand files it meant waiting through the survey, answering the interview, and only then being told
that none of it could be kept. `adopt` still checks when it writes, because it is a library function and that
contract is its own; the command line now checks first as well.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**`slipwai adopt` no longer wraps anything in a terminal: every buildable directory the survey finds is
recorded as a candidate, and which of them is an application is answered by the coding agent, with the code in
front of it.** [ADR 0003](docs/adr/0003-a-wrapped-application-begins-as-a-candidate.md) has the reasoning and
the evidence. `Wrap it as the application …? [Y/n]` defaults to yes and is asked of somebody who has not read
the directory; on the first real monorepo this met, that wrapped three asset bundles and a test suite as
applications, under names taken from their directories, with every `purpose` left blank — and there was no way
back, because a re-survey reports an unwrapped directory but has never removed a record.

So `project.json` gained the state it was missing. `deployables` says what somebody has established;
`candidates` says what was merely found, with the path, the language, the commands the build answers and the
file that found it. It is the same distinction `unrecorded` already draws for every row of the convergence
map, and it is why no un-wrap command had to be written: nothing is wrapped, so nothing needs unwrapping.

What follows from it: **`make verify` refuses while nothing is confirmed** and names what confirms one, because
a gate with nothing to hold has not been given its subject and a green run over zero applications is the false
assurance this exists to prevent. **The terminal asks one question** — the forge — and shows the rest as facts;
the language, the kind, the commands, what each directory owns, where the schema and the infrastructure live,
how a change reaches production and why the work is happening all move to the agent or to a conversation.
**`/ground` opens with the candidates**, one at a time, saying what it thinks each is and why from what it
read, before asking. **`slipwai adopt --confirm <name>`** records the answer — with `--as` for a name that is
not the directory's, and `--kind`, `--purpose`, `--command` and `--hexagonal` for the rest — builds the entry
and regenerates everything that reads it, so `deployables` is never edited by hand; **`--decline <name>`** drops
a candidate with nothing recorded in its place. **`--next`** names confirming as the step before the map's rows.
`--yes` stays the unattended path it has always been: it confirms every candidate as found, and the report now
says plainly that nobody looked.

This is the only intro. The per-directory interview it replaces — wrap it? language? kind? these commands?
what does it own? the schema, the infrastructure, the release path, why — is gone, and in a terminal `adopt`
now runs `./<delivery>/init` once its commit is made unless `--no-init` says otherwise. It arrived behind
`--experimental-intro` and `SLIPWAI_EXPERIMENTAL_INTRO=1` while it was being built; the flag is still accepted
and chooses nothing, so a script that passes it keeps working, and the variable is no longer read.

**Catch-up.** Nothing. A repository adopted before this has its applications in `deployables` already, which is
confirmation by an earlier factory and is left alone; it has no `candidates` key, which reads as an adoption
with nothing outstanding, and `--confirm` says so rather than inventing work. Two readers of an adopted record
— `--next` and `--refresh` — now tolerate a manifest with no deployables, which is the honest state between
`adopt` and the first confirmation; `add-service` still refuses one, since it needs an application to take a
language and a port from.

**`slipwai adopt` establishes which coding agent the material is for, instead of leaving it to a question
`./init` asks one step too late.** `./init` projects the canonical skills, commands and agent types into one
harness's native locations, and it has always asked which — after `adopt` had already finished. That ordering
makes the answer useless to the adoption itself, because the questions worth handing to a coding agent are the
ones asked before there is one. It was also mostly answerable without asking: a run started from inside a
harness is told so by its environment, and a repository whose team already uses one says so in the tree
(`.claude/skills`, `.gemini/commands`, `.github/copilot-instructions.md`). `adopt` now reads both and records
the answer in `project.json` under `agent`, with the evidence and `detected` provenance; `--integration <agent>`
names it outright, recorded `overridden`, and `./init` asks nothing where the record already says. What nothing
establishes stays `unrecorded` and is said out loud — a directory two harnesses read names neither, a tree that
reads for two records neither, and a thirty-six-row list is not a question a terminal can ask well — so `./init`
keeps its own question for exactly the case it is still needed in.

**Catch-up.** Nothing. A repository adopted by an earlier factory has no `agent` key, which reads as the
question still being open, and `./init --integration <agent>` answers it the way it always did. A re-survey
carries the key as recorded rather than re-reading it: which agent gets the material is not something the tree
says.

**`slipwai adopt --init` runs `./init` once the adoption is committed, so a terminal adoption can end in one
step rather than four.** Off unless asked for: `./init` reaches Spec Kit's source, and making every `--yes` in
a script or a test need the network to finish would be a poor trade for saving a line. It runs last and never
inside the commit, so an unreachable source costs the adoption nothing — the commit is already made, the
failure says so, and `slipwai adopt --next` keeps naming `./init` as the step you are on. What it writes is
left uncommitted and yours to read, exactly as in a project the factory generated. `--no-init` is the default
said out loud.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**`slipwai adopt --next` says where an adopted repository stands in the sequence the adoption report names —
what is done, what is next, and why — so the plan survives the scrollback.** That report is printed once, at
the end of the longest output this factory produces, and the sequence it names spans days and four tools;
`docs/adoption.md` carries the same list but is introduced there as a record of what was wrapped rather than
as the plan. Nothing is remembered now: every step leaves a mark, and `--next` reads them. Spec Kit writes
`.specify/integration.json`, the first gate run writes the ratchet baseline, `/ground` moves a row of the
convergence map off `unrecorded`, the root Makefile gains its `-include`, and a strategy is an accepted ADR
with a `Strategy:` line. It writes nothing itself, and it names the applications nobody has yet proved start.
A repository adopted by an earlier version needs nothing: the marks are the ones it was already leaving.

**A recorded command that changes directory first no longer reports the shell's `cd` as a tool this machine
is missing.** Every build that is not at the repository root is recorded as `cd <dir> && <build>`, and the
report read the first word off that line and asked the PATH for it — so a repository with four such builds
was told `` `cd` is not on PATH here `` above a list of all fifteen of their targets, with the one tool that
really was missing a line among them. The tools a command runs are now every shell segment's program, past
any leading `VAR=value`, and never one of the shell's own words.

**The questions a terminal cannot answer well move to the coding agent, which can read the code before
asking.** What a directory is, what it is called, what it owns, and first of all the language, which the line
above it had already printed. The candidate state is what finished the move; see the entry that introduces
it.

**The code index is kept sound, kept current and asked first by the harness, not by a sentence in a brief.** A
`/cruise` iteration on an indexed project started against a corrupt `.codegraph/codegraph.db` — which CodeGraph's
own `status` and `sync` report as up to date — repaired it by hand, asked it once and went back to grep, and its
delegates located symbols with `grep -n` and `sed -n` although their brief said to ask the index; nothing counted
who asked it. Now:

- Before every iteration the runner opens the database, runs SQLite's integrity check, moves a corrupt one to
  `.codegraph/corrupt/` and rebuilds it, and syncs one the tree has moved past; the log entry's `index` says which.
  A Claude Code session takes the same step when it opens (a `SessionStart` hook), so a person's `/drive` starts on
  a sound index too, and hears about it only when something was done. `python3 scripts/agents/code_index.py health`
  is the same repair by hand.
- `scripts/codegraph` runs the pinned CLI (`@colbymchenry/codegraph@1.6.0`, the version the MCP server now runs
  too) through `npx`, or an installed `codegraph`, so every session with a shell — a delegate's included — has a
  route. Claude Code's `.mcp.json` entry carries `alwaysLoad`, so `codegraph_explore` is loaded at session start
  instead of behind the tool-search step a delegate had to take by name.
- Claude Code's `PreToolUse` hook refuses a search of the source for a symbol — a name the index defines, or one
  shaped like one — from any session or delegate that has not asked the index yet, naming the command that
  answers; words, phrases and searches confined to documents are text search and never refused. A `PostToolUse`
  hook syncs the index each time a delegate returns, because CodeGraph turns its own watcher off where it decides
  it is sandboxed.
- `check-codegraph` no longer skips a database that fails the integrity check: where the CLI is reachable it
  rebuilds it, and syncs a stale index, before comparing, and fails only where the index cannot be made sound and
  current — so `make verify` on any harness mends a broken index rather than going red on it
  (`CODEGRAPH_GATE_NO_SYNC=1` compares without repairing).
- The log entry's `index_use`, the feed and `cruise.py status` count index queries per delegate and name each
  that searched the source for a symbol before asking.

The hooks and per-delegate counts are Claude Code's; on other harnesses the runner's repair, the gate, the wrapper
and a per-iteration count hold.

**Catch-up.** `slipwai migrate` brings the scripts, the hooks and the delegate briefs. Run `make agents` (or
`./init --extension codegraph`) once in a project that adopted the index, so `.mcp.json` and the `AGENTS.md` block
name the pinned server with `alwaysLoad`, and commit the result.

**`make verify` on the `aws` target fails when the service stack declares IAM the deploy role cannot create.**
The bootstrap stack gives the deploy role PowerUserAccess and IAM on roles named `<project>-*`, and nothing
held `infra/service/` to that: a generated project added an `aws_iam_user`, passed every gate, and met the
limit at the production apply — refused on `iam:CreateUser` part-way through. `check-deploy-role` reads both
stacks and fails on every `aws_iam_*` resource whose create or delete action the policies attached to the
deploy role do not grant on that kind of IAM resource, and on any IAM type it has no row for. Its message,
and `scripts/deploy.py`'s when an apply is refused on an `iam:` action anyway, name where the fix is: a
statement in `infra/bootstrap/main.tf` and a `make bootstrap` by a person with admin credentials — not the
service stack, not the pipeline and not the IAM console.

**Renaming a resource is a `moved` block, and the guidance says so.** The same project renamed a CloudFront
response-headers policy with no `moved` block; OpenTofu created the new one and destroyed the old one before
updating the distribution that still used it, and CloudFront refused with 409. `infra/README.md` on both
targets, and the production rule in `AGENTS.md`, now say that a renamed or moved resource gets a `moved` block
and one dropped from the code a `removed` block, and what `tofu plan` shows when either is right.

**Catch-up.** `slipwai migrate` brings the gate. If it fails on a stack that deploys today, the resource it
names was granted by hand outside `infra/bootstrap/`: put the grant in `bootstrap/main.tf` and run
`make bootstrap`, so the next bootstrap does not take it away.

**A slice with a screen now has its design decided before it is built and reviewed on the rendered screen
before the demo, as two `/drive` rungs, not as a sentence nothing asked anyone to act on.** Three new screens
reached a demo with every `check-ux-gates` gate green and still showed default-blue links, labels crammed
against their fields, a raw UUID and a diagram drawn as a bare rectangle: the design skills were installed and
`AGENTS.md` named them, but no stage of the ladder asked for them, so a delegate briefed from the plan styled
from the tokens, ran the gates and stopped. Where the project has a browser app:

- **Screen design**, between *Plan and tasks* and *Implementation*: `docs/design.md` holds the decision each
  screen needs, `skills/frontend-design`'s second pass has been over the plan, and `tasks.md` records a
  `Designed:` line per screen under `## Design review`.
- **Design review**, between *Implementation* and *Convergence*: each screen rendered, a screenshot per state,
  read against `skills/web-interface-guidelines`, every finding fixed or given its reason on a `Reviewed:`
  line. A green gate is evidence for this rung, never the rung.
- A slice with no screen says `No screen in this slice` once, and both rungs are done.

The ladder names only what every browser app ships with. The `uipro` extension's `AGENTS.md` block now puts its
search into *Screen design*, and the `ux-gates` block puts `make check-ux-gates` and the kit's `design-review.md`
and `wcag-checklist.md` into *Design review*, so a project that did not adopt them reads about neither. The
`drive-tasks` brief and the event-modelling tasks template carry the steps inside the styling task and leave the
`## Design review` heading. The demo stop checks the record. Under `/cruise`, `drive-hand` also looks at every
screen on its browser walk and writes what it sees as `design:` notes in the demo log's **Feedback**.

**Catch-up.** `slipwai migrate` brings the ladder, the brief and the template. A slice already past
*Implementation* whose `tasks.md` has no `## Design review` enters `/drive` at *Screen design*: write the
`Designed:` lines for the screens that were built, then run the review. In a project that adopted `uipro` or
`ux-gates`, run `make agents` once so its `AGENTS.md` block names the rung, and commit the result.

**A flag that describes the adoption is refused on a `--confirm` or `--decline` run, rather than read and
thrown away.** `slipwai adopt --confirm shop --integration cursor` looked like it recorded a coding agent and
recorded nothing: the settling path never reads those flags. It now names each one and says where it belongs —
`--integration` after the method is installed is `./init`'s. The same rule the intro already applies
to flags that describe an application, and nothing that previously worked stops working: a flag that did
nothing now says so.

**`check-codegraph` no longer fails a repository for files CodeGraph deliberately declined.** It inferred what
should be indexed from the suffixes already in the index, so a vendored `bootstrap.min.js` beside a `src/app.js`
read as a hole in the graph — and a real adoption failed a gate that `codegraph sync` said was already up to
date, the two tools calling each other wrong. Which files belong in the index is CodeGraph's decision; a file
the index has never seen is now a finding only where it appeared *after* the index last ran, which is the
question the check was always asking.

**A harness that cannot be projected says where its skills live instead of only that they are elsewhere.** The
registry already records the reason — Hermes keeps them at `~/.hermes/skills` — and the refusal now quotes it,
because a person told "outside the repository" still has to go and find out where.

**`docs/change-strategy.md` stopped opening by asserting that `make verify` is green.** It is written before
any gate has run, and on a repository whose build tool is not on the machine it is not true. The page says what
the gate actually does instead: runs the build's own commands, green where the ratchet has a baseline to hold
them to and plainly red where it does not.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**A migration no longer lands on gates nothing true can satisfy: `check-benchmark` warns rather than fails, the one
event model charges a slice to its own feature, and a project's slice history can be baselined for the adversary
log once.** A project migrating from a 1.2.0 snapshot met two gates that arrived in 1.2.0 without a word in its
catch-up note. `check-benchmark` failed on every slice finished before benchmark records existed, and those records
can only be taken at the time, so the only ways to pass were to invent them or never push again. It now prints
each of those findings as a `warning:` and passes, and its own self-test is still what fails it. Both it and
`check-decisions` counted every `status: implemented` slice in `docs/event-model/model.yaml`, which is the whole
project's, against every feature they checked: a second feature failed for the first feature's slices, and
nothing done inside the second could fix that. A slice now counts only for the feature its `spec` or `gwt` path
is under, or, where it names none, the feature holding `slices/<id>/`. An implemented slice that no feature holds
is reported once. `python3 scripts/check-decisions.py --adversary-baseline` writes, once, a `## <id> · predates
the adversary gate · <date>` row for every done slice with no row. The gate accepts that row. The row says the
slice was never attacked, and `/adversary` never relies on it. A second baseline is refused.

Four smaller fixes, found on the same migration. `make verify` now runs `check-python` first, and it names the
interpreter when `python3` is older than the 3.10 the gate scripts need. Before this, a non-interactive macOS
shell that found `/usr/bin/python3` (3.9) first died inside whichever gate first used a newer feature.
`check-codegraph` and `code_index.py health` now tell a database they cannot open apart from a damaged one. On
macOS's system SQLite, CodeGraph's WAL database with no `-shm` beside it refuses a read-only open. It is now
read with `immutable=1`, and an open failure is reported as one and never moves the database aside, so `health`
no longer rebuilds a sound index in a loop. The code index finds a Node that nvm, volta or fnm installed when a
hook's shell has none on `PATH`, and says that is the likely cause when it finds none. `check-ux-gates.py` can
now be loaded with `importlib` without being registered in `sys.modules`, and it says to unset an
`UX_GATES_SHARD` value it refuses.

**Catch-up.** These gates are new or stricter since 1.1: `check-benchmark` (warns since this release),
`check-decisions`' adversary rows (1.2.0), `check-deploy-role` on `aws` (1.3.0), `check-ux-gates` sharding and
its CI job (1.3.0), and `check-python` (1.3.0). If `check-decisions` reports `no row for` slices finished
before you migrated, run `python3 scripts/check-decisions.py --adversary-baseline` once and commit the rows it
writes. Slices finished after that need the row `/adversary` writes. Make sure the `python3` your shell finds
first is 3.10 or newer. Nothing else needs doing: the rest arrives whole with the merge.

**`/ground` asks, before anything about the repository, how much each answer should explain itself — and holds
to the answer.** Spelling out what every option writes, what moves because of it and what it costs is what
somebody meeting a codebase or this method for the first time needs to answer safely; it is also how a
question set becomes a wall to skim for somebody on their second adoption who already knows what confirming
an application does. So it is asked once, the agent says which it would pick for this person and why, and
either form can be changed at any question. The short form drops the elaboration and not the honesty: what
the agent thinks and why, from what it read, stays, and *I don't know* stays an answer on offer.

**And `slipwai adopt --refresh` no longer drops the outstanding candidates and the recorded agent.** A
re-survey reads the tree, and neither is a fact about the tree — a candidate is a question nobody has
answered yet, and which coding agent gets the material is `./init`'s. Rebuilding the record without them left
`project.json` holding two candidates while the `/ground` regenerated in the same run had lost the section
that asks about them: a generated file disagreeing with the record it is generated from, which is the one
thing this must not do. Found by running the command over a real adoption mid-way through.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**`/ground` can record its answers one at a time and commit them once, as it says to.** `adopt --confirm`,
`adopt --decline` and `adopt --refresh` refused any uncommitted change at all, so the first answer was refused
by what `./init` had just left for the person to read, the second by the first, and the refresh by the rows it
exists to follow — and the first repository taken end to end got through by committing after every answer. They
now refuse only where they would write over somebody's work: a path they write, from the factory's `.written`
listing or the survey's pages, holding an uncommitted change that is not what slipwai last left there. What
slipwai left is recorded by digest in `.delivery-tools/written.json`, which every `.gitignore` the factory has
written already ignores, so it belongs to the checkout and is never committed. It is kept out of `.git` on purpose: Codex runs an agent's
commands in a sandbox that makes `.git` read-only, and a record there was silently never written.
`project.json`, what `./init` wrote and a person's own source no longer stop anything, because none of them is
written. `slipwai adopt` itself still refuses an unclean tree: it commits, and the `git reset --hard HEAD^` it
offers as the undo would take uncommitted work with it.

**The code-index guard holds only searches of its own repository.** A session opened in one repository searched
another checkout and was refused, because `version` is a name the first repository's index defines — an index
that cannot answer anything about code it never read. Where a search runs is now read from the hook's `cwd`, a
Grep `path`, or a `cd` earlier in the shell command, and a search wholly outside the repository is allowed.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it
gets wrong belongs on that issue.

**`/ground` now has to say what each answer on offer will do, not just what it is called.** The first real run
of the command over a brownfield monorepo produced a page of sound reasoning per candidate and then collapsed
it into option labels — *Yes — hold its lint*, *Yes, as recommended* — and the person answering it replied
"Not sure, what do you think?" and, once, "check yourself". A person reads the options, not the paragraph
above them, so that is where the consequence has to be: each answer names what it writes, what moves because
of it, and what it costs. Three rules go with it: a question the tree can settle is read and settled rather
than put as a menu; a recommendation always comes with the reasoning that produced it, never a bare list; and
*I don't know* is offered as one of the answers every time rather than merely accepted when volunteered,
because a question that does not offer it manufactures an answer.

**And a runtime past its end of life is named once, however many applications run it.** The platform record
holds a row per application per product, so a repository whose four npm packages all run Node 20 had the same
sentence four times under the strategy's `because` and four more under its `before`. The reader needs the
products; a product is its title and its version.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**`/ground`'s long form says what being an application commits you to, before it asks about the first one.**
The question was "is this an application?", and the natural reading of the word is "something that gets
deployed" — so a person could agree to put a directory's lint and tests in front of every change without knowing
that was what they were agreeing to. In the long form the agent now says, once and in this repository's terms,
that an application here is a directory whose build the gate holds: its commands join `make verify`, which every
change has to pass, the person's and `/drive`'s and `/cruise`'s; the gate's CI runs it on every pull request;
`/drive` can change it once somebody has recorded how it starts. It says what declining leaves behind, that
leaving a directory a candidate is *not yet decided*, and that neither answer can be taken back by a command yet —
so an unsure answer is best left open.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it
gets wrong belongs on that issue.

**Go's CI cache is keyed on the files a workspace has.** `actions/setup-go` keys its cache on a root `go.sum`,
and a generated Go project is a workspace — `go.work` and `go.work.sum` at the root, each module's `go.sum`
beside its `go.mod` — so the step found nothing to key on, cached nothing, and said so only as a warning while
the run stayed green and downloaded and compiled every module from cold. `verify.yml` and `deploy.yml` now
name every module's `go.sum` and `go.work.sum` as `cache-dependency-path`.

**A language somebody spoke brings its own toolchain.** The survey reads each directory once, by the first
ecosystem that recognises it, so a directory with a `package.json` beside a `requirements.txt` is Node. Saying
it is Python — with `--language`, or through the `--confirm` that `/ground` runs once it has read the code —
moved the language and left `kind: node` behind it, and a refresh then put the reading back over the answer.
The toolchain is what CI installs, so the record was describing a pipeline that cannot run. It now follows the
language where the tree has a build in that language to follow, is left alone where it has none rather than
invented, and a refresh holds what a person settled and says what the tree now reads instead.

**Claude Code's hooks find their scripts from any directory.** They were written as repository-relative paths
and run with whatever directory the session is in, so a session opened in a subdirectory ran
`python3 delivery/scripts/agents/cruise.py` against a path that is not there — and a hook that fails is silent.
They are written from `$CLAUDE_PROJECT_DIR` now, and the two other harnesses the factory writes hooks for —
Cursor's `.cursor/hooks.json` and Gemini CLI's `.gemini/settings.json` — change to the root Git names
(`cd "$(git rev-parse --show-toplevel)" && …`) before they run, since neither harness shares a variable
for it. `make agents` rewrites them; nothing else is asked of a repository already generated.

**A command that needs an application says that confirming one is the missing step.** Between `adopt` and the
first confirmed candidate there is nothing for a frontend to sit beside, and `slipwai add-frontend web` — which
is what `./init` had just said to run — answered "project.json names no deployables, so there is nothing to add
a service to". True, and the same sentence a manifest that names none gets. It now names the candidates and the
command that settles one.

**An extension tells a wrapped repository to run the script it actually has.** `./init --extension codegraph`
is advice nobody can follow where the adoption put `init` under `delivery/`. The three shipped extensions
derive the path from where they are, in all ten places they print it.

**`slipwai adopt --next` runs to the loop rather than stopping at a ready repository.** It ended at the
strategy ADR — wrapped, gated and asked to do nothing — and the first person to take it end to end had to be
told the rest in chat. It now names `/speckit-constitution` before the first spec, because `check-constitution`
fails the moment `specs/` exists over the template it installed, then `/speckit-specify`, `/drive` once by
hand, and `make cruise`. A constitution in a repository where `./init` has never run reports as pending, which
is what it is.

**`--command app:test=` records none, as `-` does.** An empty value is what a shell leaves when a variable is
unset, and recording `""` wrote a target that runs nothing and reads as one somebody chose. The report now
says what each target was vouched for with, so a written no is visible where it was decided.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it
gets wrong belongs on that issue.

**`slipwai adopt --confirm` and `--refresh` now re-derive the harness projections, so `make verify` is not red
the moment `/ground` finishes.** Confirming a candidate changes which languages the record names, which
rewrites the skills' prose, which makes every copy under `.claude/skills/` differ from its canonical source —
and `check-agents` fails. Both real adoptions hit it and fixed it by hand with `make agents`. The factory
writes the canonical files, so the factory re-derives what copies them, exactly as `migrate` already does
after a merge. A projector that cannot run is reported rather than raised: the record is written and good
either way.

**And the typecheck the survey proposes for a TypeScript directory with no script of its own now passes
`--skipLibCheck`.** A bare `tsc --noEmit` gave seventeen errors on a real adoption, every one of them inside
`node_modules` where two dependencies ship disagreeing types — nothing the project can fix, and the ratchet
baselines the whole failure as a blanket excuse for the check. With lib types skipped the same tree is green,
and a type error the project actually wrote is what turns it red. A directory with its own `typecheck` script
keeps it, whatever it says.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**The ratchet now sees findings in an application that is not at the repository root — which, until now, it
never did.** A tool prints the paths it found relative to the directory it ran in, and a wrapped application's
build runs in its own: `cd admin-dev/themes/new-theme && npm exec -- tsc`. Every path it reported was resolved
against the repository root alone, where nothing of that name exists, so the run found no findings at all and
fell back to comparing the exit code — which passes a second error tomorrow exactly as it passed the first.
On a real adoption a plain type error in the project's own source was invisible to it. That is the ratchet
failing at the one thing it exists for, silently, on precisely the repositories it was written for: the ones
whose applications live in subdirectories. A path is now resolved against the directory the build runs in as
well as the root — `project.json` records it — and recorded root-relative either way, so a finding compares
the same however the tool that printed it spelled it.

**Catch-up.** An adopted repository with an application below its root should re-record: its `lint` or
`typecheck` entry in `baseline.json` is almost certainly `{"exit": N, "findings": []}`, which excused the whole
command. `make ratchet-tighten` after reading what the command actually reports replaces it with the findings
that are really there, and the gate holds to no new ones from then on.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**`slipwai adopt` no longer names `./init` as the next step and then runs it two lines later.** Where
`--init` is going to run it, the report says it is running now and what that leaves for you to commit; the
rest of the sequence is unchanged, since only the first line was ever about that step.

**And where `adopt` could not tell which coding agent the material was for, the record now catches up with
the answer `./init` collected.** Handing the question on was right — a tree that reads for three harnesses is
a decision and not a guess — but the answer then existed only in Spec Kit's own file while `project.json`
still said nobody had established one, and `slipwai adopt --next` went on offering `--integration` for a
question somebody had already answered. `harness.py` now reads `.specify/integration.json` as a source of its
own, and the strongest one: a person answered `./init`, so it is recorded `confirmed`, and it outranks both
the environment a run started in and what the tree reads, which are readings rather than answers. A record
that already names a harness is left alone, and one a person overrode is never moved by a later step.

Found by running the candidate intro over PrestaShop, whose tree reads for Claude Code, GitHub Copilot and
Gemini CLI at once — which is the case the ambiguity rule was written for, and the first time it has been met
in the wild.

Part of brownfield adoption, which is experimental (#74): what it offers may change in a MINOR, and what it gets wrong belongs on that issue.

**The UX render gates are spread from the first screen: side by side, sharded across six CI jobs, and scoped
to what a pull request changed.** Each per-file render gate launches its own browser, four per preview, so
their cost is linear in `screens/`: a generated project with 225 previews spent 24 minutes of a 33-minute
`verify` in them. `check-ux-gates` now runs its gates concurrently (`UX_GATES_JOBS`, one per processor by
default); `UX_GATES_SHARD=k/n` runs every n-th gate from the k-th, so n jobs cover every gate exactly once;
and `UX_GATES_SINCE=<ref>` renders only the previews whose own file, or a local stylesheet they link or
`@import`, changed since the merge base with `<ref>` — every preview again when the gate, the extension, the
lockfile or `verify.yml` moved, or when Git cannot say. The file gate over `src/` always runs. And
`./init --extension ux-gates` now writes a `ux-gates` job into `verify.yml`, between markers: six shards, each
installing the pinned kit and Playwright's Chromium and setting `UX_GATES_REQUIRE=1`, scoped to the base commit
on a pull request and whole on `main`. Until now the generated CI never installed the kit, so its render gates
were reported skipped there on every run; they are now measured before a deploy, which waits on `verify`.

**Catch-up.** Run `./init --extension ux-gates` once in a project that adopted the gates, and commit the job it
adds to `.github/workflows/verify.yml`. A project that wrote its own UX-gate job should remove it first. A project that patched the gate should know
what the upstream script no longer takes: `UX_GATES_SHARD` accepts only `k/n` (`1 <= k <= n`), and any other
value — `none` included — fails the gate, so unset it to run every gate; and `check-ux-gates.py`'s entry points
are `main()` and the `UX_GATES_*` variables, its helpers are not a contract, and a test that loads it with
`importlib` should call `main()` with the environment set rather than reach into them.

## 1.2.1 — PATCH

**`make check-imports` no longer reads a test of the domain as domain code.** The gate took any file with a
`domain/` or `application/` segment in its path for that layer, so a Decider spec at
`tests/domain/<context>.spec.ts` — exactly where `adversarial-testing` and `docs/event-modeling-to-code.md`
send it — was refused for importing its test runner ("domain imports 'vitest' — only zod may be imported
here"), and so was a test beside the Decider (`decider.test.ts`, `decider_test.go`, `test_decider.py`,
`DeciderTest.java`) that named a fake adapter. Test directories (`test/`, `tests/`, `__tests__/`) and test
files are now left to the level they are; the layer itself is held exactly as before. The path is also read
relative to `apps/` and `packages/`, so a checkout that happens to sit under a directory called `domain` no
longer turns every file into domain code.

**A `/cruise` run can no longer make a gate pass by changing the gate.** A run met `check-ux-gates` failing
because two of the kit's scripts crash where Chrome is not installed, and the bosun patched
`scripts/check-ux-gates.py` to report that as skipped, committed it, and went on. Its brief now forbids
touching anything under `scripts/`, the `Makefile`, anything under `tools/`, CI or a harness's hook settings,
and says what a gate the tree cannot satisfy becomes: a park with the gate's own words as the reason. The rule
is held in two places rather than said louder. `.claude/settings.json` runs `scripts/agents/cruise.py guard`
as Claude Code's `PreToolUse` hook on every editing tool, and in a session the runner started it refuses an
edit to any of those paths before it lands. And the runner takes the content of every gate and control before
each iteration and compares it after, on every harness: a file modified, deleted or added — a file installed
under `tools/` excepted — parks the run at once, names the files on the log entry as `controls_changed`, and
counts the iteration's last line for nothing. A person's own session meets neither.

**`check-ux-gates` runs on Playwright's own Chromium where Chrome is not installed, and never reports a
crash as a pass or a failure.** The gate now asks once which browser Playwright can open — Chrome, its bundled
Chromium, or neither — and where only the bundled one opens, starts every render gate with a Node preload that
retries the kit's `channel: 'chrome'` launch without the channel, so `verify_responsive.mjs` and
`verify_target_size.mjs` run there like the kit's other three. Where no browser opens, or Playwright is not
resolvable, the render gates are counted skipped without running one, and a gate that still fails on its launch
is reported skipped rather than as a finding; `UX_GATES_REQUIRE=1` still makes every skip a failure.

**`stop --now` returns once the runner has gone, not once it was told to go.** The runner ends the iteration's
session before it exits, which takes a moment, and a `start` typed the moment `stop --now` returned found the old
runner still alive and declined to start one — after which nobody was running and the watch seat found nobody to
watch. It now waits for the runner to be gone, up to thirty seconds, and says so if it is still ending after that.

**`/where-are-we` and `/whats-next` answer beside a running `/cruise`.** Both used to answer as if the person's
session were about to take the next slice — "Run: /drive S13" while the runner was on S13. Each now runs
`scripts/agents/cruise.py where` first, a read that prints the runner's iteration, the checkpoint's slice, stage
and next step, and a park's reason, and puts those lines in the reply; the step for a person is then the runner's,
with `/cruise`, `/cruise-tell` and `/cruise-stop` as what they can do. Where no runner is running the verb prints
nothing and both commands answer exactly as before, so nothing changes outside a run.

**`/cruise-watch` takes the watch seat on its own.** `/cruise-status` reads once and stops, and a session that
typed it to answer a question had left the seat; the way back was `/cruise`, which reads as starting a run.
`/cruise-watch` sits back down where the feed left off and starts nothing, with the seat's rules — its words
and `commands/cruise.md`'s are one text — and `make cruise-watch` stays the same seat from a terminal.

**Catch-up.** `slipwai migrate` brings the hook, the runner, the gate and the command text. A run that already
carries a patched gate is found by `git log -- scripts/` and reverted by hand; the runner parks on the next
change, not on the standing one.

**A slice branch run by `/cruise` can pass `make verify` again.** `check-slice-scope` refused two files that
two other gates require on a slice branch. `specs/<feature>/decisions.md`, which `/cruise` writes where the
ladder took the decision — during a slice's stages, that is the slice's branch — and which `check-decisions`
holds to `Written to` paths that exist only there, so the record could pass on neither branch. And
`docs/event-model/model.drawio`, which `check-drawio` requires to match the `model.yaml` block the slice is
allowed to advance, and which the scope gate refused as the host's docs. Both are now a slice's to write:
`decisions.md` beside the other cumulative artifacts the host merges in split order, and the canvas because
its own gate holds it to the model, so it can carry nothing of the slice's own. `commands/drive.md` and the
`drive-slice` brief say so, and say the canvas is regenerated again after each merge.

**A slice is compared with the newest `main` the checkout knows, not with `origin/main` first.** Both
`check-slice-scope` and `check-migrations` took `origin/main` as the base whenever it existed, so a `main`
that had moved locally and not been pushed — a migration run there, then merged into the slice — put its own
files into the slice's diff, and the slice stayed red until `main` was pushed, which `/catch-up`'s *green
before pushed* rule forbids while it is red. Every `main` is now tried and the base that is newest wins.
`/catch-up` and the upgrading page also say where a migration runs: on `main`, on a clean tree, never on a
`slice/<id>` branch.

**A decision `/cruise` takes that would cost a migration to reverse is also an ADR.** `commands/cruise.md`
now puts the `architecture-decisions` skill's one question to every decision entry — an event's schema or
name, stream identity, tenancy, the store, personal data, identity, a dependency, a contract — and where the
answer is a migration, the driver writes `docs/adr/NNNN-<title>.md` at `Proposed`, numbered the way `D<n>`
is, and names it in the entry's `Written to`. The skipper returns the five sections with its entry, or says
in a line why the decision is reversible. The owner brief and the cruise report say a person accepts them.
`check-slice-scope` allows a new ADR on a slice branch, and refuses an edit to one that stands.

**Catch-up.** `slipwai migrate` brings the two gates and the command text. A slice branch red on
`decisions.md` or `model.drawio` passes as it stands after the merge; a migration already run on a slice
branch is undone with `git reset --hard ORIG_HEAD` there and run again on `main`.

## 1.2.0 — MINOR

**A benchmark bracket now counts only its own lines, an entry a session leaves open is cut off rather than left
running, and a delivered slice with no record fails `make verify`.** A run's records showed all three holes: two
skipper rounds opened while the implementers were running counted the implementers' Sonnet tokens as the
skipper's; two entries opened by an iteration that was then stopped stayed open for good; and a whole slice was
delivered with no record at all, through a gate that only ran the script's self-test. Now a line goes to the
innermost bracket covering it, and a delegate's lines to the bracket whose stage owns the type that ran them,
across every record in the project, with the request count left to another bracket written into the entry's
`read`. The `/cruise` runner closes what an iteration left open — when it ends, or when `stop --now` ends it —
and so does the next `start` in the same record, which used to stack a second entry on top and leave the first
open for good: each is `cut off` with the reason, its tokens read from the transcript it left up to where that
transcript stopped, and no signals, and the overview's notes say so. And
`python3 scripts/agents/benchmark.py check`, run by `make check-benchmark`, fails on an entry still open, on a
slice the ladder calls done (a row in `slices/README.md`, or `status: implemented` in the event model) with no
record or an unclosed one, and on a feature with done slices and no record above the slice loop. Two things
found on the way: `make check-decisions` now also holds every finished slice to a row in `adversary-log.md`,
the attack or the recorded skip `/adversary` writes after every acceptance, which nothing checked; and the
runner ends an iteration's whole process group, so `stop --now` no longer leaves a dev server the session
started running on.

**Catch-up.** `slipwai migrate` brings the script, the runner and the Make target. A project whose delivered slices
have no record will fail `make verify` on the next run: those brackets cannot be recovered, so either write the
missing records by hand as unbracketed entries, or accept the finding until the next slice.

**A bosun's decision entry passes the gate it was written for.** `commands/cruise.md` tells `drive-bosun` to
record every workaround as a decision entry with `Decided by: drive-bosun`, and `scripts/check-decisions.py`
accepted only the host, the skipper and a human — so the first run that needed the bosun left `make verify`
failing on the entry the bosun was told to write. The gate and the record template now name the bosun, alone
or with its model, beside the other four.

**Catch-up.** `slipwai migrate` brings the gate and the command text; an entry already written as
`drive-bosun` passes as it stands.

**Every tool the factory gives a project now reaches a headless `/cruise` iteration, the code index included.**
A run in a fresh checkout kept `check-codegraph` green with `codegraph sync` and answered every *who calls this*
with grep, because the only thing that connected an agent to the index was the user-level config CodeGraph's own
installer writes on the one machine `./init` ran on — nothing a container, a CI runner or the runner's fresh session
ever sees. Three things change. `./init --extension codegraph` (and `slipwai migrate`, `make agents` or a later
`./init --integration <agent>`, for a project that adopted it earlier) names the server, started through `npx`
so the connection is true wherever Node is, in the project-scoped MCP file of every harness installed here and
commits it: `.mcp.json` for Claude Code, `.codex/config.toml` for Codex, `.gemini/settings.json` for Gemini CLI,
`.cursor/mcp.json` for Cursor, `opencode.json` for opencode, `.kiro/settings/mcp.json` for Kiro — the registry's
new `projectMcp` column, each read from the harness's own documentation and dated, null with a reason for the
thirty harnesses nobody has checked, which reach the index through the CLI from the shell. Every file is a merge
target, so a server a person added stays. Every project's `.claude/settings.json` approves that server and allows
its tools, inert until the file exists. And the runner passes each row's `headlessFlags` whenever the file exists —
`--mcp-config .mcp.json` on Claude Code, whose print session in a checkout nobody has trusted ignores the
project's settings and the servers they approve (its hooks still run); a one-run trust override on Codex, which
skips every project `.codex/` layer in an untrusted project — while the Claude Code row names every tool family
the ladder reaches for in `--allowedTools` — `Bash`, `Skill`, `Agent`, `WebFetch`, `WebSearch`,
`mcp__codegraph__*` — each tried from a print session first. What an iteration needs travels on its command line. The runner says before the first iteration how the index will be
reached, or that it cannot be, and `status` says afterwards in how many iterations it was asked, so an index kept
fresh and never queried is seen rather than suspected; an index call is one line of the feed like any command.

**Catch-up.** `slipwai migrate` writes each installed harness's project MCP file where `codegraph` was adopted,
the settings entries, the registry column and the runner; commit the new files.

**A typed `/cruise` now keeps going on every harness: it starts the runner, detached, instead of running the
ladder in a session nothing re-invokes.** The loop that continues a run used to have two paths — the runner
from a terminal, and an in-session ladder that only held where Claude Code's Stop hook could refuse a turn — so
in Cursor and every other harness the session ended on `cruise: continue` and waited for a person. Now the
runner is the one continuation mechanism: `python3 scripts/agents/cruise.py start` detaches it from the
session, writes its pid and a log under `.specify/`, and the command ends its turn with what `start` printed;
`stop` (and `make cruise-stop`) ends a run after the iteration in flight, or at once with `--now`; `status`
says whether a runner is running. The runner drives whichever CLI harness the machine has: the registry's
`headless` column now has a verified command for 27 of the 36 harnesses, each read from its own documentation
and dated, and the nine without say why; the runner takes the first installed harness with one on the PATH,
else any harness on the PATH, and asks every harness but Claude Code to read `commands/cruise.md` rather than
resolve a slash command. Hooks are the seatbelt inside a runner's iteration, not the control: the registry's new
`hooks` column says which harnesses can refuse the end of a turn, `scripts/agents/project.py` writes the hook
file where its shape was read (`.cursor/hooks.json` for Cursor, merged into `.gemini/settings.json` for Gemini
CLI), and `stopping` answers each in its own spelling and only in a session the runner started.

**Catch-up.** `slipwai migrate` brings the new runner, command text, Makefile targets and registry; a
repository with Cursor or Gemini CLI initialised gets its hook file on the next `./init` or `make agents`. The
stop file, the runner's pid and log, and the kept last response are now gitignored.

**Seven things `/drive` does, or a person configures, no longer drop out under `/cruise`.** A sweep of the
autopilot against the ladder it runs found each of these, and each is now held by a test or a gate. A Codex
iteration can write: `codex exec` is read-only by default, so its registry row now runs `--sandbox
workspace-write`. The ladder's concurrent slices can edit their worktrees: a Claude Code print session under
`acceptEdits` is refused every edit outside its working directory, and the worktrees sit beside the checkout,
so the row's new `worktreeFlags` pass `--add-dir` for the directory the checkout sits in on every iteration.
The runner no longer drives a CLI that is on PATH but was never initialised here — nothing is projected for
it, so `/cruise` was unknown to it, and a run spent its stuck budget on that before parking for the wrong
reason; the refusal names the `./init --integration <key>` that adds the CLI beside what is installed. The
`hand` setting reaches the hand: the delegation brief names the rung the ladder starts at, the delegate's own
brief says it never climbs above it, and `http` and `cli` mean what the settings table says. A fetch that
could not run — no remote, or one the environment cannot reach — is what the ladder says it is, said in the
evidence line, and the run goes on; the first stop row used to park there, which parked a local-only project
on its first iteration for good. What a demo leaves running is stopped: the command stops the app once the
hand's verdict is recorded, since no person is coming to open it, and the runner ends the iteration's process
group after the session exits and says so in the feed, so the next slice's demo finds its port free. And a
refusal inside an iteration — `enabled` turned off mid-run, a missing specification — ends on a last line the
runner reads, `cruise: stopped: human` or `cruise: parked: …`, rather than a plain sentence the runner counted
as no progress. Along the way the runner now reads `.specify/cruise.json` before every iteration, which is
what `/cruise-settings` always promised: a budget, the stuck window, the poll and `enabled` change at the next
iteration, and a file a hand edit broke keeps the last good settings and says so. And the driver's own model
is a setting: `.specify/cruise.json` gains `model` (`/cruise-settings model=opus`; `null`, the default, is the
harness's own), which the runner passes through the registry row's new `modelFlag` — `--model` on Claude Code,
Codex and Gemini CLI — on every iteration, saying before the first which model the iteration runs on or that
the row has no flag for it. Under `/drive` a person chose that model when they opened the session; under
`/cruise` nobody did, and every stage `.specify/models.json` maps to `host` ran on an unchosen default.

**Catch-up.** `slipwai migrate` brings the runner, the registry rows, the command text and the hand's brief;
`make agents` re-projects the delegate types. A project driven by Codex needs nothing else. A project whose
`/cruise` was reaching the ladder through a CLI it never initialised now needs `./init --integration <key>`
for that CLI, which the refusal names.

**A person can tell a running `/cruise` something without stopping it.** `/cruise-tell <message>` in any
session, `make cruise-tell MSG="…"`, or `python3 scripts/agents/cruise.py tell …` queues the message in
`.specify/cruise-inbox.jsonl`; the runner reads the inbox before it starts each iteration and hands the message
over as `told: <message>` in that iteration's argument — the route the kick-off takes — and the command reads it
before the first stage and acts on it first, writing what must outlive the iteration into the owner brief or a
decision entry. Between stages an iteration runs `python3 scripts/agents/cruise.py told` for what was queued since
it started, so a message can land mid-iteration without cutting a stage. A parked run resumes with a message
within the second, and a message waiting when a run is stuck goes in place of the bosun's `unblock:` iteration.
`--now` as the first word ends the iteration in flight for the message, the way `stop --now` does, and starts the
next at once; the log entry says so, and an interrupted iteration is not counted by the stuck detector. Every
message delivered is in that iteration's entry in `specs/cruise-log.jsonl` under `told`, and `/cruise-status` lists
what is queued. The watch seat queues what a person types for the run the same way and repeats what the script
said. Every setting keeps its meaning; a message never changes one.

**Catch-up.** `slipwai migrate` brings the runner, the command files and the Make target; the inbox and the
delivered file are gitignored.

**The session that types `/cruise` now watches the run, and a run can no longer park on its first command.**
`/cruise` used to start the runner and end its turn, so a run that parked thirty seconds in — as every run in a
TypeScript or Go project did, because the generated `.claude/settings.json` allowed no `python3` and the headless
iteration under `acceptEdits` cannot ask — was found only by someone typing `make cruise-status`. Three things
change. `python3 scripts/agents/cruise.py watch` is the watch seat: it prints the feed from where the last watch
left off and returns at the iteration's end, a park, the run's end, once the feed has gone quiet for twenty
seconds, or after a minute and a half with nothing new, saying which — on quiet, because a harness shows a
command's output when it returns, and the feed has to reach a person as it happens; the command runs it after `start`, again while the run continues, and ends the turn when
it says parked or ended, and a person typing into that session is answered — the feed, the settings, the status,
the decision log, a setting changed through `/cruise-settings` — and then watched for again; every line `watch`
printed goes into the reply unchanged, because a harness folds a command's output and the feed has to reach the
person. `make cruise-watch` is the same seat from a terminal, and two commands sit beside it in every session:
`/cruise-status` (the runner's state and the feed's tail) and `/cruise-stop` (after the iteration in flight, or
`now`). The feed is the harness's own event stream rendered one line per command, file,
and delegate out and back: the registry's `headless` row for Claude Code now runs `--output-format stream-json
--verbose` and Codex's `exec --json`, each row saying so with its `stream`, the runner keeps the raw stream in
`.specify/cruise-stream.jsonl` beside the log, and a refused permission is in the feed the moment it happens.
And an iteration is no longer refused its own commands: Claude Code's headless row runs with `--allowedTools
Bash`, the shell allowed wholesale because no list names the compound commands an agent writes, while the
project's new `deny` rules — a plain force-push, `reset --hard`, `clean` — still refuse what they name; the
allowlist every project's `.claude/settings.json` carries now includes the toolkit's own scripts
(`python3 scripts/*`) and the Git a slice is made of, whatever the language, so a person's own session stops
prompting at every hook and gate, and a test holds it to every command `commands/cruise.md` and the hooks
issue. Which tools a whole build needs is measured rather than guessed: `python3 scripts/agents/cruise.py
denials` lists every refusal in the raw stream by tool and command with the iterations it happened in, and
`status` says when there are any. What is typed
after `/cruise` is the kick-off — what the run is for, where the PRD is — and reaches the first iteration only;
every later one runs bare and derives from disk, so the first iteration writes down what must outlive it. Every
setting keeps its meaning.

**Catch-up.** `slipwai migrate` brings the runner, the command text, the Make target, the registry rows and the
allowlist; `make agents` re-projects the hook files. The raw stream and the watch cursor are gitignored.

**A generated project can now run `/drive` on its own until the specification is satisfied: `/cruise`.**
`/drive` stops for a product decision, an unavailable input, an exhausted split and the demo, because three of
those belong to a person. `/cruise` runs the same ladder with nobody at the wheel: it decides what the ladder
would have asked — on the host where the stage recommends an answer or a standing decision covers it, through
a new `drive-skipper` delegate where the question is open — runs each demo as the actor through a new
`drive-hand` delegate, with a browser where the slice has a screen, and audits the specification against what
shipped when the split runs out, so *done* means satisfied rather than exhausted. Every decision is written
where `/drive` would have written a person's and once more in `specs/<feature>/decisions.md`, every demo in
the slice's `demo-log.md`, and a person overturns either by editing it. A block is work before it is a stop: a third delegate, `drive-bosun`, stubs the
missing thing behind its port, takes the reading that keeps every MUST, or repairs the run, and writes down what
it did; a run parks only at the catastrophic — destroying, releasing, spending, weakening security — or when the
bosun could not move it. It stops for a human and for nothing
else: `scripts/agents/cruise.py run` (`make cruise`) re-invokes it with a fresh context until it says `done`,
parks when nothing can move, and detects a run that stopped making progress. `.specify/cruise.json` holds its
settings, `/cruise-settings` changes them checked, and it ships disabled: a project has to ask for this.
`.specify/models.json` gains a `skipper` role and the `skipper`, `hand` and `bosun` stages, and the benchmark records
`driver=cruise` on every stage a run bracketed.

Three things the first runs taught it. An iteration has a unit before the split exists — the upstream stages
together, through to the first ready set — and ends only on one of its four last lines: on Claude Code,
`.claude/settings.json` runs `scripts/agents/cruise.py stopping` as the `Stop` hook, which refuses a turn that
ends mid-iteration on anything else, or on `continue` in a session no runner started (the runner marks its
sessions with `CRUISE_RUNNER`; `cruise.py loop` says which kind a session is), handing back the checkpoint's
`Next:` line. And the session running `/cruise` allocates every identifier a decision carries — the `D<n>`
goes out in the skipper's brief, the entry comes back and is appended in number order, requirements and
criteria are numbered after concurrent delegates return — so four delegates deciding at once cannot come
back as two `D3`s with overlapping requirement ranges.

**Catch-up.** `slipwai migrate` brings the command, the three agent types, the settings file and the two new rows
of `.specify/models.json`; then `./init` reprojects the agent types and, as with every new type, the harness
reads them at its next session start. Nothing runs until `enabled` is set with `/cruise-settings enabled=true`.

**A service's purpose and bounded contexts can be recorded after the scaffold: `slipwai describe-service`.**
`purpose` and `contexts` are what the delivery loop places a slice against, and `generate` and `add-service`
take them at scaffold time — but a purpose is often left unsaid at the start, and the contexts are found later,
in the model's lanes or the specification's vocabulary, which is where `/drive` says to record them. Until now
that meant editing `project.json` by hand against a file the factory owns, while `docs/architecture.md` went on
saying "no purpose recorded yet". `describe-service <name> --purpose "..." --context <name>` edits the entry in
place — a field given replaces what was recorded, one not given is kept — and regenerates every file that
prints the two fields, derived the same way `add-service` derives its set. `/drive`, `/cruise`, the
architecture page and the `add-service` report now name it wherever they say a purpose or a context is
recorded.

**An event-profile project now commits a draw.io canvas of its model, and `make verify` proves it current.**
Everything `make model` draws — the slice diagrams, the README's segments, the whole-timeline SVG, the
browsable page — is rendered through a headless browser, which is why none of it could ever be committed or
checked on every commit: a picture nothing checks quietly stops matching `model.yaml`, and that is how a
model stops being trusted. `make model-drawio` writes `docs/event-model/model.drawio`, the whole timeline as
one editable draw.io page, from arithmetic and a string — no browser, no account, no network — and
`make check-drawio`, inside `verify`, regenerates it in memory and fails on a missing or stale file with the
fix in its message. The canvas advances in the same order as the Mermaid diagram, puts each box in the same
lane, draws the same arrows and uses the same colours, because the lane and the arrows are answered once in
`scripts/event-model/model.ts` and the palette is one table both renderers read. A read of an event modelled
far earlier detours below the bands rather than crossing every box in between, every reader of one event
shares that event's corridor, and a caption under each reader names every event it reads.
`make model-drawio-test` runs the planner's and serialiser's own tests. `make model` and `make check-model`
are unchanged.

**Catch-up.** After merging, run `make model-drawio` and commit `docs/event-model/model.drawio`; until then
`make verify` fails on the missing canvas, and says so. `make verify` now needs Node in every event-profile
project — it installs `scripts/event-model`'s three dependencies on first run — and the regenerated
`.github/workflows/verify.yml` sets a Node up where the project has none of its own.

**`./init` checks that Spec Kit's scripts have the PyYAML they compose the preset templates with, and puts it
right where it can.** From Spec Kit 1.0.9 its bash scripts read a preset's `preset.yml` through the bare
`python3` they call, and a project whose python3 lacks the module learned so at its first `/speckit-specify`:
"PyYAML is required to resolve preset template composition", with no remedy — and on a Homebrew or Debian
Python the obvious `pip install` is refused too (PEP 668). Where the installed Spec Kit's scripts mention it
and `python3` cannot import it, `./init` now installs it into the user site, or, where that Python refuses
pip outside a venv, into a venv at `.delivery-tools/venv` that shares the system's packages and prints the
`PATH` line that puts it first; where neither is possible it says exactly what to install. Never fatal, and
silent on a Spec Kit whose scripts never mention it. `docs/speckit-preset.md` says the same.

**Catch-up.** `slipwai migrate` brings the new `./init`; rerun it once after the merge on a machine whose
`python3` lacks PyYAML.

**`./init --extension uipro` installs UI/UX Pro Max as a skill in the project's own catalogue.** It is an
offline design-system generator — a Python search over local data that answers which pattern, style,
palette, type pairing, chart types and UX rules fit a product of this kind — and it lands in the root
`skills/` as one skill, so `make agents` projects it into every harness and `check-agents` holds the
projections to it, rather than as the fifteen per-harness copies its own installer would write. The copy is
ignored by Git and reproducible from the pinned CLI version. The `AGENTS.md` block says when to reach for it
(the first screen `docs/design.md` has no decision for), that the persisted `design-system/<slug>/MASTER.md`
is committed as the input `tokens.css` is filled from, and that the design page stays the one a slice reads
first and wins where the two disagree. A project with no browser app is refused with the command that would
change that.

**Catch-up.** Nothing arrives by merge. Adopt it with `./init --extension uipro` where a browser app exists;
a checkout that adopted it elsewhere sees the pointer and reinstalls with the same command.

**A project with a browser app now gets two design skills, and its design page and demo stop tell a slice
when to use them.** The catalogue had 49 skills about how work is done and none about what a screen should
look like or how to check one before it is demonstrated. `frontend-design` (Anthropic's, vendored verbatim at
a pinned commit, Apache-2.0) is the deciding half: ground the design in the subject, plan a compact token
system, review it against the brief for the generic defaults a generated page tends to cluster around, then
build. `web-interface-guidelines` is the checking half: Vercel's Web Interface Guidelines — accessibility,
focus, forms, motion, typography, content handling, the anti-patterns to flag — pinned into the skill as a
file rather than fetched before each review, because a review that needs the network is one that silently
does not happen in a sandbox or a CI runner. Both declare `capabilities: frontend` and ship only where there
is a browser app to design; `docs/design.md`'s *Rules a slice follows* now says to reach for the first before
the first screen and the second before the demo, and the demo stop's styled check names the review as its
second half. Skill counts in the docs are 51.

**Catch-up.** A merge brings both skills whole; `make agents` (or `./init`) re-projects them into every
harness. A project with no browser app receives nothing new.

**`./init --extension ux-gates` puts objective UX gates in `make verify`.** It installs plugin87's
ux-ui-agent-skills kit under `tools/ux-gates/` (ignored by Git, pinned, reproducible) and adds
`check-ux-gates`: the kit's no-literal-values gate over each browser app's `src/` — a colour, pixel size or
duration outside `tokens.css` fails the build, which is the rule `docs/design.md` already stated, now
measured — and, where Node and Playwright are present, its real-render gates over every `*.html` under
`<app>/screens/`: contrast in light and dark across default, hover and focus, visible focus, target size,
no overflow at phone widths, and axe. With no browser the render gates are reported as skipped, never as
passed; a checkout without the kit is likewise skipped, and `UX_GATES_REQUIRE=1` makes that the failure it
is wherever the kit is expected. The generated baseline passes the file gate: the focus ring's width and
offset became tokens (`--focus-ring`, `--focus-ring-offset`) rather than the two literal pixels they were.
Every generated Makefile carries the target whether or not the extension is adopted; unadopted, it says so
and passes.

**Catch-up.** A merge brings the new Makefile target and `scripts/check-ux-gates.py`, and the tokenised
focus ring in `tokens.css` and `base.css` (take the factory's side unless the project restyled the ring).
Adopt the gates with `./init --extension ux-gates` where a browser app exists.

## 1.1.0 — MINOR

**`/drive` bounds its convergence loop, checks the branch before it reads the artifacts, and gives a
delegate the one legal way to watch a test fail.** Measured on a project running the generated workflow:
convergence and the rework it ordered cost one slice 12.9 times its implementation, because the stage's exit
condition was the judgement of the model being looped and nothing bounded it; a `/drive` on a branch
fifty-seven commits behind trunk wrote a second example map for a slice that had shipped, because every
artifact the ladder reads is a property of the commit it is on; and two delegates in a row reached for
`git stash` and a copied-aside backup, both forbidden, because they needed to observe a failure without
dirtying the tree and the safety page forbade the routes without naming one. Now the convergence rung stops
at two passes by default and appends what is still open as Phase 4 tasks, only a `CRITICAL` or `HIGH` finding
re-opens it and only a `CRITICAL` re-opens it past the bound, the first pass is handed every abstraction level to account for, the tree is checked clean after
every pass including a stopped one, and a stopped pass's last line is a lead to re-run rather than a finding
to file. The entry-stage evidence names the branch, its head and its distance from trunk, and an unreachable
remote reads as *could not verify*, never as *current* or as every slice unclaimed. The implement brief and
the safety page name the sanctioned move — change the production file, run the test, restore that one path —
and ask whether each RED was observed before the implementation existed. A brief may name where a fact lives
without asserting what it says, the host derives concurrency from disjoint manifests rather than waiting for a
`[P]` the task list only applies to production-code contention, and `./init` says to restart the session
before delegating, since a harness reads its agent types once.

**`/drive` delegates implementation on two settings a project sets once and changes at any time — how much
one delegate is handed, and how many RED tests one cycle opens with — with `/drive-settings` as the checked
way to change either.** A project running the generated workflow measured most of a slice's implementation
wall as each fresh delegate re-reading the same plan, map, precedent and test file, one task at a time, and
ten of that slice's tasks as proofs with nothing to turn green because a rule had been cut up to fit one test
per increment. `.specify/drive.json`, beside the models table, now carries `delegate` — `story`, every rule of
one user story as its own cycle in one context; `rule`; or `task` — and `cycle` — `rule`, a rule's examples
together, each failing for its own stated reason, stub-first; or `example`, one at a time. The defaults are
`story` and `rule`. A story is never a cycle unit, since that is the batch Principle V prohibits, and
`scripts/agents/drive.py` refuses it. Two vetoes override the defaults on a slice: no story tags falls to
`rule`, and a map without numbered rules falls to `task` and `example`. Whatever the boundary, siblings with
disjoint manifests run concurrently and a delegate may fan its work out inside its boundary under four
constraints; one cycle is never parallel. `make check-agents` holds the file's shape, the stage line says both
settings beside the model, and the implement entry records `delegate=`, `cycle=` and `split=N`, which `make
benchmark` shows per slice.

`/who-runs` is renamed `/model-delegation-settings`, so the two commands that set how `/drive` delegates read as a
pair: which model runs each stage, and how implementation is handed out and driven. Its behaviour is unchanged.

`/whats-next` joins `/where-are-we`: the board answers how far along the work is, and this answers what to do
now — one slice, one stage, one command and the reason, in at most six lines, read off the same artifacts and
running nothing.

With it, four smaller things the same project reported. The generated Makefile names its Go modules once, in
`GO_MODULES`, and both `lint` and `format` read it, so the two can no longer cover different paths. `./init`
installs Spec Kit at the release `project.json` now records as `speckitSource`, so restoring the ignored
projections is no longer a silent upgrade to upstream HEAD; `SPECIFY_SOURCE` still overrides it. The
extension contract gains its sixth obligation: a file the user must hand-edit is a merge target, never a write
target. And the event-model renderer says which variable to set when Chromium refuses to start as root.

**Catch-up.** `commands/who-runs.md` is gone and `commands/model-delegation-settings.md` arrives in its place;
the merge offers the deletion and `make agents` reprojects the harness copies, so a harness that still lists
`/who-runs` has not been reprojected. `.specify/drive.json` and the `speckitSource` field of `project.json` arrive
through the merge;
a project that wants one delegate per task, or one test per cycle, runs `/drive-settings` once. A project that
wants to stay on the Spec Kit it has edits `speckitSource` before its next `./init --integration`. `make
format` and `make lint` now read `GO_MODULES`: a Go module the project added under `packages/` by hand goes on
that line, once.

**`make mutation` on a Go service keeps its report, and `make mutation SINCE=<branch-or-commit>` prices the
stage per change rather than per repository.** The report was Gremlins' own `gremlins.json`, written inside
the staging tree `scripts/go-mutation.py` builds and deletes, so the target left a scrollback where a slice
record expects its evidence; it is now copied to `<service>/gremlins.json` before the cleanup, whether the
run passed or failed, and git-ignored beside `coverage.out`. `SINCE` scopes the run to the production files
that differ from that ref: a project measured 324 mutants in 31 minutes where seven belonged to the change
being driven, and a stage that expensive gets routed around rather than read. The unscoped target is
unchanged and is the full sweep.

The scope is computed from git before anything is staged, not handed to Gremlins' `--diff`, which is
unusable from a module in a subdirectory: it resolves changed paths against the repository root, matches
them against paths within the module, and reports every mutant SKIPPED and the run successful — verified
against 0.6.0, from the module directory and the repository root alike. Gremlins has no include list either,
so the scope is a complement of `--exclude-files` patterns generated per run, and because that flag replaces
the yaml's list rather than adding to it, the wrapper reads `.gremlins.yaml`'s own exclusions and passes
them back. A change confined to files the project already excludes scopes to nothing and says so, rather
than failing as a run that mutated nothing. An `exclude-files` written inline is a loud failure: a scope
silently read as empty is the one outcome that would mutate what the project excluded on purpose.

**Catch-up.** A Go service's mutation stage takes all of this through the merge — `scripts/go-mutation.py`,
the `mutation:` recipe, the `.gitignore` line, the note above the target and the yaml's comments — so there
is nothing to install and no answer to give. Two things to look at while resolving that merge. A project
that edited `apps/<service>/.gremlins.yaml` or the `mutation:` recipe meets a conflict in the comments or on
the recipe line: keep its own values and take the `$(if $(SINCE),...)`, which
is what makes `SINCE` reach the script. And `gremlins.json` is now ignored at any depth, the way
`coverage.out` already is — a mutation report a project keeps deliberately, as a slice record's evidence,
must not be named `gremlins.json` or it stops being committed; name it for the run it belongs to, as a
report recovered by hand before this version already had to be. Anything a project built to rescue the
report from the staging directory can go.

**The unit of a RED-GREEN-REFACTOR increment is one rule of the example map, not one test, and RED is a
failing assertion rather than a failing build.** A project running the generated workflow found the tasks
command routinely emitting tasks with an empty GREEN — proofs over behaviour earlier tasks had produced,
ten of one slice's twenty-five — every one passing the moment it was written, which the constitution
template classifies as a defect in the test. Both documents came from this factory and disagreed. The
proof-only task is a symptom of the unit being too small: a rule had to be cut up to fit one test per
increment, and the offcuts are the tasks that produce nothing. So Principle V in both profiles' constitution
templates now takes one rule with its examples as the increment, written together or one at a time as the
implementer judges, never spanning rules; and it adds the clause that makes that safe — whatever an example
names exists far enough to compile against before the example is written, so each example fails for its own
stated reason and a red build is never a red test. `/example-map` writes rules that own their examples
(`R1`…`Rn`, each heading carrying its scenarios), never renumbered once cited and never retrofitted onto a
map already implemented. The tasks brief and template cut one task per rule and fold a proof-only task into
the increment it guards, and the implement delegate takes a task or a rule, chooses how to drive it, and may
fan its increment out to sub-delegates over disjoint files under four constraints: a manifest that is a
subset of its own, evidence verified against the tree rather than relayed, nothing it spawns writing
`tasks.md`, and one report with one cycle's evidence.

**Catch-up.** A ratified `.specify/memory/constitution.md` is human-owned and is not overwritten by the
merge. Amend its Principle V by hand if this project wants the rule as its unit — the amendment is MINOR under
the template's own versioning policy, since work built one test at a time stays compliant — and carry the
stub-first clause even if it does not, since that clause holds whatever the unit. Maps already agreed keep
their shape; the rule-owned format applies from the next slice mapped.

## 1.0.0

**A `./init` rerun that asks nothing of Spec Kit no longer reinstalls it, so adding an extension or
re-answering an axis finishes where github.com is unreachable.** Every `./init` ran
`specify init --here --force`, and where the `specify` CLI is not already installed that means fetching
Spec Kit from its repository — so `./init --extension codegraph` in an offline sandbox, or
`./init --repository <url>` once the forge tools were finally there, died on the network before doing any
of the local work it was actually asked for. Now, when the argument scan leaves nothing to forward and
`.specify/integration.json` records an installed integration — the file only `specify init` writes, since
generation itself ships presets under `.specify/` — the bootstrap is skipped and the script says so.
Anything Spec Kit-bound still delegates exactly as before: the first `./init`, and any rerun passing
`--integration <agent>` or another forwarded flag.

**Slipwai is available as an open-source project.** Version 1.0.0 is the first
release in the public version line: a one-shot scaffolder for product
monorepos, with generated verification, delivery workflows, migration support,
and coding-agent guidance.

