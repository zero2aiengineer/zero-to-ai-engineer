#!/bin/sh
# Production #9: start the stub, replay every REPL line shown on screen, stop the stub.
# Needs uv; all-MiniLM-L6-v2 is loaded from the local Hugging Face cache (downloaded free once).
cd "$(dirname "$0")"
rm -rf help && cp -r ../shared/help ./help 2>/dev/null || cp -r "$SHARED_HELP" ./help
python3 -I stub.py & SP=$!
sleep 1
MODEL=example-model HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
  uv run --no-project --with anthropic --with sentence-transformers python -I replay.py \
  2>/dev/null > replay.out
kill $SP
rm -rf help        # the local copy we edited; shared/help is never changed
cat replay.out
