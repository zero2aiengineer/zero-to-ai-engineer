# Shared made-up data for Part 9 (Fine-tuning and Open Models)

Copied from Part 8: help/ (20 help pages), customers.json, orders.json, stock.json, shop.py (made-up shop, GBP prices,
TODAY = 2026-12-24; BK-1005's 14-day damage window has passed).

New for Part 9:
- make_messages.py + messages.jsonl: 600 made-up customer messages, seed 9, labels orders / returns / delivery /
  stock / account / other (100 each). Templated, so they are easier than real traffic — say so on screen.
  Use a fixed split (e.g. first 480 train, last 120 test, or sklearn train_test_split with random_state=9).

Models already on this machine (Hugging Face cache, load with HF_HUB_OFFLINE=1; do NOT download others):
- sentence-transformers/all-MiniLM-L6-v2 (encoder, embeddings; Apache-2.0)
- cross-encoder/ms-marco-MiniLM-L6-v2 and cross-encoder/ms-marco-MiniLM-L2-v2 (rerankers; teacher/student pair)
- intfloat/multilingual-e5-small (encoder)
Check each model's licence on its model card before stating it.
- Warning: templates repeat, so many texts are exact or near duplicates. Dedupe and split by template-free text before
  training, or test scores will be inflated by leakage (episode 3 shows this for real).
- Normalised dedupe (ep 1): 180 unique texts from 48 templates; split by template (ep 1 used 133 train / 47 test).
- hard_test_ep10.jsonl (episode 10): 42 hand-written made-up messages, 7 per label, wording not taken from the templates; labels are the author's judgement. A harder held-out test set for the router.

Added 2026-12-25 (user approved the download): SmolLM2-135M-Instruct (269 MB) and SmolLM2-360M-Instruct (724 MB),
HuggingFaceTB, safetensors only, in the HF cache. Use with HF_HUB_OFFLINE=1. Licence: read its model card.
- prefs_ep08.json (episode 8): 52 hand-written made-up preference pairs (prompt, chosen, rejected, kind; 40 train / 12 test with a key fact per test prompt) for DPO; labels are the author's judgement. Written by code/ep08/make_prefs.py.
