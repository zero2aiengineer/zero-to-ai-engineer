#!/bin/bash
# Episode 20: rerun the whole mini-project (CPU, cached all-MiniLM-L6-v2 only; nothing downloaded but packages).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
PKG="--with torch --with torchao --with transformers --with peft --with sentence-transformers --with scikit-learn --with fastapi --with uvicorn"
UV="uv run --no-project $PKG python -I"
$UV clean20.py  > clean.out
$UV train20.py 2>/dev/null > train.out      # writes probs.json and router_fp32/ (90.9 MB, not kept)
$UV base20.py 2>/dev/null > base.out
$UV hook20.py   > hook.out
$UV thresh20.py > thresh.out; $UV thresh20.py --apply > apply.out
$UV quant20.py 2>/dev/null > quant.out
port_free() { ! lsof -nP -iTCP:$1 -sTCP:LISTEN >/dev/null 2>&1; }
serve() {  # $1 = port, $2 = QUANT
  port_free $1 || { echo "port $1 busy"; exit 1; }
  QUANT=$2 uv run --no-project $PKG uvicorn serve20:app --host 127.0.0.1 --port $1 --log-level warning > server_$1.log 2>&1 &
  PID=$!; for i in $(seq 1 120); do curl -s 127.0.0.1:$1/health >/dev/null && return; sleep 1; done; exit 1; }
serve 8720 1
{ python3 -I ask.py "Where is my order BK-1042?"; python3 -I ask.py "Is there parking near your store?"; python3 -I ask.py ""; } > ask.out
python3 -I bench20.py 8720 > bench_int8.out
kill $PID; sleep 2; port_free 8720
serve 8721 0
python3 -I bench20.py 8721 > bench_fp32.out
kill $PID; sleep 2; port_free 8721
