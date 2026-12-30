#!/bin/sh
# Reruns every result shown in RAG #9. Downloads all-MiniLM-L6-v2 and cross-encoder/ms-marco-MiniLM-L6-v2
# from Hugging Face on first run (free, no key). No paid API is called.
cd "$(dirname "$0")"
export TQDM_DISABLE=1
U="uv run --no-project --with sentence-transformers python"
uv run --no-project --with rank-bm25 --with sentence-transformers python ../ep04-semantic-search-with-embeddings/search.py "How long does delivery to Spain take?" > spain-before.out
$U replay.py onscreen.txt > onscreen.out
$U rerank.py "How long does delivery to Spain take?" > rerank.out
$U check.py > check.out
$U timing.py cpu > timing.out
