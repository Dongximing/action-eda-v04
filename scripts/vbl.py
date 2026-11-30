"""Verify-Backtrack Loop (VBL; Liu et al., arXiv 2610.41564v1), reimplemented for ALFWorld from the paper.

No code was released and the paper shows no Verify / Diagnose prompt text for ALFWorld (only the JSON schemas,
the household rules and AppWorld's instruction excerpts), so the prompt wording below is ours; everything the paper
does specify is followed:
  - one model plays every role; Verify and Diagnose are side calls, never appended to the executor's dialogue (App. D);
  - goal stack S = [g0], g0 = the task; node: description, parent, consecutive failures n_err, retries n, proposed
    prerequisites P, failed mark (Sec. 3.2, Alg. B.1);
  - Verify only when `due` (start, goal activation after Push / Pop / BacktrackTo, every failed action, a material
    state change), output {alignment, readiness, prerequisite, evidence} (App. D); routing: complete -> Summarize,
    Pop; misaligned -> Summarize, BacktrackTo parent; blocked with an admissible prerequisite -> Push, the action is
    withheld; unknown / blocked without one -> the executor acts (Sec. 3.3); at the root alignment is trivial;
  - Diagnose when n_err(g) >= K = 2, output {type, precondition, reason}; MISSING_PRECOND with an admissible
    prerequisite -> Push; TRANSIENT with n(g) < N_max -> retry; otherwise mark failed, BacktrackTo parent; n_err
    reset; vague proposals count as TRANSIENT (Table 1, App. D);
  - admissible prerequisite: a concrete command (ALFWorld: "go to desk 1", "open fridge 1"), not in P(g), not on the
    stack, depth <= D_max = 6, fewer than L_push = 4 pushes from g (1 at the root); L_bt = 3 backtracks per target;
    N_max = 8; at most 2B = 100 model calls per episode, executor included (Table C.1);
  - the executor keeps the unchanged ReAct instruction and examples; while a non-root goal is active its latest
    observation gets "Current subgoal focus: <goal>" (Sec. F.3), plus the few episode-buffer records that match
    the goal (Retrieve, App. E);
  - temperature 0; Verify at most 200 output tokens, Diagnose 300 (App. G).
Our choices where the paper is silent: a failed action is one answered "Nothing happens."; a material state change
is an action with an effect other than going somewhere or looking (take, put, open, close, use, clean, heat, cool);
a subgoal that is a command is complete when that command ran with an effect; Summarize / Update write the buffer
record directly (goal, action, outcome, attribution, recovery) instead of asking the model; Retrieve returns at most
2 records whose goal text is the active goal's.
"""
from __future__ import annotations

import json
import re

ENT = r"[a-z]+ \d+"
K, N_MAX, D_MAX, L_PUSH, L_PUSH_ROOT, L_BT = 2, 8, 6, 4, 1, 3
VERIFY_TOKENS, DIAGNOSE_TOKENS = 200, 300
CMD = re.compile(rf"^(go to {ENT}|open {ENT}|close {ENT}|take {ENT} from {ENT}|(?:put|move) {ENT} (?:in/on|in|on|to) {ENT}"
                 rf"|use {ENT}|clean {ENT} with {ENT}|heat {ENT} with {ENT}|cool {ENT} with {ENT}|examine {ENT})$")
MATERIAL = re.compile(r"^(take|put|move|open|close|use|clean|heat|cool)\b")

VERIFY_ROOT = (
    "You check an agent in a household text game before it acts. The task is the ROOT goal. Decide whether the task "
    "is already complete, and whether one specific prerequisite is missing before the agent can make progress now. "
    "readiness=blocked ONLY when one specific, concrete command must come first (for example: go to desk 1, open "
    "fridge 1); never propose vague steps such as searching everywhere or exploring. The prerequisite must be one "
    "admissible command with exact object and receptacle names seen in the game, and different from the task.\n"
    'Answer only JSON: {"alignment": "aligned", "readiness": "ready|blocked|unknown", '
    '"prerequisite": "<one command if blocked, else empty>", "evidence": "<brief>"}. Use "complete" as alignment '
    "only if the game's replies show the task is done.")
VERIFY_SUB = (
    "You check an agent in a household text game before it acts. The TOP goal of the goal stack is what the agent "
    "is working on now; it was set up to serve the goal below it. Decide: alignment = complete if the game's replies "
    "show the TOP goal is achieved; misaligned if pursuing it no longer serves its parent goal; aligned otherwise. "
    "readiness = blocked ONLY for one specific missing prerequisite that must come first (for example: go to desk 1, "
    "open fridge 1); never propose vague explore steps. The prerequisite must be one admissible command with exact "
    "names seen in the game, and different from the TOP goal.\n"
    'Answer only JSON: {"alignment": "aligned|misaligned|complete", "readiness": "ready|blocked|unknown", '
    '"prerequisite": "<one command if blocked, else empty>", "evidence": "<brief>"}.')
