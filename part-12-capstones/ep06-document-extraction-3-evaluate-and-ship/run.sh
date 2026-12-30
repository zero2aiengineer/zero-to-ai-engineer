#!/bin/sh
# Capstone #6: run the whole project (../project2/run.sh: episode 5, then the held-out and fresh batches,
# Needs uv and tesseract; swiftc for Apple Vision on a Mac. Downloads only Python packages; no paid API, no real key.
# Throughput (docs_per_minute) changes from run to run; the film shows the run recorded in replay.out.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
../project2/run.sh > "${RUN_OUT:-project-run.out}" 2>&1 || { echo "project run failed"; exit 1; }
U="uv run -q --no-project --python 3.12 --with fpdf2==2.9.0 --with pypdf==7.4.2 --with pillow==13.0.0 --with pydantic==2.14.4 --with anthropic==2.25.0 python -I -B"
$U replay.py > "${OUT:-replay.out}" 2>&1
