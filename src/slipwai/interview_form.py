"""The interview as a page: the rows, the two things a static form cannot do, and the refusal card.

Split from `interview_page` at the seam its budget note names. That module is the interview's one list of
questions, each held in step with the terminal's, and the half that turns the answers back into the flags
`generate` takes — a pairing worth keeping in one file. None of that is true of *rendering* them: a row is
a label and a control, and which control depends on the kind of question rather than on which flag it
becomes.
"""
from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from urllib.parse import parse_qs, quote, urlencode

from . import goes_live, handover, who_opens
from .brief_session import SKETCHES
from .catalog import CATALOG
from .errors import GenerationError
from .folder_field import SCRIPT as CHOOSING
from .folder_field import folder_field
from .interview_page import (
    DECLINE,
    WAS,
    Question,
    asked,
    extensions_asked,
    given,
    init_asked,
    live_asked,
    opens_asked,
    repository_asked,
)
from .machine_card import WATCH, lacking_line
from .machine_policy import repository
from .page_shell import WORKS, document, esc
from .targets import first_target, managed, offered_backends

#: On the confirmation's form, so a change there is answered with the confirmation and not the long form.
CONFIRMING = "confirming"
#: What the confirmation asks that the long form is opened with too.
KEPT = ("target", goes_live.LIVE, who_opens.OPENS, "repository")


def field_html(question: Question) -> str:
    """One question, as a row of the form. The `id` is the name: the label has always said `for` and had
    nothing to point at, so clicking one focused nothing and the browser reported fifteen of them."""
    if question.kind == "checks":
        # Checkboxes and not a multiple-select: every row's name and what it is for has to be readable at
        # once, which is the whole reason a person can answer this on a page and not in `./init`'s menu.
        asking = '<div class="checks">' + "".join(
            f'<label class="check"><input type="checkbox" name="{esc(question.name)}" value="{esc(name)}"'
            f'{" checked" if name in question.default.split(",") else ""}>'
            f"<span>{esc(question.labels.get(name, name))}</span></label>" for name in question.choices
        ) + "</div>"
    elif question.kind == "radio":
        # Every row on the page, for the same reason: what a choice does is read before it is made. Asked again
        # on a change, since the lines around it repeat what was picked.
        def row(name: str) -> str:
            head, _, rest = question.labels.get(name, name).partition(" — ")
            return (f'<label class="check"><input type="radio" id="{esc(question.name)}-{esc(name)}" '
                    f'name="{esc(question.name)}" value="{esc(name)}"{" checked" if name == question.default else ""}'
                    f' data-asks><span><b>{esc(head)}</b>{f" — {esc(rest)}" if rest else ""}</span></label>')
        asking = (f'<div class="checks" role="radiogroup" aria-label="{esc(question.label)}">'
                  + "".join(row(name) for name in question.choices) + "</div>")
        no = "".join(f'<div class="no">{esc(name)} — {esc(line)}</div>' for name, line in question.unavailable.items())
        why = f'<div class="why">{esc(question.why)}</div>' if question.why else ""
        return f'<div class="q"><b>{esc(question.label)}</b>{asking}{why}{no}</div>'
    elif question.choices:
        options = "".join(
            f'<option value="{esc(name)}"{" selected" if name == question.default else ""}>'
            f"{esc(question.labels.get(name, name))}</option>" for name in question.choices)
        asking = f'<select id="{esc(question.name)}" name="{esc(question.name)}" data-asks>{options}</select>'
    elif question.kind == "path":
        asking = folder_field(question.name, question.default)
    elif question.kind == "file":
        asking = (f'<input id="{esc(question.name)}" name="{esc(question.name)}" type="file" '
                  f'accept=".md,.markdown,.txt,text/markdown,text/plain">')
    else:
        asking = (f'<input id="{esc(question.name)}" name="{esc(question.name)}" value="{esc(question.default)}"'
                  f'{"" if question.optional else " required"}>')
    why = f'<div class="why">{esc(question.why)}</div>' if question.why else ""
    no = "".join(f'<div class="no">{esc(name)} — {esc(line)}</div>'
                 for name, line in question.unavailable.items())
    return (f'<div class="q"><label for="{esc(question.name)}">{esc(question.label)}</label>'
            f"{asking}{why}{no}</div>")


