"""SpecGraph (arm react_dep_spec): react_dep_graph whose rules come from a checklist the model writes once per game.

What changes against DepGraph (scripts/dep_graph.py):
  - the conditions a command needs (DepGraph.deps, hand-written for ALFWorld) are the checklist's conditions for that
    command (checklist_graph/spec_rules.py), mapped onto the graph's beliefs:
        at P -> you are at P          holding O -> you are holding O     hands_empty -> your hands are empty
        open P -> P is open           done V O -> O has been V-ed        kind O W -> O is the W the task asks for
        holding_kind W -> you are holding a W
  - the task words (object, transform, destination, two objects, light) are the checklist's "target", not parse_task;
  - holds per command are capped: a command held 3 times is let through (as ECLoop), and recorded;
  - the checklist is corrected from the game within the episode:
        a condition on the situation (at P, holding O, hands_empty, open P) that held a command which then worked
        when let through is dropped (task conditions, kind / done, are never dropped: the game accepting a command
        does not say it was the task's object or order);
        a command that failed while all its checklist conditions held gets the conditions on its own arguments
        (at P, holding O, open P) that were false then and never false when the same kind of command worked
        before; one of those that is false when the command later works is dropped again.
Unchanged: the reader of the game's replies, the graph, the walk back to the earliest unsupported assumption,
blocking commands that rely on a ruled-out belief, the completion check.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))   # dep_graph.py (the shared graph)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dep_graph import ENT, DepGraph, kind, norm
from spec_rules import holds, needs, parse_command

MAX_HOLDS = 3
# conditions on a command's own arguments that a failure can teach, per command (take's object is not held yet; use's
# argument is the lamp itself)
LEARNABLE = {"take": ("at P", "open P"), "move": ("at P", "holding O", "open P"), "clean": ("at P", "holding O"),
             "heat": ("at P", "holding O"), "cool": ("at P", "holding O"), "use": ("at P",), "open": ("at P",)}
# conditions the game's acceptance can disprove: whether a command runs says nothing about the task's object or
# order (a towel can be put in the cabinet; the task still wants a cloth), so only these are ever dropped
STATE_CONDS = ("at P", "holding O", "hands_empty", "open P")


class SpecGraph(DepGraph):
    def __init__(self, task: str, opening: str, spec: dict, hops=None, off=frozenset()):
        super().__init__(task, opening, hops=hops, off=off)
        self.spec = {"target": dict(spec.get("target") or {}), "rules": [dict(r, need=list(r["need"])) for r in spec["rules"]]}
        t = self.spec["target"]
        words = set(re.findall(r"[a-z]+", task.lower()))
        obj = str(t.get("object") or "").lower().strip()
        self.obj = obj if obj in words else None
        v = str(t.get("transform") or "").lower().strip()
        self.verb = v if v in ("clean", "heat", "cool") else None
        goal = re.sub(r"\s*\d+$", "", str(t.get("destination") or "").lower().strip())
        self.goal = goal if goal in words else None
        self.two = str(t.get("count", "")).strip() == "2" or bool(re.search(r"\btwo\b", task.lower()))
        self.light = bool(str(t.get("light") or "").strip())
        self.learned: dict = {}      # verb -> conditions added from failures
        self.dropped: dict = {}      # verb -> conditions taken out after the command worked without them
        self.holds: dict = {}        # command -> times held
        self.let_through: dict = {}  # step -> (verb, conditions unmet when it was let through)
        self.worked_states: dict = {}  # verb -> states (before) of commands of that verb that worked
        self.spec_events: list = []
        self._before_state = None

    # ----------------------------------------------------------------- the checklist on the graph
    def state(self) -> dict:
        return {"at": self.loc, "holding": self.held, "closed": {p for p, (c, _) in self.closed.items() if c},
                "done": {x: set(v) for x, v in self.done.items()}}

    def conditions(self, command: str) -> list:
        p = parse_command(command)
        if not p:
            return []
        verb = p[0]
        out = [c for c in needs(self.spec, command) if c not in self.dropped.get(verb, set())]
        return sorted(set(out) | (self.learned.get(verb, set()) - self.dropped.get(verb, set())))

    def deps(self, command: str) -> list:
        p = parse_command(command)
        if not p:
            return []
        _, obj, rec = p
        out = []
        for c in self.conditions(command):
            if c == "at P" and rec:
                out.append(("at", rec))
            elif c == "holding O" and obj:
                out.append(("holding", obj))
            elif c == "hands_empty":
                out.append(("empty",))
            elif c == "open P" and rec:
                out.append(("open", rec))
            elif c.startswith("done ") and obj:
                out.append(("done", c.split()[1], obj))
            elif c.startswith("kind O ") and obj:
                w = c.split()[2]
                out.append(("bind", obj) if w == self.obj else ("kind", obj, w))
            elif c.startswith("holding_kind "):
                out.append(("holding_kind", c.split()[1]))
        return list(dict.fromkeys(out))

    def text(self, key) -> str:
        if key[0] == "kind":
            return f"{key[1]} is a {key[2]}"
        if key[0] == "holding_kind":
            return f"you are holding a {key[1]}"
        return super().text(key)

    def level(self, key, step: int):
        if key in self.ruled_out:
            return super().level(key, step)
        if key[0] == "kind":
            return ("supported", step, "") if kind(key[1]) == key[2] else \
                ("refuted", step, f"{key[1]} is not a {key[2]}")
        if key[0] == "holding_kind":
            if self.held and kind(self.held) == key[1]:
                return "supported", self.held_step, ""
            return "refuted", self.held_step, (f"you are holding {self.held} (step {self.held_step})" if self.held
                                               else "your hands are empty")
        return super().level(key, step)

    # ----------------------------------------------------------------- decisions
    def before(self, step: int, command: str):
        decided = super().before(step, command)
        if not decided:
            return None
        c = norm(command)
        self.holds[c] = self.holds.get(c, 0) + 1
        if self.holds[c] > MAX_HOLDS:          # held 3 times already: let it through and see what the game says
            p = parse_command(command)
            unmet = [x for x in self.conditions(command) if holds(x, command, self.state()) is False] if p else []
            self.let_through[step] = (p[0] if p else None, unmet)
            self.spec_events.append({"step": step, "type": "let_through", "command": c, "unmet": unmet})
            return None
        return decided

    def update(self, step: int, action: str, obs: str) -> None:
        self._before_state = self.state()
        super().update(step, action, obs)
        p = parse_command(action)
        if not p:
            return
        verb = p[0]
        if self.failed_at.get(step):
            return
        st = self._before_state
        self.worked_states.setdefault(verb, []).append((action, st))
        if step in self.let_through:            # held conditions that the game did not need: dropped
            v, unmet = self.let_through[step]
            for x in unmet:
                if x not in STATE_CONDS:
                    continue
                self.dropped.setdefault(verb, set()).add(x)
                self.spec_events.append({"step": step, "type": "dropped", "verb": verb, "condition": x,
                                         "why": "the command worked without it"})
        for x in list(self.learned.get(verb, set())):   # a learned condition false when it worked: dropped
            if holds(x, action, st) is False:
                self.learned[verb].discard(x)
                self.spec_events.append({"step": step, "type": "unlearned", "verb": verb, "condition": x})

    def after(self, step: int, action: str, obs: str, ran_as_agent: bool) -> str | None:
        p = parse_command(action)
        if p and ran_as_agent and self.failed_at.get(step) and self._before_state is not None:
            st = self._before_state
            if all(holds(x, action, st) is not False for x in self.conditions(action)):   # the checklist missed it
                verb = p[0]
                new = []
                for x in LEARNABLE.get(verb, ()):
                    if x in self.conditions(action) or holds(x, action, st) is not False:
                        continue
                    if any(holds(x, a, s) is False for a, s in self.worked_states.get(verb, [])):
                        continue
                    if x in self.dropped.get(verb, set()):
                        continue
                    new.append(x)
                for x in new:
                    self.learned.setdefault(verb, set()).add(x)
                    self.spec_events.append({"step": step, "type": "learned", "verb": verb, "condition": x,
                                             "why": "the command failed while the checklist's conditions held"})
                if new:   # the graph's beliefs for this failed command now include the learned ones
                    an = f"a{step}"
                    for key in self.deps(action):
                        self._edge(an, "needs", self._belief(key, step), step)
        return super().after(step, action, obs, ran_as_agent)

    def snapshot_spec(self) -> dict:
        return {"spec": self.spec, "learned": {k: sorted(v) for k, v in self.learned.items()},
                "dropped": {k: sorted(v) for k, v in self.dropped.items()}, "events": self.spec_events}
