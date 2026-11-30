#!/usr/bin/env bash
# Run one arm on the 35 valid_unseen games standard ReAct lost, fresh: scripts/run_arm35.sh react_dep_checklist
# Needs the OpenRouter key (OPENROUTER_API_KEY or .openrouter_key) and the local OneJev server at 127.0.0.1:8000.
set -euo pipefail
cd "$(dirname "$0")/.."
A=${1:?arm name, e.g. react_dep_checklist}
shift                                         # any further arguments go to run_online.py (e.g. --reader qwen)
PY=${ALFWORLD_PYTHON:-$HOME/state-audit-pilot/.venv/bin/python}   # the venv with textworld + alfworld
G=${GAMES:-u007,u008,u013,u025,u030,u033,u042,u043,u046,u047,u049,u055,u056,u072,u074,u079,u081,u083,u095,u097,u101,u102,u103,u107,u108,u109,u110,u111,u115,u117,u119,u122,u124,u129,u132}   # GAMES=u013,u047,... runs a subset
OUT=${OUT:-runs/online/fresh_$A}   # OUT=... keeps a pilot apart
mkdir -p "$OUT" && cp -n runs/online/fresh_react_dep_state/protocol.json "$OUT/" 2>/dev/null || true
"$PY" scripts/run_online.py --out "$OUT" --arm "$A" --no-baseline --react-max-tokens 1536 \
  --split-dir data/alfworld/json_2.1.1/valid_unseen --games "$G" --workers "${WORKERS:-4}" "$@" 2>&1 | tee "$OUT/run.log"
grep -m1 'Wins:' "$OUT"/summary_*.md
