#!/bin/sh
# Start the local stub, replay every REPL line shown in RAG #19, stop the stub.
# No real API, no key, no paid call. Downloads all-MiniLM-L6-v2 from Hugging Face
# on first run (free). help/ is a copy of ../shared/help/; site/ is a scratch copy
# of it that the code edits to simulate the help team's changes.
cd "$(dirname "$0")"
[ -d help ] || cp -r ../shared/help ./help
unset ANTHROPIC_API_KEY OPENAI_API_KEY
export TQDM_DISABLE=1 HF_HUB_DISABLE_PROGRESS_BARS=1 HF_HUB_VERBOSITY=error TRANSFORMERS_VERBOSITY=error ANONYMIZED_TELEMETRY=False
U="uv run -q --no-project --with sentence-transformers --with chromadb --with anthropic python -I"
$U stub.py & S=$!
trap 'kill $S; rm -rf site' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8819 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8819
$U replay.py > replay.out 2>replay.err
echo "===== whole.py" >> replay.out
$U whole.py >> replay.out 2>>replay.err
echo "===== stress.py (not on screen)" >> replay.out
$U stress.py >> replay.out 2>>replay.err
