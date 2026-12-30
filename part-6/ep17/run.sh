#!/bin/sh
# Start the local stub, run the replay and the recap, stop the stub.
# Needs ./help -> ../shared/help (the shared help centre).
cd "$(dirname "$0")"
[ -e help ] || ln -s ../shared/help help
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with rank-bm25 --with sentence-transformers python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8817 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8817
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())"
