#!/bin/sh
# Re-run every REPL line shown in Fine-tuning #3 (local, one machine; cached models only).
cd "$(dirname "$0")"
[ -f messages.jsonl ] || cp ../shared/messages.jsonl .
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
for p in hook look split fix write; do
  uv run --no-project --with sentence-transformers --with scikit-learn --with datasets python -I -B -u replay.py $p > replay-$p.out 2> replay-$p.err
done
