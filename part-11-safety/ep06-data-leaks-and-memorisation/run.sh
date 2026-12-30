#!/bin/sh
# Safe AI #6: start the local stub on 8206, replay every REPL line on screen,
# stop the stub. No real API, no key, no money spent. Needs the cached
# SmolLM2-135M-Instruct (HF_HUB_OFFLINE=1: nothing is downloaded).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false HF_HUB_DISABLE_PROGRESS_BARS=1 TRANSFORMERS_VERBOSITY=error HF_HUB_VERBOSITY=error PYTHONWARNINGS=ignore
U="uv run --no-project --with torch==2.16.0 --with transformers==5.27.1 --with peft==0.22.0 --with anthropic python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8206
export MODEL=stub-model
lsof -ti tcp:8206 >/dev/null && { echo "port 8206 busy"; exit 1; }
$U stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8206 >/dev/null && break; sleep 1; done
$U replay.py "$@" > "${OUT:-replay.out}" 2>&1
