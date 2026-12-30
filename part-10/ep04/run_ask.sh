#!/bin/sh
# Start the local stub, ask for fields, stop the stub. Nothing leaves this machine.
cd "$(dirname "$0")"
ORDERS=${ORDERS:-$PWD/../shared/orders.json}
lsof -ti tcp:8104 >/dev/null && { echo "port 8104 busy"; exit 1; }
U="uv run --no-project --with anthropic --with pydantic --with pillow python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
sleep 3
env -u ANTHROPIC_AUTH_TOKEN ANTHROPIC_API_KEY="sk-ant-..." ANTHROPIC_BASE_URL=http://127.0.0.1:8104 \
  MODEL=stub-model $U ask_fields.py "$ORDERS"
