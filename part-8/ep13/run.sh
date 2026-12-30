#!/bin/sh
# One run per setup: start the stub and the service, send 100 requests, stop both.
cd "$(dirname "$0")"
export SHARED="${SHARED:-$PWD/../shared}"
export MODEL=placeholder-model-id SEED=13   # the stub only echoes MODEL
U="uv run -q --no-project --with fastapi --with uvicorn --with httpx python -I"
N=${N:-100}
run() { # name PROMPT STEPS STREAM
  $U -m uvicorn stub:app --app-dir . --host 127.0.0.1 --port 18913 --log-level warning & A=$!
  PROMPT=$2 STEPS=$3 STREAM=$4 $U -m uvicorn service:app --app-dir . --host 127.0.0.1 --port 18813 --log-level warning & B=$!
  for i in $(seq 1 40); do curl -s -o /dev/null 127.0.0.1:18813/docs && curl -s -o /dev/null 127.0.0.1:18913/docs && break; sleep 0.5; done
  $U load.py $N $1
  kill $A $B; wait $A $B 2>/dev/null
}
run before full seq 0
run trim   trim seq 0
run par    trim par 0
run stream trim par 1
