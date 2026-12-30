#!/bin/sh
# One streamed request with every change on; prints each SSE event and when it arrived.
cd "$(dirname "$0")"
export SHARED="${SHARED:-$PWD/../shared}"
export MODEL=placeholder-model-id SEED=13
U="uv run -q --no-project --with fastapi --with uvicorn --with httpx python -I"
$U -m uvicorn stub:app --app-dir . --host 127.0.0.1 --port 18913 --log-level warning & A=$!
PROMPT=trim STEPS=par STREAM=1 $U -m uvicorn service:app --app-dir . --host 127.0.0.1 --port 18813 --log-level warning & B=$!
for i in $(seq 1 40); do curl -s -o /dev/null 127.0.0.1:18813/docs && curl -s -o /dev/null 127.0.0.1:18913/docs && break; sleep 0.5; done
$U stream_demo.py
echo "--- raw SSE, first 3 events (curl -N)"
curl -sN "127.0.0.1:18813/ask?q=Where+is+BK-1003%3F&order=BK-1003" | head -9
kill $A $B; wait $A $B 2>/dev/null
