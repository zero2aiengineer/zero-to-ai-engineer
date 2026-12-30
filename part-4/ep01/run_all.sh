#!/bin/sh
# Runs every snippet against the local stub on 127.0.0.1:47801.
# Start it first in another terminal: uv run --no-project python -I stub_ep01.py
# The key is the docs' placeholder, not a real key. HOME points at an
# empty folder so no saved sign-in is found.
cd "$(dirname "$0")"
H=$PWD/fakehome; mkdir -p "$H"
R="uv run --no-project --with anthropic --with pydantic python -I"
echo "== no key"
env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN HOME=$H MODEL=your-model-id ANTHROPIC_BASE_URL=http://127.0.0.1:47801 $R pantry_chat.py 2>&1 | tail -1
echo "== pantry_chat.py"
env -u ANTHROPIC_AUTH_TOKEN HOME=$H ANTHROPIC_API_KEY='sk-ant-...' ANTHROPIC_BASE_URL=http://127.0.0.1:47801 MODEL=your-model-id $R pantry_chat.py
echo "== demo.py"
env -u ANTHROPIC_AUTH_TOKEN HOME=$H ANTHROPIC_API_KEY='sk-ant-...' ANTHROPIC_BASE_URL=http://127.0.0.1:47801 MODEL=your-model-id $R demo.py
