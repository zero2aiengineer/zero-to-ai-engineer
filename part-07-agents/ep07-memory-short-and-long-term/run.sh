#!/bin/sh
# Start the local stub, replay every REPL line shown in Agents #7, stop the stub.
# Session 1 and session 2 run in two separate Python processes; only
# memory.db (SQLite) carries over. No real API, no key, no paid call.
# Needs ../shared/ (the Part 7 shop data) and the all-MiniLM-L6-v2
# tokenizer.json already in the local Hugging Face cache (set
# TOKENIZER_JSON to its path if it is somewhere else).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1
export TOKENIZER_JSON="${TOKENIZER_JSON:-$(ls $HOME/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/*/tokenizer.json | head -1)}"
U="uv run --no-project --with anthropic --with pydantic --with tokenizers==0.23.3 python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8807 >/dev/null && break; sleep 1; done
rm -f memory.db
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8807
$U replay.py 1 > replay.out 2>replay.err
$U replay.py 2 >> replay.out 2>>replay.err
