#!/bin/sh
# Start the local stub, replay every REPL line shown in Agents #20, stop the stub.
# No real API, no key, no paid call. Needs ../shared/ (the Part 7 shop data).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8820 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8820
$U replay.py > replay.out 2>replay.err
rm -f payments.json run-*.json run-*.tmp
