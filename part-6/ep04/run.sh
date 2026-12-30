#!/bin/sh
# Reruns every result shown in RAG #4. Downloads all-MiniLM-L6-v2 from Hugging Face on first run (free, no key).
cd "$(dirname "$0")"
export TQDM_DISABLE=1
U="uv run --no-project --with rank-bm25 --with sentence-transformers python"
$U replay.py session.txt > replay.out
$U replay.py onscreen.txt > onscreen.out
$U compare.py > compare.out
$U search.py "book cover ripped" > search.out
