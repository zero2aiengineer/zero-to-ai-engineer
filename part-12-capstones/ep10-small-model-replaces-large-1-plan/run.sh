#!/bin/sh
# Capstone #10: run the project's plan checks and baseline (code/project4/run.sh), then replay every REPL
# line on screen. Local stub on 127.0.0.1 only; no real model, no API, no key, no network.
cd "$(dirname "$0")"
../project4/run.sh > project4-run.out 2>&1
MODEL="${MODEL:-example-large-model}" HF_HUB_OFFLINE=1 uv run --offline --no-project \
  --with scikit-learn==1.10.0 --with pyyaml==6.0.2 --with tokenizers --with huggingface_hub \
  --with torch==2.16.0 --with transformers==5.27.1 --with peft==0.22.0 python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
