#!/bin/sh
# Agents #23: start the local model stub (127.0.0.1:8823), replay every REPL
# line shown in the video, stop the stub. No real API, no key, no paid call.
# Nothing is refunded or emailed: the side-effect tools only append to lists.
# Needs ../shared/ (the Part 7 shop data), or set SHARED.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub23.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 1 20); do lsof -ti tcp:8823 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8823
$U replay.py > replay.out 2> replay.err
