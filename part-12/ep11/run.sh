#!/bin/sh
# Capstone #11: replay every REPL line on screen, then run the whole project (plan, then build; servers
# stopped at the end) so results/ ends as the project writes it.
# No paid API: the large model is a local stub with hand-written example replies on a free 127.0.0.1 port;
# the key is a placeholder; cached models only (HF_HUB_OFFLINE=1). Timings are local, one machine.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL
export HF_HUB_OFFLINE=1 ANTHROPIC_API_KEY=placeholder-not-a-key MODEL="${MODEL:-example-large-model}"
uv run --offline --no-project --with scikit-learn==1.10.0 --with pyyaml==6.0.2 --with tokenizers \
  --with torch==2.16.0 --with transformers==5.27.1 --with peft==0.22.0 --with anthropic==2.25.0 \
  --with fastapi==0.168.5 --with uvicorn==0.58.0 --with httpx==0.29.0 \
  python -I -B -u replay.py "$@" 2>&1 | grep -v -E "^Warning: You are sending unauthenticated" > "${OUT:-replay.out}"
../project4/run.sh > project4-run.out 2>&1
