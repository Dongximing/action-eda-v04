"""Per-task checklists written by a language model, checked by code (design after ECLoop, arXiv 2607.28815).

Once per game the model reads the task and the opening room description and writes which conditions each kind of
world-changing action needs in this game, using only a fixed vocabulary that code can check from the game's replies:

  at P            the agent is at P (the action's receptacle)
  holding O       the agent holds O (the action's object)
  hands_empty     the agent holds nothing
  open P          P is not closed
  done V O        O has been V-ed (V: clean, heat, cool)
  kind O W        O is a W (its name is W followed by a number)
  holding_kind W  the agent holds some W

A rule is {"action": verb, "where": "any" or a receptacle word, "need": [conditions]}; verbs: take, move (put),
clean, heat, cool, use, open. Anything outside the vocabulary, or naming a word that is neither in the task nor in
the opening description, is dropped (a wrong checklist can miss a check but cannot add one code cannot evaluate).
"""
from __future__ import annotations

import json
import re

ENT = r"[a-z]+ \d+"
VERBS = ("take", "move", "clean", "heat", "cool", "use", "open")
SPEC_SYSTEM = (
    "You plan the checks for an agent in a household text game. The agent's commands are: go to P; open P; close P; "
    "take O from P; put O in/on P; clean O with P; heat O with P; cool O with P; use O; where O is an object and P a "
    "receptacle or appliance, both named like 'cloth 1'.\n"
    "Read the task and the room. Write, for this task, the conditions each world-changing command needs before it "
    "is run. Use ONLY these conditions (O = the command's object, P = the command's receptacle):\n"
    "  at P | holding O | hands_empty | open P | done clean O | done heat O | done cool O | kind O <word> | "
    "holding_kind <word>\n"
    "kind O <word> means the object is a <word>; holding_kind <word> means the agent holds some <word>. A rule can "
    "apply to every receptacle (\"where\": \"any\") or only to one kind of receptacle (\"where\": \"<word>\", e.g. "
    "the task's destination). Commands: take, move (put), clean, heat, cool, use, open.\n"
    "Answer only JSON: {\"target\": {\"object\": \"<word>\", \"transform\": \"clean|heat|cool|none\", "
    "\"destination\": \"<word or empty>\", \"count\": <1 or 2>, \"light\": \"<word or empty>\"}, "
    "\"rules\": [{\"action\": \"<command>\", \"where\": \"any|<word>\", \"need\": [\"<condition>\", ...]}]}")

COND = re.compile(r"^(at P|holding O|hands_empty|open P|done (clean|heat|cool) O|kind O ([a-z]+)|holding_kind ([a-z]+))$")


def canon(c) -> str:
    """Lower case, with the placeholders O and P upper case again ("At p" -> "at P", "kind o cloth" -> "kind O cloth")."""
    c = " ".join(str(c).lower().replace("_", "_").split())
    return re.sub(r"\b([op])\b", lambda m: m.group(1).upper(), c)


def words_of(task: str, opening: str) -> set:
    text = f"{task} {opening}".lower()
    return set(re.findall(r"[a-z]+", text))


def parse_spec(text: str, task: str, opening: str) -> tuple[dict, list]:
    """(checklist with only checkable rules, what was dropped and why)."""
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        raw = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        raw = {}
    if not isinstance(raw, dict):
        raw = {}
    known = words_of(task, opening)
    dropped, rules = [], []
    for r in raw.get("rules") or []:
        if not isinstance(r, dict):
            dropped.append((r, "not a rule"))
            continue
        verb = str(r.get("action", "")).lower().strip().split(" ")[0]
        verb = "move" if verb == "put" else verb
        where = str(r.get("where") or "any").lower().strip()
        where = re.sub(r"\s*\d+$", "", where)
        if verb not in VERBS:
            dropped.append((r, "unknown command"))
            continue
        if where != "any" and where not in known:
            dropped.append((r, f"receptacle word {where!r} not in the task or room"))
            continue
        need = []
        for c in r.get("need") or []:
            c = canon(c)
            cm = COND.match(c)
            if not cm:
                dropped.append((c, "condition outside the vocabulary"))
                continue
            w = cm.group(3) or cm.group(4)
            if w and w not in known:
                dropped.append((c, f"word {w!r} not in the task or room"))
                continue
            need.append(c)
        if need:
            rules.append({"action": verb, "where": where, "need": sorted(set(need))})
    t = raw.get("target") if isinstance(raw.get("target"), dict) else {}
    return {"target": t, "rules": rules}, dropped


def parse_command(command: str):
    """(verb, object, receptacle) of a world-changing command, or None."""
    c = " ".join((command or "").lower().split())
    m = re.fullmatch(rf"take ({ENT}) from ({ENT})", c)
    if m:
        return "take", m.group(1), m.group(2)
    m = re.fullmatch(rf"(?:move|put) ({ENT}) (?:to|in/on|in|on) ({ENT})", c)
    if m:
        return "move", m.group(1), m.group(2)
    m = re.fullmatch(rf"(clean|heat|cool) ({ENT}) with ({ENT})", c)
    if m:
        return m.group(1), m.group(2), m.group(3)
    m = re.fullmatch(rf"use ({ENT})", c)
    if m:
        return "use", m.group(1), m.group(1)
    m = re.fullmatch(rf"open ({ENT})", c)
    if m:
        return "open", None, m.group(1)
    return None


def needs(spec: dict, command: str) -> list:
    """The checklist's conditions for this command: rules for any receptacle plus rules for its kind."""
    p = parse_command(command)
    if not p:
        return []
    verb, _, rec = p
    out = []
    for r in spec["rules"]:
        if r["action"] == verb and (r["where"] == "any" or (rec and rec.split()[0] == r["where"])):
            out += r["need"]
    return sorted(set(out))


def holds(cond: str, command: str, state: dict) -> bool | None:
    """Whether a condition holds before the command (state: at, holding, closed set, done {obj: set of verbs});
    None when it does not apply (e.g. holding O for a command without an object)."""
    _, obj, rec = parse_command(command)
    if cond == "at P":
        return state["at"] == rec if rec else None
    if cond == "holding O":
        return state["holding"] == obj if obj else None
    if cond == "hands_empty":
        return state["holding"] is None
    if cond == "open P":
        return (rec not in state["closed"]) if rec else None
    m = re.fullmatch(r"done (clean|heat|cool) O", cond)
    if m:
        return (m.group(1) in state["done"].get(obj, set())) if obj else None
    m = re.fullmatch(r"kind O ([a-z]+)", cond)
    if m:
        return (obj.split()[0] == m.group(1)) if obj else None
    m = re.fullmatch(r"holding_kind ([a-z]+)", cond)
    if m:
        return bool(state["holding"]) and state["holding"].split()[0] == m.group(1)
    return None


def unmet(spec: dict, command: str, state: dict) -> list:
    return [c for c in needs(spec, command) if holds(c, command, state) is False]
