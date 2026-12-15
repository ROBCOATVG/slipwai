"""The check before a person is asked: whether what a slice handed back is already done on trunk.

One project's *Waiting on you* held six rows marked *probably done*: the slice had merged, no rule could tell
whether its need was met, and each row waited for a person to look it up and press. Most were done. The
answer was in the files, and nobody read them before asking.

So each such row is read first, once, by a session that can read and search and nothing else — the console's
confinement (`BoardAgent(reads_only=True)`). It is handed the need and the slice it came from, and answers
with a verdict and its evidence:

- **proven**: trunk has it, with the file that shows so. The need is ticked, by `checker` and with the
  evidence on the line, and the row leaves the list. It is kept under *Cleared by the check*, where *Put it
  back* tells the stream a person says it is not done. A project turns the ticking off with
  `ask_clear_proven: false` in `harbour.json`; the row then stays, saying what was found.
- **not-done**: what is missing, said on the row.
- **unproven**: what was checked and what could not be — a thing only a person at a device can see. The row
  asks the question the session wrote, in plain words.

One file a row under `.slipwai/run/asks/`, so a row is checked once and not at every poll; *Check again*
forgets the file. One check at a time, in a thread of its own: it is not the board's one child, so it never
keeps a stage waiting. `ask_check: false` turns it off, and a board with no agent to launch checks nothing;
either way the row is drawn from the stream's own words, as before.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .logs import deck_path, entry, run_dir

#: The verdicts a check may give, and the only ones: anything else is `unproven`.
VERDICTS = ("proven", "not-done", "unproven")
#: How long one check may take. It is a handful of file reads.
LIMIT = 240
#: Where each row's check is kept, under the run folder.
PLACE = "asks"
#: Set to `off`, no check is ever started: what the test suite runs under.
OFF = "SLIPWAI_ASK_CHECK"
#: The two settings a project keeps in `harbour.json`, both on unless it says otherwise, and what each is on
#: the board: whether a row is read against trunk before a person is asked, and whether what that proves
#: is cleared without a press.
SETTINGS = {"ask_check": "Check trunk before asking me", "ask_clear_proven": "Clear what the check proves"}
RUNNING: set[str] = set()
GUARD = threading.Lock()

PROMPT = """You are checking, for the board of this project, whether something a slice handed back is already
done. You can read and search files and nothing else. The files in this folder are the project's trunk.

A slice hands back what it could not do itself. This one came from {slices}, which has since merged:

{needs}

The slice's own words when it handed it back:

{what}

Read the code, the specs under `specs/` and the logs under `.slipwai/run/logs/` and decide:

- "proven": trunk already has what each need asks for, and you can name the file that shows it.
- "not-done": trunk does not have it. Say what is missing.
- "unproven": the files cannot settle it, for example because it is something a person must see on a device.

Then write one question a person who does not know this codebase can answer by looking at the product. No
slice ids, decision numbers, file paths or internal terms in the question. Under 25 words.

Answer with one JSON object and nothing after it:
{{"verdict": "proven" | "not-done" | "unproven", "question": "...", "found": ["what you checked and found, \
one short plain sentence each, naming the file"], "unproven": ["what you could not check, and why"]}}
"""


def key_of(group: dict[str, Any]) -> str:
    """One row's name on disk: the park it came from and what it asks, so a changed need is checked again."""
    parks = sorted(f"{park.get('fairway')}@{park.get('t')}" for park in group.get("parks") or [])
    needs = [str(need.get("what") or "") for need in group.get("needs") or []]
    return hashlib.sha256(json.dumps([parks, needs]).encode()).hexdigest()[:16]


def read_all(root: Path) -> dict[str, dict[str, Any]]:
    """Every check this project has kept, by row."""
    found: dict[str, dict[str, Any]] = {}
    place = run_dir(root) / PLACE
    for path in sorted(place.glob("*.json")) if place.is_dir() else []:
        try:
            said = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(said, dict) and said.get("verdict") in VERDICTS:
            found[path.stem] = said
    return found


