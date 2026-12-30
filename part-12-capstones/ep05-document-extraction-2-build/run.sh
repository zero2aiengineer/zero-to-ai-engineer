#!/bin/sh
# Capstone #5: run the whole project (../project2/run.sh), then the same batch with the fix switched off,
# Needs uv, tesseract, swiftc, pdftoppm (poppler). Downloads only Python packages; no paid API, no real key.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
../project2/run.sh > "${RUN_OUT:-project-run.out}" 2>&1 || { echo "project run failed"; exit 1; }
U="uv run -q --no-project --python 3.12 --with fpdf2==2.9.0 --with pypdf==7.4.2 --with pillow==13.0.0 --with pydantic==2.14.4 --with anthropic==2.25.0 python -I -B"
free() { python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])"; }
export STUB_PORT=$(free)
lsof -ti tcp:$STUB_PORT >/dev/null && { echo "port $STUB_PORT busy"; exit 1; }
$U ../project2/stub/stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
export ANTHROPIC_API_KEY="sk-ant-..." MODEL="${MODEL:-stub-model}" ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
for i in $(seq 1 60); do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 0.5; done
mkdir -p before
OUT_DIR="$PWD/before" CATALOGUE_CHECK=0 $U ../project2/pipeline.py
OUT_DIR="$PWD/before" $U ../project2/score.py > /dev/null
$U replay.py > "${OUT:-replay.out}" 2>&1
kill $S 2>/dev/null
