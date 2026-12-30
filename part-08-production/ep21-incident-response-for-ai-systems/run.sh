#!/bin/sh
# Start the stub and the helper, replay the REPL lines, then stop both.
# No paid API is called; the key is a placeholder the stub ignores.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic python -I"
for p in 8210 8211; do
  if lsof -nP -iTCP:$p -sTCP:LISTEN >/dev/null; then echo "port $p busy"; exit 1; fi
done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model ANTHROPIC_BASE_URL=http://127.0.0.1:8211
rm -f helper.log events.jsonl evidence.log postmortem.md prompts.json; touch helper.log
$U stub.py 8211 & S=$!
$U helper.py 8210 & H=$!
trap 'kill $S $H 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8210 >/dev/null && lsof -ti tcp:8211 >/dev/null && break; sleep 1; done
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