def form(answers: Mapping[str, str], root: Path | None = None) -> str:
    """The whole interview, as one card. Re-rendered when an answer changes what comes after it."""
    rows = "".join(field_html(question) for question in asked(answers, root))
    rows += (f'<input type="hidden" name="{WAS}" '
             f'value="{esc(given(answers).get("quickstart") or DECLINE)}">')
    rows += field_html(init_asked(answers, root or Path(".")))
    # Beside `./init` and not among the generator's flags, because this is `./init`'s own question: the
    # board runs it as a child, and a child has no `/dev/tty` for the menu that would otherwise ask.
    if (offered := extensions_asked(answers)) is not None:
        rows += field_html(offered)
    rows += field_html(repository_asked(answers))
    return (f'<div class="card" id="interview"><h2>Start from a PRD</h2>'
            f'{lacking_line("/generate", answers, inline=True)}'
            f'<form class="ask-page">{rows}</form>'
            f'<div class="ask"><button class="go" id="generate">Generate</button></div>'
            f'<pre class="said" id="said" data-tail hidden></pre></div>')


#: The two things the page does that a static form cannot. An answer to a question that decides a later one
#: — the target decides which languages are offered, the backend decides which axes apply — is asked again
#: rather than patched, because deciding in the browser which questions follow would be the second reading
#: of the catalogue this slice exists to avoid.
SCRIPT = WORKS + CHOOSING + WATCH + """
// A file input's entry is a File, which JSON would render as `{}`: it is read here and sent as its text,
// with its name beside it, and only when it is about to be used — a re-ask of the questions is sent the
// name alone.
const answers = async (withFiles) => {
  const form = document.querySelector('form.ask-page');
  const held = Object.fromEntries(new FormData(form).entries());
  // A checkbox group sends one entry per checked box under one name, and `fromEntries` keeps the last of
  // them: three checked would arrive as one. Joined here, which is how the verb and `./init` take a list.
  for (const group of form.querySelectorAll('.checks')) {
    const name = group.querySelector('input').name;
    held[name] = [...group.querySelectorAll('input:checked')].map(one => one.value).join(',');
  }
  for (const [name, value] of Object.entries(held)) {
    if (!(value instanceof File)) continue;
    held[name] = withFiles && value.size ? await value.text() : '';
    if (value.size) held[name + '-name'] = value.name;
  }
  return held;
};

async function post(path, withFiles){
  return fetch(path, {method:'POST', headers:{'Content-Type':'application/json'},
                      body: JSON.stringify(await answers(withFiles))});
}
document.addEventListener('change', async event => {
  if (!event.target.matches('[data-asks]')) return;
  // The form is rendered again from the catalogue, and a chosen file does not survive that unless carried.
  const chosen = document.getElementById('prd');
  const files = chosen && chosen.files.length ? chosen.files : null;
  const answer = await post('/generate/ask', false);
  if (!answer.ok) return;
  const at = event.target.id;
  document.getElementById('interview').outerHTML = await answer.text();
  const same = at && document.getElementById(at);
  if (same) same.focus();  // a radio moved by the arrow keys goes on from where it was
  const again = document.getElementById('prd');
  if (again && files) again.files = files;
});
document.addEventListener('click', async event => {
  if (event.target.id !== 'generate') return;
  const said = document.getElementById('said');
  said.hidden = false;
  said.className = 'said';
  said.textContent = 'generating…';
  // The longest press on this board: a tree written, committed, and `./init` started in it. The button
  // says so itself rather than only the log below, which on a long form is off the bottom of the screen.
  const was = working(event.target, 'Generating…');
  let answer;
  try {
    answer = await post('/generate/run', true);
    said.textContent = await answer.text();
  } catch (fault) {
    said.textContent = 'the board could not be reached: ' + fault;
    said.className = 'said bad';
    return;
  } finally { was(); }
  said.scrollTop = said.scrollHeight;
  if (!answer.ok) { said.className = 'said bad'; return; }
  // Made. This window is the new project's window from here, and the voyage opens beside it rather than
  // over it: a run is watched for an afternoon and this window is where the next project is started from.
  // `look` and not this window's seat, so the two are genuinely two — a Look here typed in this one later
  // moves this one, and the run goes on being watched where it was opened.
  const receipt = await (await fetch('/init.json')).json();
  const where = '/voyage?look=' + encodeURIComponent(receipt.root);
  // A browser lets a page open a tab for a few seconds after the click that asked, and a generate takes
  // longer: the tab was refused without a word, and the run went on where nobody was looking. So the way
  // there is on the page as well, said as what it is, whether or not the tab opened.
  const opened = window.open(where, '_blank');
  const link = document.createElement('a');
  link.href = where; link.target = '_blank';
  link.style.cssText = 'display:inline-block;margin-top:10px;font-weight:500';
  link.textContent = opened ? 'The voyage is open in another tab: open it again'
                            : 'Open the voyage: the project is being finished there';
  said.after(link);
});
"""


