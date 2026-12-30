#!/bin/sh
# Start the local model stub and the Bookshop Helper service, replay every
# REPL line shown in Production #2, then stop both. No real API, no key.
cd "$(dirname "$0")"
rm -f app.log helper.db
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I -B"
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8831
export API_TOKENS=demo-c002=C002,demo-c003=C003
$U stub.py & S=$!
$U helper/api.py & A=$!
trap 'kill $S $A' EXIT
for i in $(seq 1 30); do
  lsof -ti tcp:8830 >/dev/null && lsof -ti tcp:8831 >/dev/null && break; sleep 1
done
$U replay.py > replay.out 2>replay.err
# Which file holds each concern? (shown in the "one place" scene)
for w in anthropic max_retries sqlite3 API_TOKENS "VERSION =" app.log; do
  echo "\$ grep -rl \"$w\" helper"; grep -rl "$w" helper
done > grep.out
# Log lines shown in the logging and retries scenes
{ echo '$ grep req_0001 app.log'; grep req_0001 app.log
  echo '$ grep req_0003 app.log | grep -v reply'
  grep req_0003 app.log | grep -v reply
  echo '$ grep retries app.log | head -1'
  grep retries app.log | head -1; } > logs.out
