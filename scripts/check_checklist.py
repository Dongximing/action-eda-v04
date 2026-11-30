#!/usr/bin/env python3
"""Step 2 of the checklist route: test the model-written checklist on training games and keep the questions the
records support. Local only (Jev); no API key.

  python3 scripts/check_checklist.py ask      # Jev answers each command's checklist on the read training records
  python3 scripts/check_checklist.py score    # -> data/learned/checklist_checked.json / .md
  add --qwen to both: qwen3.5-9b answers, on the readings of learn_rules.py read --qwen
                      (-> checklist_answers_qwen.jsonl, data/learned/checklist_checked_qwen.json / .md)

Inputs: data/learned/checklist_vote.json (step 1: per command, the drafts and their grouped questions) and
runs/online/analysis/rule_readings.jsonl (learn_rules.py read: each training record with the notebook before it,
read by Jev: where the agent is, what it carries, places read as closed, where the named objects were last seen).
Candidates for a command: every grouped question when grouping worked (kept or not by the vote: the data decides),
else every distinct question of its drafts.
Ask: for each record of a listed command, Jev gets the task, the command and the notebook, and answers every
candidate question of that command (yes/no). "no" means: the checklist says do not run it.
Score, per (command, question), with two signals the environment gives without any rule:
  false alarm  "no" on a command that worked in an episode that finished its task (it should have run)
  catch        "no" on a command that had no effect, or on one that worked in an episode that did not finish its
               task (it may be where the episode went wrong: e.g. a wrong object, which "Nothing happens" never shows)
At most CAP records per command are checked (for speed), half of them commands that had no effect when there are
enough. A question is kept when it said "no" to at least MIN_NO records, its false-alarm rate (false alarms / commands that
worked in finished episodes) is at most MAX_FA, and it caught at least MIN_CATCH.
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
VOTE = ROOT / "data/learned/checklist_vote.json"
READINGS = ROOT / "runs/online/analysis/rule_readings.jsonl"
ANSWERS = ROOT / "runs/online/analysis/checklist_answers.jsonl"
OUT = ROOT / "data/learned/checklist_checked.json"
MIN_NO, MAX_FA, MIN_CATCH = 3, 0.10, 2
QWEN = "--qwen" in sys.argv          # qwen3.5-9b reads (learn_rules.py read --qwen) and answers; separate files
if QWEN:
    READINGS = READINGS.with_name("rule_readings_qwen.jsonl")
    ANSWERS = ANSWERS.with_name("checklist_answers_qwen.jsonl")
    OUT = OUT.with_name("checklist_checked_qwen.json")
    CAP = 60                         # qwen answers in parallel, so more records per command are checked
CAP = 30          # records checked per command at most: half that had no effect, the rest that worked (seeded)


def verb(command: str) -> str:
    v = (command.split() or [""])[0]
    return {"move": "put", "go": "go"}.get(v, v)


def candidates() -> dict:
    per = json.loads(VOTE.read_text())["per_command"]
    out = {}
    for v, o in per.items():
        qs = [g["question"] for g in o.get("groups") or []] or \
             list(dict.fromkeys(q for d in o.get("drafts") or [] for q in d))
        out[v] = [q for q in dict.fromkeys(qs) if isinstance(q, str) and q.strip()]
    return out


def notebook(x: dict) -> dict:
    """The same notebook as the test arm (dep_graph_jev.notebook_for), from a training record's reading."""
    from dep_graph_jev import notebook_for
    b = x["before"]
    closed = {p: (True, None) for p in b["closed"]} | {p: (False, None) for p in b.get("open") or []}
    return notebook_for(list(dict.fromkeys(x.get("args") or [])), b["at"], b["holding"], closed, x.get("seen") or {})


