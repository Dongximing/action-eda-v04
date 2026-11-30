#!/usr/bin/env python3
"""Learn which conditions each kind of command needs, from logged games and the environment's own feedback, with the
states read by the decision model (no ALFWorld reply formats, no hand-written preconditions).

  python3 scripts/learn_preconditions.py read     # ask Jev to read every record of the training games (resumable)
  python3 scripts/learn_preconditions.py learn    # turn the readings into data/learned/preconditions.json

Training games: the 12 valid_seen d1 games (standard ReAct runs runs/online/d1/*/react_std.json and the baseline
agent's runs baseline/oneshot12/game*/natural.json); the test games are valid_unseen, so the two never overlap.
Reading: JevGraph (scripts/dep_graph_jev.py) reads each record in order (where the agent is, what it carries, what is
open, whether the command had an effect); the state before each command and its outcome are saved to
runs/online/analysis/precond_readings.jsonl.
Learning: a command's form is its words with every entity replaced by a slot, P (a place listed at the start) or O
(any other entity), e.g. "clean O1 with P1". For each form and each candidate condition (at Pi, Pi is open, holding Oj,
hands empty) the condition is learned as needed when, among the commands of that form whose condition was false,
at least MIN_FALSE were seen and at least FAIL_RATE of them had no effect, and the condition was true in at least
FAIL_RATE of the ones that worked (at least MIN_WORKED of them: a form that never worked says nothing about which
condition matters). Outputs longer than MAX_WORDS words are broken replies, not commands, and are left out.
"""
from __future__ import annotations

import collections
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from dep_graph import ENT, norm  # noqa: E402
from dep_graph_jev import JevGraph, form  # noqa: E402

READINGS = ROOT / "runs/online/analysis/precond_readings.jsonl"
TABLE = ROOT / "data/learned/preconditions.json"
MIN_FALSE, FAIL_RATE, MAX_WORDS, MIN_WORKED = 3, 0.9, 8, 2


def training_games():
    for f in sorted((ROOT / "runs/online/d1").glob("game*/react_std.json")):
        yield f"{f.parent.name}/react_std", json.loads(f.read_text())
    for f in sorted((ROOT / "baseline/oneshot12").glob("game*/natural.json")):
        yield f"{f.parent.name}/baseline", json.loads(f.read_text())


class Reader(JevGraph):
    """JevGraph reading only: no command needs to be looked up while the training games are read."""
    def deps(self, command):
        return []


def read(url="http://127.0.0.1:8000/v1/systemone"):
    import run_online as R
    jev = R.JevPlaces(url, "OneJev1.6-4B", timeout=300)
    done = set()
    if READINGS.exists():
        done = {json.loads(l)["game"] for l in open(READINGS)}
    READINGS.parent.mkdir(parents=True, exist_ok=True)
    games = [(k, r) for k, r in training_games() if k not in done]
    print(f"{len(games)} training games to read ({len(done)} already read)", flush=True)
    for k, r in games:
        t0 = time.time()
        H = r["history"]
        g = Reader(r["task"], H[0]["observation"], lambda s, q, op: jev.ask(s, q), R.REACT_STD_INSTRUCTION)
        rows = []
        for t in range(1, len(H)):
            cmd, obs = H[t]["action"] or "", H[t]["observation"] or ""
            before = {"at": g.loc, "holding": g.held, "closed": sorted(p for p, (c, _) in g.closed.items() if c)}
            g.update(t, cmd, obs)
            f, args = form(cmd, g.places)
            rows.append({"game": k, "step": t, "command": cmd, "form": f, "args": args, "before": before,
                         "worked": not g.failed_at.get(t, False)})
        with open(READINGS, "a") as fh:      # one game at a time, so an interrupted run resumes
            for x in rows:
                fh.write(json.dumps(x) + "\n")
        print(f"{k}: {len(rows)} records read in {time.time() - t0:.0f}s", flush=True)


def learn():
    rows = [json.loads(l) for l in open(READINGS)]
    by = collections.defaultdict(list)
    for x in rows:
        if len(x["form"].split()) <= MAX_WORDS:   # a broken output (a thought taken as the command) is not a command form
            by[x["form"]].append(x)
    table, stats = {}, {}
    for f, xs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        slots = re.findall(r"\b([PO]\d)\b", f)
        cands = [("at", s) for s in slots if s[0] == "P"] + [("open", s) for s in slots if s[0] == "P"] + \
                [("holding", s) for s in slots if s[0] == "O"] + ([("empty", "")] if any(s[0] == "O" for s in slots) else [])
        need, st = [], {}
        for kind_, s in cands:
            def true(x):
                arg = x["args"][slots.index(s)] if s else None
                b = x["before"]
                return {"at": b["at"] == arg, "open": arg not in b["closed"], "holding": b["holding"] == arg,
                        "empty": b["holding"] is None}[kind_]
            false_ = [x for x in xs if not true(x)]
            worked = [x for x in xs if x["worked"]]
            fail_rate = sum(not x["worked"] for x in false_) / len(false_) if false_ else None
            true_in_worked = sum(true(x) for x in worked) / len(worked) if worked else None
            name = f"{kind_} {s}".strip()
            st[name] = {"false": len(false_), "fail_rate_when_false": fail_rate, "true_when_worked": true_in_worked}
            if len(false_) >= MIN_FALSE and fail_rate >= FAIL_RATE and len(worked) >= MIN_WORKED \
                    and true_in_worked >= FAIL_RATE:       # a form that never worked cannot tell which condition matters
                need.append(name)
        table[f] = need
        stats[f] = {"n": len(xs), "worked": sum(x["worked"] for x in xs), "conditions": st}
    TABLE.parent.mkdir(parents=True, exist_ok=True)
    TABLE.write_text(json.dumps({"min_false": MIN_FALSE, "fail_rate": FAIL_RATE, "training_records": len(rows),
                                 "needs": table, "stats": stats}, indent=1))
    for f, need in table.items():
        if stats[f]["n"] >= 3:
            print(f"{f:28s} n={stats[f]['n']:4d} worked={stats[f]['worked']:4d}  needs: {need}")
    print(f"-> {TABLE.relative_to(ROOT)}")


if __name__ == "__main__":
    {"read": read, "learn": learn}[sys.argv[1] if len(sys.argv) > 1 else "learn"]()
