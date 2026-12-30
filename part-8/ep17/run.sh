#!/bin/sh
# Make the made-up week, start the local model stub and Bookshop Helper,
# replay every REPL line shown in Production #17, then stop both. No real API, no key.
cd "$(dirname "$0")"
rm -f live.db week.db eval.db cases_ep17.jsonl
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8977
for p in 8977 8978; do lsof -ti tcp:$p >/dev/null && { echo "port $p busy"; exit 1; }; done
wait_port() { for i in $(seq 1 30); do lsof -ti tcp:$1 >/dev/null && return; sleep 1; done; }
$U make_week.py week.db > make_week.out
$U stub.py & S=$!
trap 'kill $S $A 2>/dev/null' EXIT
wait_port 8977
# Part 1: live requests, feedback and signals (helper on help-v3 for returns)
DB=live.db $U helper.py 2>helper-live.log & A=$!
wait_port 8978
$U replay.py live > replay-live.out 2>&1
kill $A; wait $A 2>/dev/null; sleep 1
# Part 2: the made-up week
$U replay.py week > replay-week.out 2>&1
# Part 3: eval set against the helper on help-v3, then on help-v4
DB=eval.db RETURNS_PROMPT=help-v3 $U helper.py 2>/dev/null & A=$!
wait_port 8978
$U replay.py eval3 > replay-eval3.out 2>&1
kill $A; wait $A 2>/dev/null; sleep 1; rm -f eval.db
DB=eval.db RETURNS_PROMPT=help-v4 $U helper.py 2>/dev/null & A=$!
wait_port 8978
$U replay.py eval4 > replay-eval4.out 2>&1
kill $A; wait $A 2>/dev/null
rm -f eval.db
