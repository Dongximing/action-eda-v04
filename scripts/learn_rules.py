#!/usr/bin/env python3
"""Route 2: learn what each kind of command needs, from training games, by proposal and check (no hand-written
preconditions). The agent's model proposes the conditions; the logged records keep or drop them.

  python3 scripts/learn_rules.py select    # pick training trajectories (valid_seen only), by the commands they hold
  python3 scripts/learn_rules.py read      # Jev reads them, record by record (resumable; local, no API key)
  python3 scripts/learn_rules.py read --qwen   # qwen3.5-9b reads them instead (rule_readings_qwen.jsonl; API key)
  python3 scripts/learn_rules.py propose   # qwen3.5-9b proposes each form's conditions (needs OPENROUTER_API_KEY)
  python3 scripts/learn_rules.py verify    # keep the proposals the records do not contradict -> data/learned/rules_llm.json

Training data: logged trajectories of the 12 valid_seen d1 games (every arm in runs/online/d1/game*/*.json) and the
baseline agent's runs (baseline/oneshot12/game*/natural.json). The test games are valid_unseen; the two never overlap.
Selection looks only at the agent's commands (their verbs), never at the game's replies.
Reading: the same reader as the react_dep_state_jev arm (StateReadGraph.read: Jev answers, with the named-object
guard). For each record: the command's form (entities replaced by slots, P = a place listed at the start, O = any
other entity), the state before it (place, what is carried, places read as closed) and whether it had an effect.
Proposal: for each form, the model sees the environment's action list, a few records where the form failed and a few
where it worked (state before each), and picks from the candidate conditions (at Pi, Pi is open, holding Oj, hands
empty) the ones the command needs. SAMPLES answers per form; a condition is proposed when most answers pick it.
Check: a proposed condition is dropped when the records contradict it, i.e. the command worked while the condition
was false in more than MAX_CONTRA of such records (some slack: the states are Jev's readings, not the truth).
"""
from __future__ import annotations

import collections
import glob
import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

SELECTION = ROOT / "runs/online/analysis/rule_selection.json"
READINGS = ROOT / "runs/online/analysis/rule_readings.jsonl"
PROPOSALS = ROOT / "data/learned/rule_proposals.json"
TABLE = ROOT / "data/learned/rules_llm.json"
KEY_VERBS = ("take", "put", "move", "open", "close", "clean", "heat", "cool", "use")
TARGET, BUDGET, MAX_WORDS = 60, 1500, 8         # commands per key verb wanted, records read at most, longest command
SAMPLES, SHOW, MAX_CONTRA = 3, 4, 0.10


def _cmd(a) -> str:
    return " ".join((a or "").lower().split())


def training_files() -> list[Path]:
    fs = sorted(glob.glob(str(ROOT / "runs/online/d1/game*/*.json"))) + \
         sorted(glob.glob(str(ROOT / "baseline/oneshot12/game*/natural.json")))
    return [Path(f) for f in fs]


def load(f: Path):
    try:
        j = json.loads(f.read_text())
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(j, dict) or not j.get("history") or not j.get("task"):
        return None
    return j


# ------------------------------------------------------------------------------------------------ select
def select():
    """Greedy: the trajectory prefixes (up to the last key command) that add the most still-wanted key commands per
    record read, until every key verb has TARGET commands or BUDGET records are chosen."""
    cands = []
    for f in training_files():
        j = load(f)
        if not j:
            continue
        verbs = [(_cmd(r.get("action")).split() or [""])[0] if len(_cmd(r.get("action")).split()) <= MAX_WORDS else ""
                 for r in j["history"][1:]]
        last = max((i for i, v in enumerate(verbs) if v in KEY_VERBS), default=-1)
        if last >= 0:
            cands.append((str(f.relative_to(ROOT)), last + 1, collections.Counter(v for v in verbs[:last + 1] if v in KEY_VERBS)))
    have, chosen, used = collections.Counter(), [], 0
    while cands and used < BUDGET and any(have[v] < TARGET for v in KEY_VERBS):
        def gain(c):
            return sum(min(n, max(0, TARGET - have[v])) for v, n in c[2].items()) / c[1]
        best = max(cands, key=gain)
        if gain(best) == 0:
            break
        cands.remove(best)
        chosen.append({"file": best[0], "records": best[1]})
        used += best[1]
        have.update(best[2])
    SELECTION.parent.mkdir(parents=True, exist_ok=True)
    SELECTION.write_text(json.dumps({"target": TARGET, "budget": BUDGET, "records": used,
                                     "key_commands": dict(have), "trajectories": chosen}, indent=1))
    print(f"{len(chosen)} trajectories, {used} records; key commands: {dict(have)} -> {SELECTION.relative_to(ROOT)}")


