#!/bin/sh
# Start the local stub, replay every REPL line shown in RAG #2, stop the stub.
# No real API, no key, no paid call. help/ is a copy of ../shared/help/.
cd "$(dirname "$0")"
[ -d help ] || cp -r ../shared/help ./help
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8802 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8802
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())"