def parse(text: str) -> dict[str, Any]:
    """The verdict in what the session said: its last JSON object, held to the shape. A verdict of `proven`
    that names no evidence is `unproven` — the one answer here that changes something is the one held hardest."""
    said: dict[str, Any] = {}
    for found in reversed(re.findall(r"\{.*\}", text, re.DOTALL)):
        try:
            said = json.loads(found)
        except ValueError:
            continue
        if isinstance(said, dict):
            break
        said = {}
    lines = lambda name: [str(one).strip()[:300] for one in said.get(name) or [] if str(one).strip()][:6]  # noqa: E731
    verdict = said.get("verdict") if said.get("verdict") in VERDICTS else "unproven"
    found_, unproven = lines("found"), lines("unproven")
    if verdict == "proven" and not found_:
        verdict, unproven = "unproven", [*unproven, "The check named nothing that shows it is done."]
    if not said:
        unproven = ["The check ended without an answer."]
    return {"verdict": verdict, "question": str(said.get("question") or "").strip()[:240], "found": found_,
            "unproven": unproven}


def prompt_for(group: dict[str, Any]) -> str:
    needs = "\n".join(f"- {need.get('what')}" + (f" ({need['plain']})" if need.get("plain") else "")
                      for need in group.get("needs") or [] if need.get("met") != "yes")
    return PROMPT.format(slices=", ".join(group.get("slices") or []) or "a slice", needs=needs or "- (none listed)",
                         what=str(group.get("what") or "")[:3000])


def ask_agent(root: Path, asked: str) -> str:
    """What a read-only session answers to `asked`; nothing where this board has no agent it can launch."""
    from .board_agent import BoardAgent  # noqa: PLC0415 — a session is started only where a check runs
    from .board_settings import chosen, read  # noqa: PLC0415
    from .harness import acp_environment  # noqa: PLC0415
    from .shell_environment import login_environment, with_tools  # noqa: PLC0415

    env = with_tools(login_environment(os.environ))
    launch = chosen(read(), root, env.get("PATH"))
    if launch is None or not launch.able:
        return ""
    words: list[str] = []

    def take(role: str, kind: str, text: str, more: dict | None) -> None:
        if kind == "text" and role == "checker":
            words.append(text)

    agent = BoardAgent(launch, root, "checker", take, reads_only=True, kept=run_dir(root) / PLACE / "session",
                       env={**env, **acp_environment(launch.key)})
    try:
        agent.forget()  # each check is its own session: nothing one row said bears on the next
        agent.turn(asked, LIMIT)
    finally:
        agent.close()
    return "\n".join(words)


def tick(root: Path, group: dict[str, Any], found: list[str]) -> int:
    """Every unmet need of the row ticked, by the check and with its evidence on the line; how many."""
    from .deck import feature_of  # noqa: PLC0415

    ticked = 0
    for park in group.get("parks") or []:
        fairway, parked = str(park.get("fairway") or ""), str(park.get("t") or "")
        if not fairway or not parked:
            continue
        path = deck_path(root, feature_of(root, fairway), fairway)
        with path.open("a", encoding="utf-8") as handle:
            for index, need in enumerate(group.get("needs") or []):
                if need.get("met") != "yes":
                    handle.write(entry("need-done", fairway=fairway, parked=parked, need=int(need.get("index", index)),
                                       by="checker", found=found).line())
                    ticked += 1
    return ticked


def check(root: Path, group: dict[str, Any], clear: bool = True,
          run: Callable[[Path, str], str] = ask_agent) -> dict[str, Any] | None:
    """One row checked and its file written; `None` where no session could be run, and nothing is written, so
    the row is tried again once there is an agent."""
    answered = run(root, prompt_for(group))
    if not answered:
        return None
    said = parse(answered)
    newest = max(group.get("parks") or [{}], key=lambda park: str(park.get("t", "")))
    said.update(t=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), slices=list(group.get("slices") or []),
                fairway=str(newest.get("fairway") or ""), slice=str(newest.get("aim") or newest.get("slice") or ""),
                title=str((group.get("needs") or [{}])[0].get("plain") or (group.get("needs") or [{}])[0].get("what")
                          or group.get("what") or "")[:200])
    if said["verdict"] == "proven" and clear:
        said["cleared"] = tick(root, group, said["found"])
    place = run_dir(root) / PLACE
    place.mkdir(parents=True, exist_ok=True)
    (place / f"{key_of(group)}.json").write_text(json.dumps(said, indent=1), encoding="utf-8")
    return said


