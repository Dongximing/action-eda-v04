"""GenericGraph (arm react_dep_generic): the dependency graph built from signals any text game gives, with no rules
about the game.

What the graph knows
  - Entities: the named things a command mentions ("towel 1", "sinkbasin 1": a word followed by a number).
  - Effect: a command had an effect when the game's reply mentions at least one of the command's entities
    ("You pick up the towel 1 ..."); a reply that mentions none of them ("Nothing happens.") means it had none.
    Commands that name no entity ("look", "inventory") are not part of the graph.
  - Nodes: every command that had an effect. Edges: a command depends, for each of its entities, on the latest
    earlier command with an effect that involved that entity (the chain of that entity's history).
Nothing about which commands need what, what the replies mean, or which object the task asks for.

What it decides
  - After a command with no effect: walk back along the chains of the failed command's entities (several hops:
    move cup 1 -> heat cup 1 -> take cup 1) and point the agent at the earliest step on them that it has not been
    pointed at yet: the originating step rather than the latest one. A command repeated a third time with the same
    reply each time (no new information) counts as a failure too.
    A walk goes on from a step only when that step related two or more entities; an earlier visit to the same
    place is not a cause.
  - Before a command: an exact repeat of a command that had no effect is not run when no command with an effect
    has involved any of its entities since (the game would answer the same way); the agent is told why.
  - A pointed step whose entity is later used with effect in a command that had failed before is cleared: the
    failure was not the step's fault (e.g. the clean worked once the agent was at the sink).
"""
from __future__ import annotations

import re

ENT = r"[a-z]+ \d+"


def norm(a: str) -> str:
    return " ".join((a or "").lower().split())


def ents(command: str) -> list:
    out = []
    for e in re.findall(ENT, norm(command)):
        if e not in out:
            out.append(e)
    return out


def mentions(reply: str, e: str) -> bool:
    return re.search(rf"\b{re.escape(e)}\b", norm(reply)) is not None


class GenericGraph:
    hops, off = None, frozenset()

    def __init__(self, task: str, opening: str):
        self.task = task
        self.nodes: dict = {}          # step -> {"command", "entities", "deps": {entity: step}}
        self.last: dict = {}           # entity -> latest step with an effect that involved it
        self.failed: dict = {}         # command -> step it last had no effect
        self.replies: dict = {}        # (command, reply) -> times seen
        self.pointed: dict = {}        # step pointed at -> step it was pointed at
        self.notes: dict = {}          # step -> note for the agent
        self.events: list = []
        self.edges: list = []

    # ----------------------------------------------------------------- reading the record
    def deps(self, es: list) -> dict:
        return {e: self.last[e] for e in es if e in self.last}

    def update(self, step: int, action: str, obs: str) -> None:
        c, es = norm(action), ents(action)
        if not es:
            return
        seen = self.replies[(c, norm(obs))] = self.replies.get((c, norm(obs)), 0) + 1
        effect = any(mentions(obs, e) for e in es)
        d = self.deps(es)
        if effect:
            if c in self.failed:       # it works now: a step pointed at for its earlier failure is cleared
                f = self.failed.pop(c)
                for k in [k for k, at in self.pointed.items() if at == f]:
                    self.events.append({"step": step, "type": "cleared", "pointed": k, "by": c})
                    self.pointed.pop(k)
            self.nodes[step] = {"command": c, "entities": es, "deps": d}
            for e, k in d.items():
                self.edges.append({"from": f"a{k}", "to": f"a{step}", "via": e})
            for e in es:
                self.last[e] = step
            if seen < 3:
                return
            what = f'step {step} "{c}" got the same reply for the {seen}th time, so it told you nothing new.'
        else:
            self.failed[c] = step
            what = f'step {step} "{c}" had no effect: the reply mentions none of {", ".join(es)}.'
        note = self.blame(step, es, what)
        if note:
            self.notes[step] = note

    def chain(self, es: list, before: int) -> list:
        """Steps the failed command builds on, walked back hop by hop (earliest first): the latest step with an effect
        on each of its entities, and from a step that related two or more entities (take cup 1 from countertop 1,
        heat cup 1 with microwave 1) on to the steps before it on the same entities. A step on one entity alone
        (go to sinkbasin 1) is where a walk stops: an earlier visit to the same place is not a cause of this one."""
        out, todo = set(), [self.last[e] for e in es if e in self.last and self.last[e] < before]
        while todo:
            k = todo.pop()
            if k in out:
                continue
            out.add(k)
            if len(self.nodes[k]["entities"]) > 1:
                todo += [j for e, j in self.nodes[k]["deps"].items() if e in es]
        return sorted(out)

    def blame(self, step: int, es: list, what: str) -> str | None:
        steps = self.chain(es, step)
        new = [k for k in steps if k not in self.pointed]
        if not new:
            self.events.append({"step": step, "type": "failure", "what": what, "candidates": steps, "culprit": None})
            return None
        k = new[0]
        self.pointed[k] = step
        via = [e for e in self.nodes[k]["entities"] if e in es]
        rest = [j for j in steps if j != k]
        self.events.append({"step": step, "type": "culprit", "what": what, "culprit": k, "candidates": steps})
        note = (f'{what[0].upper()}{what[1:]} The earliest step it builds on is step {k} "{self.nodes[k]["command"]}" '
                f'(through {", ".join(via)}): that step is the likely cause, not the latest one.')
        if rest:
            note += " It also builds on " + ", ".join(f'step {j} "{self.nodes[j]["command"]}"' for j in rest[-3:]) + "."
        return note

    # ----------------------------------------------------------------- decisions
    def before(self, step: int, command: str):
        c, es = norm(command), ents(command)
        k = self.failed.get(c)
        if k is None or not es:
            return None
        if any(self.last.get(e, -1) > k for e in es):
            return None
        self.events.append({"step": step, "type": "blocked", "command": c, "failed_at": k})
        return "look", (f'Not run: "{c}" had no effect at step {k}, and no command since has involved '
                        f'{", ".join(es)}, so the game would answer the same way.')

    def after(self, step: int, command: str, obs: str, ran_as_agent: bool = True) -> str | None:
        return self.notes.get(step) if ran_as_agent else None

    def graph_at(self, step: int) -> dict:
        return {"step": step, "nodes": [{"id": f"a{k}", **v} for k, v in self.nodes.items()], "edges": list(self.edges),
                "pointed": dict(self.pointed), "failed": dict(self.failed)}
