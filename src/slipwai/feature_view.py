"""The Voyage window on a project with several features: what the feature in view, or All features, adds.

`voyage_live` draws the window and its one poll; this decides what a scope puts around them — the rail, the
feature's head with any banner about a parked stream that works it, its Spec tab, and on All features the
Overview, a swimlane per feature, a Hardening swimlane per careen fairway and the Project-wide one — and which
decisions, screenshots and mock-ups a scope shows. On a project with one feature it adds nothing.
"""
from __future__ import annotations

from typing import Any

from .board_read import Read
from .carried_over import dialog_html as carried_dialog
from .carried_over import tile_html
from .chart_rows import charted
from .decision_log import decisions
from .feature_close import SCRIPT as CLOSE_SCRIPT
from .feature_close import STYLE as CLOSE_STYLE
from .feature_close import actions_html, carried, dialog_html
from .feature_closed import receipts_due
from .feature_fold import careen_rows
from .feature_overview import STYLE as OVERVIEW_STYLE
from .feature_overview import by_feature, in_open, left_out, open_names, overview_card
from .feature_owed import STYLE as OWED_STYLE
from .feature_owed import card as owed_card
from .feature_rail import STYLE as RAIL_STYLE
from .feature_rail import rail_html, waiting_of
from .feature_scope import ALL, Scoped, banner_html, chosen, head_html, multi, of_feature, scope_of, spec_card
from .feature_swimlanes import SCRIPT as LANES_SCRIPT
from .feature_swimlanes import STYLE as LANES_STYLE
from .feature_swimlanes import hardening, project_wide, swimlanes
from .intake_card import next_features
from .project.intake import ideas
from .voyage import CAREENS, screens
from .voyage_page import band


def scoped_view(board: Any, kept: Read, query: str, rows: list[dict[str, str]],
                listed: dict[str, Any]) -> Scoped | None:
    """The feature this window is showing, or all of them, with the rail beside it; None where the project
    has one feature and no idea waiting, which is today's page exactly."""
    features = kept.features
    if not multi(features):
        return None
    scope = scope_of(query, features)
    one = chosen(features, scope)
    waits = waiting_of(features, listed.get("slices") or [])
    rail = rail_html(features, scope, waits, int(listed.get("count") or 0))
    style, script = RAIL_STYLE + OVERVIEW_STYLE + LANES_STYLE + CLOSE_STYLE + OWED_STYLE, LANES_SCRIPT + CLOSE_SCRIPT
    inbox = list(kept.fleet.get("inbox") or [])
    if one is None:
        held = set(listed.get("slices") or [])
        lanes = swimlanes(features, rows, held, waits)
        lanes.update(hardening(careen_rows(board.root), CAREENS.get(str(board.root), {})))
        if (wide := project_wide(inbox)):
            lanes["work-project"] = wide
        counted: dict[str, int] = {}
        for shot in screens(board.root, rows):
            counted[shot["feature"]] = counted.get(shot["feature"], 0) + 1
        handed = carried(board.root, kept.fleet)
        overview = overview_card(features, decisions(board.root), waits, int(listed.get("count") or 0),
                                 sum(1 for row in rows if row.get("state") == "working"), counted, tile_html(handed))

        def everything(found: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
            shown = [("overview", "Overview", band("overview", overview))]
            for key, face, body in found:
                shown.append((key, face, left_out(features, "Screens") + body if key == "screens" and body else body))
            return ingest(board.root, features, shown)
        return Scoped(ALL, rail, "", everything, "".join(band(name, html) for name, html in lanes.items()),
                      {"overview": overview, **lanes}, style, script, carried_dialog(handed))
    spec = spec_card(one.name, board.named_seat()) if (board.root / "specs" / one.name / "spec.md").is_file() else ""

    def tabs(found: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
        shown: list[tuple[str, str, str]] = []
        if one.idea:
            # An idea has no slices, screens or model of its own yet: its window is its strip above, and the
            # idea itself with what moves it, which the tab of every idea draws for this one alone.
            mine = [each for each in ideas(board.root) if each.slug == one.idea]
            follow = ('<p><button type="button" class="go" data-agent-session>Follow the session working on it'
                      "</button></p>" if board.fitting else "")
            return [("idea", "This idea", follow + next_features(board.root, mine, []))]
        for key, face, body in found:
            shown.append((key, face.replace("Screens", "Screens &amp; storyboards", 1) if key == "screens" else face,
                          body))
            if key == "model":
                shown.append(("spec", "Spec", spec))
            if key == "read" and one.owed:
                shown.append(("owed", f'Owed<span class="count quiet">{len(one.owed)}</span>', owed_card(one)))
        return ingest(board.root, features, shown)
    done = {row["slice"] for row in rows if row.get("state") == "done"}
    fairway_of = {piece: row.fairway for piece, row in charted(board.root).items()}
    due = receipts_due(one, decisions(board.root), inbox)
    return Scoped(scope, rail, head_html(one, actions_html(one)) + banner_html(one, inbox, fairway_of, done), tabs,
                  style=style, script=script, outside=dialog_html(one, due))


def kept_for(scoped: Scoped | None, kept: Read) -> dict[str, Any]:
    """Which decisions the window shows, and how: the feature in view's; on All features the open features',
    under a heading each; every one, as it always was, on a project with one feature."""
    if scoped is None:
        return {}
    if scoped.scope == ALL:
        return {"keep": in_open(kept.features), "draw": by_feature(kept.features)}
    return {"keep": lambda one: one.feature == scoped.scope}


def shown_of(scoped: Scoped | None, kept: Read, found: list[dict[str, str]]) -> list[dict[str, str]]:
    """Screenshots or mock-ups in view: the feature's own, or on All features the open features'."""
    if scoped is None:
        return found
    if scoped.scope == ALL:
        going = open_names(kept.features) | {""}
        known = {one.name for one in kept.features}
        return [one for one in found if one.get("feature") in going or one.get("feature") not in known]
    return of_feature(found, scoped.scope)


def scoped_count(listed: dict[str, Any], rows: list[dict[str, str]], scoped: Scoped | None) -> int:
    """The Work tab's count: the one list's, or on a window about one feature, its slices among it."""
    if scoped is None or scoped.scope == ALL:
        return int(listed.get("count") or 0)
    mine = {row["slice"] for row in rows}
    return sum(1 for one in listed.get("slices") or [] if one in mine)


def ingest(root: Any, features: list, found: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    """The Next features tab as *Ingest a feature*: a new feature, or more work for one of these."""
    kinds = [(one.name, one.state) for one in features if not one.idea]
    return [(key, "Ingest a feature", next_features(root, ideas(root), kinds)) if key == "next" else (key, face, body)
            for key, face, body in found]
