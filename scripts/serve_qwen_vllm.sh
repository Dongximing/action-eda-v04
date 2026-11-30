#!/usr/bin/env bash
# Serve Qwen3.5-9B on one RTX 3090 (24 GB) with vLLM, as an OpenAI-compatible endpoint (VBL App. G: "served locally
# via an OpenAI-compatible vLLM endpoint", --served-model-name Qwen3.5-9B).
#
#   pip install -U vllm            # a release that supports Qwen3.5
#   bash scripts/serve_qwen_vllm.sh
#
# Then, from the machine that runs the games (this one or another on the network):
#   python scripts/run_online.py ... --actor-url http://<gpu-host>:8001/v1 --actor-model Qwen3.5-9B
#
# Settings:
#   bf16 weights (about 19 GB) leave about 3 GB for the cache on 24 GB; Qwen3.5 mixes linear and full attention, so
#   a 32k context fits. If startup fails for memory, lower MAX_LEN to 16384 (a 50-step ALFWorld episode with the
#   one-shot prompt stays under about 12k tokens) or add --enforce-eager.
#   Images are switched off (text only), so no memory is kept for the vision encoder's inputs.
#   Thinking is switched off per request by the client (chat_template_kwargs enable_thinking=false), as in our
#   OpenRouter runs (reasoning disabled) and ReflAct's Qwen3 runs (thinking mode disabled).
#   Prefix caching: every step resends the whole episode, so the shared prefix is computed once.
set -euo pipefail
MODEL=${MODEL:-Qwen/Qwen3.5-9B}
PORT=${PORT:-8001}
MAX_LEN=${MAX_LEN:-32768}
exec vllm serve "$MODEL" \
  --served-model-name Qwen3.5-9B \
  --host 0.0.0.0 --port "$PORT" \
  --dtype bfloat16 \
  --max-model-len "$MAX_LEN" \
  --gpu-memory-utilization 0.92 \
  --max-num-seqs 8 \
  --enable-prefix-caching \
  --limit-mm-per-prompt '{"image": 0, "video": 0}' \
  --seed 0
