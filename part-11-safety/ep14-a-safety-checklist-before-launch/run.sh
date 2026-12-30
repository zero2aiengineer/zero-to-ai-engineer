#!/bin/sh
# Safe AI #14: run the pre-launch checklist for real, as the film shows it:
# first run (two made-up gaps), the two fixes, the final run, the report.
# Works on a copy (demo/) so release/ keeps its first state. Every check runs
# an earlier episode's code in a temporary copy of code/ep01-ep13 + shared.
# Local only: stubs on 127.0.0.1:8203-8206 are started and stopped per check.
# Needs the cached all-MiniLM-L6-v2 (HF_HUB_OFFLINE=1: nothing is downloaded).
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
export PART_CODE="${PART_CODE:-$(cd .. && pwd)}" PYTHONDONTWRITEBYTECODE=1 COLUMNS=200
for p in 8203 8204 8205 8206; do lsof -ti tcp:$p >/dev/null && { echo "port $p busy"; exit 1; }; done
rm -rf demo && mkdir demo && cp -R launch_check.py release demo/
python3 -I -B -u replay.py > "${OUT:-replay.out}" 2>&1
cp demo/LAUNCH-REPORT.md LAUNCH-REPORT.md
rm -rf demo   # rebuilt on every run
