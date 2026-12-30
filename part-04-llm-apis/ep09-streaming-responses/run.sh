#!/bin/sh
# Start the local stub, save one raw event stream, run the replay and
# the recap, stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18937 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:18937
curl -sN http://127.0.0.1:18937/v1/messages -H "content-type: application/json" \
  -d '{"model":"stub-model","max_tokens":300,"stream":true,"messages":[{"role":"user","content":"Plan three meals."}]}' > saved.txt
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())"
