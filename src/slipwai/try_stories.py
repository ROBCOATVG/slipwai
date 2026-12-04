"""Try it by capability: what a person can try, as the stories inside each thing the product can do.

The card listed one link per record every slice's story made. On manda that was ninety-one links in one
list, their labels the slices' own acceptance scripts, under two headings that both read "quickstart" — a
merge is the slices' unit, and nobody judges a product by slice. A capability is what a person judges, and
the stories in it are a number they can look at.

**The rows are the project's.** Its `try_it.py` writes `capabilities` into the state it already writes: each
capability, whether it is built, walked and accepted, and its stories. This draws them, and where an older
state has none the card draws its links by slice as it did.

**One feature's changes are the same rows, filtered.** A further feature adds capabilities of its own and
adds stories to ones an earlier feature built. Choosing it shows only its stories: the first kind marked
new, the second changed. Nothing is fetched to do it; the choice is kept while the card repaints.
"""
from __future__ import annotations

import re
from collections.abc import Callable

from .page_shell import esc

#: How much of what refused a story is said on its row, and of one line of what holds a capability back.
SAID = 160
HOLD = 400

STYLE = """
#try-stories .views{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
#try-stories .view{font:inherit;font-size:.84rem;padding:6px 12px;border-radius:999px;cursor:pointer;
  border:1px solid var(--rule);background:transparent;color:var(--ink-2)}
#try-stories .view.on{border-color:var(--teal);color:var(--teal);background:var(--teal-soft)}
#try-stories .feat{font-size:.8rem;font-weight:500;color:var(--ink-3);margin:16px 0 6px}
#try-stories details.cap{border:1px solid var(--rule);border-radius:8px;margin:6px 0;padding:0 12px}
#try-stories details.cap>summary{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;padding:9px 0;
  cursor:pointer;font-size:.9rem}
#try-stories details.cap>summary b{font-weight:600}
#try-stories .diff:empty{display:none}
#try-stories ul.stories{list-style:none;margin:0;padding:0 0 8px}
#try-stories ul.stories li{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;padding:7px 0;
  border-top:1px solid var(--rule-2);font-size:.86rem}
#try-stories ul.stories .what{flex:1 1 280px}
#try-stories ul.stories details{flex-basis:100%;color:var(--ink-2)}
#try-stories .sid{font-family:var(--mono);font-size:.74rem;padding:1px 6px;border-radius:4px;
  background:var(--rule-2);color:var(--ink-2)}
"""

SCRIPT = """
// Try it's stories: one feature's changes are the same list with the other features' rows hidden, and the
// choice outlives the card's repaint.
(function(){
  // The window is showing one feature where its address names it, so the card opens on that feature's
  // stories; a person who chose another view keeps it.
  let view = null;
  const apply = () => {
    const box = document.getElementById('try-stories');
    if (!box) return;
    if (view === null) {
      const named = new URLSearchParams(location.search).get('feature') || '';
      view = [...box.querySelectorAll('[data-try-view]')].some(one => one.dataset.tryView === named) ? named : '';
    }
    box.querySelectorAll('[data-try-view]').forEach(one => one.classList.toggle('on', one.dataset.tryView === view));
    box.querySelectorAll('.feat, #try-cap-bare').forEach(one => { one.hidden = !!view; });
    box.querySelectorAll('details.cap[data-features]').forEach(cap => {
      const mine = !view || cap.dataset.features.split(' ').includes(view);
      cap.hidden = !mine;
      if (view && mine) cap.open = true;
      cap.querySelectorAll('ul.stories > li[data-feature]').forEach(
        one => { one.hidden = !!view && one.dataset.feature !== view; });
      const mark = cap.querySelector('.diff');
      if (mark) mark.textContent = view && cap.dataset.feature !== view ? 'added to' : '';
    });
  };
  document.addEventListener('click', event => {
    const at = event.target.closest && event.target.closest('[data-try-view]');
    if (!at) return;
    view = at.dataset.tryView;
    apply();
  });
  document.addEventListener('try-painted', apply);
  apply();
})();
"""


def named(text: str) -> str:
    """A capability's name as a folder may spell it, as the project's `try_it.py` reads the films' folders."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def feature_title(feature: str) -> str:
    """`004-real-io-template-model` as a person would say it."""
    words = re.sub(r"^\d+-", "", feature).replace("-", " ").strip()
    return words[:1].upper() + words[1:] if words else feature


def spoken(capability: str) -> str:
    """A capability's name as it is read: a chart that keys them `catch-me-up` still means *Catch me up*."""
    if " " in capability or "-" not in capability:
        return capability
    words = capability.replace("-", " ")
    return words[:1].upper() + words[1:]


