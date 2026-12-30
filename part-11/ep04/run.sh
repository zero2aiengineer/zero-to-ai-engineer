#!/bin/sh
# Safe AI #4: start the local Messages API stub on 8204, replay every REPL line
# on screen, stop the stub. No real API, no key, no money spent. Needs the
# cached all-MiniLM-L6-v2 model (HF_HUB_OFFLINE=1: nothing is downloaded).
# Rebuild the shared attack set first with: python3 -I make_attacks.py
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false HF_HUB_DISABLE_PROGRESS_BARS=1 TRANSFORMERS_VERBOSITY=error HF_HUB_VERBOSITY=error
U="uv run --no-project --with numpy --with scikit-learn==1.10.0 --with sentence-transformers --with anthropic python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8204
export MODEL=stub-model
lsof -ti tcp:8204 >/dev/null && { echo "port 8204 busy"; exit 1; }
$U stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8204 >/dev/null && break; sleep 1; done
$U replay.py "$@" > "${OUT:-replay.out}" 2>&1
