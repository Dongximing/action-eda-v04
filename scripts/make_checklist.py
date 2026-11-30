#!/usr/bin/env python3
"""Step 1 of the checklist route: the agent's model looks at what went wrong in training games and writes a
checklist of yes/no questions to ask before a command runs. Nothing here is hand-written about ALFWorld's rules.

  python3 scripts/make_checklist.py --dry-run   # print the prompts only (no API calls)
  python3 scripts/make_checklist.py             # needs OPENROUTER_API_KEY -> data/learned/checklist_v2.json / .md

Training data: logged episodes of the 12 valid_seen d1 games (every arm in runs/online/d1/game*/*.json) and the
baseline agent's runs (baseline/oneshot12/game*/natural.json). The test games (valid_unseen) are never read.
Only commands whose first word is one of the action list's are used (malformed outputs such as "done" are left out).

Two kinds of mistakes, both with a contrast so the model compares instead of guessing:
1) A command with no effect (the environment's own "Nothing happens."), N_FAIL of them spread over the verbs. Shown
   with the CONTEXT records before it AND a command of the same verb that worked elsewhere (with its own context).
2) An episode that ended without the task done, shown next to an episode of the SAME game that finished it (one pair
   per game that has both; the lost one picked something up). Each episode is shown as its commands that had an effect, other than going somewhere.
   This is the mistake "Nothing happens" never shows: e.g. a wrong object that is moved without complaint.
For each, the model says what went wrong and writes 1-3 general yes/no questions that, asked just before the
command that caused it, would have caught it ("no" = the command should not run).
3) Merge (one call): all questions -> at most MAX_ITEMS, each with the commands it applies to; a command is listed
   only when "no" means that command cannot work or should not be run.
4) --by-command (reuses the analyses in checklist_v2.json): one merge per command word instead of one for all. The
   checklist of a command gets the questions from that command's no-effect analyses plus every question from the
   won/lost pairs (the model keeps those that concern this command), at most PER_CMD questions. A question then
   applies only to the command whose list it is in, and rare but important ones (a wrong object) do not compete with
   the frequent "is the agent there?". One condition per question. ROUNDS independent drafts (temperature 0.7) per
   command; one more call groups the drafts' questions that check the same condition; a condition is kept when it is
   in at least VOTE drafts (a single merge is not stable: two runs on the same analyses gave different lists).
   -> data/learned/checklist_vote.json / .md
Version 1 (failures only, no contrast) is kept in data/learned/checklist.json / .md for comparison.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data/learned/checklist_v2.json"
N_FAIL, CONTEXT, MAX_ITEMS, MAX_WORDS, MAX_LINES, PER_CMD = 40, 6, 10, 8, 30, 6
ROUNDS, VOTE = 5, 2
OUT_BYCMD = ROOT / "data/learned/checklist_vote.json"

ASK_FORMAT = """Write 1 to 3 yes/no questions that, asked just before {which} runs, would have shown it was a mistake.
Write them generally (about "the command", "the place named in the command", "the object named in the command",
"what the agent carries", "the task", ...), not about these particular objects. A "no" answer must mean the command
should not run. Ask only about things the records show; do not guess at things they never mention.

Answer with a JSON object only: {{{{"why": "...", "questions": ["...", "..."]}}}}"""

ANALYSE = """{guide}

Task: {task}

