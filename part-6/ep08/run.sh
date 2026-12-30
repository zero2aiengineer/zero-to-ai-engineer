#!/bin/sh
# Reruns every output shown in RAG #8. Needs uv. Runs inside code/shared (help/ and questions.jsonl).
# Downloads all-MiniLM-L6-v2 from Hugging Face on first run (free, no key). No API is called.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../shared"
export TQDM_DISABLE=1
RUN="uv run --no-project --with rank-bm25==0.2.2 --with sentence-transformers python -I"
for f in replay scorecard ranks kvalues rawsum whole; do
  $RUN "$HERE/$f.py" > "$HERE/$f.out" 2>/dev/null
done
cat "$HERE"/*.out
