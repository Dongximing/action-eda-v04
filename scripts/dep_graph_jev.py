#!/usr/bin/env python3
"""The dependency graph with a decision model (OneJev / Jev) doing the reading: no ALFWorld reply formats, no
hand-written preconditions and no name comparison. Arm react_dep_jev in run_online.py.

The graph and its reasoning are DepGraph's (scripts/dep_graph.py): evidence levels, the walk back from a failure,
ruling a belief out, not running what relies on it. What the decision model answers, each a small local question
(System One: yes/no "noul" or a choice), never a judgement of the whole history:
  the task (once)        which kind of place the object must end up in; what must be done to it first
  each record            did the command have an effect; which listed place did the agent arrive at; whose contents
                         does the feedback show; what happened to what the agent carries (state_ledger.py's questions,
                         95% right offline); did it open/close a place or heat/cool/clean an object
  (preconditions)        not asked: OneJev does not know them (it called "hands empty" a need of "clean X with Y").
                         They are learned from training games (scripts/learn_preconditions.py, valid_seen), with the
                         states read by the same questions: data/learned/preconditions.json
  object identity        a comparison, not a yes/no: "which of these kinds of objects seen so far is the one the task
                         asks for?" X is backed only if its kind is the answer (a better-matching object, once seen,
                         takes the support away)
What stays structural (from the action guide's command forms, not game rules): a transform "V X with T" and a
placement into the task's place rely on X being the task's object; a transform also relies on T's kind being able
to V. Compared with DepGraph this graph also retracts: a belief ruled out at a failure where other assumptions were
unsupported too is restored when one of those is ruled out later (the failure may have been that one's fault), and
an object assumption is blamed before a tool assumption (a tool can only be tested with the right object).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import state_ledger as L  # noqa: E402
from analyze_loops import parse_task  # noqa: E402
from dep_graph import ENT, DepGraph, kind, norm  # noqa: E402

FAILED_Q = "The command had no effect: the feedback says that nothing happened or refuses the command."
DOOR_Q = "What does the feedback say about whether the place the agent is at is open or closed?"
CHANGE_Q = "Besides moving the agent or what it carries, what did this command change?"
GOAL_Q = "According to the task, in or on which kind of place must the object end up?"
VERB_Q = "According to the task, what must be done to the object before it is put there?"
MATCH_Q = "Which of these kinds of objects is the kind the task asks for?"
TABLE_PATH = Path(__file__).resolve().parents[1] / "data/learned/preconditions.json"
TABLE = json.loads(TABLE_PATH.read_text())["needs"] if TABLE_PATH.exists() else {}   # scripts/learn_preconditions.py


def form(command: str, places: list) -> tuple:
    """A command's form and its entities: ("clean O1 with P1", ["handtowel 1", "sinkbasin 1"]); P = a place listed
    at the start, O = any other entity."""
    c, args, n = norm(command), [], {"P": 0, "O": 0}

    def slot(m):
        e = m.group(1)
        k = "P" if e in places else "O"
        n[k] += 1
        args.append(e)
        return f"{k}{n[k]}"
    return re.sub(rf"\b({ENT})\b", slot, c), args


def _yes(ans) -> bool:
    try:
        return L._yes(ans)
    except (ValueError, TypeError, AttributeError):
        return False


def _choice(ans, labels):
    try:
        return L._choice(ans, labels)
    except (ValueError, TypeError, AttributeError):
        return None


class JevGraph(DepGraph):
    def __init__(self, task: str, opening: str, ask, guide: str, hops=None, off=frozenset({"done"})):
        """ask(state, questions, operation) -> the System One response {"answers": {...}}. guide: the environment's
        public action list. off: as DepGraph (the transform-before-goal rule is off by default: it did not help)."""
        super().__init__(task, opening, hops=hops, off=off)
        self.ask, self.guide, self.opening = ask, guide, opening
        self.places = list(dict.fromkeys(re.findall(rf"\b({ENT})\b", opening.lower())))
        self.retract, self.object_first = True, True
        self.contexts: dict = {}
        self._needs: dict = {}
        self._match: dict = {}
        self.light = False                       # no task-type specific completion rule
        self._read_task()

    # ---------------------------------------------------------------- the task, read once
    def _read_task(self):
        kinds = list(dict.fromkeys(kind(p) for p in self.places))
        crit_goal = {k: k for k in kinds} | {"none": "the task does not ask to put the object in or on a place"}
        crit_verb = {"heat": "heat it", "cool": "cool it", "clean": "clean it",
                     "none": "nothing besides finding, moving or looking at it"}
        r = self.ask({"task": self.task, "opening": self.opening},
                     {"goal": {"type": "choice", "instructions": GOAL_Q, "criteria": crit_goal},
                      "verb": {"type": "choice", "instructions": VERB_Q, "criteria": crit_verb}}, "task")
        a = (r or {}).get("answers", {})
        g, v = _choice(a.get("goal"), list(crit_goal)), _choice(a.get("verb"), list(crit_verb))
        self.goal = None if g in (None, "none") else g
        self.verb = None if v in (None, "none") else v
        self.obj = "object"

    def text(self, key) -> str:
        if key[0] == "bind":
            return f"{key[1]} is the object the task asks for"
        return super().text(key)

    # ---------------------------------------------------------------- reading one record
    def read(self, step: int, action: str, obs: str) -> dict:
        rec = {"action": action, "observation": obs or ""}
        ents = list(dict.fromkeys(re.findall(rf"\b({ENT})\b", (action + " " + (obs or "")).lower())))
        objs = [e for e in ents if e not in self.places]
        change = {f"opened {p}": f"it opened {p}" for p in ents if p in self.places}
        change |= {f"closed {p}": f"it closed {p}" for p in ents if p in self.places}
        for x in dict.fromkeys(objs + ([self.held] if self.held else [])):
            change |= {f"{v} {x}": f"it {p} {x}" for v, p in (("heat", "heated"), ("cool", "cooled"), ("clean", "cleaned"))}
        change["none"] = "nothing else"
        door = {"closed": "it says that place is closed", "open": "it says that place is open", "not said": "it says neither"}
        qs = L.questions(rec, self.places) | {
            "failed": {"type": "noul", "instructions": FAILED_Q},
            "door": {"type": "choice", "instructions": DOOR_Q, "criteria": door},
            "change": {"type": "choice", "instructions": CHANGE_Q, "criteria": change}}
        r = self.ask({"guide": self.guide, "record": rec, "agent was at": self.loc or "the starting position",
                      "agent was carrying": self.held or "nothing"}, qs, "read")
        a = (r or {}).get("answers", {})
        led = L.read(r or {}, rec, self.places)
        ev = {"failed": _yes(a.get("failed")), "arrived": led["arrived"], "arrived_closed": None, "opened": None,
              "opened_items": [], "closed": None, "seen_here": [], "seen_at": None, "picked": None, "dropped": None,
              "transformed": None}
        d = _choice(a.get("door"), list(door))
        if ev["arrived"] and d in ("closed", "open"):
            ev["arrived_closed"] = d == "closed"
        c = _choice(a.get("change"), list(change)) or "none"
        items = [e for e in re.findall(rf"\b({ENT})\b", (obs or "").lower()) if e not in self.places]
        if c.startswith("opened "):
            ev["opened"], ev["opened_items"] = c[len("opened "):], items
        elif c.startswith("closed "):
            ev["closed"] = c[len("closed "):]
        elif c != "none" and not ev["failed"]:
            v, x = c.split(" ", 1)
            tool = next((e for e in re.findall(rf"\b({ENT})\b", action.lower()) if e in self.places), self.loc)
            ev["transformed"] = (v, x, tool)
        if led["searched"] and not ev["opened"]:
            ev["seen_at"] = (led["searched"], items)
        if led["carry"] and led["carry"][0] == "pick" and not ev["failed"]:
            ev["picked"] = led["carry"][1]
        elif led["carry"] and led["carry"][0] == "put" and self.held and not ev["failed"]:
            dest = next((e for e in reversed(re.findall(rf"\b({ENT})\b", action.lower())) if e in self.places), self.loc)
            ev["dropped"] = (self.held, dest)
        return ev

    # ---------------------------------------------------------------- what a command needs: the learned table
    def deps(self, command: str) -> list:
        c = norm(command)
        f, args = form(c, self.places)
        slots = re.findall(r"\b([PO]\d)\b", f)
        out = []
        for need in TABLE.get(f, []):
            k, _, s = need.partition(" ")
            out.append(("empty",) if k == "empty" else (k, args[slots.index(s)]))
        m = re.fullmatch(rf"(heat|cool|clean) ({ENT}) with ({ENT})", c)
        if m:                                    # a transform relies on the object and on the tool's kind
            out += [("bind", m.group(2)), ("can", m.group(1), kind(m.group(3)))]
        m = re.fullmatch(rf"move ({ENT}) to ({ENT})", c)
        if m and self.is_goal(m.group(2)):       # a placement into the task's place relies on the object
            out.append(("bind", m.group(1)))
            if self.verb and "done" not in self.off:
                out.append(("done", self.verb, m.group(1)))
        return out

    # ---------------------------------------------------------------- object identity: a comparison
    def matches_task(self, x: str) -> bool:
        kinds = sorted({kind(o) for o in list(self.where) + list(self.bind) + ([self.held] if self.held else [])
                        if o not in self.places} | {kind(x)})
        key = tuple(kinds)
        if key not in self._match:
            crit = {k: k for k in kinds} | {"none": "none of these"}
            r = self.ask({"task": self.task, "kinds of objects seen": kinds},
                         {"match": {"type": "choice", "instructions": MATCH_Q, "criteria": crit}}, "match")
            self._match[key] = _choice((r or {}).get("answers", {}).get("match"), list(crit))
        return self._match[key] == kind(x)

    def level(self, key, step: int):
        lv = super().level(key, step)
        if key[0] == "bind" and lv[0] == "unsupported":
            best = next((v for k, v in self._match.items() if kind(key[1]) in k), None)
            why = (f'of the kinds of objects seen so far, the one that fits the task best is "{best}", not "{kind(key[1])}"'
                   if best and best != "none" else
                   f'none of the kinds of objects seen so far clearly fits the task, "{kind(key[1])}" included')
            return lv[0], lv[1], why
        if key[0] == "bind" and lv[0] == "ruled_out":
            return lv
        return lv


# ====================================================================================================================
# ClaimGraph (arm react_dep_claim): the rule-read graph of react_dep_graph, with one change: whether an object is the
# one the task asks for is never taken as shown. The game says nothing about it until the task is won, so it stays an
# unverified assumption, a suspect when something fails; one the decision model finds contradicted is suspected first.
# The decision model can only refute: it is not asked whether the record supports the claim (on logged games it called
# every wrong object, e.g. handtowel for "cloth", supported).
CLAIM_Q = ("Claim: {x} is the object the task asks for. Using only the task text, the game's replies and the objects "
           "seen so far, does the record contradict this claim?")
CLAIM_OPTS = {"contradicted": "the record shows the claim is false, for example the task asks for a different kind of "
                              "object, or an object seen so far fits the task's words better",
              "no evidence": "nothing in the record shows the claim is false"}


class ClaimGraph(DepGraph):
    def __init__(self, task: str, opening: str, ask, hops=None, off=frozenset({"done"})):
        """ask(state, questions, operation) -> System One response. Everything but object identity is DepGraph's."""
        super().__init__(task, opening, hops=hops, off=off)
        self.ask = ask
        self.retract, self.object_first = True, True
        self.verdicts: dict = {}                 # (object, kinds seen) -> verdict
        self.replies: list = []                  # the game's replies so far, for the claim's record

    def seen_kinds(self) -> list:
        return sorted({kind(o) for o in list(self.where) + list(self.bind) + ([self.held] if self.held else [])})

    def verdict(self, x: str) -> str:
        key = (x, tuple(self.seen_kinds()))
        if key not in self.verdicts:
            state = {"task": self.task, "replies": self.replies[-12:], "objects seen so far": sorted(
                {o for o in list(self.where) + list(self.bind) + ([self.held] if self.held else [])})}
            r = self.ask(state, {"claim": {"type": "choice", "instructions": CLAIM_Q.format(x=x), "criteria": CLAIM_OPTS}},
                         "claim")
            self.verdicts[key] = _choice((r or {}).get("answers", {}).get("claim"), list(CLAIM_OPTS)) or "no evidence"
            self.events.append({"step": getattr(self, "step", 0), "type": "claim", "belief": f"{x} is the object the task asks for",
                                "verdict": self.verdicts[key], "kinds_seen": list(key[1])})
        return self.verdicts[key]

    def matches_task(self, x: str) -> bool:
        return False                             # no record confirms it before the task is won

    def text(self, key) -> str:
        if key[0] == "bind":
            return f"{key[1]} is the object the task asks for"
        return super().text(key)

    def update(self, step: int, action: str, obs: str) -> None:
        self.replies.append(f"{step}. {action} -> {(obs or '').strip()}")
        self.step = step
        super().update(step, action, obs)
        if self.held and self.held_step == step:
            self.verdict(self.held)                # asked when it is taken; used only once something fails

    def order_suspects(self, roots: list, step: int, command: str, what: str) -> list:
        """A contradicted object is the first suspect; it is not ruled out before anything fails (on logged games
        most of the decision model's contradictions were of the right object)."""
        def contra(c):
            return c[0][0] == "bind" and self.verdict(c[0][1]) == "contradicted"
        return sorted(roots, key=lambda c: (not contra(c), self._rank(c)))

    def _why(self, x: str) -> str:
        v = self.verdict(x)
        return {"contradicted": "the decision model finds the record contradicts it",
                "no evidence": "nothing in the record confirms it"}.get(v, "")

    def level(self, key, step: int):
        if key[0] == "bind" and key not in self.ruled_out:
            if self.off & {"name", "assumptions"}:
                return "supported", self.bind.get(key[1], step), ""
            return "unsupported", self.bind.get(key[1], step), self._why(key[1])
        return super().level(key, step)