def due(fleet: dict[str, Any], known: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """The rows a check would read and has not: probably done, and not paused."""
    return [group for group in fleet.get("groups") or []
            if group.get("probably") and group.get("paused") != "yes" and key_of(group) not in known]


def attach(root: Path, fleet: dict[str, Any], config: dict[str, Any] | None = None,
           run: Callable[[Path, str], str] = ask_agent) -> None:
    """Hang every kept check on the fleet's read, for the rows to be drawn from, and start the next one that
    is due. Returns at once: a check runs in a thread of its own, one at a time a project."""
    config = config or {}
    known = read_all(root)
    fleet["checks"] = known
    fleet["check_settings"] = {name: config.get(name) is not False for name in SETTINGS}
    waiting = due(fleet, known)
    # The suite sets the variable (`tests/checkout_packages.py`): a test must never start a session that costs.
    if config.get("ask_check") is False or not waiting or os.environ.get(OFF) == "off":
        return
    name = str(root.resolve())
    with GUARD:
        if name in RUNNING:
            return
        RUNNING.add(name)

    def work() -> None:
        try:
            check(root, waiting[0], config.get("ask_clear_proven") is not False, run)
        except Exception:  # noqa: BLE001, S110 — a check that fails leaves the row as the stream wrote it
            pass
        finally:
            with GUARD:
                RUNNING.discard(name)

    threading.Thread(target=work, daemon=True).start()


def cleared(checks: dict[str, dict[str, Any]], now: datetime | None = None) -> list[tuple[str, dict[str, Any]]]:
    """What the check cleared in the last day and nobody has put back, newest first."""
    at = (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")
    day = at[:10]
    found = [(key, one) for key, one in checks.items()
             if one.get("cleared") and not one.get("back") and str(one.get("t", ""))[:10] == day]
    return sorted(found, key=lambda pair: str(pair[1].get("t")), reverse=True)


def set_setting(root: Path, name: str, on: bool) -> str:
    """Turn one of the two settings on or off in the project's `harbour.json`, leaving every other line as it
    was; `ValueError` for any other name, so the route writes nothing else there."""
    if name not in SETTINGS:
        raise ValueError(f"{name!r} is not a setting of the check: {', '.join(SETTINGS)}")
    path = root / "harbour.json"
    held = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(held, dict):
        raise ValueError("harbour.json is not a settings file this can write to")
    held[name] = on
    path.write_text(json.dumps(held, indent=2) + "\n", encoding="utf-8")
    return f"{SETTINGS[name]}: {'on' if on else 'off'}"


def route_post(board: Any, where: str, held: dict) -> bool:
    """`/ask/check` — forget a row's check so it is read again; `/ask/back` — a person says a row the check
    cleared is not done: its stream is told, and the row leaves *Cleared by the check*; and `/ask/setting`,
    one of the check's two settings turned on or off."""
    if where not in ("/ask/check", "/ask/back", "/ask/setting"):
        return False
    text = "text/plain; charset=utf-8"
    if where == "/ask/setting":
        try:
            board.send(200, set_setting(board.root, str(held.get("name") or ""), held.get("on") is True), text)
        except (ValueError, OSError) as refused:
            board.send(400, str(refused) or type(refused).__name__, text)
        return True
    key = str(held.get("key") or "")
    path = run_dir(board.root) / PLACE / f"{key}.json"
    try:
        if not re.fullmatch(r"[0-9a-f]{16}", key) or not path.is_file():
            raise ValueError("that row has no check on this board")
        if where == "/ask/check":
            path.unlink()
            said = "it will be checked again"
        else:
            from .talk_said import tell  # noqa: PLC0415

            kept = json.loads(path.read_text(encoding="utf-8"))
            tell(board.root, str(kept.get("fairway") or ""),
                 f"A person says this is not done after all, though a check of trunk cleared it: {kept.get('title')}",
                 str(kept.get("slice") or ""))
            kept["back"] = True
            path.write_text(json.dumps(kept, indent=1), encoding="utf-8")
            said = f"told {kept.get('fairway')}"
        board.send(200, said, text)
    except (ValueError, OSError) as refused:
        board.send(400, str(refused) or type(refused).__name__, text)
    return True
