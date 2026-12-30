#!/bin/sh
# Start the local model stub and the guarded Bookshop Helper, replay every
# REPL line shown in Production #6, run the labelled check, then stop both.
cd "$(dirname "$0")"
rm -f guard.log
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I -B"
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8967
export API_TOKENS=demo-c002=C002,demo-c003=C003
$U stub.py & S=$!
(cd helper && exec $U app.py) & A=$!
trap 'kill $S $A' EXIT
for i in $(seq 1 30); do
  lsof -ti tcp:8966 >/dev/null && lsof -ti tcp:8967 >/dev/null && break; sleep 1
done
$U replay.py > replay.out 2>replay.err
$U labelled.py > labelled.out
cp helper/guard.log guard.log
{ echo '$ tail -2 guard.log'; tail -2 guard.log; } > logs.out
