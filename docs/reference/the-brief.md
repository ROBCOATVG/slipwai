# The brief

**A brief is one folder. The requirements document in it is found, not named; everything else is carried;
a surface is a page and a state is an article on it.** A person who has never written a specification can
fill a folder, and a prototyping tool can write one, so the folder is the one shape slipwai's front door
reads. The command is `slipwai generate --brief <dir>`, or the *Everything else* question on the board's
start form. [The prototyping plan](../prototyping-plan.md) says why a folder and not a mode.

```
<brief>/
  prd.md             the requirements document: what it must do, how to tell it works, out of scope
  people.md          one heading per person, with a role and what they do
  domain.md          facts that are true whether or not this product exists, each saying where it came from
  look/              a stylesheet, a brand sheet, a logo: the direction the drawing follows
  surfaces/
    <surface>.html   one page per surface, no framework, no build step
  prototype/
    index.html       the drawing a person played, where the brief came from the board's first page
```

Only the first line is required. A folder of wireframes and a brand sheet with no document in it is a
brief; so is a document on its own.

---

## How the requirements document is found

`design_docs.briefed` sorts the folder. It asks three questions in order of how much each proves, and the
first answer wins:

1. **The name a requirements document usually has:** `prd.md`, `prd.txt`, `requirements.md` or
   `brief.md`, anywhere in the folder, in that order.
2. **A name that says what it is:** any `.md` or `.txt` whose name contains `prd`, `requirement` or
   `product brief`, so `game-prd.md` is found.
3. **The document's own first heading:** a `# ` heading containing one of those words, which survives a
   file somebody called `v2-final.md`.

The document lands as `docs/prd.md`. Every relative link in it to a file inside the folder is rewritten to
where that file landed, and a document in a subfolder may point back up into the rest of the brief; a link
outside the folder, a symlink out of it and an absolute path are left exactly as written and never copied.

**No document is an answer, not a failure.** The folder is carried as design material and the
specification is written in the agent, the way it always could be. `generate` prints which it found.

`--prd` and `--design` name either half exactly, and win where both are given: an explicit answer is never
second-guessed.

---

## What everything else is

Every other file lands under `docs/design/`, keeping its own path inside the folder: `look/look.css`
becomes `docs/design/look/look.css`. Dotfiles and dot-directories do not travel. One handed-over tree may
hold at most 200 files and 50 MB; over either, `generate` refuses with the count, because a home directory
or a `node_modules` pointed at by mistake is a refusal naming the size rather than a generate that appears
to hang.

The mock-up stage (`commands/mockups.md`) reads `docs/design/` before it draws anything, and is told to
follow a direction it finds there rather than invent one. The whole folder is committed with the project.

---

## A surface page

A surface is one HTML page under `surfaces/`. `drawn.page_states` reads two things from it and nothing else:

- `<title>` names the surface. A leading *Mock:* or *Mock-up:* is dropped, and so is anything before a dash,
  so `Mock: Club boats — Book a boat` is the surface *Book a boat*.
- Each `<article class="state">` is one state, named by the first `<h2>` inside it. Two articles with the
  same heading are one state.

A page with no article at all is one state, `shown`. That is what the stage read before this contract was
written down, and it is why a plain page is still a brief.

The page is embedded where it is. The surfaces stage storyboards handed-over pages instead of redrawing
them, the storyboard links each page under `docs/design/surfaces/`, and the board's *Approve storyboard*
writes `specs/<feature>/mockups/mock-states.md` from the pages the storyboard shows, one verdict per state.
So a relative `<link rel="stylesheet" href="../look/look.css">` resolves, because `look/` landed beside
`surfaces/` the way it was handed over.

**`data-decided`** on an article records who chose the state: `person`, for a state the person asked for or
answered a question about, or `proposed`, for one the tool put in because every good version of the screen
has it. The storyboard's note on the Voyage window counts them — *16 states: 10 decided by a person, 6
proposed* — and each verdict line in `mock-states.md` ends `(decided by a person)` or `(proposed)`, after
the verdict, so the gates that read the line are unchanged. A page that does not say is written as before.

A page may hold anything else a browser can show. Nothing beyond the title and the articles is read.

---

## Who runs it

Two lines under `## Who runs it` in the requirements document size the first build, in the person's words
and none of ours: `- Used by: staff — …` or `- Used by: customers — …`, and `- When it is down: an
annoyance — …` or `- When it is down: an emergency — …`. A staff tool whose outage is an annoyance starts
as [a skiff](the-skiff-and-the-liner.md), one environment on the smallest compute; anything else starts as
a liner, the full stack. The first page works the two out from what was said and drawn and writes them
`(proposed)`, which the check shows amber; where it cannot tell, it asks the two questions in plain words.

A fourth line, `- Built as: <a browser app's name> — <why>`, is written only where the product decides the
kind of app: one that has to be installed on a phone, say. The name is one `slipwai list` prints under
*Frontends*. The hand-over then starts with that app instead of the usual one, and where it starts on this
machine it writes the service in that app's own language, so there is one toolchain. A name this machine
cannot write is said on the start page, which starts with the usual browser app.

A third line says where it runs: `- Where it runs: in our own <cloud> account`, `on a platform another team
runs`, or `nowhere yet, I just want to try it`. The hand-over starts from the quickstart that place names:

| Where it runs | Quickstart |
|---|---|
| A cloud | the carried quickstart whose target is that cloud — today `aws-customer-product` for AWS and `azure-staff-service` for Azure |
| A platform another team runs | `existing-platform-service`, or `internal-tool` for a staff screen |
| Nowhere yet, or not said | `laptop-trial`, as before |

