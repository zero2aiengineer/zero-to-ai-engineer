#!/bin/sh
# Start the local stub, run a script against it, stop the stub.
# No real API, no key, no paid call. Needs shared/ beside it or ../shared/.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8824 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8824
$U "${1:-replay.py}" > "${2:-replay.out}" 2>"${3:-replay.err}"
