#!/bin/sh
# Start the two local stubs, replay the REPL lines, stop the stubs.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub.py 8806 & S1=$!
$U stub.py 8807 stubborn & S2=$!
trap 'kill $S1 $S2' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
  lsof -ti tcp:8806 >/dev/null && lsof -ti tcp:8807 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8806
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
