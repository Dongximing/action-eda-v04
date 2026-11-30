#!/usr/bin/env python3
"""TextCraft (Prasad et al., ADaPT; packaged by the StateAct authors: pip install textcraft) with the same agent as
the ALFWorld runs: qwen/qwen3.5-9b on OpenRouter, standard ReAct (Thought/Action), temperature 0, reasoning off,
1536-token outputs, fixed provider route, no answer reuse.

  .venv-textcraft/bin/python scripts/run_textcraft.py --out runs/textcraft/react_v2 --seeds 0-199
  .venv-textcraft/bin/python scripts/run_textcraft.py --out runs/textcraft/react_v2 --seeds 0-19 --workers 8

Test games are seeds 0-199 (the ADaPT / StateAct test set size). The one demonstration in the prompt is seed 200,
solved by the recipe list of its opening and checked step by step in the environment (see DEMO), so no test game is
seen. One record per game: <out>/s<seed>.json (task, opening, every model output, command, reply), and summary.json.

Prompt: the same layout as the ALFWorld ReAct baseline (react_std_prompt: instruction, one example, the task; then
the model's outputs and "Observation: ..." turns). An output with no "Action:" line gets the MPO error reply and
counts as a step. The game ends when the goal item is crafted (the environment's reward) or after --max-steps.
Workaround: textcraft 0.0.3's default data path is a context manager on current Python; the path is passed in.
"""
from __future__ import annotations

import argparse
import importlib.resources
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

INSTRUCTION = (
    "Craft an item in a text crafting game. At the start you are given a list of crafting commands and a goal item. "
    "For each of your turns you will be given the observation of the last turn. You should first think about the "
    "current condition and plan for your future actions, and then output your action in this turn. Your output must "
    "strictly follow this format:\"Thought: your thoughts.\\n Action: your next action\".\n"
    "The available actions are:\n1. get <count> <item>\n2. craft <count> <item> using <count> <item>, <count> <item>, ...\n"
    "3. inventory\n"
    "Only base items can be obtained with get; every other item has to be crafted with one of the listed crafting "
    "commands, with the counts as listed (to make more, run the command again). An ingredient in a listed command "
    "can be a group name such as planks or logs: in your command, name the item of that group you have, e.g. "
    "oak planks for planks. If the environment says \"Could not ...\", the previous action had no effect and you "
    "should try something else.")
PROMPT_VERSION = 2   # 1 (runs/textcraft/react, 20 games): said "written exactly as listed", wrong for group names
STOP = ["\nObservation:", "\nTask:", "\n---"]
ERROR_REPLY = "Observation: Error Input. Your input must contains 'Action: '"
DEMO_SEED = 200
DEMO = [
    ("The goal is yellow terracotta. The command craft 8 yellow terracotta using 8 terracotta, 1 yellow dye makes it. "
     "Terracotta has no crafting command, so it is a base item I can get. Yellow dye is made from 1 sunflower. "
     "First I get 8 terracotta.", "get 8 terracotta", "Got 8 terracotta"),
    ("Now I need 1 yellow dye. Sunflower has no crafting command, so I get 1 sunflower.", "get 1 sunflower",
     "Got 1 sunflower"),
    ("I craft yellow dye from the sunflower.", "craft 2 yellow dye using 1 sunflower", "Crafted 2 minecraft:yellow_dye"),
    ("I have 8 terracotta and 2 yellow dye, enough for yellow terracotta.",
     "craft 8 yellow terracotta using 8 terracotta, 1 yellow dye", "Crafted 8 minecraft:yellow_terracotta"),
]


def make_env():
    import textcraft.crafting_tree as CT
    from textcraft.env import TextCraft
    CT.print = lambda *a, **k: None      # silence its "Wrong Item Count for: ..." debug line (the reply says it)
    return TextCraft(minecraft_dir=str(importlib.resources.files("textcraft") / "data"))


def demo_text() -> str:
    env = make_env()
    opening, _ = env.reset(seed=DEMO_SEED)
    lines = [opening]
    for thought, action, reply in DEMO:
        obs = env.step(action)[0]
        if obs != reply:
            raise RuntimeError(f"demonstration step {action!r} now replies {obs!r}, not {reply!r}")
        lines += [f"Thought: {thought}\nAction: {action}", f"Observation: {obs}"]
    return "\n".join(lines)


