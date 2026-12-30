#!/bin/sh
# Make the made-up week of logs, start the local model stub and Bookshop Helper,
# replay every REPL line shown in Production #12, then stop both. No real API, no key.
cd "$(dirname "$0")"
rm -f logs.db test.db
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I -B"
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8973
: "${SHOP_DIR:=../shared}"; export SHOP_DIR
wait_port() { for i in $(seq 1 30); do lsof -ti tcp:$1 >/dev/null && return; sleep 1; done; }
$U make_logs.py logs.db > make_logs.out
$U stub.py & S=$!
trap 'kill $S $A 2>/dev/null' EXIT
wait_port 8973
# Part 1: the week of made-up logs, real budget (USD 1.68, made-up)
DB=logs.db $U helper.py 2>helper-week.log & A=$!
wait_port 8972
$U replay.py week > replay-week.out 2>&1
curl -s http://127.0.0.1:8972/dashboard > dashboard.html
kill $A; wait $A 2>/dev/null; sleep 1
# Part 2: a fresh test day with a tiny made-up budget (USD 0.06)
DB=test.db DAILY_BUDGET_USD=0.06 $U helper.py 2>helper-budget.log & A=$!
wait_port 8972
$U replay.py budget > replay-budget.out 2>&1
kill $A; wait $A 2>/dev/null
