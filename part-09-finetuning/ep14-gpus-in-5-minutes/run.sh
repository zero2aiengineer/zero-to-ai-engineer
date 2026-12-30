#!/bin/sh
# Episode 14: rerun everything (cached SmolLM2-360M-Instruct only for kv14.py; nothing downloaded but packages).
# Timings are local, one machine (Apple M4 Pro, 24 GB); numbers will differ on other machines and between runs.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch python -I"
$UV dtypes14.py > dtypes.out 2>/dev/null                    # bytes per number, fp16 overflow
$UV matmul14.py 2>/dev/null; mv matmul.json matmul_run1.json # matmul GFLOP/s by size, CPU vs MPS
$UV matmul14.py 2>/dev/null; mv matmul.json matmul_run2.json # second run (the film shows run 2)
$UV bound14.py 2>/dev/null; mv bound.json bound_run1.json   # matmul vs add on the same 4096x4096 data
$UV bound14.py 2>/dev/null; mv bound.json bound_run2.json   # second run (the film shows run 2)
$UV matvec14.py 2>/dev/null                                 # one token vs 64 through a 960->2560 layer
$UV bw14.py > bw.out 2>/dev/null                            # achieved bandwidth, add on 8192x8192
uv run --no-project --with torch --with transformers python -I kv14.py > kv.out 2>/dev/null   # real KV cache bytes
$UV replay14.py > replay.out 2>/dev/null                    # the film's >>> lines
for c in matmul bound matvec; do echo "== $c"; python3 -I show14.py $c; done > show.out