# ====================================================================================================================
# StateReadGraph (arm react_dep_state_jev): react_dep_state with the reading done by the decision model. The controller
# is DepGraph's state-only one (off={"assumptions"}: names and tools count as supported, nothing is blamed or ruled
# out; position, hands, open/closed, transform-before-goal and the completion check stay, with the hand-written
# command needs). The only change: every game reply is read by JevGraph.read (no ALFWorld reply formats), and the
# task's goal place and verb by the decision model's task questions. Question it answers: does react_dep_state's
# effect need a hand-written reply parser?
class StateReadGraph(JevGraph):
    def __init__(self, task: str, opening: str, ask, guide: str):
        super().__init__(task, opening, ask, guide, hops=None, off=frozenset({"assumptions"}))
        self.retract, self.object_first = False, False      # as DepGraph: nothing is ruled out in this arm anyway
        self.obj = parse_task(task)[1]                       # wording only (names count as supported here)
        self.light = "lamp" in task.lower()                  # DepGraph's look-at completion check, as in react_dep_state

    def read(self, step: int, action: str, obs: str) -> dict:
        """JevGraph.read, with one guard: what the agent carries changes only through a command that names the object
        (a reply read as "picked up X" or "put X down" is ignored when the command does not mention X). Found on u046,
        where an arrival was read as putting the handtowel down and the hands stayed "empty" for 32 steps."""
        ev = super().read(step, action, obs)
        named = set(re.findall(rf"\b({ENT})\b", norm(action)))
        if ev["picked"] and ev["picked"] not in named:
            ev["picked"] = None
        if ev["dropped"] and ev["dropped"][0] not in named:
            ev["dropped"] = None
        return ev

    deps = DepGraph.deps
    matches_task = DepGraph.matches_task
    text = DepGraph.text
    level = DepGraph.level


