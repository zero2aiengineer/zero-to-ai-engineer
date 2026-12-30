#!/bin/sh
# Start the local stub, replay every REPL line, run the whole program, stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with rank-bm25==0.2.2 --with sentence-transformers python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8822 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8822
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())" 2>/dev/null | grep -v -E "Loading weights|Warning: You are"
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())" 2>/dev/null | grep -v -E "Loading weights|Warning: You are"
