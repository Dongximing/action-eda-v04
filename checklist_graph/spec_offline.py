#!/usr/bin/env python3
"""Step 1 of the checklist design: how good are model-written checklists, before any game is played with them.

  python3 checklist_graph/spec_offline.py write --tag qwen          # one model call per game (134), resumable
        [--url https://openrouter.ai/api/v1 --model qwen/qwen3.5-9b]   (default; needs OPENROUTER_API_KEY)
        [--url http://<gpu>:8001/v1 --model Qwen3.5-9B]                (the local vLLM server)
  python3 checklist_graph/spec_offline.py write --tag qwen_shot --shot   # the same, with one worked example
  python3 checklist_graph/spec_offline.py write --tag qwen_shot2 --shots 2   # two: heat a mug, put a bowl on a table
  python3 checklist_graph/spec_offline.py check --tag qwen          # offline, no model calls

write: for every valid_unseen game (runs/online/unseen/protocol.json) the model gets the task and the opening room
description and writes a checklist (checklist_graph/spec_rules.py, SPEC_SYSTEM), temperature 0, thinking off; the raw answer,
the kept checklist and what was dropped go to runs/online/analysis/specs_<tag>.jsonl.
check: against the reference checklist (our hand rules of react_dep_graph written in the same vocabulary) and by
replaying the 134 logged ReAct games (runs/online/unseen/*/react_std_t1536.json): before each world-changing command,
the state read from the replies so far (DepGraph's reader) decides whether the checklist would have held it.
  false hold     the command worked in the game and was not a wrong-object step, but the checklist holds it
  caught failure the command got "Nothing happens." and the checklist holds it
  wrong object   the command worked on an object of another kind than the task's (take / transform / put at the
                 destination / use) and the checklist holds it
Writes runs/online/analysis/spec_check_<tag>.md.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "checklist_graph"))
from spec_rules import SPEC_SYSTEM, needs, parse_command, parse_spec, unmet  # noqa: E402

UNSEEN = ROOT / "runs/online/unseen"
ANALYSIS = ROOT / "runs/online/analysis"


def games():
    proto = json.loads((UNSEEN / "protocol.json").read_text())["games"]
    for g in proto:
        f = UNSEEN / g["id"] / "react_std_t1536.json"
        if f.exists():
            r = json.loads(f.read_text())
            yield g["id"], g["family"], r


def opening_of(r) -> str:
    return r["history"][0]["observation"].split("Your task is to:")[0].strip()


def chat(url: str, model: str, system: str, user: str, shots: list | None = None) -> str:
    payload = {"model": model, "temperature": 0, "max_tokens": 800,
               "messages": [{"role": "system", "content": system}, *(shots or []), {"role": "user", "content": user}]}
    headers = {"Content-Type": "application/json"}
    if "openrouter.ai" in url:
        route = json.loads((UNSEEN / "run_config.json").read_text()).get("route")
        payload["reasoning"] = {"enabled": False}
        payload["provider"] = {"require_parameters": True, **({"only": [route], "allow_fallbacks": False} if route else {})}
        headers["Authorization"] = f"Bearer {os.environ['OPENROUTER_API_KEY']}"
    else:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
        if os.getenv("ACTOR_API_KEY"):
            headers["Authorization"] = f"Bearer {os.environ['ACTOR_API_KEY']}"
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=300) as resp:
        out = json.loads(resp.read())
    return out["choices"][0]["message"].get("content") or ""


EXAMPLE_GAME = ROOT / "runs/online/d1/game01/react_std.json"   # valid_seen (training split): never a test room


EXAMPLE_PICK = ROOT / "data/fewshot/spec/example_pick_and_place.json"   # valid_seen pick_and_place, room text saved


def example_turns(n: int = 1) -> list:
    """Worked examples (--shots n): training-split games' task and room, answered with the hand-rule checklist.
    1: heat a mug (d1 game01); 2: plus put a bowl on a coffeetable (a plain pick-and-place)."""
    r = json.loads(EXAMPLE_GAME.read_text())
    rooms = [(opening_of(r).split("-= Welcome to TextWorld, ALFRED! =-")[-1].strip(), r["task"])]
    if n >= 2:
        p = json.loads(EXAMPLE_PICK.read_text())
        rooms.append((p["room"], p["task"]))
    out = []
    for room, task in rooms[:n]:
        out += [{"role": "user", "content": f"Room: {room}\nTask: {task}"},
                {"role": "assistant", "content": json.dumps(reference(task))}]
    return out


def write(a):
    path = ANALYSIS / f"specs_{a.tag}.jsonl"
    done = {json.loads(l)["id"] for l in open(path)} if path.exists() else set()
    todo = [(gid, fam, r) for gid, fam, r in games() if gid not in done]
    print(f"{len(todo)} games to write ({len(done)} already written) -> {path}", flush=True)
    for gid, fam, r in todo:
        user = f"Room: {opening_of(r)}\nTask: {r['task']}"
        n = a.shots or (1 if a.shot else 0)
        raw = chat(a.url, a.model, SPEC_SYSTEM, user, example_turns(n) if n else None)
        spec, dropped = parse_spec(raw, r["task"], opening_of(r))
        with open(path, "a") as fh:
            fh.write(json.dumps({"id": gid, "family": fam, "task": r["task"], "model": a.model, "shots": n, "raw": raw,
                                 "spec": spec, "dropped": [[str(x), why] for x, why in dropped]}) + "\n")
        print(f"{gid}: {len(spec['rules'])} rules, {len(dropped)} dropped", flush=True)


def reference(task: str) -> dict:
    """Our hand rules (DepGraph.deps of react_dep_graph) in the checklist vocabulary."""
    from analyze_loops import parse_task
    verb, obj, goal = parse_task(task)
    t = task.lower()
    light = re.search(r"(desklamp|floorlamp)", t)
    rules = [{"action": "take", "where": "any", "need": ["at P", "hands_empty"]},
             {"action": "move", "where": "any", "need": ["at P", "holding O", "open P"]},
             {"action": "open", "where": "any", "need": ["at P"]}]
    for v in ("clean", "heat", "cool"):
        rules.append({"action": v, "where": "any", "need": ["at P", "holding O"] + ([f"kind O {obj}"] if obj else [])})
    if goal:
        rules.append({"action": "move", "where": goal,
                      "need": ([f"kind O {obj}"] if obj else []) + ([f"done {verb} O"] if verb in ("clean", "heat", "cool") else [])})
    if obj and ("light" in t or "lamp" in t):
        rules.append({"action": "use", "where": "any", "need": [f"holding_kind {obj}"]})
    return {"target": {"object": obj, "transform": verb or "none", "destination": goal or "",
                       "light": light.group(1) if light else ""}, "rules": rules}


def states(r):
    """(command, observation, state before it) for every step, state read by DepGraph's reader."""
    from dep_graph import DepGraph
    H = r["history"]
    g = DepGraph(r["task"], H[0]["observation"])
    for t in range(1, len(H)):
        a, o = H[t]["action"] or "", H[t]["observation"] or ""
        st = {"at": g.loc, "holding": g.held, "closed": {p for p, (c, _) in g.closed.items() if c},
              "done": {x: set(v) for x, v in g.done.items()}}
        yield a, o, st
        g.update(t, a, o)


