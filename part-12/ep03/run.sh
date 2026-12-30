#!/bin/sh
# Capstone #3: run the whole project first (plan checks, baseline, build, eval suite, release gate
# blocked then go; servers stopped), then replay every REPL line on screen (the gate lines read the
# results the project wrote). No paid API: the model is a local stub with hand-written example
# replies on a free 127.0.0.1 port; the key is a placeholder; cached models only.
cd "$(dirname "$0")"
../project1/run.sh > project1-run.out 2>&1
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL
export HF_HUB_OFFLINE=1 ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model
uv run --no-project --with pyyaml==6.0.2 --with rank-bm25==0.2.2 --with sentence-transformers==6.3.0 \
  --with anthropic==2.25.0 --with fastapi==0.168.5 --with uvicorn==0.58.0 --with httpx==0.29.0 \
  python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