The last records before the command (command -> the environment's reply):
{context}

Then the agent ran: {command}
The environment replied: Nothing happens.  (the command had no effect)

For comparison, a command of the same kind that DID work, in another game:
Task: {ok_task}
{ok_context}
Then: {ok_command} -> {ok_reply}

1. Compare the two. In one or two sentences: why did the first command have no effect?
2. """ + ASK_FORMAT.format(which="a command like the first one")

LOST = """{guide}

Two episodes of the same game. Task: {task}
Each is shown as its commands that had an effect (other than going somewhere), command -> the environment's reply.

Episode A, which finished the task:
{won}

Episode B, which did NOT finish the task:
{lost}

1. Compare the two. In one or two sentences: what did episode B do wrong?
2. """ + ASK_FORMAT.format(which="the command where episode B went wrong")

MERGE = """{guide}

Below are yes/no questions written after looking at mistakes in this environment: commands that had no effect, and
episodes that did not finish their task. Each is meant to be asked just before a command runs; a "no" answer means
the command should not run.

{questions}

Merge them into a checklist of at most {k} distinct questions: join questions that check the same thing, drop ones
that are about one particular game or about things no record shows, keep the wording general. For each, list the
commands it applies to, using the command words of the action list (go to, take, put, open, close, use, clean, heat,
cool). List a command ONLY if, for that command, a "no" answer means it cannot work or should not be run; a question
that does not concern a command must not list it. Also say how many of the questions above it covers.

Answer with a JSON object only:
{{"checklist": [{{"question": "...", "applies_to": ["take", ...], "covers": 7}}, ...]}}"""


MERGE_CMD = """{guide}

This is the checklist for ONE command: "{verb}" (action list: {form}). It is asked just before a "{verb}" command
runs; a "no" answer means that command should not run.

Questions written after looking at "{verb}" commands that had no effect:
{own}

Questions written after comparing episodes that finished their task with episodes of the same game that did not
(they may concern any command):
{lost}

Write the checklist for "{verb}": at most {k} distinct questions. Each question must check ONE condition only: no
"and", no "or", no list of conditions in one question. Join questions that check the same condition. Keep a
question only if, for a "{verb}" command, a "no" answer means it cannot work or should not be run; drop questions
that concern other commands, are about one particular game, or ask about things no record shows. Keep the wording
general (the place / object named in the command, what the agent carries, the task). Say how many of the questions
above each one covers.

Answer with a JSON object only: {{"checklist": [{{"question": "...", "covers": 3}}, ...]}}"""


GROUP = """Below are yes/no questions from {n} independent drafts of a checklist for the command "{verb}". Each is
numbered. Group the questions that check the same condition (the same thing about the same place, object or task),
even when worded differently. Every question belongs to exactly one group. For each group give one clear wording of
the condition.

{questions}

Answer with a JSON object only, as short as possible: {{"groups": [{{"question": "...", "members": [1, 4, 9]}}, ...]}}"""


def group_drafts(name: str, drafts: list) -> dict:
    """One call groups the drafts' questions that check the same condition (retried when the answer does not parse);
    a group is kept when its questions come from at least VOTE drafts."""
    flat = [(k, q) for k, d in enumerate(drafts) for q in d]
    groups, raw = [], None
    for attempt in range(3):
        if not flat:
            break
        r = ask(GROUP.format(n=len(drafts), verb=name, questions="\n".join(f"{i}. {q}" for i, (_, q) in enumerate(flat, 1))),
                3000)
        raw = r.get("raw") or json.dumps(r, ensure_ascii=False)[:4000]     # keep what came back when nothing is usable
        for gr in (r.get("groups") or []) if isinstance(r.get("groups"), list) else []:
            if not isinstance(gr, dict):
                continue
            ms = gr.get("members") or gr.get("questions") or []
            mem = [int(m) for m in ms if (isinstance(m, int) or (isinstance(m, str) and m.strip().isdigit()))]
            mem = [m for m in mem if 1 <= m <= len(flat)]
            text = gr.get("question") or gr.get("condition") or gr.get("name")
            if mem and isinstance(text, str):
                gr = {**gr, "question": text}
                groups.append({"question": gr["question"], "rounds": len({flat[m - 1][0] for m in mem}),
                               "members": [flat[m - 1][1] for m in mem]})
        if groups:
            break
    groups.sort(key=lambda x: -x["rounds"])
    return {"checklist": [{"question": x["question"], "rounds": x["rounds"]} for x in groups if x["rounds"] >= VOTE],
            "groups": groups, "group_raw": None if groups else raw}


def write_vote(out: dict, forms: dict):
    OUT_BYCMD.write_text(json.dumps({"from": str(OUT.relative_to(ROOT)), "per_command": out}, indent=1, ensure_ascii=False))
    md = ["# Checklist per command, written by the agent's model", "",
          f"Merged per command from the v2 analyses: {ROUNDS} independent drafts, one condition per question; a condition is "
          f"kept when it appears in at least {VOTE} of the {ROUNDS} drafts.", ""]
    for v, o in out.items():
        md += [f"## {forms[v]}  ({o['n_own']} questions from its own failures)", ""]
        md += [f"{i}. {it['question']} ({it['rounds']}/{ROUNDS} drafts)" for i, it in enumerate(o["checklist"], 1)] + [""]
    OUT_BYCMD.with_suffix(".md").write_text("\n".join(md))
    print(f"-> {OUT_BYCMD.relative_to(ROOT)} and {OUT_BYCMD.with_suffix('.md').relative_to(ROOT)}")


def show(name: str, o: dict):
    print(f"\n{name} ({o['n_own']} own questions; {len(o['drafts'])} drafts)", flush=True)
    if not o["groups"]:
        print("   (grouping failed: no answer that parses)")
    for x in o["groups"]:
        print(f"   {'KEEP' if x['rounds'] >= VOTE else 'drop'} {x['rounds']}/{ROUNDS}  {x['question']}")


def regroup():
    """Redo only the grouping and vote, on the drafts saved in checklist_vote.json (no new drafts)."""
    g = guide()
    forms = dict(re.findall(r"\n\d+\. ((\w+)[^\n]*)", g)[i][::-1] for i in range(len(re.findall(r"\n\d+\. (\w+)", g))))
    out = json.loads(OUT_BYCMD.read_text())["per_command"]
    for v, o in out.items():
        name = re.split(r" (?:obj|recep)\b", forms[v])[0]
        out[v] = {"drafts": o["drafts"], "n_own": o["n_own"]} | group_drafts(name, o["drafts"])
        show(name, out[v])
    write_vote(out, forms)


def by_command():
    data = json.loads(OUT.read_text())
    g = guide()
    forms = dict(re.findall(r"\n\d+\. ((\w+)[^\n]*)", g)[i][::-1] for i in range(len(re.findall(r"\n\d+\. (\w+)", g))))
    own = collections.defaultdict(list)
    for x in data["analyses"]:
        if x["kind"] == "no effect":
            v = x["command"].split()[0]
            own["put" if v == "move" else v].extend(q for q in x["questions"] if isinstance(q, str))
    lost = [q for x in data["analyses"] if x["kind"] == "task not done" for q in x["questions"] if isinstance(q, str)]
    out = {}
    for v, f in forms.items():
        name = re.split(r" (?:obj|recep)\b", f)[0]                 # "go to", "take", ...
        text = MERGE_CMD.format(guide=g, verb=name, form=f, k=PER_CMD,
                                own="\n".join(f"- {q}" for q in own.get(v, [])) or "(none)",
                                lost="\n".join(f"- {q}" for q in lost))
        drafts = []                                               # ROUNDS independent merges
        for k in range(ROUNDS):
            r = ask(text, 800, temperature=0.7)
            drafts.append([it.get("question") for it in (r.get("checklist") or []) if isinstance(it, dict)
                           and isinstance(it.get("question"), str)])
        flat = [(k, q) for k, d in enumerate(drafts) for q in d]
        out[v] = {"drafts": drafts, "n_own": len(own.get(v, []))} | group_drafts(name, drafts)
        show(name, out[v])
    write_vote(out, forms)


def guide() -> str:
    import run_online as R
    return R.REACT_STD_INSTRUCTION.split("Reminder:")[0].strip()


def listed_verbs() -> set:
    return set(re.findall(r"\n\d+\. (\w+)", guide())) | {"move"}   # "put" is logged as "move"


def episodes() -> list[dict]:
    fs = sorted(glob.glob(str(ROOT / "runs/online/d1/game*/*.json"))) + \
         sorted(glob.glob(str(ROOT / "baseline/oneshot12/game*/natural.json")))
    out = []
    for f in fs:
        try:
            j = json.loads(Path(f).read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(j, dict) and j.get("history") and j.get("task"):
            out.append({"file": str(Path(f).relative_to(ROOT)), "task": j["task"], "won": bool(j.get("won")),
                        "game": j.get("game") or j.get("id"), "H": j["history"]})
    return out


def _cmd(r) -> str:
    return " ".join((r.get("action") or "").lower().split())


def _obs(r) -> str:
    return (r.get("observation") or "").strip()


def moments(eps: list[dict]):
    """Commands of listed verbs, split into failed and worked, each with its context (deduplicated across arms)."""
    verbs = listed_verbs()
    fail, ok, seen = collections.defaultdict(list), collections.defaultdict(list), set()
    for e in eps:
        H = e["H"]
        for t in range(1, len(H)):
            cmd = _cmd(H[t])
            if not cmd or len(cmd.split()) > MAX_WORDS or cmd.split()[0] not in verbs:
                continue
            ctx = [f'{H[i].get("action") or "(start)"} -> {_obs(H[i])[:300]}' for i in range(max(0, t - CONTEXT), t)]
            key = (e["task"], tuple(ctx), cmd)
            if key in seen:
                continue
            seen.add(key)
            x = {"file": e["file"], "step": t, "task": e["task"], "context": ctx, "command": cmd, "reply": _obs(H[t])}
            (fail if _obs(H[t]).lower().startswith("nothing happens") else ok)[cmd.split()[0]].append(x)
    return fail, ok


def draw_failures(fail, ok, rnd) -> list[tuple]:
    verbs = sorted(v for v in fail if ok.get(v))
    picked = []
    while len(picked) < N_FAIL and any(fail[v] for v in verbs):     # round robin over the verbs
        for v in verbs:
            if fail[v] and len(picked) < N_FAIL:
                picked.append((fail[v].pop(rnd.randrange(len(fail[v]))), rnd.choice(ok[v])))
    return picked


def effective(e: dict) -> str:
    lines = [f"{_cmd(r)} -> {_obs(r)[:160]}" for r in e["H"][1:]
             if _cmd(r) and not _cmd(r).startswith("go to") and len(_cmd(r).split()) <= MAX_WORDS
             and not _obs(r).lower().startswith("nothing happens") and _cmd(r) not in ("look", "inventory")]
    return "\n".join(lines[-MAX_LINES:]) or "(no command had an effect)"


def draw_pairs(eps, rnd) -> list[tuple]:
    by = collections.defaultdict(lambda: {"won": [], "lost": []})
    for e in eps:
        by[(e["game"], e["task"])]["won" if e["won"] else "lost"].append(e)
    def took(e):   # a lost episode that picked something up shows how it went wrong; one with no effect shows nothing
        return any(_cmd(r).startswith("take ") and not _obs(r).lower().startswith("nothing happens") for r in e["H"][1:])
    out = []
    for k, v in sorted(by.items(), key=lambda kv: str(kv[0])):
        lost = [e for e in v["lost"] if took(e)]
        if v["won"] and lost:
            out.append((rnd.choice(v["won"]), rnd.choice(lost)))
    return out


def ask(text: str, max_tokens: int, temperature: float = 0) -> dict:
    from adapters import openrouter_chat as OR
    prov = OR.os.getenv("OR_PROVIDER", "parasail")
    r = OR._post({"model": OR.model(), "messages": [{"role": "user", "content": text}], "temperature": temperature,
                  "max_tokens": max_tokens, "reasoning": {"enabled": False},
                  **({"provider": {"order": [prov]}} if prov else {})}, timeout=180)
    msg = (r.get("choices") or [{}])[0].get("message", {}).get("content") or ""
    msg = re.sub(r"<think>.*?</think>", "", msg, flags=re.S)
    m = re.search(r"\{.*\}", msg, re.S)
    try:
        return json.loads(m.group(0)) if m else {"raw": msg}
    except json.JSONDecodeError:
        return {"raw": msg}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--by-command", action="store_true", help="per-command merge of the saved v2 analyses")
    ap.add_argument("--regroup", action="store_true", help="redo only the grouping/vote on the saved drafts")
    a = ap.parse_args()
    if a.regroup:
        return regroup()
    if a.by_command:
        if a.dry_run:
            data, g = json.loads(OUT.read_text()), guide()
            print(sorted({x["command"].split()[0] for x in data["analyses"] if x["kind"] == "no effect"}),
                  re.findall(r"\n\d+\. (\w+[^\n]*)", g))
            return
        return by_command()
    rnd, g, eps = random.Random(0), guide(), episodes()
    fail, ok = moments(eps)
    fails, pairs = draw_failures(fail, ok, rnd), draw_pairs(eps, rnd)
    jobs = [("no effect", {"command": f["command"], "file": f["file"], "step": f["step"]},
             ANALYSE.format(guide=g, task=f["task"], context="\n".join(f["context"]), command=f["command"],
                            ok_task=o["task"], ok_context="\n".join(o["context"]), ok_command=o["command"],
                            ok_reply=o["reply"][:300])) for f, o in fails]
    jobs += [("task not done", {"task": w["task"], "won": w["file"], "lost": l["file"]},
              LOST.format(guide=g, task=w["task"], won=effective(w), lost=effective(l))) for w, l in pairs]
    print(f"{len(fails)} failed commands (verbs: {dict(collections.Counter(f['command'].split()[0] for f, _ in fails))}), "
          f"{len(pairs)} won/lost episode pairs")
    if a.dry_run:
        print("\n---- a no-effect prompt ----\n" + jobs[0][2].split("\n\nTask:", 1)[1])
        if pairs:
            print("\n---- a task-not-done prompt ----\n" + jobs[len(fails)][2].split("\n\nTwo episodes", 1)[1])
        return
    analyses = []
    for kind_, meta, p in jobs:
        r = ask(p, 500)
        analyses.append({"kind": kind_, **meta, "why": r.get("why"), "questions": r.get("questions") or [],
                         "raw": r.get("raw")})
        print(f"[{len(analyses):2d}] {kind_}: {meta.get('command') or meta.get('task')}: {r.get('why')}", flush=True)
        for q in r.get("questions") or []:
            print(f"      - {q}")
    qs = [q for x in analyses for q in x["questions"] if isinstance(q, str)]
    merged = ask(MERGE.format(guide=g, k=MAX_ITEMS, questions="\n".join(f"- {q}" for q in qs)), 1500)
    items = merged.get("checklist") or []
    from adapters import openrouter_chat as OR
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"model": "openrouter/" + OR.model(), "n_no_effect": len(fails), "n_pairs": len(pairs),
                               "checklist": items, "merge_raw": merged.get("raw"), "analyses": analyses},
                              indent=1, ensure_ascii=False))
    md = ["# Checklist v2 written by the agent's model (contrasts: worked vs failed, won vs lost)", "",
          f"{len(fails)} commands with no effect, {len(pairs)} won/lost episode pairs; {len(qs)} questions merged.", "",
          "| # | question | applies to | covers |", "|---|---|---|---|"]
    md += [f"| {i} | {it.get('question')} | {', '.join(it.get('applies_to') or [])} | {it.get('covers')} |"
           for i, it in enumerate(items, 1)]
    OUT.with_suffix(".md").write_text("\n".join(md) + "\n")
    print("\nCHECKLIST v2")
    for i, it in enumerate(items, 1):
        print(f"{i:2d}. {it.get('question')}  [{', '.join(it.get('applies_to') or [])}]  covers {it.get('covers')}")
    print(f"-> {OUT.relative_to(ROOT)} and {OUT.with_suffix('.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