# ------------------------------------------------------------------------------------------------ read
QWEN = "--qwen" in sys.argv          # the agent's own model reads instead of Jev (separate files, parallel)
if QWEN:
    READINGS = READINGS.with_name("rule_readings_qwen.jsonl")


def _read_one(s, ask, R, StateReadGraph, form):
    j = load(ROOT / s["file"])
    H = j["history"]
    g = StateReadGraph(j["task"], H[0]["observation"], lambda st, q, op: ask(st, q), R.REACT_STD_INSTRUCTION)
    rows = []
    for t in range(1, min(len(H), s["records"] + 1)):
        cmd, obs = H[t].get("action") or "", H[t].get("observation") or ""
        before = {"at": g.loc, "holding": g.held, "closed": sorted(p for p, (c, _) in g.closed.items() if c),
                  "open": sorted(p for p, (c, _) in g.closed.items() if not c)}
        f, args = form(cmd, g.places)
        seen = {e: g.where[e][0] for e in args if e in g.where}     # where each named object was last seen
        g.update(t, cmd, obs)
        rows.append({"traj": s["file"], "task": j["task"], "step": t, "command": cmd, "form": f, "args": args,
                     "before": before, "seen": seen, "reply": obs, "worked": not g.failed_at.get(t, False)})
    return rows


def read(url="http://127.0.0.1:8000/v1/systemone"):
    """Jev (default) or, with --qwen, qwen3.5-9b reads the selected trajectories; one trajectory at a time is
    appended, so an interrupted run resumes. Jev serves one request at a time; qwen trajectories run 8 in parallel."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    import run_online as R
    from dep_graph_jev import StateReadGraph, form
    sel = json.loads(SELECTION.read_text())["trajectories"]
    done = {json.loads(l)["traj"] for l in open(READINGS)} if READINGS.exists() else set()
    todo = [s for s in sel if s["file"] not in done]
    print(f"{len(todo)} trajectories to read ({len(done)} already read) by {'qwen' if QWEN else 'Jev'}", flush=True)
    lock = threading.local()

    def client():
        if not hasattr(lock, "c"):
            if QWEN:
                from adapters.qwen_systemone import QwenSystemOne
                lock.c = QwenSystemOne()
            else:
                lock.c = R.JevPlaces(url, "OneJev1.6-4B", timeout=300)
        return lock.c

    write = threading.Lock()

    def job(s):
        t0 = time.time()
        rows = _read_one(s, lambda st, q: client().ask(st, q), R, StateReadGraph, form)
        with write, open(READINGS, "a") as fh:
            for x in rows:
                fh.write(json.dumps(x) + "\n")
        print(f"{s['file']}: {len(rows)} records in {time.time() - t0:.0f}s", flush=True)

    with ThreadPoolExecutor(8 if QWEN else 1) as ex:
        list(ex.map(job, todo))


# ------------------------------------------------------------------------------------------------ propose / verify
def candidates(f: str) -> list[str]:
    slots = list(dict.fromkeys(re.findall(r"\b([PO]\d)\b", f)))
    return ([f"at {s}" for s in slots if s[0] == "P"] + [f"open {s}" for s in slots if s[0] == "P"] +
            [f"holding {s}" for s in slots if s[0] == "O"] + (["empty"] if any(s[0] == "O" for s in slots) else []))


def holds(cond: str, x: dict, f: str) -> bool:
    slots = list(dict.fromkeys(re.findall(r"\b([PO]\d)\b", f)))
    k, _, s = cond.partition(" ")
    arg = x["args"][slots.index(s)] if s else None
    b = x["before"]
    return {"at": lambda: b["at"] == arg, "open": lambda: arg not in b["closed"],
            "holding": lambda: b["holding"] == arg, "empty": lambda: b["holding"] is None}[k]()


def forms(rows) -> dict:
    by = collections.defaultdict(list)
    for x in rows:
        if len(x["command"].split()) <= MAX_WORDS and candidates(x["form"]):
            by[x["form"]].append(x)
    return by


def describe(x: dict) -> str:
    b = x["before"]
    return (f'command "{x["command"]}" | before it: at {b["at"] or "the starting position"}, carrying '
            f'{b["holding"] or "nothing"}, closed places seen: {", ".join(b["closed"]) or "none"} | '
            f'{"it worked" if x["worked"] else "it had no effect"}')


PROMPT = """{guide}

