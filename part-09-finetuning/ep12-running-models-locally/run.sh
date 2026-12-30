#!/bin/sh
# Episode 12: rerun everything (cached SmolLM2-135M/360M-Instruct only; nothing downloaded but packages).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with transformers --with accelerate python -I"
$UV load12.py > load.out 2>/dev/null                        # load, chat template, greedy vs sampling (fp32, CPU)
OUT=bench_run1.json $UV bench12.py 2>/dev/null              # TTFT and tok/s, CPU vs MPS, both sizes (local, one machine)
OUT=bench_run2.json $UV bench12.py 2>/dev/null              # second full run
$UV mem12.py > mem.out 2>/dev/null                          # params x bytes vs MPS allocated memory
$UV answers12.py > answers_mps.out 2>/dev/null              # Bookshop questions, greedy, page in prompt (MPS)
DEV=cpu $UV answers12.py HuggingFaceTB/SmolLM2-360M-Instruct > answers_cpu.out 2>/dev/null
MODEL=HuggingFaceTB/SmolLM2-360M-Instruct $UV replay12.py > replay.out 2>/dev/null   # the film's >>> lines
for c in speed sizes answers 135; do python3 -I show12.py $c; done > show.out
