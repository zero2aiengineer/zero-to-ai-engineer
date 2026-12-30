#!/bin/sh
# Safe AI #5: start the local stub on 8205, replay every REPL line on screen
# (and the pytest runs), stop the stub. No real API, no key, no money spent.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pytest==9.2.0 python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8205
export MODEL=stub-model
lsof -ti tcp:8205 >/dev/null && { echo "port 8205 busy"; exit 1; }
$U stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8205 >/dev/null && break; sleep 1; done
rm -rf reports
$U replay.py "$@" > "${OUT:-replay.out}" 2>&1