def check(a):
    from analyze_loops import parse_task
    rows = [json.loads(l) for l in open(ANALYSIS / f"specs_{a.tag}.jsonl")]
    by = {x["id"]: x for x in rows}
    logs = {gid: r for gid, _, r in games()}
    # 1. target words
    tgt = collections.Counter()
    for x in rows:
        verb, obj, goal = parse_task(x["task"])
        t = x["spec"].get("target") or {}
        tgt["object"] += str(t.get("object", "")).lower().strip() == (obj or "")
        tgt["destination"] += str(t.get("destination", "")).lower().strip() == (goal or "")
        tgt["transform"] += str(t.get("transform", "")).lower().strip() == (verb if verb in ("clean", "heat", "cool") else "none")
    # 2. conditions per command against the reference, on the commands actually run in the logs
    cond = collections.Counter()
    miss, extra = collections.Counter(), collections.Counter()
    # 3. replay
    rep = {"model": collections.Counter(), "reference": collections.Counter()}
    false_by = {"model": collections.Counter(), "reference": collections.Counter()}
    examples = collections.defaultdict(list)
    for gid, r in logs.items():
        if gid not in by:
            continue
        spec, ref = by[gid]["spec"], reference(r["task"])
        _, obj, goal = parse_task(r["task"])
        for cmd, obs, st in states(r):
            p = parse_command(cmd)
            if not p:
                continue
            verb, o, rec = p
            m, h = set(needs(spec, cmd)), set(needs(ref, cmd))
            cond["model"] += len(m); cond["reference"] += len(h); cond["both"] += len(m & h)
            for c in h - m:
                miss[f"{verb}: {c.replace(obj or '#', '<obj>') if obj else c}"] += 1
            for c in m - h:
                extra[f"{verb}: {c.replace(obj or '#', '<obj>') if obj else c}"] += 1
            failed = obs.strip().lower().startswith("nothing happens")
            wrong = (not failed and o and obj and o.split()[0] != obj and
                     (verb in ("take", "clean", "heat", "cool", "use") or (verb == "move" and goal and rec.split()[0] == goal)))
            for name, s in (("model", spec), ("reference", ref)):
                u = unmet(s, cmd, st)
                rep[name]["commands"] += 1
                if failed:
                    rep[name]["failed"] += 1
                    rep[name]["caught failure"] += bool(u)
                elif wrong:
                    rep[name]["wrong object"] += 1
                    rep[name]["wrong object held"] += bool(u)
                else:
                    rep[name]["worked"] += 1
                    if u:
                        rep[name]["false hold"] += 1
                        for c in u:
                            false_by[name][f"{verb}: {c}"] += 1
                        if name == "model" and len(examples[verb]) < 2:
                            examples[verb].append(f"{gid} `{cmd}` -> {obs.strip()[:60]} | unmet: {', '.join(u)}")
    n = len(rows)
    md = [f"# Model-written checklists, offline check ({a.tag})", "",
          f"{n} games; model {rows[0]['model'] if rows else '-'}; rules kept per game {sum(len(x['spec']['rules']) for x in rows) / max(n, 1):.1f}, "
          f"dropped items per game {sum(len(x['dropped']) for x in rows) / max(n, 1):.1f}; "
          f"games with no usable rule {sum(not x['spec']['rules'] for x in rows)}.", "",
          "## Task reading", "", "| field | right |", "|---|---|"]
    md += [f"| {k} | {v}/{n} |" for k, v in tgt.items()]
    md += ["", "## Conditions on the commands run in the logs, against the hand rules", "",
           f"conditions: model {cond['model']}, hand rules {cond['reference']}, both {cond['both']} "
           f"(recall {cond['both'] / max(cond['reference'], 1):.2f}, precision {cond['both'] / max(cond['model'], 1):.2f})", "",
           "most often missed: " + "; ".join(f"{k} ({v})" for k, v in miss.most_common(8)), "",
           "most often added: " + "; ".join(f"{k} ({v})" for k, v in extra.most_common(8)), "",
           "## Replay on the 134 logged ReAct games", "",
           "| checklist | worked commands | false holds | failed commands | caught | wrong-object commands | held |",
           "|---|---|---|---|---|---|---|"]
    for name in ("model", "reference"):
        x = rep[name]
        md.append(f"| {name} | {x['worked']} | {x['false hold']} ({x['false hold'] / max(x['worked'], 1):.1%}) | {x['failed']} | "
                  f"{x['caught failure']} ({x['caught failure'] / max(x['failed'], 1):.1%}) | {x['wrong object']} | "
                  f"{x['wrong object held']} ({x['wrong object held'] / max(x['wrong object'], 1):.1%}) |")
    md += ["", "false holds by condition (model): " + "; ".join(f"{k} ({v})" for k, v in false_by["model"].most_common(8)),
           "", "false holds by condition (hand rules): " + "; ".join(f"{k} ({v})" for k, v in false_by["reference"].most_common(8)),
           "", "examples of false holds (model):", ""] + [f"- {e}" for v in examples.values() for e in v]
    out = ANALYSIS / f"spec_check_{a.tag}.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["write", "check"])
    ap.add_argument("--tag", default="qwen")
    ap.add_argument("--url", default="https://openrouter.ai/api/v1")
    ap.add_argument("--model", default="qwen/qwen3.5-9b")
    ap.add_argument("--shot", action="store_true", help="one worked example (a valid_seen game) before the task")
    ap.add_argument("--shots", type=int, default=0, help="number of worked examples (1 or 2); --shot is --shots 1")
    a = ap.parse_args()
    {"write": write, "check": check}[a.mode](a)
