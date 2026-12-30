#!/bin/bash
cd "$(dirname "$0")"; export HF_HUB_OFFLINE=1 TARGET=${TARGET:-HuggingFaceTB/SmolLM2-360M-Instruct} DRAFT=${DRAFT:-HuggingFaceTB/SmolLM2-135M-Instruct}
UV="uv run --no-project --with torch --with transformers python -I"
F='Loading|Warning|warn|deprecat|return forward'
$UV spec16.py 2>&1 | grep -E "^(returns|delivery|damaged|repeat|poem|gift) " > spec.out
$UV rounds16.py damaged 2>&1 | grep -v -E "$F" > rounds.out
$UV replay16.py 2>&1 | grep -v -E "$F" > replay.out
python3 -I show16.py all > show.out
