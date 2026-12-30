#!/bin/sh
# Episode 17: rerun everything (CPU, cached all-MiniLM-L6-v2 only; nothing downloaded but packages).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with sentence-transformers --with datasets --with accelerate python -I"
$UV base.py questions17.json > base.out 2>/dev/null   # the whole 200-question set, before training
$UV inbatch17.py > inbatch.out                         # one batch of 4: the in-batch negatives grid
$UV pick17.py > pick.out                               # epochs and learning rate, picked on train-only validation
$UV train17.py 8 5e-5 tuned17 17 > train.out           # the real run: writes tuned17/ (not kept) and tuned17.json
for s in 18 19; do $UV train17.py 8 5e-5 seed$s $s > seed$s.out; rm -rf seed$s; done
$UV show17.py > show.out                               # every on-screen table
for s in hook before pairs leak train results moved general; do echo "### $s"; $UV film17.py $s; done > film.out   # the exact on-screen tables
$UV replay17.py > replay.out                           # the >>> lines in the embed and in-batch scenes
