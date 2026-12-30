#!/bin/sh
# Make the data, start the local model stub and Bookshop Helper, replay every
# REPL line shown in Production #7, then stop both. No real API, no key.
cd "$(dirname "$0")"
rm -rf requests
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I -B"
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model
export ANTHROPIC_BASE_URL=http://127.0.0.1:8871
$U make_data.py
$U stub.py & S=$!
$U helper.py & A=$!
trap 'kill $S $A' EXIT
for i in $(seq 1 30); do
  lsof -ti tcp:8870 >/dev/null && lsof -ti tcp:8871 >/dev/null && break; sleep 1
done
$U replay.py > replay.out 2>replay.err
{ echo '$ grep -rn "assistant" data/help'; grep -rn "assistant" data/help; } > grep.out