DIAGNOSE = (
    "The TOP goal of an agent in a household text game failed twice in a row (the game answered \"Nothing "
    "happens.\"). Classify the cause: MISSING_PRECOND (a specific state must be obtained first; give it as one "
    "concrete admissible command with exact names seen in the game, e.g. go to sinkbasin 1, open fridge 1), "
    "WRONG_DECOMPOSITION (this goal does not serve the task as set up), TRANSIENT (a slip worth retrying; vague "
    "proposals such as searching around count here), or UNRECOVERABLE.\n"
    'Answer only JSON: {"type": "MISSING_PRECOND|WRONG_DECOMPOSITION|TRANSIENT|UNRECOVERABLE", '
    '"precondition": "<one command if MISSING_PRECOND, else empty>", "reason": "<brief>"}.')


def norm(a: str) -> str:
    a = " ".join((a or "").lower().strip().rstrip(".").split())
    m = re.match(r"put\s+(.*?)\s+(?:in/on|in|on)\s+(.*)$", a)
    return f"move {m.group(1)} to {m.group(2)}" if m else a


def parse_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        v = json.loads(m.group(0))
        return v if isinstance(v, dict) else {}
    except json.JSONDecodeError:
        return {}


class Goal:
    def __init__(self, text: str, parent: "Goal | None"):
        self.text, self.parent = text, parent
        self.n_err = self.n = self.pushes = self.backtracks = 0
        self.proposed: set = set()
        self.failed = False

    def depth(self) -> int:
        return 0 if self.parent is None else 1 + self.parent.depth()


