#!/bin/sh
# Start the local stub, run ask.py, stop the stub. Nothing leaves this machine.
cd "$(dirname "$0")"
ORDERS=${ORDERS:-$(cd ../shared && pwd)/orders.json}
lsof -ti tcp:8102 >/dev/null && { echo "port 8102 busy"; exit 1; }
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with pillow python -I"
$U make_photo.py
$U sizes.py
$U stub.py & S=$!
trap 'kill $S; rm -f photo.jpg photo.png' EXIT  # big files: rebuilt each run
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8102 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=sk-ant-placeholder MODEL=example-model ANTHROPIC_BASE_URL=http://127.0.0.1:8102
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['ask.py','$ORDERS']; exec(open('ask.py').read())"
