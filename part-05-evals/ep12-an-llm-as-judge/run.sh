#!/bin/sh
# Episode 12: start the local stub, replay every REPL scene and the whole
# script, stop the stub. The judge's answers are hand-written example
# verdicts (verdicts_ep12.json) served by stub.py; no paid API, no real key.
cd "$(dirname "$0")"
cp ../shared/cases.jsonl ../shared/policy.md ../shared/replies_ep12.json .
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8812 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-bot JUDGE_MODEL=stub-judge ANTHROPIC_BASE_URL=http://127.0.0.1:8812
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())" > replay.out
cat replay.out
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())"
