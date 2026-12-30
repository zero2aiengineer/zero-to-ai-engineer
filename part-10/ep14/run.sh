#!/bin/sh
# Draw the receipts, start the local stub and the FastAPI app on free 127.0.0.1 ports,
# upload all 20 receipts, evaluate, stop both servers. Needs tesseract (Homebrew) and swiftc.
# Nothing is downloaded except Python packages; no paid API is called.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
export SHARED="${SHARED:-$(cd ../shared && pwd)}"
U="uv run --no-project --python 3.12 --with pillow --with numpy --with pydantic --with anthropic --with fastapi --with uvicorn --with python-multipart --with httpx python -I"
rm -rf receipts uploads review_queue.jsonl
$U make_receipts.py
[ -x vision_ocr ] || swiftc -O vision_ocr.swift -o vision_ocr
free() { python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])"; }
export STUB_PORT=$(free) APP_PORT=$(free)
for p in $STUB_PORT $APP_PORT; do lsof -ti tcp:$p >/dev/null && { echo "port $p busy"; exit 1; }; done
echo "stub on 127.0.0.1:$STUB_PORT, app on 127.0.0.1:$APP_PORT (both checked free)"
$U stub.py & S=$!
export ANTHROPIC_API_KEY="sk-ant-..." MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
$U -m uvicorn app:app --app-dir "$PWD" --host 127.0.0.1 --port $APP_PORT --log-level warning & A=$!
trap 'kill $S $A 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:$APP_PORT >/dev/null && lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 1; done
$U client.py
$U evaluate.py
$U replay.py > replay.out
cat replay.out
