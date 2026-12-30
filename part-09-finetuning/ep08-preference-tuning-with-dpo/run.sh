#!/bin/sh
# Episode 8: DPO on SmolLM2-135M-Instruct (cached), LoRA, CPU, seeded. About 3 minutes in all, local, one machine.
# common.py reads prefs_ep08.json from this folder (a copy of ../shared/prefs_ep08.json, written by make_prefs.py).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with transformers --with peft --with trl --with datasets python -I"
python3 -I make_prefs.py                       # writes prefs_ep08.json (40 train, 12 test pairs)
python3 -I test_checker.py                     # the rule checker against the hand labels
$UV gen.py base before.json                    # greedy replies, base model
for x in A:5e-5 B:2e-4 C:5e-4; do n=${x%%:*}; lr=${x##*:}
  $UV train_dpo.py runs/run$n $lr 4            # writes runs/run$n/log_history.json and adapter/
  $UV gen.py runs/run$n/adapter after$n.json
  python3 -I report.py before.json after$n.json
done
for c in pairs checker evals lr; do python3 -I show8.py $c; done
