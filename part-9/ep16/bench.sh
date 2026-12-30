#!/bin/bash
cd "$(dirname "$0")"; export HF_HUB_OFFLINE=1 TARGET=${TARGET:-HuggingFaceTB/SmolLM2-360M-Instruct} DRAFT=${DRAFT:-HuggingFaceTB/SmolLM2-135M-Instruct} RUNS=5
UV="uv run --no-project --with torch --with transformers python -I"
for tag in run1 run2; do for d in "cpu fp32" "mps fp32" "mps fp16"; do
  TAG=$tag $UV assist16.py $d > log_assist_${tag}_${d/ /_}.txt 2>&1
  $UV cost16.py $d > log_cost_${tag}_${d/ /_}.txt 2>&1
done; done
echo done
