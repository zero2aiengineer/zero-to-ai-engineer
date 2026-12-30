#!/bin/sh
# Start the local stub, run the replay and the recap, stop the stub.
# Needs ./help -> ../shared/help and ./terms-of-sale.md -> ../shared/terms-of-sale.md
cd "$(dirname "$0")"
[ -e help ] || ln -s ../shared/help help
[ -e terms-of-sale.md ] || ln -s ../shared/terms-of-sale.md terms-of-sale.md
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with sentence-transformers python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8799 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8799
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())" 2>/dev/null
echo "===== whole.py"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('whole.py').read())" 2>/dev/null
