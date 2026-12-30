#!/bin/sh
# Evals #24: build the made-up week of logs, replay every REPL scene, run the
# monitor, then add the new cases and rerun the test-set eval. No API calls.
cd "$(dirname "$0")"
head -10 ../shared/cases.jsonl > cases10.jsonl
cp cases10.jsonl cases.jsonl
python3 -I make_logs.py
python3 -I replay.py > replay.out && cat replay.out
echo "===== monitor.py"; python3 monitor.py
echo "===== eval v3, 10 cases"; python3 eval.py replies_ep24_v3.json
echo "===== add_cases.py"; python3 add_cases.py
echo "===== eval v3, 12 cases"; python3 eval.py replies_ep24_v3.json
echo "===== eval v4, 12 cases"; python3 eval.py replies_ep24_v4.json