class VBL:
    def __init__(self, task: str, opening: str, ask, max_steps: int = 50):
        """ask(role, system, user, max_tokens) -> text; one call to the same model as the executor."""
        self.task, self.ask, self.max_steps = task, ask, max_steps
        self.stack = [Goal(task, None)]
        self.due = True
        self.buffer: list = []
        self.calls = 0              # controller calls; executor calls are counted by the caller
        self.seen_text = (opening or "").lower()
        self.focus: dict = {}       # record index -> focus text shown after that record's observation
        self.events: list = []
        self.done = 0               # records already processed

    # ------------------------------------------------------------------ helpers
    @property
    def top(self) -> Goal:
        return self.stack[-1]

    def budget_ok(self, steps_done: int) -> bool:
        """2B calls per episode, executor included: the executor needs at most B, so the controller gets B."""
        return self.calls < self.max_steps

    def admissible(self, p: str, g: Goal) -> bool:
        p = norm(p)
        if not p or not CMD.match(p) or p in g.proposed or p == norm(g.text):
            return False
        if any(norm(x.text) == p for x in self.stack):
            return False
        if g.depth() + 1 > D_MAX or g.pushes >= (L_PUSH_ROOT if g.parent is None else L_PUSH):
            return False
        return all(e in self.seen_text for e in re.findall(ENT, p))

    def view(self, hist: list, upto: int) -> str:
        stack = "\n".join(f"{'TOP ' if i == len(self.stack) - 1 else ''}[{i}] {g.text}"
                          for i, g in enumerate(self.stack))
        recent = "\n".join(f"{i}. {hist[i]['action']} -> {(hist[i]['observation'] or '').strip()}"
                           for i in range(max(1, upto - 7), upto + 1))
        notes = "\n".join(f"- {r['goal']}: {r['action']} -> {r['outcome']} ({r['attribution']})"
                          for r in self.retrieve(self.top)) or "(none)"
        return (f"Task: {self.task}\nOpening: {hist[0]['observation'].strip()}\nGoal stack (top = current focus):\n"
                f"{stack}\nRecent steps:\n{recent or '(none yet)'}\nNotes from this episode:\n{notes}")

    def retrieve(self, g: Goal) -> list:
        return [r for r in self.buffer if r["goal"] == g.text][-2:]

    def record(self, g: Goal, hist: list, i: int, attribution: str, recovery: str) -> None:
        self.buffer.append({"goal": g.text, "action": hist[i]["action"] if i else "",
                            "outcome": (hist[i]["observation"] or "").strip()[:120] if i else "",
                            "attribution": attribution, "recovery": recovery})

    def push(self, p: str, step: int, why: str) -> None:
        g = self.top
        g.proposed.add(norm(p))
        g.pushes += 1
        self.stack.append(Goal(norm(p), g))
        self.due = True
        self.events.append({"step": step, "type": "push", "goal": norm(p), "why": why})

    def pop(self, step: int, why: str) -> None:
        if len(self.stack) > 1:
            g = self.stack.pop()
            self.due = True
            self.events.append({"step": step, "type": "pop", "goal": g.text, "why": why})

    def backtrack(self, step: int, why: str) -> None:
        g = self.top
        if g.parent is None:
            self.events.append({"step": step, "type": "backtrack_skipped", "why": "at the root"})
            return
        target = g.parent
        if target.backtracks >= L_BT:
            self.events.append({"step": step, "type": "backtrack_skipped", "why": "allowance used", "goal": g.text})
            return
        target.backtracks += 1
        while self.top is not target:
            self.stack.pop()
        self.due = True
        self.events.append({"step": step, "type": "backtrack", "from": g.text, "to": target.text, "why": why})

    # ------------------------------------------------------------------ the loop
    def observe(self, hist: list) -> None:
        """After each action: completion of a command subgoal, failure counting, Diagnose at K failures."""
        for i in range(self.done + 1, len(hist)):
            a, o = norm(hist[i]["action"]), (hist[i]["observation"] or "").strip()
            self.seen_text += " " + o.lower()
            failed = o.lower().startswith("nothing happens")
            g = self.top
            if not failed and g.parent is not None and a == norm(g.text):
                self.record(g, hist, i, "done", "pop")
                self.pop(i, "the subgoal command ran")
                continue
            if failed:
                g.n_err += 1
                self.due = True
                if g.n_err >= K and self.budget_ok(i):
                    self.diagnose(hist, i)
            elif MATERIAL.match(a):
                self.due = True
        self.done = len(hist) - 1

    def diagnose(self, hist: list, i: int) -> None:
        g = self.top
        self.calls += 1
        r = parse_json(self.ask("diagnose", DIAGNOSE, self.view(hist, i), DIAGNOSE_TOKENS))
        t = str(r.get("type", "")).upper().strip()
        p = str(r.get("precondition") or "")
        self.events.append({"step": i, "type": "diagnose", "goal": g.text, "answer": r})
        g.n_err = 0
        if t == "MISSING_PRECOND" and self.admissible(p, g):
            self.record(g, hist, i, f"missing precondition: {r.get('reason', '')}", f"push {norm(p)}")
            self.push(p, i, "diagnose: missing precondition")
        elif t in ("TRANSIENT", "MISSING_PRECOND", "") and g.n < N_MAX:   # vague / inadmissible -> transient
            g.n += 1
            self.record(g, hist, i, f"transient: {r.get('reason', '')}", "retry")
        else:
            g.failed = True
            self.record(g, hist, i, f"{t.lower() or 'retries used up'}: {r.get('reason', '')}", "backtrack")
            self.backtrack(i, f"diagnose: {t or 'retries used up'}")

    def prepare(self, hist: list) -> None:
        """Before the executor acts: Verify while due (bounded), then the focus line for the latest observation."""
        upto = len(hist) - 1
        for _ in range(D_MAX + 2):
            if not self.due or not self.budget_ok(upto):
                break
            self.due = False
            g = self.top
            self.calls += 1
            r = parse_json(self.ask("verify", VERIFY_ROOT if g.parent is None else VERIFY_SUB,
                                    self.view(hist, upto), VERIFY_TOKENS))
            q = str(r.get("alignment", "")).lower().strip()
            u = str(r.get("readiness", "")).lower().strip()
            p = str(r.get("prerequisite") or "")
            self.events.append({"step": upto, "type": "verify", "goal": g.text, "answer": r})
            if g.parent is not None and q == "complete":
                self.record(g, hist, upto, "complete", "pop")
                self.pop(upto, "verify: complete")
            elif g.parent is not None and q == "misaligned":
                self.record(g, hist, upto, "misaligned", "backtrack")
                self.backtrack(upto, "verify: misaligned")
            elif u == "blocked" and self.admissible(p, g):
                self.push(p, upto, "verify: blocked")
            # unknown, ready, or blocked without an admissible prerequisite: the executor acts
        g = self.top
        if g.parent is not None:
            notes = self.retrieve(g)
            text = f"Current subgoal focus: {g.text}"
            if notes:
                text += " Notes: " + " ".join(f"{r['action']} -> {r['outcome']} ({r['attribution']})." for r in notes)
            self.focus[upto] = text
        else:
            self.focus.pop(upto, None)
