#!/bin/sh
# Start the local stub, run every result shown in RAG #10, stop the stub.
# Needs ./help -> ../shared/help (the shared help centre). Downloads
# all-MiniLM-L6-v2 from Hugging Face on first run (free, no key).
cd "$(dirname "$0")"
[ -e help ] || ln -s ../shared/help help
unset ANTHROPIC_API_KEY
export TQDM_DISABLE=1
U="uv run --no-project --with anthropic --with rank-bm25 --with sentence-transformers python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8799 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8799
R="import sys; sys.path.insert(0,'.'); exec(open(sys.argv[1]).read())"
$U -c "$R" replay.py > replay.out 2>&1
echo "===== measure.py" >> replay.out
$U -c "$R" measure.py >> replay.out 2>&1
echo "===== whole.py" >> replay.out
$U -c "$R" whole.py >> replay.out 2>&1
