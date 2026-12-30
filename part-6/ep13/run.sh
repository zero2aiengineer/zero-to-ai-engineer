#!/bin/sh
# Reruns every output shown in RAG #13. Needs uv. Runs inside code/shared
# (help/, questions.jsonl, track-order.html, delivery-prices.pdf). No API is called.
# make_inputs.py rebuilt the two made-up inputs once (needs reportlab); not rerun here.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../shared"
RUN="uv run --no-project --with rank-bm25==0.2.2 --with beautifulsoup4==4.15.0 --with pypdf==7.4.2 python -I"
for f in replay stats whole; do
  $RUN "$HERE/$f.py" > "$HERE/$f.out"
done
cat "$HERE"/*.out
