#!/bin/sh
# Start the local stub, replay every REPL line shown in Agents #10, stop
# the stub. MCP servers are started (and stopped) by the agent itself
# over stdio. No real API, no key, no paid call. Needs ./shared/ (a copy
# of the Part 7 shop data) or ../shared/ next to this folder.
cd "$(dirname "$0")"
[ -d shared ] || ln -s ../shared shared
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with mcp==2.4.1 python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8810 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8810
$U replay.py > replay.out 2>replay.err
