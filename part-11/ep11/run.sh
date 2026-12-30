#!/bin/sh
# Safe AI #11: replay every REPL line on screen. No model, no API, no key, no network.
# Reads model cards from the local Hugging Face cache (HF_HUB_OFFLINE=1).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1
uv run --no-project --with numpy==2.5.5 --with pydantic==2.14.4 --with huggingface_hub==2.8.0 \
  --with tokenizers==1.0.1 --with safetensors==0.8.0 python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
