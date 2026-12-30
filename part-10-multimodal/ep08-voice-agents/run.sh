#!/bin/sh
# See and Hear #8: make the audio with `say`, start the local stub on 8108,
# replay every REPL line on screen, stop the stub. No real API, no key.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY OPENAI_API_KEY
U="uv run --no-project --with anthropic --with openai --with numpy python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8108
export OPENAI_API_KEY=placeholder-not-a-key OPENAI_BASE_URL=http://127.0.0.1:8108/v1
export MODEL=stub-model STT_MODEL=stub-stt-model
lsof -ti tcp:8108 >/dev/null && { echo "port 8108 busy"; exit 1; }
$U make_audio.py
$U stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8108 >/dev/null && break; sleep 1; done
$U replay.py "$@" > replay.out 2>&1
