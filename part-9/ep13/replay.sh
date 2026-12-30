#!/bin/bash
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 MODEL=${MODEL:-HuggingFaceTB/SmolLM2-135M-Instruct}
UV="uv run --no-project --with torch --with transformers --with fastapi --with uvicorn --with openai python -I"
PORT=$(python3 -I -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1]);s.close()")
MODE=single $UV -m uvicorn --app-dir . server13:app --host 127.0.0.1 --port $PORT --log-level warning > server_replay.log 2>&1 &
SPID=$!
for i in $(seq 1 120); do curl -s "http://127.0.0.1:$PORT/health" >/dev/null && break; sleep 0.5; done
{ echo "$ curl 127.0.0.1:$PORT/health"; curl -s "http://127.0.0.1:$PORT/health"; echo; } > replay.out
$UV replay13.py $PORT | tee -a replay.out
kill $SPID; wait $SPID 2>/dev/null || true
