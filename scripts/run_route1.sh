#!/usr/bin/env bash
# Route 1: react_dep_state with every game reply read by Jev (no reply parser), on the 35 games standard ReAct lost.
# Needs OPENROUTER_API_KEY (agent: qwen/qwen3.5-9b) and the local OneJev server at 127.0.0.1:8000.
# 1) smoke test on u007 in a throw-away folder (not reused by the real run), 2) the 35 games, fresh.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${OPENROUTER_API_KEY:?set OPENROUTER_API_KEY first}"
G=u007,u008,u013,u025,u030,u033,u042,u043,u046,u047,u049,u055,u056,u072,u074,u079,u081,u083,u095,u097,u101,u102,u103,u107,u108,u109,u110,u111,u115,u117,u119,u122,u124,u129,u132
PY=${ALFWORLD_PYTHON:-$HOME/state-audit-pilot/.venv/bin/python}   # the venv with textworld + alfworld (as baseline/runner)
COMMON=(--arm react_dep_state_jev --no-baseline --react-max-tokens 1536 --split-dir data/alfworld/json_2.1.1/valid_unseen)
SMOKE=${TMPDIR:-/tmp}/route1_smoke_$$
mkdir -p "$SMOKE" && cp runs/online/fresh_react_dep_state/protocol.json "$SMOKE/"
echo "== smoke test (u007) in $SMOKE"
"$PY" scripts/run_online.py --out "$SMOKE" "${COMMON[@]}" --games u007 --workers 1
grep -m1 'Wins:' "$SMOKE"/summary_*.md
echo "== 35 games -> runs/online/fresh_react_dep_state_jev"
"$PY" scripts/run_online.py --out runs/online/fresh_react_dep_state_jev "${COMMON[@]}" --games "$G" --workers 4 \
  2>&1 | tee runs/online/fresh_react_dep_state_jev/run.log
grep -m1 'Wins:' runs/online/fresh_react_dep_state_jev/summary_*.md
