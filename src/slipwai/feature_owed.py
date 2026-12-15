"""What a built feature still owes, laid out to be read and talked about.

A built feature's pill said *Built · 130 owed*, and the only place the 130 could be seen was the dialog that
closes the feature, which asks for an outcome on each. One project's owner asked where they go. Nowhere: they
wait for that dialog. Before deciding anything about them a person wants to read them, by kind, and to ask
what one means.

So a feature that owes anything has an **Owed** tab: each kind under a heading in plain words, how many, the
items themselves a press away, and *Talk about this* on each kind and each item, which opens the console on
it (`console_page`). The console reads the project and answers; it changes nothing, and nothing here settles
anything. Settling is still *Close feature*, which the tab points to.
"""
from __future__ import annotations

import json

from .feature_fold import Feature, Owed
from .page_shell import esc

#: Each kind a feature can owe, as a person reads it: its heading, and what it means in a sentence.
KINDS = {
    "held": ("Waiting on an answer", "A slice of this feature stopped on a question or a hand-back. Work waits on it."),
    "demo": ("Waiting for you to accept", "A capability is built and demoed, and this project asks for your verdict."),
    "blocker": ("Built on a stand-in, or not reachable yet",
                "A capability works in tests but stands on something temporary: a placeholder, a screen nobody "
                "can reach yet, or an example story with nothing in it."),
    "gates": ("Finished and never demoed", "A capability is whole and was never walked through its demo."),
    "careen": ("Set aside to fix later", "Something a review found that was not worth holding a merge for. It "
                                         "was written down to be fixed in a later tidy-up slice."),
    "decisions": ("Decisions to look over", "Taken for you with low or medium confidence, and not read yet."),
}
#: How many of a kind's items go with a talk about the kind: enough to see the shape of them.
SAMPLE = 25

STYLE = """
#owed{display:grid;gap:12px}#owed h2{margin:0}
#owed .kind{border:1px solid var(--rule);border-radius:10px;padding:10px 12px;display:grid;gap:6px}
#owed .kind header{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline;justify-content:space-between}
#owed .kind h3{margin:0;font-size:.98rem}#owed .kind h3 span{color:var(--ink-3);font-weight:400}
#owed .kind p{margin:0;color:var(--ink-2);font-size:.88rem;max-width:70ch}
#owed .kind summary{cursor:pointer;color:var(--ink-3);font-size:.82rem}
#owed .kind ol{margin:8px 0 0;padding-left:1.4rem;display:grid;gap:8px;font-size:.88rem}
#owed .kind li{overflow-wrap:anywhere}
#owed .kind li button{margin-left:8px;font:inherit;font-size:.78rem;padding:1px 8px;border-radius:999px;cursor:pointer;
  border:1px solid var(--rule);background:var(--paper);color:var(--ink-3)}
"""


def talk(face: str, title: str, asked: str, primary: bool = False) -> str:
    """*Talk about this*: the console opened on these words. It carries no stream, so there is no answer to
    send from under the talk: what is owed is settled by closing the feature, not by a message."""
    about = {"title": title[:110], "asked": asked[:1500], "fairway": "", "slice": "", "of": "", "question": ""}
    return (f'<button type="button" class="{"go" if primary else "install"}" '
            f"data-w-talk='{esc(json.dumps(about))}'>{esc(face)}</button>")


def kind_html(feature: Feature, kind: str, items: list[Owed]) -> str:
    title, means = KINDS.get(kind, (kind.title(), ""))
    listed = "".join(f"<li>{esc(one.what)}"
                     + talk("Talk about this", one.what, f"In {feature.name}, this is owed ({title.lower()}): "
                                                         f"{one.what} What does it mean and what would settle it?")
                     + "</li>" for one in items)
    sample = " | ".join(one.what[:200] for one in items[:SAMPLE])
    asked = (f"{feature.name} owes {len(items)} thing(s) of this kind: {title.lower()}. {means} Here are "
             f"{min(len(items), SAMPLE)} of them: {sample}. Sort them for me: which matter to someone using the "
             f"product, which are safe to write off, and which should be fixed before the feature is closed?")
    return (f'<section class="kind"><header><h3>{esc(title)} <span>· {len(items)}</span></h3>'
            f'{talk("Talk about these", f"{title} in {feature.name}", asked)}</header><p>{esc(means)}</p>'
            f"<details><summary>Show all {len(items)}</summary><ol>{listed}</ol></details></section>")


def card(feature: Feature) -> str:
    """The Owed tab's card, or nothing for a feature that owes nothing."""
    if not feature.owed:
        return ""
    by_kind: dict[str, list[Owed]] = {}
    for one in feature.owed:
        by_kind.setdefault(one.kind, []).append(one)
    order = [kind for kind in KINDS if kind in by_kind] + [kind for kind in by_kind if kind not in KINDS]
    body = "".join(kind_html(feature, kind, by_kind[kind]) for kind in order)
    return (f'<div class="card" id="owed"><h2>What {esc(feature.name)} still owes · {len(feature.owed)}</h2>'
            f'<p class="empty">None of this stops anything. It stays here until the feature is closed, where each '
            f"is written off, carried over or fixed first: Close feature, above. Read them and talk them through "
            f"first.</p>{body}</div>")
