#!/bin/sh
# Start the local stub, replay every REPL line shown in RAG #18, run
# whole.py, stop the stub. No real API, no key, no paid call. Downloads
# all-MiniLM-L6-v2 from Hugging Face on first run (free).
# help/ and the two *_ep18.json files are copies from ../shared/
cd "$(dirname "$0")"
[ -d help ] || cp -r ../shared/help ./help
for f in extractions_ep18.json examples_ep18.json; do [ -f $f ] || cp ../shared/$f .; done
unset ANTHROPIC_API_KEY
export TQDM_DISABLE=1 HF_HUB_DISABLE_PROGRESS_BARS=1 HF_HUB_VERBOSITY=error TRANSFORMERS_VERBOSITY=error
U="uv run --no-project --with sentence-transformers --with anthropic --with networkx python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8818 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8818
$U replay.py > replay.out 2>replay.err
echo "===== whole.py" >> replay.out
$U whole.py >> replay.out 2>>replay.err