A cloud is a target the catalogue deploys to, or one a carried quickstart starts on, so a brief naming a
cloud whose package is not installed is still read as naming it.

It does so only where this machine can reach the place: the quickstart's languages and its target are
installed, and the target's own tools are on the PATH. Where any is missing, the hand-over starts on this
machine and says what it needs ("You said AWS. This machine cannot start there yet: it needs the AWS CLI").
The place is picked first on the page, and any other can be picked there. A brief that does not say starts on
this machine, or where the machine's [policy](a-hosted-board.md) says projects go. On a target the keel
deploys, the first two lines pick how it goes live: a test environment with production held, or production
alone for a staff tool whose outage is an annoyance. On this machine nothing is deployed, and the page says
what the build will be when it goes live.

Where it runs is settled before the project is made because it cannot be changed after: a deployment's
shape can be moved later (`converge --shape`), but the place it deploys to cannot.

The page a brief is handed over on asks nothing the brief has answered. It asks which agent runs its board and the
default model, where the project runs, how it goes live and which repository it is pushed to, because those have to be
seen before the project exists. The board's own agent is the one picked; the answer is this project's, and the
model is kept as `model` in its `.specify/cruise.json`, which every session is started on except a stage whose profile has a model of its own in
`.specify/models.json`. It
also keeps the dev tooling — `./init`'s own menu, which no brief can answer — with every extension this machine has ticked;
untick what the project should not have, then press *Make it*. Once the project is
made, the page goes to its voyage. *Change something* opens the whole form.

## People and facts

**`people.md`** is one `## ` heading per person, a `role:` line and a sentence of what they do. It lands as
`docs/design/people.md`, and the draft writes one `specs/<feature>/people/<username>.json` per heading, in
the shape the try-it stories sign in as: the heading lowercased as the username, the heading as the name,
a generated password, the project's realm, the role, and no email. The draft lists them under `## People`
in the specification. A project with no sign-in server has nothing to sign in to, so the draft writes the
heading and no files, and says so.

**`domain.md`** is one `## ` heading per fact and a line saying where it came from. A fact is what is true
whether or not this product exists: *a checkout lasts two years* is a fact; *show the keelboats greyed* is a
decision, and belongs in the document. The file lands as `.specify/domain/brief.md`, beside the project's
own domain files and in their shape, so a decision cites a fact by its heading and the skipper reads what
the business already knows rather than guessing it. Only the folder's top-level `domain.md` is read this
way; one deeper travels as material like anything else.

---

## What the brief does not carry

**Code.** A prototype that arrives as an application is a brownfield repository, and its door is
`slipwai adopt`, with a survey and a convergence map. A folder of static pages is the better route for a
first feature, and this contract does not try to make the other one better.

---

## Who reads what

| In the folder | Lands as | Read by | When |
|---|---|---|---|
| the requirements document | `docs/prd.md` | `/draft` | the first stage after `./init`, which stops with the specification and its `## Assumptions` |
| `surfaces/*.html` | `docs/design/surfaces/*.html` | the surfaces stage, then `drawn.page_states` | the storyboard, and the approve button on the Voyage window |
| `prototype/index.html` | `docs/design/prototype/index.html` | the surfaces stage, which embeds it first and draws to match it; never a surface itself | the storyboard |
| `look/` and anything else | `docs/design/…` | `commands/mockups.md` | before a surface is drawn |
| `people.md` | `docs/design/people.md` | the draft, which writes `specs/<feature>/people/` from it | the first stage after `./init` |
| `domain.md` | `.specify/domain/brief.md` | every stage that cites a fact, by its heading | from the draft on |

---

## The refusals

Each ends with what to do.

| `generate` says | Why | The fix |
|---|---|---|
| `--brief <dir> is not a directory` | the flag names the folder, not the document | point it at the folder, or use `--prd <file>` for one document |
| `--brief <dir> holds N files, over the 200 one handed-over tree may carry` | a parent directory was named | point it at the design material rather than at its parent |
| `--brief <dir> is NMB, over the 50MB one handed-over tree may carry` | the folder holds something that is not design material | move the large files out, or link to them from the document |

## The check

`slipwai brief check <dir>` reads the folder the way `generate` would — the same sorting, the same page
reader, the same limits — and prints what it found, before anything is generated:

```
requirements document: prd.md, by name
surfaces: 3, states: 16, each with a heading, 10 decided by a person, 6 proposed
look: look/look.css
people: 2   facts: 2, cited
the draft will have to assume: 1 — Can a member hold two bookings on the same day? (prd.md, ## Open)
```

- A folder with no document says so and exits 0: that is an answer, the one `generate` gives.
- A page with no `<article class="state">` is counted as one state, `shown`, and the line names the page.
- A fact whose section has no `Source:` line is named as having no source.
- The last line is a reading of the document, not the draft: a heading that is a question, whatever is
  under a `## Open` heading, and a bullet that ends in a question mark, says `TBD` or starts `open:`. It
  finds what the document says it left open. What the document does not know it left open, the draft
  finds, and lists under `## Assumptions`.
- Not a directory, and over either limit, are the refusals above, exit 2.

---

## The worked example

[`tests/fixtures/brief/`](../../tests/fixtures/brief/) is a brief as a prototyping tool would export it: a
document with one line left open, two people, two facts with their sources, a look, and three surfaces
with sixteen states between them, each saying who decided it. The suite reads it, so it cannot drift from
the shape this page describes.

---

Next: [the runsheet for a new project](../guide/runsheet-generate.md), where the folder is handed over ·
[the chart and the mark](the-chart-and-the-mark.md), which is written after the storyboard the folder's
surfaces become
