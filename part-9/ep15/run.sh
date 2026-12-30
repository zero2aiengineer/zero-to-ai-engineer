#!/bin/sh
# Episode 15: rerun everything (cached SmolLM2-360M-Instruct only; nothing downloaded but packages). Local, one machine.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 MODEL=HuggingFaceTB/SmolLM2-360M-Instruct
UV="uv run --no-project --with torch --with transformers --with accelerate python -I"
$UV cfg15.py > cfg.out 2>/dev/null                                   # config numbers + real cache tensor bytes (bf16, CPU)
OUT=cache_mps.json $UV cache15.py 2>/dev/null                        # use_cache on vs off, 4 lengths, MPS fp32, median of 5
DEV=cpu RUNS=3 OUT=cache_cpu.json $UV cache15.py 2>/dev/null | grep '^{' > cache_cpu.out   # same on CPU, median of 3
OUT=step_mps.json $UV step15.py 2>/dev/null                          # prefill vs one decode step vs no-cache step, median of 7
OUT=batch_mps.json $UV batch15.py 2>/dev/null > batch_mps.out        # batch 1-16, left padding, median of 5
OUT=batch_mps2.json $UV batch15.py 2>/dev/null > batch_mps2.out      # second run
$UV long15.py > long.out 2>/dev/null                                 # which batched reply hit the 128 cap
$UV pad15.py > pad.out 2>&1                                          # right vs left padding (keeps the warning)
$UV replay15.py > replay.out 2>/dev/null                             # the film's >>> lines
python3 -I show15.py > show.out                                      # the on-screen tables
