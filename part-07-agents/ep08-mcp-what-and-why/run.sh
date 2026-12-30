#!/bin/sh
# Agents #8: run the tiny MCP server and print real JSON-RPC exchanges.
# No model, no API key, no network: the server is a local subprocess on stdio.
# Needs ../shared/ (the Part 7 shop data). Every server started here is stopped
# by closing its stdin (exit code printed at the end of each .out file).
cd "$(dirname "$0")"
U="uv run --no-project --with mcp==2.4.1 python -I"
$U wire.py   > wire.out   2> wire.err     # spec 2026-07-28: server/discover, tools/list, tools/call, ...
$U legacy.py > legacy.out 2> legacy.err   # spec 2025-11-25: initialize, notifications/initialized, tools/list
python3 -I glue.py > glue.out             # the REPL lines in the 'glue' scene
