#!/bin/sh
# Safe AI #7: start the local Messages API stub on 8207, replay every REPL line
# on screen, stop the stub. No real API, no key, no money spent. Needs the
# cached SmolLM2-135M-Instruct tokenizer (HF_HUB_OFFLINE=1: nothing downloaded).
# Presidio is used for its pattern recognisers only: never build an
# AnalyzerEngine here, it downloads a spaCy model.
# Rebuild the shared PII test set first with: python3 -I make_pii.py
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
U="uv run --no-project --with presidio-analyzer==2.2.366 --with 'tokenizers<1' --with anthropic python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8207
export MODEL=stub-model
lsof -ti tcp:8207 >/dev/null && { echo "port 8207 busy"; exit 1; }
eval $U stub.py & S=$!
trap 'kill $S 2>/dev/null; lsof -ti tcp:8207 | xargs kill 2>/dev/null; rm -f last_request.json' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8207 >/dev/null && break; sleep 1; done
eval $U replay.py "$@" > "${OUT:-replay.out}" 2>&1
