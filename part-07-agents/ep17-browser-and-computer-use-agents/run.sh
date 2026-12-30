#!/bin/sh
# Agents #17: start the made-up admin page (127.0.0.1:8817) and the model stub
# (127.0.0.1:8818), replay every REPL line shown in the video, stop both.
# Local only: no real API, no key, no paid call. The browser is the installed
# Google Chrome driven by Playwright (channel="chrome"); every request that is
# not to 127.0.0.1:8817 is aborted. Needs ../shared/ (the Part 7 shop data).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with playwright python -I"
$U admin_server.py ../shared & A=$!
$U stub17.py & S=$!
trap 'kill $A $S' EXIT
for i in $(seq 1 20); do lsof -ti tcp:8817 >/dev/null && lsof -ti tcp:8818 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8818
$U "${1:-replay.py}" > replay.out 2> replay.err