Below are records of commands of the form "{form}" from earlier games ({slots}). For each, the state just before it and
whether it had an effect.

{examples}

Which of these conditions must be true before a command of the form "{form}" can have an effect?
{cands}

Answer with a JSON object only: {{"needs": [the conditions, copied exactly from the list]}}"""


def propose():
    import run_online as R
    from adapters import openrouter_chat as OR
    rows = [json.loads(l) for l in open(READINGS)]
    out = json.loads(PROPOSALS.read_text()) if PROPOSALS.exists() else {}
    rnd = random.Random(0)
    for f, xs in sorted(forms(rows).items(), key=lambda kv: -len(kv[1])):
        if f in out or len(xs) < 3:
            continue
        fail, ok = [x for x in xs if not x["worked"]], [x for x in xs if x["worked"]]
        ex = rnd.sample(fail, min(SHOW, len(fail))) + rnd.sample(ok, min(SHOW, len(ok)))
        slots = ", ".join(f"{s} = a {'place listed at the start' if s[0] == 'P' else 'object'}"
                          for s in dict.fromkeys(re.findall(r"\b([PO]\d)\b", f)))
        cands = candidates(f)
        text = PROMPT.format(guide=R.REACT_STD_INSTRUCTION.split("Reminder:")[0].strip(), form=f, slots=slots,
                             examples="\n".join(describe(x) for x in ex),
                             cands="\n".join(f"- {c}" for c in cands))
        answers = []
        for k in range(SAMPLES):
            r = OR._post({"model": OR.model(), "messages": [{"role": "user", "content": text}],
                          "temperature": 0.7, "max_tokens": 400, "reasoning": {"enabled": False}, "seed": k,
                          **({"provider": {"order": [OR.os.getenv("OR_PROVIDER", "parasail")]}}
                             if OR.os.getenv("OR_PROVIDER", "parasail") else {})})
            msg = (r.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            m = re.search(r"\{.*\}", msg, re.S)
            try:
                picked = [c for c in json.loads(m.group(0)).get("needs", []) if c in cands] if m else []
            except json.JSONDecodeError:
                picked = []
            answers.append(picked)
        votes = collections.Counter(c for a in answers for c in set(a))
        out[f] = {"proposed": [c for c in cands if votes[c] * 2 > SAMPLES], "answers": answers,
                  "shown": [describe(x) for x in ex]}
        PROPOSALS.parent.mkdir(parents=True, exist_ok=True)
        PROPOSALS.write_text(json.dumps(out, indent=1))
        print(f"{f:28s} n={len(xs):4d}  proposed: {out[f]['proposed']}  (answers {answers})", flush=True)


def check(f: str, cond: str, xs: list) -> dict:
    false_ = [x for x in xs if not holds(cond, x, f)]
    contra = sum(x["worked"] for x in false_)
    rate = contra / len(false_) if false_ else None
    return {"false": len(false_), "worked_while_false": contra, "rate": rate,
            "kept": rate is None or rate <= MAX_CONTRA}


def verify():
    rows = [json.loads(l) for l in open(READINGS)]
    props = json.loads(PROPOSALS.read_text())
    by = forms(rows)
    table, report = {}, {}
    for f, p in props.items():
        xs = by.get(f, [])
        report[f] = {c: check(f, c, xs) for c in p["proposed"]}
        table[f] = [c for c in p["proposed"] if report[f][c]["kept"]]
    TABLE.write_text(json.dumps({"max_contradiction": MAX_CONTRA, "training_records": len(rows),
                                 "needs": table, "check": report}, indent=1))
    for f in table:
        dropped = [c for c in props[f]["proposed"] if c not in table[f]]
        print(f"{f:28s} n={len(by.get(f, [])):4d}  needs: {table[f]}" + (f"  dropped: {dropped}" if dropped else ""))
    print(f"-> {TABLE.relative_to(ROOT)}")


if __name__ == "__main__":
    {"select": select, "read": read, "propose": propose, "verify": verify}[sys.argv[1]]()
