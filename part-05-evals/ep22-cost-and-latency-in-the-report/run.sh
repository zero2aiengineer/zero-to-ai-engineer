#!/bin/sh
# Evals #22: start the local stub, replay every REPL scene and run the whole
# script on the made-up example run logs (runs_ep22.json), stop the stub.
# No paid API, no real key: the SDK talks only to 127.0.0.1.
cd "$(dirname "$0")"
[ -f runs_ep22.json ] || cp ../shared/runs_ep22.json .
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18922 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:18922
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())" > replay.out
cat replay.out
echo "===== whole.py"
$U whole.py
