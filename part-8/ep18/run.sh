#!/bin/sh
# Start the local stub, replay the REPL lines, then stop the stub.
# No paid API is called; the key is a placeholder the stub ignores.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
for p in 8918 8968; do
  if lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null; then echo "port $p busy"; exit 1; fi
done
U="uv run --no-project --with anthropic --with fastapi --with uvicorn --with httpx python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8918 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model ANTHROPIC_BASE_URL=http://127.0.0.1:8918
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
