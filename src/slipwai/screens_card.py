"""The Screens tab's card: what the design review photographed, beside the mock-up it was drawn from.

Out of `voyage_page.py`, which was at its budget, so a view of one feature's screens could be drawn from the
same card without the page growing: the card takes the screenshots and the mock-ups it is given, and the
caller decides whose they are.
"""
from __future__ import annotations

from .page_shell import esc

TITLES = {"todo": "To do", "queued": "Queued", "working": "Working", "waiting": "Waiting on you", "done": "Done"}


def shot_html(shot: dict[str, str]) -> str:
    """One photograph, linked at its own size. The address is the file, so opening it is the picture."""
    label = shot["title"] or shot["name"]
    return (f'<a class="shot" href="{esc(shot["href"])}" target="_blank" rel="noopener">'
            f'<img src="{esc(shot["href"])}" alt="{esc(label)}" loading="lazy">'
            f"<b>{esc(label)}</b></a>")


def intended_html(mocks: list[dict[str, str]]) -> str:
    """The mock-ups of one feature, the storyboard where there is one — it is how the rest are reached."""
    boards = [row for row in mocks if row["name"] == "storyboard.html"]
    tiles = "".join(
        f'<a class="mock" href="{esc(row["href"])}" target="_blank" rel="noopener">'
        f'<iframe src="{esc(row["href"])}" loading="lazy" tabindex="-1" title="{esc(row["title"])}"></iframe>'
        f"<b>{esc(row['title'])}</b></a>"
        for row in (boards or mocks))
    return f"<div><h3>Intended</h3><div class=\"mocks\">{tiles}</div></div>"


def built_group(shots: list[dict[str, str]]) -> str:
    """One slice's photographs, under its name and the standing the columns already use."""
    one = shots[0]
    name = f'{one["slice"]} · {one["title"]}' if one["title"] else one["slice"]
    images = "".join(shot_html(shot) for shot in shots)
    return (f'<div class="slice {esc(one["state"])}"><b>{esc(name)}</b>'
            f'<span class="fw">{esc(TITLES[one["state"]])}</span><div class="shots">{images}</div></div>')


def screens_card(shots: list[dict[str, str]], mocks: list[dict[str, str]], app: str) -> str:
    """What has been rendered, beside the mock-up it was drawn from.

    Nothing where the design review has not photographed a screen yet: an empty band would be a promise
    that pictures are coming. The running app is a link, where the project records one, and not a frame —
    the picture is the record, and the link is how a person opens the thing itself.
    """
    if not shots:
        return ""
    features: list[str] = []
    for shot in shots:
        if shot["feature"] not in features:
            features.append(shot["feature"])
    blocks = ""
    for feature in features:
        mine = [shot for shot in shots if shot["feature"] == feature]
        groups: list[list[dict[str, str]]] = []
        for shot in mine:
            if groups and groups[-1][0]["slice"] == shot["slice"]:
                groups[-1].append(shot)
            else:
                groups.append([shot])
        built = f"<div><h3>Built</h3>{''.join(built_group(group) for group in groups)}</div>"
        intended = [row for row in mocks if row["feature"] == feature]
        blocks += f'<div class="compare">{intended_html(intended)}{built}</div>' if intended else built
    link = (f'<a class="quiet" href="{esc(app)}" target="_blank" rel="noopener">Open the running app</a>'
            if app else "")
    return f'<div class="card" id="built"><h2>Built screens · {len(shots)}</h2>{link}{blocks}</div>'
