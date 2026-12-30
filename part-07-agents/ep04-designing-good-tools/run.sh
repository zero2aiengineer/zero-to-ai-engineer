#!/bin/sh
# Start the local stub, replay the REPL lines, stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with jsonschema python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8804 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8804
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
