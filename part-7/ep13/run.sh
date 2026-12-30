#!/bin/sh
# Start the local stub, replay every REPL line shown in Agents #13, stop the stub.
# No real API, no key, no paid call. Needs ./shared (the Part 7 shop data; in the
# saved copy, run.sh links ../shared there).
cd "$(dirname "$0")"
[ -e shared ] || ln -s ../shared shared
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8813 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8813
$U replay.py > replay.out 2>replay.err
