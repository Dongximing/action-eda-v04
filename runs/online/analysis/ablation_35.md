# Ablations of react_dep_graph on the 35 valid_unseen games standard ReAct lost (one independent run each, no reused answers)

| arm | what is switched off | won |
|---|---|---|
| full (react_dep_graph) | nothing | 33/35 |
| state only (react_dep_state) | no assumption is checked, blamed or ruled out; no walk back | 30/35 |
| no name (react_dep_noname) | the name comparison | 28/35 |
| no done (react_dep_nodone) | 'heated/cooled/cleaned before the goal' | 34/35 |
| no completion (react_dep_nocomp) | 'the task should be finished now' | 30/35 |

Games lost by at least one arm (C1 origin label of the ReAct loss in brackets):

| game | task | full | state only | no name | no done | no completion |
|---|---|---|---|---|---|---|
| u042 | put some watch on safe. (wrong object) | **lost** | won | won | won | **lost** |
| u046 | clean some cloth and put it in cabinet. (wrong object) | won | **lost** | **lost** | **lost** | **lost** |
| u047 | clean some cloth and put it in cabinet. (wrong object) | won | won | **lost** | won | won |
| u049 | clean some cloth and put it in countertop. (wrong object) | **lost** | **lost** | **lost** | won | won |
| u055 | put a clean knife in countertop. (wrong object) | won | **lost** | **lost** | won | **lost** |
| u101 | put a hot cup in cabinet. (wrong object) | won | won | won | won | **lost** |
| u102 | put a hot cup in cabinet. (wrong object) | won | won | **lost** | won | won |
| u103 | put a hot cup in cabinet. (wrong object) | won | won | won | won | **lost** |
| u109 | put a hot mug in cabinet. (put down early) | won | **lost** | **lost** | won | won |
| u111 | heat some mug and put it in coffeemachine. (put down early) | won | **lost** | **lost** | won | won |

Single runs: run-to-run differences of 1-2 games are within noise (ReAct alone differs by 2 games between two runs of the same 9 games).

## react_dep_claim: no name comparison, Jev may only refute object claims (35 lost games, fresh run)

Object identity is an unverified assumption, a suspect whenever something fails; OneJev (local) is asked at pickup
whether the record contradicts "X is the object the task asks for", and a contradicted object is suspected first.
Result folder: `runs/online/fresh_react_dep_claim`.

| arm | won / 35 |
|---|---|
| full react_dep_graph | 33 |
| state-only | 30 |
| no-name | 28 |
| **react_dep_claim** | **23** |

Why it loses:
- 8 games won by both state-only and no-name are lost (u095 u101 u107 u115 u117 u122 u124 u129): with no evidence
  for any object, a failure blames the right object (object-first ranking) and rules it out, e.g. u101 rules out
  cup 2, cup 1, cup 3 and cup 4 in turn.
- 3 cloth games (u046 u047 u049) loop: the graph replaces each use of the ruled-out towel with "put it down here",
  which the game refuses at a sinkbasin or garbagecan ("Nothing happens"), 6-17 times. This put-down loop is a bug of
  the shared graph code, not seen in the full-method run.
- The note no longer names the task's object ("the task names cloth"), so the agent is not told what to look for.
- OneJev's contradictions are noise: on logged games it caught 1 of 4 wrong objects and contradicted the right one in
  4 games; in this run it also contradicted cloth 1 (u047) and cloth 2 (u049) for a cloth task.

## react_dep_generic: graph from game-independent signals only (35 lost games, fresh run)

Entities named in commands, effect = the reply mentions one of them (agreed with the game's "Nothing happens" on
all 3232 logged commands), points at the earliest step the failed command builds on, does not run an exact repeat
when no command since has involved its entities. Result folder: `runs/online/fresh_react_dep_generic`.

| arm | won / 35 | on the 9-game set |
|---|---|---|
| full react_dep_graph | 33 | 9 |
| state-only | 30 | 9 |
| no-name | 28 | |
| react_dep_claim | 23 | |
| **react_dep_generic** | **18** | **4** |
| ReAct reruns | | 5, 3 |
| placebo ("This failed.") | | 4 |

On the 9 games it is at the level of a ReAct rerun and the placebo: no measurable effect.
- Most failures here are about the agent's own situation (not at the place, hands full), which entity chains do not
  see: u101 moves mug 1 to nine receptacles while standing at the microwave, and the note points at the take.
- The repeat block is unsound for commands whose outcome depends on where the agent is: u124 "go to countertop 3"
  failed once (already there), was then blocked after the agent had walked away; "take peppershaker 2" (hands full)
  was blocked five times with no reason given. The agent is an entity of every command; the block ignores it.

## react_dep_spec: rules from a checklist the agent model writes once per game (35 lost games, fresh run)

react_dep_graph with DepGraph's hand rules replaced by a checklist Qwen3.5-9B writes at the start of each game from
the task and the room (one worked example from valid_seen, checklist_graph/spec_rules.py), checked by code, corrected from the
game's feedback within the episode (checklist_graph/dep_graph_spec.py), holds capped at 3 per command (after ECLoop,
arXiv 2607.28815). Offline quality of these checklists: runs/online/analysis/spec_check_qwen_shot.md (checklist_graph/spec_offline.py).
Result folder: `runs/online/fresh_react_dep_spec`.

| arm | won / 35 |
|---|---|
| full react_dep_graph (hand rules) | 33 |
| **react_dep_spec (model-written checklist)** | **33** |
| state-only | 30 |
| no-name | 28 |
| react_dep_claim | 23 |
| react_dep_generic | 18 |

- Wins every game the full method wins except u007 and u111, and wins u042 and u049 (u049 is lost by every other arm).
- u007 (look at bowl under the desklamp): the checklist says "use needs holding O, kind O desklamp" (hold the lamp);
  the agent keeps trying to take the desklamp. A wrong model-written rule the feedback did not correct in time.
- u111: the agent's own output degenerates ("take mug 2 from countertop 1 Action: take mug 2 ...", repeated); not
  the controller.
- Corrections within episodes (35 games): learned move/at P (2), move/holding O (2), use/at P (2), take/at P (1);
  dropped use/at P (1), use/holding O (1); one let-through.
- One run per arm: run-to-run variation of the API at temperature 0 is a few games on 35 (see the 9-game reruns).
