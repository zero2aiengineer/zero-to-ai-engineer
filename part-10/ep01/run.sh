#!/bin/sh
# Draw the receipt, start the local stub on a free port, replay every REPL line, stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with pillow --with numpy --with anthropic python -I"
$U draw_receipt.py
STUB_PORT=$(python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])")
export STUB_PORT
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
$U replay.py
echo "===== whole.py"
$U whole.py
uv run --no-project --with pillow python -I crops.py
