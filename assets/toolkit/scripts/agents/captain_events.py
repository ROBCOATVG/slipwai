#!/usr/bin/env python3
"""The program under the captain's agent: an event out, orders in, each checked again, done or refused.

Where a stream's captain is an agent (`harbour.json` `captain.agent`, and a session the program can hold over
the Agent Client Protocol), every choice the captain program used to make by a fixed rule
(`captain_rules.py`) goes through `Helm.decide`: an event file is written with the facts the choice needs and
the orders the program will accept for it (`may`), the agent is woken with it, and what it orders through
`orders.py` is read here while it works. **Nothing the script checked is believed**: each order is held again
to its signature, its shape, its event, `may`, and the rule that owns the thing it touches — clearance and the
free slots for a start, a person's hold for a resume — and is done or refused, the result written beside it
(`captain_orders.py`). An event is closed by its orders or, where the agent is silent past its bound, gives
nothing allowed, or cannot be run, by the fixed rule for that one decision, and the closing record says which
and why. The next event tries the agent again.

**Bounded, whoever waits.** One captain answers one event at a time, and an ask from a slice's turn under way
is put ahead of every other. Nobody waits past the bound for the captain to be free, and a captain whose
session is not ready within the bound has that event closed by the rule. The captain program's own loop
waits on none of it: what it asks is asked in a thread of its own (`later`), and the loop carries on. Past
`captain.per_hour` events in an hour, counted by this process, the stream runs on its rules alone until the
hour has passed, and says so.

The agent can reach the project only as its session's policy lets it — reading, and running this project's
own `orders.py` (`captain_agent.permit`). That is why it is only ever a held session: a captain run as a
process with a shell of its own could not be confined, so there is none.

Standalone and dependency-free: this runs inside a generated project, which has no slipwai to import.
"""
# budget: 530 — the one place an order is read, checked again, done or refused, and told what became of it,
# with the bound, the queue of asks and the fallback to the rule that keep the program from waiting on its agent
from __future__ import annotations

import json
import os
import secrets
import sys
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

sys.path.insert(0, str(Path(__file__).resolve().parent))

import captain_orders  # noqa: E402
import orders as order_door  # noqa: E402
import talk  # noqa: E402

Order = dict[str, Any]
Check = Callable[[Order, list[Order]], str]
#: The orders that are a decision, by the event they answer, handed back to the program to carry out.
DECIDING = {"choose-next": ("start",), "gate-failed": ("retry", "park"), "stuck": ("park",),
            "question": ("allow", "refuse"), "permission": ("allow", "refuse")}
#: The events whose choice has to be made one way or the other: with no deciding order the rule makes it.
#: Any other is the captain's where it did anything at all — a nudge to a stuck slice is its answer.
NEEDS = ("choose-next", "gate-failed", "question", "permission")
#: What a slice's turn under way asks: put to the captain ahead of everything else, since the turn waits on it.
ASKS = ("question", "permission")
#: The orders the program accepts at once and carries out after: a start waits for the loop to start it, and a
#: stuck slice's park for its turn to end. Their result says `accepted` until `Helm.carried` says what became of it.
LATER = (("start", "choose-next"), ("park", "stuck"))
#: How often the orders folder is read while the agent works.
LOOK = 0.1
#: Events a stream's captain is woken for in an hour, where `harbour.json` does not say.
PER_HOUR = 30
HOUR = 3600.0


class Turn(Protocol):
    """One wake-up of the agent: whether it is done, when it started and was ready, and how to end it."""

    kind: str

    def finished(self) -> bool: ...

    def started(self) -> float: ...

    def ready(self) -> float | None: ...

    def end(self) -> None: ...


class Runner(Protocol):
    def wake(self, event: Path, state: Path, held: dict[str, Any], env: dict[str, str]) -> Turn | str: ...

    def bound(self, turn: Turn | None) -> float: ...

    def holds_session(self) -> bool: ...

    def reset(self) -> None: ...


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def mtime(path: Path) -> float:
    """When a plain file was last written, or 0 for anything else — a link that leads nowhere among them."""
    try:
        return path.lstat().st_mtime if talk.regular(path) else 0.0
    except OSError:
        return 0.0


