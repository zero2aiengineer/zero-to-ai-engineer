#!/bin/sh
# Starts the stub on a free local port, replays the REPL, runs the router, stops the stub.
set -e
cd "$(dirname "$0")"
PORT=8991
UV="uv run --no-project --with torch --with transformers --with sentence-transformers --with scikit-learn --with anthropic --with pydantic python -I"
python3 -I stub.py $PORT & STUB=$!
trap 'kill $STUB' EXIT
sleep 1
export MODEL=stub-model STUB_URL=http://127.0.0.1:$PORT ANTHROPIC_API_KEY=placeholder-not-a-key HF_HUB_OFFLINE=1
$UV replay.py > replay.out 2>&1
$UV router.py 2>&1 | grep -v -E "Hub|Loading weights" > router.out