# ====================================================================================================================
# ChecklistGraph (arm react_dep_checklist): no hand-written command needs at all. Jev keeps the notebook (as in
# react_dep_state_jev: StateReadGraph.read, with the named-object guard), and before a command runs Jev answers the
# learned checklist of that command (data/learned/checklist_checked.json: written by the agent's model from training
# failures, kept by the check on training games). Any "no" stops the command; the agent is told which question.
# Nothing else speaks: no completion check, no transform-before-goal rule, no culprit search.
CHECKLIST_PATH = Path(__file__).resolve().parents[1] / "data/learned/checklist_checked.json"


def load_checklist(path=None) -> dict:
    """Kept questions per command; CHECKLIST_FILE (env) picks another file, e.g. the hand-picked pilot list."""
    import os
    path = path or os.getenv("CHECKLIST_FILE") or CHECKLIST_PATH
    if not Path(path).exists():
        return {}
    per = json.loads(Path(path).read_text())["per_command"]
    return {v: [s["question"] for s in ss if s.get("kept")] for v, ss in per.items()}


# Each checklist question is answered from the notebook with three options. Only "no" stops a command: a question the
# notebook cannot settle ("not shown", e.g. whether a place is open when nothing was read about it) lets it run, as
# the dependency graph runs a command whose need has no evidence either way and stops only one that is refuted.
# (The first pilot asked yes/no: "not known" came back as "no" and 629 of 710 blocks were open/closed questions.)
ANSWER_OPTS = {"yes": "the notebook shows it is true",
               "no": "the notebook shows it is false",
               "not shown": "the notebook does not say either way"}


