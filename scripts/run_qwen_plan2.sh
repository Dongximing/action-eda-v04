#!/usr/bin/env bash
# Plan 2: no Jev anywhere. qwen3.5-9b (the agent's own model, OpenRouter) reads the replies and answers the checklist.
#   1) qwen reads the training trajectories into notebooks      -> runs/online/analysis/rule_readings_qwen.jsonl
#   2) qwen answers the candidate checklist on them; scored     -> data/learned/checklist_checked_qwen.json / .md
#   3) the 35 games, fresh, with the kept questions             -> runs/online/fresh_react_dep_checklist_qwen/
# The candidate questions are step 1's (data/learned/checklist_vote.json, written by qwen from training failures).
# Needs the OpenRouter key (OPENROUTER_API_KEY or .openrouter_key). Each step resumes if interrupted.
# Run only step 3 again:  STEP=3 scripts/run_qwen_plan2.sh
set -euo pipefail
cd "$(dirname "$0")/.."
STEP=${STEP:-1}
if [ "$STEP" -le 1 ]; then python3 scripts/learn_rules.py read --qwen; fi
if [ "$STEP" -le 2 ]; then
  python3 scripts/check_checklist.py ask --qwen
  python3 scripts/check_checklist.py score --qwen
fi
CHECKLIST_FILE=data/learned/checklist_checked_qwen.json OUT=runs/online/fresh_react_dep_checklist_qwen WORKERS=${WORKERS:-8} \
  scripts/run_arm35.sh react_dep_checklist --reader qwen --checker qwen