def prompt(task_opening: str) -> str:
    return (f"{INSTRUCTION}\n---\nHere is an example.\n\n{demo_text()}\n---\n\n"
            f"Now, it's your turn and here is the task.\n{task_opening}")


def parse_action(output: str) -> str | None:
    m = re.findall(r"Action:\s?(.*)", (output or "").strip(), re.DOTALL)
    if not m:
        return None
    action = " ".join(m[0].split())
    return action or None


def ask_actor(messages: list, max_tokens: int) -> tuple[str, dict]:
    from adapters import openrouter_chat as OR
    route = os.getenv("OR_PROVIDER", "parasail")
    payload = {"model": OR.model(), "messages": messages, "temperature": 0, "max_tokens": max_tokens, "stop": STOP,
               "reasoning": {"enabled": False},
               "provider": {"require_parameters": True, **({"only": [route], "allow_fallbacks": False} if route else {})}}
    r = OR._post(payload, timeout=180)
    choice = (r.get("choices") or [{}])[0]
    return (choice.get("message") or {}).get("content") or "", r.get("usage") or {}


def play(seed: int, max_steps: int, max_tokens: int) -> dict:
    env = make_env()
    opening, _ = env.reset(seed=seed)
    msgs = [{"role": "user", "content": prompt(opening)}]
    history, won, end, usage = [], False, "step_limit", []
    for step in range(1, max_steps + 1):
        out, u = ask_actor(msgs, max_tokens)
        usage.append(u)
        action = parse_action(out)
        if action is None:
            obs, reply = None, ERROR_REPLY
        else:
            obs, reward, terminated, truncated, _ = env.step(action)
            reply = f"Observation: {obs}"
            won = won or reward > 0
        history.append({"step": step, "output": out, "action": action, "observation": obs})
        msgs += [{"role": "assistant", "content": out}, {"role": "user", "content": reply}]
        if won:
            end = "success"
            break
    return {"seed": seed, "goal": env.goal, "opening": opening, "won": won, "steps": len(history), "end": end,
            "history": history, "usage": usage}


def seeds_of(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    if DEMO_SEED in out:
        raise SystemExit(f"seed {DEMO_SEED} is the demonstration; leave it out")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", default="0-199")
    ap.add_argument("--max-steps", type=int, default=40)
    ap.add_argument("--max-tokens", type=int, default=1536)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    config = {"env": "textcraft 0.0.3", "agent": "react", "prompt_version": PROMPT_VERSION, "seeds": a.seeds, "max_steps": a.max_steps,
              "max_tokens": a.max_tokens, "demo_seed": DEMO_SEED, "route": os.getenv("OR_PROVIDER", "parasail")}
    (out / "run_config.json").write_text(json.dumps(config, indent=1))
    todo = [s for s in seeds_of(a.seeds) if not (out / f"s{s}.json").exists()]     # rerun resumes
    print(f"{len(todo)} games to play -> {out}", flush=True)
    lock, t0 = threading.Lock(), time.time()

    def job(s):
        try:
            r = play(s, a.max_steps, a.max_tokens)
        except Exception as e:                       # one failed game does not stop the others; rerun resumes it
            with lock:
                print(f"s{s}: FAILED {type(e).__name__}: {e}", flush=True)
            return
        (out / f"s{s}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
        with lock:
            print(f"s{s}: {'WIN ' if r['won'] else 'lost'} in {r['steps']} steps ({r['goal']}) [{time.time() - t0:.0f}s]",
                  flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(job, todo))
    res = [json.loads(f.read_text()) for f in sorted(out.glob("s*.json"))]
    won = sorted(r["seed"] for r in res if r["won"])
    summary = {"games": len(res), "won": len(won), "won_seeds": won,
               "lost_seeds": sorted(r["seed"] for r in res if not r["won"])}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(f"won {len(won)}/{len(res)} -> {out / 'summary.json'}")


if __name__ == "__main__":
    main()
