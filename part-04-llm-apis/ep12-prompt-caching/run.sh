#!/bin/sh
# Start the local stub, run the replay and the recap, stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub_server.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18612 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:18612
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
echo "===== whole.py (fresh stub cache)"
kill $S; sleep 1
$U stub_server.py & S=$!
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18612 >/dev/null && break; sleep 1; done
$U whole.py