def checklist_questions(qs: list) -> dict:
    return {f"q{k}": {"type": "choice", "instructions": q, "criteria": dict(ANSWER_OPTS)} for k, q in enumerate(qs)}


def notebook_for(named: list, at, held, closed: dict, where: dict) -> dict:
    """What Jev sees before answering the checklist: where the agent is, what it carries, and for each thing named in
    the command what the notebook says about it (open/closed as read, carried, where last seen). Stated per thing
    because a 4B model checks a name against a list poorly: with lists of closed/open places it called an unread shelf
    "not open" and a listed closed drawer "open"; stated per thing, 12 of 12 test answers were right.
    closed: place -> (is closed, step or None); where: object -> (place, step) or place."""
    facts = {}
    for e in named:
        f = []
        if e == held:
            f.append("carried by the agent")
        if e in closed:
            c, s = closed[e] if isinstance(closed[e], tuple) else (closed[e], None)
            f.append(f"read as {'closed' if c else 'open'}" + (f" (step {s})" if s else ""))
        if e in where and e != held:
            w = where[e]
            place, s = w if isinstance(w, tuple) else (w, None)
            f.append(f"last seen in/on {place}" + (f" (step {s})" if s else ""))
        facts[e] = "; ".join(f) or "nothing read about it yet"
    return {"agent is at": at or "the starting position (has not arrived anywhere)",
            "agent carries": held or "nothing",
            "what the notebook says about each thing named in the command": facts or "the command names nothing"}


