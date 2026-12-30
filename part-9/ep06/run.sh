#!/bin/sh
# Episode 6 (QLoRA and memory): runs everything locally on CPU with the cached MiniLM only.
# No model weights or datasets are downloaded (HF_HUB_OFFLINE=1). No API is called.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with transformers --with peft --with accelerate --with bitsandbytes --with scikit-learn python -I"
F='Loading weights|Hub|Warning|warn'
$UV replay.py 2>&1 | grep -v -E "$F" > replay.out        # every REPL line shown on screen
$UV memory.py 2>&1 | grep -v -E "$F" > memory.out        # weights, grads, Adam, activations
$UV quant.py 2>&1 | grep -v -E "$F" > quant.out          # own 4-bit quantiser vs bitsandbytes NF4 table
$UV qlora_toy.py 2>&1 | grep -v -E "$F" > qlora_toy.out  # 4-bit base + LoRA on the router
$UV seeds.py 2>&1 | grep -v -E "$F" > seeds.out          # same, seeds 1-3
$UV bnb_real.py 2>&1 | grep -v -E "$F" > bnb_real.out    # real bitsandbytes 4-bit + PEFT LoRA, CPU
