#!/bin/bash
# Rerun everything for Fine-tuning #13 (local, one machine; timings will differ run to run).
# Needs SmolLM2-135M/360M-Instruct already in the Hugging Face cache. Starts and stops its own servers on 127.0.0.1.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
for k in 1 2; do ./run_bench.sh >/dev/null; cp bench.jsonl bench_run$k.jsonl
  for f in server_*.log; do grep generate $f | sed "s/^/$k $f: /"; done > gen_run$k.log; done
python3 -I show13.py all > show.out
uv run --no-project --with torch --with transformers python -I kv13.py > kv.out 2>/dev/null
./replay.sh > /dev/null 2>&1
