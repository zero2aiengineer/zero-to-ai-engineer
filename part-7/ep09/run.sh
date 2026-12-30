#!/bin/sh
# Agents #9: run the bookshop MCP server for real and replay every REPL line
# shown in the film. No model, no API key, no network beyond installing
# packages. Needs ../shared/ (the Part 7 shop data). Python 3.12, mcp 2.4.1.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
[ -x .venv/bin/python ] || { uv venv -q -p 3.12 .venv && uv pip install -q -p .venv "mcp[cli]==2.4.1"; }
PY="$PWD/.venv/bin/python"
"$PY" -I replay.py > replay.out 2> replay.err      # SDK Client over stdio
"$PY" -I wire.py > wire.out                         # raw JSON-RPC lines by hand
"$PY" -I noisy.py > noisy.out 2> noisy.err          # a server that print()s
# MCP Inspector CLI (Node; no account). Exit code 5 = the tool returned isError.
npx -y @modelcontextprotocol/inspector@2.20.0 --cli "$PY" -I shop_server.py \
    --method tools/list > insp_list.out 2>/dev/null
npx -y @modelcontextprotocol/inspector@2.20.0 --cli "$PY" -I shop_server.py \
    --method tools/call --tool-name get_order --tool-arg order_id=BK-1042 \
    > insp_call.out 2>/dev/null
rm -rf __pycache__
