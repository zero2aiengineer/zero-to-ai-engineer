#!/bin/sh
# Start the local model stub and Bookshop Helper, send 5,000 made-up users
# through each experiment, replay every REPL line shown in Production #16,
# then stop both. No real API, no key.
cd "$(dirname "$0")"
rm -f ab.db
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with numpy --with scipy python -I -B"
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8963
for p in 8963 8964; do lsof -ti tcp:$p >/dev/null && { echo "port $p busy"; exit 1; }; done
wait_port() { for i in $(seq 1 30); do lsof -ti tcp:$1 >/dev/null && return; sleep 1; done; }
$U stub.py & S=$!
$U helper.py & A=$!
trap 'kill $S $A 2>/dev/null' EXIT
wait_port 8963; wait_port 8964
$U run_sims.py > sims.out 2>&1
if [ -f replay.py ]; then $U replay.py > replay.out 2>&1; fi
