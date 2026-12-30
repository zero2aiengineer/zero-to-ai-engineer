#!/bin/sh
# Start the local stub, replay every REPL line shown in Agents #18, stop the stub.
# No real API, no key, no paid call. pytest runs for real on repo/ (a copy of repo_start/).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with pytest python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8818 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8818
$U replay.py > replay.out 2>replay.err