def ask():
    import run_online as R
    cands = candidates()
    rows = [json.loads(l) for l in open(READINGS)]
    done = {(json.loads(l)["traj"], json.loads(l)["step"]) for l in open(ANSWERS)} if ANSWERS.exists() else set()
    todo = [x for x in rows if verb(x["command"]) in cands and cands[verb(x["command"])] and len(x["command"].split()) <= 8
            and (x["traj"], x["step"]) not in done]
    import random
    rnd, by = random.Random(0), collections.defaultdict(list)
    for x in todo:
        by[verb(x["command"])].append(x)
    todo = []
    for v, xs in by.items():                      # at most CAP per command, failures first up to half of it
        fail, ok = [x for x in xs if not x["worked"]], [x for x in xs if x["worked"]]
        rnd.shuffle(fail), rnd.shuffle(ok)
        f = fail[:max(CAP // 2, CAP - len(ok))]
        todo += f + ok[:CAP - len(f)]
    print(f"{len(todo)} records to check ({len(done)} done); questions per command: "
          f"{ {v: len(q) for v, q in cands.items()} }", flush=True)
    import threading
    from concurrent.futures import ThreadPoolExecutor
    local, write, t0, count = threading.local(), threading.Lock(), time.time(), [0]

    def client():
        if not hasattr(local, "c"):
            if QWEN:
                from adapters.qwen_systemone import QwenSystemOne
                local.c = QwenSystemOne()
            else:
                local.c = R.JevPlaces("http://127.0.0.1:8000/v1/systemone", "OneJev1.6-4B", timeout=300)
        return local.c

    def job(x):
        qs = cands[verb(x["command"])]
        state = {"task": x["task"], "command": x["command"], "notebook": notebook(x)}
        from dep_graph_jev import ANSWER_OPTS, _choice, checklist_questions   # the same questions as the test arm
        r = client().ask(state, checklist_questions(qs))
        a = (r or {}).get("answers", {})
        label = {q: _choice(a.get(f"q{k}"), list(ANSWER_OPTS)) for k, q in enumerate(qs)}
        with write, open(ANSWERS, "a") as fh:
            fh.write(json.dumps({"traj": x["traj"], "step": x["step"], "verb": verb(x["command"]),
                                 "answer": label}) + "\n")
            count[0] += 1
            if count[0] % 25 == 0:
                print(f"  {count[0]}/{len(todo)} in {time.time() - t0:.0f}s", flush=True)

    with ThreadPoolExecutor(8 if QWEN else 1) as ex:
        list(ex.map(job, todo))


def won_of(traj: str) -> bool:
    try:
        return bool(json.loads((ROOT / traj).read_text()).get("won"))
    except (OSError, json.JSONDecodeError):
        return False


def score():
    rows = {(x["traj"], x["step"]): x for x in map(json.loads, open(READINGS))}
    won = {t: won_of(t) for t in {k[0] for k in rows}}
    stats = collections.defaultdict(lambda: {"asked": 0, "no": 0, "fa": 0, "ok_in_won": 0, "catch": 0,
                                             "no_on_failed": 0, "no_on_lost_worked": 0})
    for a in map(json.loads, open(ANSWERS)):
        x = rows.get((a["traj"], a["step"]))
        if not x:
            continue
        good = x["worked"] and won[x["traj"]]
        for q, lab in a["answer"].items():
            if lab is None:
                continue
            s = stats[(a["verb"], q)]
            s["asked"] += 1
            s["ok_in_won"] += good
            if lab == "no":                     # only "no" stops a command; "not shown" lets it run
                s["no"] += 1
                if good:
                    s["fa"] += 1
                elif not x["worked"]:
                    s["catch"] += 1
                    s["no_on_failed"] += 1
                else:
                    s["catch"] += 1
                    s["no_on_lost_worked"] += 1
    per = collections.defaultdict(list)
    for (v, q), s in stats.items():
        fa_rate = s["fa"] / s["ok_in_won"] if s["ok_in_won"] else None
        s.update(question=q, fa_rate=fa_rate,
                 kept=s["no"] >= MIN_NO and fa_rate is not None and fa_rate <= MAX_FA and s["catch"] >= MIN_CATCH)
        per[v].append(s)
    for v in per:
        per[v].sort(key=lambda s: (not s["kept"], -(s["catch"])))
    OUT.write_text(json.dumps({"min_no": MIN_NO, "max_false_alarm": MAX_FA, "min_catch": MIN_CATCH,
                               "per_command": per}, indent=1, ensure_ascii=False))
    md = ["# Checklist checked on training games", "",
          f"Kept: said no at least {MIN_NO} times, false alarms (no on a command that worked in a finished episode) at "
          f"most {MAX_FA:.0%} of such commands, at least {MIN_CATCH} catches.", ""]
    for v, ss in per.items():
        md += [f"## {v}", "", "| kept | question | no | false alarms | catches (no effect / lost episode) |",
               "|---|---|---|---|---|"]
        md += [f"| {'✅' if s['kept'] else '—'} | {s['question']} | {s['no']}/{s['asked']} | {s['fa']}/{s['ok_in_won']}"
               f" | {s['catch']} ({s['no_on_failed']} / {s['no_on_lost_worked']}) |" for s in ss] + [""]
    OUT.with_suffix(".md").write_text("\n".join(md))
    for v, ss in per.items():
        print(f"\n{v}")
        for s in ss:
            fa = f"{s['fa']}/{s['ok_in_won']}"
            print(f"  {'KEEP' if s['kept'] else 'drop'}  no {s['no']:3d}/{s['asked']:3d}  false alarm {fa:>7s}  "
                  f"catch {s['catch']:3d}  {s['question']}")
    print(f"-> {OUT.relative_to(ROOT)} and {OUT.with_suffix('.md').relative_to(ROOT)}")


if __name__ == "__main__":
    {"ask": ask, "score": score}[sys.argv[1]]()
