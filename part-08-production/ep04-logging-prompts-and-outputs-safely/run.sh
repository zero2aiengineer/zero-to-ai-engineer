#!/bin/sh
# Start the stub and the service (naive mode first), replay the REPL lines, stop both.
# No paid API is called: the SDK talks to the local stub on 127.0.0.1:8803.
cd "$(dirname "$0")"
rm -f app.log events.jsonl payloads.db history.db
export ANTHROPIC_BASE_URL=http://127.0.0.1:8803 ANTHROPIC_API_KEY=sk-ant-placeholder
export MODEL=your-model-id
UV="uv run --no-project --with anthropic python -I"
wait_port() { for i in $(seq 1 30); do nc -z 127.0.0.1 "$1" 2>/dev/null && return; sleep 0.5; done; echo "port $1 never opened"; }
wait_closed() { for i in $(seq 1 30); do nc -z 127.0.0.1 "$1" 2>/dev/null || return; sleep 0.5; done; }
$UV stub.py & STUB=$!
wait_port 8803
NAIVE=1 $UV helper.py & SVC=$!
wait_port 8802
$UV replay.py naive
kill $SVC; wait_closed 8802
$UV helper.py & SVC=$!
wait_port 8802
$UV replay.py rest
kill $SVC $STUB
