#!/bin/sh
# Capstone #9: run the whole project (episodes 7-9, incl. the cached local model with SMOL=1), then replay
# every REPL line on screen. No paid API, a placeholder key, no network. Every server started is stopped.
cd "$(dirname "$0")"
SMOL=1 ../project3/run.sh > project3-run.out 2>&1 || { cat project3-run.out; exit 1; }
export HF_HUB_OFFLINE=1 ANTHROPIC_API_KEY=placeholder-not-a-key MODEL="${MODEL:-stub-model}"
unset ANTHROPIC_BASE_URL
uv run --no-project --with pyyaml==6.0.2 --with jsonschema==4.23.0 --with tokenizers==0.21.1 \
  --with anthropic==2.25.0 --with mcp==2.4.1 --with opentelemetry-sdk==1.46.2 \
  python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2> replay.err