def nothing(refused: GenerationError) -> str:
    """The card a board with no language to generate on shows: what is missing, and the tab that fixes it.

    The terminal answers this with `nothing_to_generate`, which prints an install line per language the
    chandlery offers — the right answer for somebody who can type one. Here the install is a tab away, so
    the page says that instead; the refusal itself is still shown, because it is the sentence that says why.

    Before this, the questions were asked of a catalogue with no backend in it and the refusal came out of
    the server as a closed connection — which is what a person met on the first machine they ever installed
    this on, where no language is installed yet by definition.
    """
    return ('<div class="card"><h2>There is no language to generate with yet</h2>'
            f'<p class="empty">{esc(refused)}</p>'
            '<dl><dt><a href="/packages">Install a language</a></dt>'
            "<dd>this page asks its questions the moment there is one</dd></dl></div>")


def from_query(query: str) -> dict[str, str]:
    """The two things the address may carry: the brief's folder, which the first page's hand-over fills, and
    `edit`, which asks for the whole form rather than the hand-over's few lines.

    Only those. The start page with no query is what it always was, and an answer typed into an address is
    still an answer a person reads on the page before pressing.
    """
    asked = parse_qs(query)
    folder = (asked.get("brief") or [""])[0].strip()
    held = {"brief": folder} if folder else {}
    if folder and (asked.get("edit") or [""])[0]:
        held["edit"] = "1"
    return held


def drafts(answers: Mapping[str, str], where: Path) -> bool:
    """Whether the draft follows `./init`: a document was given, or the brief carried one.

    The second is read off the project rather than off the answers, because sorting the folder is
    `generate`'s and the one fact that matters here is whether it wrote `docs/prd.md`. The first live run
    through the first page generated, ran `./init`, and stopped there: the answers had a brief and no PRD.
    """
    return bool(str(answers.get("prd") or "").strip()) or (where / "docs" / "prd.md").is_file()


def confirm(held: Mapping[str, str]) -> str:
    """The hand-over's page: what the brief settled and what the builder takes as read, in a few lines,
    one button to make it and one to change something. The answers ride in a hidden form, so the one
    script this page has posts them exactly as it posts the long form's."""
    lines = "".join(f"<li>{esc(line)}</li>" for line in handover.said(dict(held)))
    # The dev tooling is the one choice kept on this page, every row ticked: it is `./init`'s own question
    # and the brief cannot answer it, so it is asked here rather than elected silently or not at all.
    tooling = extensions_asked(held)
    # Where it runs, how it goes live and the repository: asked, with the likeliest answer picked. A project
    # that is deployed needs all three, and none was on this page.
    placed = where_asked(held)
    target = str(held.get("target") or "")
    asked_here = [*placed, *live_asked(held, target), *opens_asked(held, target), repository_asked(held)]
    shown = {"edit", CONFIRMING, handover.PICKED, *(one.name for one in asked_here)}
    shown |= {"extensions"} if tooling else set()
    hidden = "".join(f'<input type="hidden" name="{esc(key)}" value="{esc(value)}">'
                     for key, value in {**held, CONFIRMING: "1"}.items() if key not in shown or key == CONFIRMING)
    choice = goes_live.sentence(str(held.get(goes_live.LIVE) or ""), target)
    folder = str(held.get("brief") or "")
    again = urlencode({"brief": folder, "edit": "1", **{key: str(held[key]) for key in KEPT if held.get(key)}})
    return (f'<div class="card" id="interview"><h2>Make {esc(str(held.get("name") or "it"))}</h2>'
            f'<p>From the brief at <code>{esc(folder)}</code>. Everything below was settled there or is the '
            f'smallest start. Where it runs and how it goes live are yours to pick'
            f'{", and the dev tooling, which is all ticked" if tooling else ""}.</p>'
            f'<ul class="settled">{lines}</ul>'
            f'<form class="ask-page">{hidden}{"".join(field_html(one) for one in asked_here)}'
            f'<p class="settled-place" id="settled-place">{esc(choice)}</p>'
            f'{field_html(tooling) if tooling else ""}</form>'
            f'<div class="ask"><button class="go" id="generate">Make it</button>'
            f'<a class="quiet-link" href="/generate?{esc(again)}">Change something</a>'
            f'{reading_link(Path(folder))}</div>'
            f'<pre class="said" id="said" data-tail hidden></pre></div>')


