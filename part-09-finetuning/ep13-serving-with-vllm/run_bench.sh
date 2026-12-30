#!/bin/bash
# Start our server in each mode on a free 127.0.0.1 port, run the client, stop the server.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 MODEL=${MODEL:-HuggingFaceTB/SmolLM2-135M-Instruct}
UV="uv run --no-project --with torch --with transformers --with fastapi --with uvicorn --with openai python -I"
run() {  # mode how label [mixed]
  PORT=$(python3 -I -c "import socket;s=socket.socket();s.bind(('127.0.0.1',0));print(s.getsockname()[1]);s.close()")
  MODE=$1 $UV -m uvicorn --app-dir . server13:app --host 127.0.0.1 --port $PORT --log-level warning > server_$3.log 2>&1 &
  SPID=$!
  for i in $(seq 1 120); do curl -s "http://127.0.0.1:$PORT/health" >/dev/null && break; sleep 0.5; done
  echo "# port $PORT free and in use by our server (pid $SPID)" >&2
  $UV bench13.py $PORT $2 $3 $4 | tee -a bench.jsonl
  kill $SPID; wait $SPID 2>/dev/null || true
}
: > bench.jsonl
run single seq one_at_a_time
run naive conc naive_concurrent
run static conc static_batch
run static conc static_mixed mixed
run single seq single_mixed mixed
