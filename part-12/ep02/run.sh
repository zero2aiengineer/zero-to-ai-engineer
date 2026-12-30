#!/bin/sh
# Capstone #2: replay every REPL line on screen, then run the whole project (plan checks, baseline,
# build, scores; servers stopped at the end) so results/ ends as the project writes it.
# No paid API: the model is a local stub with hand-written example replies on a free 127.0.0.1 port;
# the key is a placeholder; cached models only.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL
export HF_HUB_OFFLINE=1 ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model
uv run --no-project --with pyyaml==6.0.2 --with rank-bm25==0.2.2 --with sentence-transformers==6.3.0 \
  --with anthropic==2.25.0 --with fastapi==0.168.5 --with uvicorn==0.58.0 --with httpx==0.29.0 \
  python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
../project1/run.sh > project1-run.out 2>&1
