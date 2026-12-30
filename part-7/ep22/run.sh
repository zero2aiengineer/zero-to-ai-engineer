#!/bin/sh
# Start the local stub, replay every REPL line (or run the script named), stop the stub.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U stub22.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do lsof -ti tcp:8822 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-big MODEL_SMALL=stub-small ANTHROPIC_BASE_URL=http://127.0.0.1:8822
F=${1:-replay.py}
$U -c "import sys; sys.path.insert(0,'.'); exec(open('$F').read())"
