---
base_model: sentence-transformers/all-MiniLM-L6-v2
library_name: transformers
pipeline_tag: text-classification
tags: [lora, peft, int8, torchao, bookshop-helper, made-up-data]
---
# Bookshop Helper message router (episode 20 mini-project)

## Model
all-MiniLM-L6-v2 with a 6-label head (orders, returns, delivery, stock, account, other), fine-tuned with LoRA
(r 8, alpha 8, dropout 0.1, query and value; 76,038 trainable of 22,791,564), merged, then Linear weights quantised
to int8 with torchao's Int8WeightOnlyConfig (90.9 MB to 58.7 MB). Served by `serve20.py` (FastAPI, 127.0.0.1).

## Intended use
Route made-up Bookshop Helper customer messages to a team. Messages with confidence below 0.75 go to a human.

## Not for
Real customers, other shops, other languages, or any decision about a person. Not tested on real traffic.

## Training data
600 made-up templated messages (seed 9), deduplicated to 180 unique texts from 48 templates; 133 train,
47 test, split by template (no template in both). Base model licence: apache-2.0, as its model card states (not legal advice); its own training data: see that card.

## Evaluation (local, one machine)
- Held-out test (47, templated): 46/47 = 0.979 (bootstrap 95% interval 0.936 to 1.000). Keyword rules score 1.000 here.
- Hard set (42 hand-written messages, labels the author's judgement): 0.714 (0.571 to 0.857);
  keyword rules 0.357, logistic regression on frozen embeddings 0.595, majority 0.167.
  Against logistic regression the paired interval for the gap includes 0 (-0.048 to +0.286).
- Threshold 0.75, picked on out-of-fold training predictions for 0.95 accuracy on answered messages:
  test 4/47 to a human, 43/43 right; hard 16/42 to a human, 24/26 = 0.923 right (0.808 to 1.000), below the target.
- int8: 1 of 89 labels and 1 of 89 routes changed against fp32.
- Latency over HTTP, one message at a time, 445 requests: int8 p50 3.35 ms, p95 3.62 ms; fp32 p50 2.68 ms.

## Limitations
Templated data is far easier than real wording. Softmax confidence is not a calibrated probability; two hard-set
messages were wrong at 0.80 and 0.85 confidence and would be answered automatically. Small test sets: one message
is 0.021 of the test score and 0.024 of the hard score.