def write_json(path: Path, body: dict[str, Any]) -> None:
    """Written aside and renamed into place, so a reader never meets half of it; where either step fails, the
    file aside is removed before the fault goes on, so nothing is left behind by a write that did not land."""
    path.parent.mkdir(parents=True, exist_ok=True)
    aside = path.with_name(f".{path.name}.{secrets.token_hex(2)}.part")
    try:
        aside.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        os.replace(aside, path)
    except BaseException:
        aside.unlink(missing_ok=True)
        raise


class Helm:
    def __init__(self, run: Path, fairway: str, runner: Runner, stream: captain_orders.Stream,
                 say: Callable[[str], None] = print, settings: dict[str, Any] | None = None,
                 failed: Callable[[BaseException, str], None] | None = None) -> None:
        self.run, self.fairway, self.runner, self.stream, self.say = Path(run), fairway, runner, stream, say
        #: What is called where the agent's machinery raised, from whichever thread: the captain program's one
        #: path for letting its agent go (`captain.agent_failed`), or — with no program around it — `fail`.
        self.failed = failed or (lambda fault, during: self.fail(f"the captain agent failed while {during} "
                                                                 f"({type(fault).__name__}: {fault})"))
        #: Why this captain was let go, or `''` while it is the captain: once set, nothing is put to it again.
        self.down = ""
        #: The events put and not yet closed, each closed once, by whichever of the decision and `fail` is first.
        self.live: set[str] = set()
        self.settings = settings or {}
        self.events = self.run / "events" / fairway
        self.orders = self.run / "orders" / fairway
        self.home = talk.place(self.run, fairway, talk.CAPTAIN)
        #: The key orders are signed with, made in this process's memory and handed to the captain's agent in
        #: its environment, never to a slice's session. Who else can read it: any process of the same user, on
        #: a platform that shows another process's environment (`/proc/<pid>/environ` on Linux, `ps eww` on
        #: macOS). A 0600 file, or a descriptor the agent inherits, is readable by the same user just the same,
        #: so neither is better; what is, is a key that is good for little: one per held session, and a key an
        #: order carries in its words is replaced at once, with the session.
        self.key = secrets.token_bytes(32)
        self.acts = captain_orders.Acts(self.run, fairway, stream)
        self.cond = threading.Condition()
        self.busy = False
        self.queue: list[tuple[int, int]] = []
        self.tickets = 0
        self.said_ceiling = False
        self.asked: list[threading.Thread] = []
        #: When each event this hour was put, kept by this process: what the agent's own hands can reach
        #: — its session's reads, and `orders.py` — cannot reset it. Seeded from the closing records this
        #: process and the ones before it wrote, so a restart does not hand the captain a fresh hour.
        since = time.time() - HOUR
        self.woken: list[float] = sorted(stamp for stamp in (mtime(path) for path in self.events.glob("*.closed.json"))
                                         if stamp >= since) if self.events.is_dir() else []
        #: Order files this process will not look at again: refused, and — where its result could not be
        #: written beside it — remembered here instead.
        self.refused: set[Path] = set()

    def environment(self) -> dict[str, str]:
        """What the captain's agent is started under, beside its harness's own: a new key unless the session
        that was handed the last one is still open."""
        if not self.runner.holds_session():
            self.key = secrets.token_bytes(32)
        # The command it gives orders with is in its prompt alone, quoted as one: a second spelling of it here was
        # unquoted, and refused in a project whose path has a space. `_PY` is the script's path, for the suite's
        # stand-in, and advertised to nobody.
        return {order_door.KEY: self.key.hex(), order_door.FAIRWAY: self.fairway,
                order_door.EVENTS: str(self.events), order_door.ORDERS: str(self.orders), "SLIPWAI_STAGE": "captain",
                "SLIPWAI_CAPTAIN_ORDERS_PY": str(Path(__file__).resolve().parent / "orders.py")}

    # -- whose turn ---------------------------------------------------------------------------------------------

    def acquire(self, priority: int, until: float) -> bool:
        """The captain, for this decision, once every earlier ask and decision of higher priority is done — or
        False at `until`, when the caller decides by the rule rather than wait on a captain any longer."""
        with self.cond:
            self.tickets += 1
            ticket = (priority, self.tickets)
            self.queue.append(ticket)
            try:
                while self.busy or min(self.queue) != ticket:
                    left = until - time.monotonic()
                    if left <= 0 or self.down:
                        return False
                    self.cond.wait(left)
                self.busy = True
                return True
            finally:
                self.queue.remove(ticket)
                self.cond.notify_all()

    def release(self) -> None:
        with self.cond:
            self.busy = False
            self.cond.notify_all()

    # -- one decision ------------------------------------------------------------------------------------------

    def decide(self, kind: str, slice_id: str, facts: dict[str, Any], may: list[str], default: list[Order],
               check: Check | None = None) -> tuple[list[Order], str]:
        """Put one choice to the agent and return (the orders that decide it, `captain` or `rule`)."""
        if self.down:
            return default, "rule"  # let go: nothing is put to it again
        limit = int(self.settings.get("per_hour") or PER_HOUR)
        self.woken = [one for one in self.woken if one >= time.time() - HOUR]
        if len(self.woken) >= limit:
            if not self.said_ceiling:
                self.said_ceiling = True
                self.say(f"captain: {self.fairway} has woken its captain {self.settings.get('per_hour') or PER_HOUR} "
                         f"times this hour, the ceiling; it runs on its rules alone until the hour has passed")
            return default, "rule"
        self.said_ceiling = False
        self.woken.append(time.time())
        if not self.acquire(0 if kind in ASKS else 1, time.monotonic() + self.runner.bound(None)):
            return default, self.ruled(kind, slice_id, "the captain was answering another event for the whole "
                                                       "of its bound")
        try:
            return self.decided(kind, slice_id, facts, may, default, check)
        finally:
            self.release()

    def ruled(self, kind: str, slice_id: str, why: str) -> str:
        self.say(f"captain: {kind}{' on ' + slice_id if slice_id else ''} decided by the rule — {why}")
        return "rule"

    def decided(self, kind: str, slice_id: str, facts: dict[str, Any], may: list[str], default: list[Order],
                check: Check | None) -> tuple[list[Order], str]:
        held = self.open(kind, slice_id, facts, may, default)
        began = time.monotonic()
        try:
            return self.answered(kind, slice_id, held, began, may, default, check)
        except BaseException as fault:
            # Whatever ends a decision part way — the machinery failing, the program stopped — the event it opened
            # is closed by the rule, with why: an event left open is one no rule ever closed.
            self.close(held["id"], {"v": 1, "id": held["id"], "t": now(), "by": "rule",
                                    "why": f"the decision ended part way ({type(fault).__name__})", "orders": [],
                                    "cost": {"seconds": round(time.monotonic() - began, 3), "ready_seconds": None,
                                             "ended": "failed", "via": "none", "tokens": None}})
            raise

    def answered(self, kind: str, slice_id: str, held: dict[str, Any], began: float, may: list[str],
                 default: list[Order], check: Check | None) -> tuple[list[Order], str]:
        done: list[Order] = []
        taken = captain_orders.Taken()
        turn = self.runner.wake(self.events / f"{held['id']}.json", self.events / "state.json", held,
                                self.environment())
        how, ready = "unavailable", None
        if isinstance(turn, str):
            why = f"the captain agent cannot be run: {turn}"
        else:
            how, why = self.watch(turn, held, check, done, taken)
            ready = waited(turn.ready(), began)
        self.take(held, check, done, taken)
        refused = getattr(self.runner, "refusals", str)()
        if refused:
            self.stream.noted(refused)  # one line for the whole event, however many it was refused
        if taken.rekey:
            self.key = secrets.token_bytes(32)
            self.runner.reset()
        deciding = [one for one in done if one["verb"] in DECIDING.get(kind, ())]
        acted = [one for one in done if one["verb"] != "none"]
        by = "captain" if (deciding if kind in NEEDS else acted) else "rule"
        if by == "rule" and how == "finished":
            declined = next((one for one in done if one["verb"] == "none"), None)
            why = (f"the captain declined: {declined.get('why')}" if declined else
                   "the captain gave no order this event takes" if not done else
                   "the captain acted and gave no decision")
        elif by == "captain":
            why = "; ".join(f"{one['verb']} {one.get('slice') or one.get('ask') or ''}".strip() for one in done)
        closed = {"v": 1, "id": held["id"], "t": now(), "by": by, "why": why, "orders": taken.seen,
                  "cost": {"seconds": round(time.monotonic() - began, 3), "ready_seconds": ready,
                           "ended": how, "via": getattr(turn, "kind", "none"), "tokens": None}}
        self.close(held["id"], closed)
        self.sweep()
        if by == "rule":
            self.ruled(kind, slice_id, why)
            return default, by
        # An event no order decides (`DECIDING`) hands back what the captain did, for the caller to read: a
        # message is answered only by an order that addresses it.
        return (deciding if kind in DECIDING else acted), by

    def later(self, kind: str, slice_id: str, facts: dict[str, Any], may: list[str], default: list[Order],
              then: Callable[[list[Order], str], None], check: Check | None = None) -> threading.Thread:
        """`decide` in a thread of its own, `then` called with what it came to: what the captain program's loop
        asks, so that the loop never waits on its captain — it carries on, and the order or the rule is carried
        out when it arrives or the bound has passed."""
        def run() -> None:
            # `then` is always called: a decision that raised is the rule's, so whatever waits on it — a choice
            # the loop holds open — is always answered.
            try:
                chosen, by = self.decide(kind, slice_id, facts, may, default, check)
            except Exception as fault:  # noqa: BLE001 — the agent's machinery failed: let go as on the main thread
                self.failed(fault, f"deciding {kind}")
                chosen, by = default, "rule"
            try:
                then(chosen, by)
            except Exception as fault:  # noqa: BLE001 — what is done with an answer never ends the program
                self.say(f"captain: carrying out {kind} failed ({type(fault).__name__}: {fault})")
        asked = threading.Thread(target=run, name=f"captain-{kind}", daemon=True)
        self.asked = [one for one in self.asked if one.is_alive()] + [asked]
        asked.start()
        return asked

    def drain(self) -> None:
        """Let what was asked in the background close, each by its bound, before the captain program leaves:
        an event left open would be one no rule ever closed."""
        for asked in [one for one in self.asked if one is not threading.current_thread()]:
            asked.join(timeout=2 * self.runner.bound(None) + 5)

    def close(self, ident: str, record: dict[str, Any]) -> None:
        """Write an event's closing record, once: by whichever of its decision and `fail` comes first."""
        with self.cond:
            if ident not in self.live:
                return
            self.live.discard(ident)
        write_json(self.events / f"{ident}.closed.json", record)

    def fail(self, why: str) -> None:
        """Let this captain go: nothing is put to it again; every event still open is closed by the rule now, its
        record saying why; what was asked in the background is answered — by the rule, at once — before this
        returns; its session is ended; and no file of its own is left half written."""
        with self.cond:
            self.down = why
            self.cond.notify_all()
            opened = sorted(self.live)
        for ident in opened:
            try:
                self.close(ident, {"v": 1, "id": ident, "t": now(), "by": "rule", "why": why, "orders": [],
                                   "cost": {"seconds": None, "ready_seconds": None, "ended": "failed", "via": "none",
                                            "tokens": None}})
            except OSError:
                pass  # the folder may be the very thing that failed
        self.drain()
        try:
            getattr(self.runner, "close", lambda: None)()
        finally:
            for part in list(self.events.glob(".*.part")) if self.events.is_dir() else []:
                part.unlink(missing_ok=True)

    def watch(self, turn: Turn, held: dict[str, Any], check: Check | None, done: list[Order],
              taken: captain_orders.Taken) -> tuple[str, str]:
        """Read orders while the agent works, until it ends its turn or its bound runs out. (how, why)."""
        bound = self.runner.bound(turn)
        while True:
            self.take(held, check, done, taken)
            if turn.finished():
                return "finished", ""
            if self.down:
                turn.end()
                return "failed", self.down
            ready = turn.ready()
            if ready is None and time.monotonic() - turn.started() > bound:
                turn.end()
                return "bound", f"the captain's session was not ready within its bound of {bound:.0f}s"
            if ready is not None and time.monotonic() - ready > bound:
                turn.end()
                return "bound", f"the captain agent said nothing it could act on within its bound of {bound:.0f}s"
            time.sleep(LOOK)

    def open(self, kind: str, slice_id: str, facts: dict[str, Any], may: list[str],
             default: list[Order]) -> dict[str, Any]:
        t = now()
        held = {"v": 1, "id": f"{t.replace('-', '').replace(':', '')}-{secrets.token_hex(3)}", "t": t, "kind": kind,
                "fairway": self.fairway, "slice": slice_id or None, "facts": facts, "may": list(may),
                "default": default}
        try:
            state = self.stream.state()
        except Exception as fault:  # noqa: BLE001 — a fold that fails must not cost the decision
            state = {"unreadable": str(fault)}
        write_json(self.events / "state.json", {"v": 1, "t": t, "fairway": self.fairway, **state})
        with self.cond:
            self.live.add(held["id"])
        try:
            write_json(self.events / f"{held['id']}.json", held)
        except BaseException:
            with self.cond:
                self.live.discard(held["id"])  # never put: there is nothing to close
            raise
        return held

    # -- the orders --------------------------------------------------------------------------------------------

    def waiting(self) -> list[Path]:
        present = sorted(self.orders.glob("*.json")) if self.orders.is_dir() else []
        self.refused.intersection_update(present)  # remembered while it is on disk, and no longer
        return [path for path in present if not path.name.endswith(".result.json") and path not in self.refused
                and not path.with_name(f"{path.stem}.result.json").exists()]

    def answer(self, path: Path, state: str, why: str, **more: str) -> None:
        """The result beside the order — or, where none can be written there (a name too long, a folder gone
        read-only), the order remembered so it is not looked at again."""
        self.refused.add(path)
        try:
            write_json(path.with_name(f"{path.stem}.result.json"),
                       {"v": 1, "t": now(), "state": state, "why": why, **more})
        except OSError:
            return

    def carried(self, order: Order, done: bool, why: str = "") -> None:
        """What became of an order the program accepted and carries out later (`LATER`): `carried out`, or
        `not carried out` with why — a start the stream could no longer make, a park whose slice had ended. Its
        `state` stays `done`, which says it was accepted, so a reader of the first form is not misled."""
        ident = str(order.get("id") or "")
        path = self.orders / f"{ident}.result.json"
        held = talk.read_json(path) if ident else None
        if not isinstance(held, dict) or held.get("carried") != "accepted":
            return
        try:
            write_json(path, {**held, "carried": "carried out" if done else "not carried out",
                              **({} if done else {"carried_why": why})})
        except OSError:
            return

    def take(self, held: dict[str, Any], check: Check | None, done: list[Order], taken: captain_orders.Taken) -> None:
        """Read every order not yet read, and do each that passes as it comes — none, once this captain is let go."""
        if self.down:
            return
        for path in self.waiting():
            order = talk.read_json(path)
            if order is None:
                self.answer(path, "refused", "it is not an order this reads")
                continue
            taken.seen.append(path.stem)
            try:
                why = captain_orders.refusal(self, order, path, held, check, done, taken)
            except Exception as fault:  # noqa: BLE001 — a file in a folder is never what stops the captain
                why = f"it could not be read as an order ({type(fault).__name__})"
            if why:
                self.answer(path, "refused", why)
            else:
                self.carry(path, order, held, done)

    def carry(self, path: Path, order: Order, held: dict[str, Any], done: list[Order]) -> None:
        try:
            said = self.acts.act(order, held)
        except Exception as fault:  # noqa: BLE001 — refused with why, never the captain program's end
            self.answer(path, "refused", str(fault) or type(fault).__name__)
            return
        done.append(order)
        later = (order["verb"], held["kind"]) in LATER
        self.answer(path, "done", said, carried="accepted" if later else "carried out")

    def sweep(self) -> None:
        """Every order still unanswered once its event is closed: refused, saying so."""
        for path in self.waiting():
            self.answer(path, "refused", "its event was closed before it was read: the decision was made")

    # -- what a slice's session asks mid-turn ----------------------------------------------------------------

    def ruling(self, ask: dict[str, Any], default: Order) -> dict[str, Any]:
        """`drive.ruling`'s place, for this stream's slices. A permission outside the berth is the captain's to
        allow within the rules. A question is declined, as it always was — a question a person must decide is
        a `question` line in the deck log, which reaches the skipper under `/cruise` and a person otherwise —
        unless the project turns the captain's answering on (`captain.answers: true`). Then every answer it
        gives, and every refusal with words in it, is written as a `decision` in the deck log, `decided_by` the
        captain, for a person to review. The program cannot tell a product question from an operational one by
        its words, and under `/cruise` the ceiling on unreviewed decisions forces nothing, which is why it is
        off unless a project says otherwise."""
        what = str(ask.get("what") or "")
        if what == "question" and self.settings.get("answers") is not True:
            return answer_of(what, default, "rule")
        facts = {"ask": str(ask.get("id", "")), "text": str(ask.get("text") or ""),
                 "options": list(ask.get("options") or []), "tool": ask.get("tool") or None}
        may = ["allow", "refuse", "none"] + (["say"] if what == "question" else [])

        def check(order: Order, done: list[Order]) -> str:
            if str(order.get("ask")) != facts["ask"]:
                return f"{order.get('ask')} is not the ask this event is about ({facts['ask']})"
            if any(one["verb"] in ("allow", "refuse") for one in done):
                return "this ask is answered already"
            why = unreadable(ask) if order["verb"] == "allow" and what == "permission" else ""
            if why:
                return f"not the captain's to allow: {why}"
            return ""

        slice_id = str(ask.get("slice") or "")
        chosen, by = self.decide(what, slice_id, facts, may, [default], check)
        order = chosen[0] if chosen else default
        if what == "question" and by == "captain" and order.get("verb") in ("allow", "refuse") and order.get("why"):
            ident = self.stream.decided(slice_id, facts["text"], str(order.get("why") or ""))
            order = {**order, "why": f"{order.get('why')} (the captain's answer, recorded as decision {ident} for a "
                                     f"person to review)"}
        return answer_of(what, order, by)


