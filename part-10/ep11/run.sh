#!/bin/sh
# Draw the image pages, OCR them, start the local stub on a free port, replay every REPL line, stop the stub.
# Needs: tesseract (Homebrew), swiftc (Xcode tools), the cached all-MiniLM-L6-v2 model. Nothing is downloaded
# except Python packages; no paid API is called.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export SHARED="${SHARED:-$(cd ../shared && pwd)}"
U="uv run --no-project --with pillow --with numpy --with sentence-transformers --with anthropic python -I"
$U make_kb.py
[ -x vision_ocr ] || swiftc -O vision_ocr.swift -o vision_ocr
$U ocr.py
STUB_PORT=$(python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])")
export STUB_PORT
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
$U replay.py 2>/dev/null | grep -v -e "Loading weights" -e "Could not reach the Hub" > replay.out
cat replay.out
