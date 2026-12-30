#!/bin/sh
# Run every piece of code shown in RAG #5 for real (no API, no key needed).
# Needs ./help -> ../shared/help (the shared help centre).
cd "$(dirname "$0")"
[ -e help ] || ln -s ../shared/help help
unset ANTHROPIC_API_KEY OPENAI_API_KEY
export ANONYMIZED_TELEMETRY=False HF_HUB_DISABLE_TELEMETRY=1 TQDM_DISABLE=1
U="uv run -q --no-project --with sentence-transformers --with chromadb python -I"
R() { $U -c "import sys; sys.argv=['$1','$2']; sys.path.insert(0,'.'); exec(open('$1').read())"; }
rm -rf helpdb
trap 'rm -rf helpdb' EXIT
echo "===== build.py"; R build.py
R replay.py main
R replay.py persist
echo "===== whole.py"; R whole.py
echo "===== timing.py (times depend on the machine)"; R timing.py