class ChecklistGraph(StateReadGraph):
    def __init__(self, task: str, opening: str, ask, guide: str, checklist: dict | None = None):
        super().__init__(task, opening, ask, guide)
        self.off = frozenset({"assumptions", "done", "completion"})
        self.checklist = load_checklist() if checklist is None else checklist
        self.task_text = task

    def deps(self, command: str) -> list:
        return []                                # no hand-written needs

    def notebook(self, command: str) -> dict:
        named = list(dict.fromkeys(re.findall(rf"\b({ENT})\b", norm(command))))
        return notebook_for(named, self.loc, self.held, self.closed, {e: w for e, w in self.where.items()})

    def before(self, step: int, command: str):
        c = norm(command)
        v = {"move": "put"}.get((c.split() or [""])[0], (c.split() or [""])[0])
        qs = self.checklist.get(v) or []
        if not qs:
            return None
        r = self.ask({"task": self.task_text, "command": c, "notebook": self.notebook(command)},
                     checklist_questions(qs), "checklist")
        a = (r or {}).get("answers", {})
        labels = [_choice(a.get(f"q{k}"), list(ANSWER_OPTS)) for k in range(len(qs))]
        no = [q for q, l in zip(qs, labels) if l == "no"]           # only a "no" the notebook shows stops it
        self.events.append({"step": step, "type": "checklist", "command": c, "no": no,
                            "answers": dict(zip(qs, labels))})
        if not no:
            return None
        return "look", f"Not run: before this command, the check \"{no[0]}\" was answered no."

    def after(self, step: int, action: str, obs: str, ran_as_agent: bool):
        self.last = None
        return None