def titled(story: dict) -> str:
    """A story's title without what a developer needed to know to see it: `(needs <a build flag>=on)` is
    a note about a build, the card turns every flag on, and it was half of some titles."""
    title = re.sub(r"\s*\((?:needs|requires)\b[^)]*\)?", "", str(story.get("title", ""))).strip(" ;,:…")
    return title or str(story.get("path", "")) or "its story"


def told_once(stories: list[dict]) -> list[dict]:
    """The stories with those that read the same and open the same place as one row, naming every slice:
    two slices that built one screen are one thing to try."""
    found: dict[tuple[str, str, str, str], dict] = {}
    for story in stories:
        key = (titled(story), str(story.get("path", "")), str(story.get("as", "")), str(story.get("failed", "")))
        if key in found:
            found[key]["slices"].append(str(story.get("slice", "")))
        else:
            found[key] = {**story, "slices": [str(story.get("slice", ""))]}
    return list(found.values())


def refused(stories: list[dict]) -> int:
    """How many slices' stories did not load: a filmed slice has a row per chapter and failed once."""
    return len({str(one.get("slice", "")) for one in stories if one.get("failed")})


def counted(number: int, one: str, many: str = "") -> str:
    return f"{number} {one if number == 1 else many or one + 's'}"


#: What a capability's record can say holds it back, by how the line starts or ends, and how each is counted.
HELD = (("built on a stand-in", "stand-in", "stand-ins"),
        ("the walk cannot reach", "screen not reached", "screens not reached"),
        ("try-it.json is empty", "slice with no story", "slices with no story"))


def held_by(row: dict) -> str:
    """What is holding a capability back, counted by kind: manda's card said *built on a stand-in* on all
    fifteen of its held capabilities, and fourteen of their forty lines were stand-ins."""
    lines = [str(one) for one in row.get("blockers") or []]
    parts = []
    for mark, one, many in HELD:
        number = sum(1 for line in lines if mark in line)
        if number:
            parts.append(counted(number, one, many))
    other = len(lines) - sum(1 for line in lines if any(mark in line for mark, _, _ in HELD))
    if other:
        parts.append(counted(other, "other thing holding it", "other things holding it"))
    return ", ".join(parts) or "held back from done"


def standing(row: dict) -> tuple[str, str]:
    """How far a capability has come, as the chip says it and the chip's kind."""
    if row.get("blocked"):
        return held_by(row), "failed"
    if row.get("accepted"):
        return "walked and accepted", "ready"
    if row.get("gated"):
        return "walked", "ready"
    if row.get("whole"):
        return "built, not walked yet", "starting"
    return f"{row.get('merged', 0)} of {row.get('of', 0)} slices merged", "stopped"


def feature_of(story: dict) -> str:
    return str(story.get("slice", "")).rpartition("/")[0]


def views_html(rows: list[dict]) -> str:
    """The choice between everything and one feature's changes, where there is more than one feature."""
    features = sorted({feature_of(story) for row in rows for story in row.get("stories") or []} - {""})
    if len(features) < 2:
        return ""
    buttons = '<button type="button" class="view on" data-try-view="">All capabilities</button>'
    for feature in features:
        mine = [(row, story) for row in rows for story in told_once(row.get("stories") or [])
                if feature_of(story) == feature]
        new = sum(1 for row, _ in mine if row.get("feature") == feature)
        parts = ([counted(new, "story", "stories")] if new else []) + (
            [f"{len(mine) - new} added to earlier capabilities"] if len(mine) - new else [])
        buttons += (f'<button type="button" class="view" data-try-view="{esc(feature)}">'
                    f'{esc(feature_title(feature))} · {esc(", ".join(parts))}</button>')
    return f'<div class="views">{buttons}</div>'


