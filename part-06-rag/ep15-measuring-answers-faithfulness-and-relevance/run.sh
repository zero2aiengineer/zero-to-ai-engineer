#!/bin/sh
# Start the local stub, run the replay and the grid, stop the stub.
# Needs ./help -> ../shared/help
cd "$(dirname "$0")"
[ -e help ] || ln -s ../shared/help help
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with sentence-transformers python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 1 20); do lsof -ti tcp:8815 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8815
$U -c "import sys; sys.path.insert(0,'.'); exec(open('grid.py').read())" 2>/dev/null > grid.out
[ -e replay.py ] && $U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())" 2>/dev/null > replay.out
[ -e whole.py ] && { echo "===== whole.py"; $U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())" 2>/dev/null; } > whole.out
true
