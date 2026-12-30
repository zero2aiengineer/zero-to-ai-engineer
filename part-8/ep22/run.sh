#!/bin/sh
# Production #22: make the made-up weeks, start the local model stub and
# Bookshop Helper in each configuration, replay every REPL line on screen,
# then stop both. No real API, no key, no model download (offline cache only).
cd "$(dirname "$0")"
rm -f weeks.db history.db index_20261130.json index_20261223.json helper-*.log
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with scipy --with sentence-transformers python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8961
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
for p in 8961 8962; do lsof -ti tcp:$p >/dev/null && { echo "port $p busy"; exit 1; }; done
wait_port() { for i in $(seq 1 60); do lsof -ti tcp:$1 >/dev/null && return; sleep 1; done; }
$U make_weeks.py weeks.db > make_weeks.out
$U -c "import sys; sys.path.insert(0, '.'); from pages import *; print(build_index(SHARED, '2026-11-30', 'index_20261130.json'))"
$U stub.py & S=$!
trap 'kill $S $A 2>/dev/null' EXIT
wait_port 8961
helper() {  # helper <MODEL> <INDEX> <log>
  MODEL=$1 INDEX=$2 $U helper.py 2>helper-$3.log & A=$!
  wait_port 8962
}
stop() { kill $A; wait $A 2>/dev/null; sleep 1; }
helper stub-model-a index_20261130.json hook
$U replay.py hook > replay-hook.out 2>&1
$U replay.py n18 > replay-n18.out 2>&1
$U replay.py n20 > replay-n20.out 2>&1
stop
$U replay.py weeks > replay-weeks.out 2>&1
$U replay.py stale > replay-stale.out 2>&1
helper stub-model-b index_20261130.json modelb   # someone changed MODEL
$U replay.py modelb > replay-modelb.out 2>&1
$U replay.py n22 > replay-n22.out 2>&1
stop
helper stub-model-a index_20261223.json fresh    # pinned model, new index
$U replay.py fresh > replay-fresh.out 2>&1
$U replay.py n24 > replay-n24.out 2>&1
stop
