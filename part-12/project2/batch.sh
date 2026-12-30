#!/bin/sh
# One scored batch run against the local stub (Capstone #6). Usage: ./batch.sh DOCS OUT_DIR [VAR=value ...]
# e.g. ./batch.sh holdout release/holdout-v1 RULES=v1      ./batch.sh fresh release/fresh-v2 RULES=v2 STUB_DELAY=2.5
# Starts the stub on a free 127.0.0.1 port, runs the pipeline with structured logs, scores, evaluates, stops the stub.
# STUB_DELAY is a MADE-UP wait per model answer (seconds), so throughput is not measured at zero latency.
cd "$(dirname "$0")"
DOCS=$1; OUT=$2; shift 2
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
U="uv run -q --no-project --python 3.12 --with fpdf2==2.9.0 --with pypdf==7.4.2 --with pillow==13.0.0 --with pydantic==2.14.4 --with anthropic==2.25.0 python -I -B"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
export STUB_PORT=$(python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])")
lsof -ti tcp:$STUB_PORT >/dev/null && { echo "port $STUB_PORT busy"; exit 1; }
STUB_SETS=testset,holdout,fresh env "$@" $U stub/stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
export ANTHROPIC_API_KEY="sk-ant-..." MODEL="${MODEL:-stub-model}" ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
for i in $(seq 1 60); do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 0.5; done
export DOCS OUT_DIR="$OUT" LOG_FILE="$OUT/log.jsonl"
echo "{\"docs\": \"$DOCS\", \"env\": \"$*\"}" > "$OUT/run.json"
env "$@" $U pipeline.py && env "$@" $U score.py > /dev/null && env "$@" $U evaluate.py > /dev/null
