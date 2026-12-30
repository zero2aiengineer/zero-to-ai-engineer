---
# Model card for the shipped small router (v2). Metadata as the Hugging Face model card docs describe; sections
# after Mitchell et al., "Model Cards for Model Reporting" (arXiv 1810.03993, 2018), tailored to this project.
base_model: sentence-transformers/all-MiniLM-L6-v2
pipeline_tag: text-classification
language: en
# no license field: our head has no licence; the base model's card states apache-2.0 (see Licences)
---
# Bookshop router v2 (small model, large-model fallback)

Made up and small: a course project for a made-up UK bookshop. Education, not legal advice. Reviewed 2026-12-26.

## What it is
- Frozen all-MiniLM-L6-v2 sentence embeddings (384 numbers per message) + a 6-label logistic-regression head
  (2,310 trained weights, `models/router_a_head.pt`).
- Labels: orders, returns, delivery, stock, account, other.
- Confidence = top softmax probability. At or above 0.87 the small model answers; below, the large model does
  (`client.messages.create`, today's prompt); if that fails, label "other" and the human queue.

## Intended use
Route Bookshop Helper's customer messages to the right queue. Not for decisions about a customer, refunds or
anything with legal effect; a routing mistake must be cheap to fix (a person re-routes it).

## Training data
- 168 labels from the large model (the teacher): 132 from episode 11 (1 invalid reply dropped) + 36 hard-style
  messages written for episode 12. The teacher is a local stub with hand-written example replies, so 8 of 168
  labels disagree with the shop's own labels on purpose (label noise the student copies).
- All texts made up; 0 hits for names, emails, phones, postcodes or cards by Part 11 #7's detector (R4).

## Evaluation (scored against the shop's labels; `results/eval.json`)
| set | messages | large only (stub) | v2 served | fallback |
|---|---|---|---|---|
| test (templates unseen in training) | 47 | 45 | 47 | 5 (11%) |
| hard (hand-written; its style shaped the slice) | 42 | 38 | 40 | 11 (26%) |
| new held-out (episode 12, new styles, never trained or tuned on) | 42 | 39 | 40 | 9 (21%) |

The large model's scores are set by hand-written example replies, so they are a stand-in, not a measurement.
New set by style: formal 6/6, text-speak 11/11, story 7/7, polite 7/9, fragment 9/9.
Latency: see `results/eval.json` (local, one machine; small path p95 a few ms, target 50 ms).

## Limits
- English only; tiny made-up data; 42-message sets give wide intervals (9/42 fallback: 95% Wilson 0.117–0.359).
- Sure and wrong happens: "recommend something like a cosy crime series" → stock at 0.957 (should be other).
- New topics the shop never saw land in a confident wrong label or in fallback; watch the drift rule
  (`plan/drift.yaml`): on the new set the low-confidence share was 21%, over the 20% alert line.
- The hard set is no longer a clean check for v2 (the 36-message slice was written in its style).

## Licences (by reference to Safe AI #11, Part 11)
- all-MiniLM-L6-v2: its model card's `license:` field states apache-2.0 (read from the local cache by Part 11 #11's
  `card_licence`, risk check R3). Apache-2.0 s.4(a): give anyone you pass it on to a copy of the licence (as Part 11 #11 read it).
- Our head and the made-up data: no licence given. Python packages: run Part 11 #11's `check_packages`.
- Training on a provider's outputs: the provider's terms may restrict it; read them yourself (named as risk R3,
  not summarised here). Education, not legal advice.

## Owner and rollback
Owner: the shop's support lead (example). Rollback: `ROUTER_MODE=large_only` (ROLLOUT.md).
