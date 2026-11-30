"""The agent's own model (qwen/qwen3.5-9b on OpenRouter) as a stand-in for Jev's System One endpoint.

Same interface as run_online.JevPlaces: ask(state, questions) -> {"answers": {id: answer}}, where a "noul" (yes/no)
question gets {"noul": 1.0 or 0.0} and a "choice" question gets {"choice": label}; `model` names it in the answer
cache and `calls` holds the transport log. Every question of one call goes in one prompt; the model answers with a
JSON object. A question it leaves out (or answers with a label that is not offered) is left out of the answers, as an
unusable Jev answer is, and the callers treat it the same way (no / none).
Used by run_online.py --reader qwen / --checker qwen and scripts/check_checklist.py --checker qwen.
"""
from __future__ import annotations

import json
import re
import time

from adapters import openrouter_chat as OR

PROMPT = """You answer short questions about a record from a text household game. Use only what is given below.

{state}

Questions:
{questions}

Answer with a JSON object only, with every question id as a key: "yes" or "no" for a yes/no question, and for a
choice question exactly one of its option labels (the text in quotes)."""


class QwenSystemOne:
    def __init__(self, timeout: float = 180):
        self.model = "openrouter/" + OR.model()
        self.timeout, self.calls = timeout, []

    @staticmethod
    def render(state: dict, questions: dict) -> str:
        lines = []
        for qid, q in questions.items():
            if q.get("type") == "choice":
                opts = "; ".join(f'"{k}" = {v}' for k, v in (q.get("criteria") or {}).items())
                lines.append(f"- {qid} (choose one): {q.get('instructions')}\n  options: {opts}")
            else:
                lines.append(f"- {qid} (yes/no): {q.get('instructions')}")
        st = json.dumps(state, ensure_ascii=False, indent=1)
        return PROMPT.format(state=st, questions="\n".join(lines))

    @staticmethod
    def parse(text: str, questions: dict) -> dict:
        text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
        m = re.search(r"\{.*\}", text, re.S)
        try:
            raw = json.loads(m.group(0)) if m else {}
        except json.JSONDecodeError:
            raw = {}
        out = {}
        for qid, q in questions.items():
            v = raw.get(qid)
            if not isinstance(v, str):
                continue
            v = v.strip()
            if q.get("type") == "choice":
                labels = list(q.get("criteria") or {})
                hit = v if v in labels else next((l for l in labels if l.lower() == v.lower().strip('"')), None)
                if hit is not None:
                    out[qid] = {"choice": hit}
            elif v.lower() in ("yes", "no"):
                out[qid] = {"noul": 1.0 if v.lower() == "yes" else 0.0}
        return out

    def ask(self, state: dict, questions: dict) -> dict:
        prov = OR.os.getenv("OR_PROVIDER", "parasail")
        prompt = self.render(state, questions)
        t, answers, usage = time.time(), {}, {}
        for attempt in range(2):                     # one retry when the answer does not parse at all
            r = OR._post({"model": OR.model(), "messages": [{"role": "user", "content": prompt}], "temperature": 0,
                          "max_tokens": 120 + 40 * len(questions), "reasoning": {"enabled": False},
                          **({"provider": {"order": [prov]}} if prov else {})}, timeout=self.timeout)
            usage = r.get("usage") or {}
            answers = self.parse((r.get("choices") or [{}])[0].get("message", {}).get("content") or "", questions)
            if answers:
                break
        self.calls.append({"ok": True, "attempts": attempt + 1, "seconds": round(time.time() - t, 3),
                           "input_tokens": usage.get("prompt_tokens"), "answered": len(answers),
                           "asked": len(questions)})
        return {"answers": answers}