def where_asked(held: Mapping[str, str]) -> list[Question]:
    """Where it runs, as rows: every place on offer that this machine can start on, and what the others need.
    One place is not a choice, and is not asked."""
    offered = [name for name in CATALOG["targets"] if offered_backends(CATALOG, name)]
    lacking = {name: handover.place_short_of(name) for name in offered if managed(CATALOG, name)}
    ready = [name for name in offered if not lacking.get(name) or name == held.get("target")]
    if len(ready) < 2:
        return []
    ready.sort(key=lambda name: (name != first_target(CATALOG, offered), not managed(CATALOG, name)))
    return [Question("target", "Where it runs", str(held.get("target") or ""), tuple(ready),
                     {name: goes_live.place_row(name) for name in ready}, kind="radio",
                     unavailable={goes_live.place(name): f"this machine needs {' and '.join(needs)}"
                                  for name, needs in lacking.items() if needs and name not in ready})]


def from_brief(folder: str, answers: Mapping[str, str]) -> dict[str, str]:
    """The answers a brief gives, with a person's own over them. A place they picked settles the rest again: what
    one place takes for a store or a sign-in another may not."""
    picked = str(answers.get("target") or "")
    held = {**handover.answers(Path(folder), picked), **{k: v for k, v in answers.items() if k != "brief"}}
    return {**held, handover.PICKED: "1"} if picked else held


def asked_again(answers: Mapping[str, str], root: Path | None = None) -> str:
    """The card again, for the answers given so far: the confirmation where that is what is on the page, else the
    form. Of the confirmation only what it asks is taken back; every other answer on it was settled for the place
    that was picked then."""
    if not answers.get(CONFIRMING):
        return form(answers, root)
    taken = {key: answers[key] for key in (*KEPT, "extensions", "init") if key in answers}
    held = from_brief(str(answers.get("brief") or ""), taken)
    usual = repository(held["name"])
    if not managed(CATALOG, held["target"]) and held.get("repository") == usual:
        held["repository"] = ""  # filled in for a place that deploys, and this one does not
    elif managed(CATALOG, held["target"]) and not held.get("repository"):
        held["repository"] = usual
    return confirm(held)


def reading_link(folder: Path) -> str:
    """A link to read the brief's document on the board, where the brief is a sketch's; nothing otherwise,
    since the board reads a sketch's folder and no other."""
    if folder.name != "brief" or folder.parent.parent != SKETCHES:
        return ""
    return f'<a class="quiet-link" href="/brief/read?sketch={quote(folder.parent.name)}">Read the brief</a>'


def page(answers: Mapping[str, str], title: str = "Start from a PRD", root: Path | None = None) -> str:
    """The interview as a page of its own. 14.4 makes it a tab of the board; the questions do not change.
    From a brief it is a confirmation first, and the questions only on *Change something*."""
    folder = str(answers.get("brief") or "").strip()
    if folder:
        held = from_brief(folder, answers)
        if not answers.get("edit"):
            return document(title, "from the brief", confirm(held), SCRIPT, now="/generate")
        answers = {k: v for k, v in held.items() if k != "edit"}
    try:
        body, sub = form(answers, root), f"{len(asked(answers))} questions, read from the catalogue"
    except GenerationError as refused:
        return document(title, "nothing to generate yet", nothing(refused), now="/generate")
    return document(title, sub, body, SCRIPT, now="/generate")
