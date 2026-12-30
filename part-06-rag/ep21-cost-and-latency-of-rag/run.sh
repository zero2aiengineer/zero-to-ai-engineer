#!/bin/sh
# Start the local stub, replay every REPL line shown on screen, stop the stub.
# Needs ./help, ./questions.jsonl and ./terms-of-sale.md from ../shared.
cd "$(dirname "$0")"
[ -e help ] || ln -s ../shared/help help
[ -e questions.jsonl ] || ln -s ../shared/questions.jsonl questions.jsonl
[ -e terms-of-sale.md ] || ln -s ../shared/terms-of-sale.md terms-of-sale.md
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with rank-bm25 --with sentence-transformers python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8821 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8821
export TOKENIZERS_PARALLELISM=false HF_HUB_DISABLE_PROGRESS_BARS=1
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['replay.py','replay.txt']; exec(open('replay.py').read())" 2>/dev/null
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())" 2>/dev/null
