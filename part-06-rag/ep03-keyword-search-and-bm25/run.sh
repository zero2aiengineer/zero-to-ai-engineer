#!/bin/sh
# Reruns every output shown in RAG #3. Needs uv. Runs inside code/shared (help/ and questions.jsonl).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../shared"
RUN="uv run --no-project --with rank-bm25==0.2.2 python -I"
$RUN "$HERE/whole.py"  > "$HERE/whole.out"
$RUN "$HERE/why.py"    > "$HERE/why.out"
$RUN "$HERE/check12.py" > "$HERE/check12.out"
$RUN "$HERE/replay.py" > "$HERE/replay.out"
cat "$HERE"/*.out