def story_html(story: dict, people: dict[str, dict], link: Callable[[str, str, str], str]) -> str:
    who, path, slice_id = str(story.get("as", "")), str(story.get("path", "")), str(story.get("slice", ""))
    title = esc(titled(story))
    failed = str(story.get("failed", ""))
    what = (f'<a href="{link(path, slice_id, who)}" target="try-it-app">{title}</a>' if path and not failed
            else title)
    person = people.get(who)
    notes = ([f'as {esc(person.get("name") or who)}'] if person else []) + (
        ['<span title="The step that leads here is not built yet, so this was put in place for you">set up'
         "</span>"] if story.get("given") else [])
    detail = (f'<details><summary class="empty">the whole example</summary>{esc(story["detail"])}</details>'
              if story.get("detail") else "")
    refused = f'<span class="warn">did not load: {esc(failed[:SAID])}</span>' if failed else ""
    sids = "".join(f'<span class="sid">{esc(one.rpartition("/")[2])}</span>'
                   for one in story.get("slices") or [slice_id])
    return (f'<li data-feature="{esc(feature_of(story))}">{sids}<span class="what">{what}</span>'
            + "".join(f'<span class="empty">{note}</span>' for note in notes) + refused + detail + "</li>")


def capability_html(number: int, row: dict, people: dict[str, dict], link: Callable[[str, str, str], str],
                    say: Callable[[dict], str], films: dict[tuple[str, str], str]) -> str:
    stories = told_once(row.get("stories") or [])
    said, kind = standing(row)
    failed = refused(stories)
    film = films.get((str(row.get("feature", "")), named(str(row.get("capability", "")))))
    head = (f'<b>{esc(spoken(str(row.get("capability", ""))))}</b><span class="pill {kind}">{esc(said)}</span>'
            f'<span class="pill starting diff"></span>'
            f'<span class="empty">{counted(len(stories), "story", "stories") if stories else "nothing to try yet"}'
            f'</span>' + (f'<span class="warn">{failed} did not load</span>' if failed else "")
            + (f'<a href="{esc(film)}" target="_blank" rel="noopener">Film</a>' if film else
               '<span class="warn">no film</span>' if (row.get("gated") or row.get("accepted"))
               and any(one.get("path") for one in stories) else "")
            + say({"capability": str(row.get("capability", "")), "feature": str(row.get("feature", ""))}))
    listed = "".join(story_html(one, people, link) for one in stories)
    holding = "".join(f"<li>{esc(str(one)[:HOLD])}</li>" for one in row.get("blockers") or [])
    if holding:
        listed += (f'<li><details><summary class="warn">What is holding it back</summary><ul>{holding}</ul>'
                   f"</details></li>")
    return (f'<details class="cap" id="try-cap-{number}" data-feature="{esc(row.get("feature", ""))}" '
            f'data-features="{esc(" ".join(row.get("features") or []))}"{" open" if failed else ""}>'
            f'<summary>{head}</summary><ul class="stories">{listed}</ul></details>')


def stories_html(state: dict, link: Callable[[str, str, str], str], say: Callable[[dict], str],
                 films: dict[tuple[str, str], str] | None = None) -> str:
    """Every capability with something built, under its feature, each with its stories.

    `link` makes the address into the app for a story's path, slice and person; `say` makes the button that
    opens the feedback box on a capability; `films` is each filmed capability's address, by feature and
    `named` capability. Each is the card's, so this module draws rows and reads nothing.
    """
    rows = sorted((row for row in state.get("capabilities") or [] if isinstance(row, dict)),
                  key=lambda row: str(row.get("feature", "")))
    people = {str(one.get("username", "")): one for one in state.get("people") or []}
    stories = [story for row in rows for story in told_once(row.get("stories") or [])]
    failed = refused(stories)
    body = views_html(rows)
    body += (f'<p class="empty">{counted(sum(1 for row in rows if row.get("stories")), "capability", "capabilities")}'
             f' · '
             f'{counted(len(stories), "story", "stories")} to try'
             + (f' · <span class="warn">{failed} did not load</span>' if failed else "")
             + ". Sign in once, in the app's tab: every story opens in that same tab.</p>")
    feature = None
    for number, row in enumerate(rows):
        if not row.get("stories"):
            continue
        if row.get("feature") != feature:
            feature = row.get("feature")
            body += f'<p class="feat">{esc(feature_title(str(feature or "")))}</p>'
        body += capability_html(number, row, people, link, say, films or {})
    bare = [row for row in rows if not row.get("stories")]
    if bare:
        listed = "".join(f'<li><span class="what">{esc(spoken(str(row.get("capability", ""))))}</span>'
                         f'<span class="empty">{esc(standing(row)[0])}</span></li>' for row in bare)
        body += (f'<details class="cap" id="try-cap-bare"><summary><b>Built, with no story to try</b>'
                 f'<span class="empty">{counted(len(bare), "capability", "capabilities")}</span></summary>'
                 f'<ul class="stories">{listed}</ul></details>')
    return f'<div id="try-stories">{body}</div>'