def waited(ready: float | None, began: float) -> float | None:
    """Seconds from the decision's start to the session's being ready, or `None` where it never was. A turn says
    when it was ready by the monotonic clock, an instant that means nothing on its own (the machine's uptime),
    so the cost is that instant less the one the decision began at."""
    return None if ready is None else round(max(0.0, ready - began), 3)


#: The project this program runs: a slice's berth is a worktree beside it, never inside it.
PROJECT = order_door.project_root(Path(__file__).resolve())


def readable(ask: dict[str, Any], project: Path = PROJECT) -> bool:
    """Whether a permission is a read a captain may allow outside a berth (`unreadable`)."""
    return not unreadable(ask, project)


def unreadable(ask: dict[str, Any], project: Path = PROJECT) -> str:
    """Why a permission is not a read a captain may allow, or `''`: a `read` of one plain file of the project
    (`captain_orders.unreadable`), measured against the project, not the berth the slice asked from — a read
    inside its berth is allowed by its own policy and never asked — with a relative path the berth's."""
    tool = ask.get("tool") if isinstance(ask.get("tool"), dict) else {}
    if str(tool.get("kind") or "") != "read":
        return "only a read is the captain's to allow outside a berth: no write, command, search or fetch"
    places = [str(one) for one in tool.get("locations") or []]
    if len(places) != 1:
        return "a read of one file is the most a captain allows"
    return captain_orders.unreadable(places[0], project, Path(str(ask.get("root") or project)))


def answer_of(what: str, order: Order, by: str) -> dict[str, Any]:
    """The answer `drive` hands the agent, from an order: `allow` for a permission, `accept` with the words for
    a question; anything else refuses or declines, with why."""
    allow = order.get("verb") == "allow"
    if what == "permission":
        return {"allow": allow, "why": str(order.get("why") or ""), "by": by}
    if allow:
        return {"action": "accept", "content": {"answer": str(order.get("why") or "")},
                "why": str(order.get("why") or ""), "by": by}
    return {"action": "decline", "why": str(order.get("why") or ""), "by": by}
