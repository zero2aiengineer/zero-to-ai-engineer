# Changelog — invoice extractor (project 2)

All numbers are real output of `run.sh` on made-up invoices, on one Mac (local, one machine). Model replies come
from a local stub and are hand-written example replies, so model-route accuracy tests the checks, not a model.
Cost uses made-up prices (USD 1.80 / USD 9.00 per million input / output tokens) and example token counts.

## 0.2.0 — 2026-12-26 (episode 6: evaluate and ship)

### First score on unseen data (RULES=v1, unchanged from episode 5)
Held-out batch `holdout/` (30 invoices, seed 66, new supplier G, new layout H for Northgate Books):
240 fields, 237 right (0.988); review rate 0.333 (10 of 30); accepted but wrong 1 (h29, supplier "Rosa
Quill"); planted problems caught 4 of 5 (h21's note on a scan was missed); review precision 0.6 (4 false
alarms: h02, h16, h23, h30, all "not in our catalogue" for titles printed with "(pbk)" or "(hbk)").
`release_gate.py --targets plan release/holdout-v1` → **RELEASE: BLOCKED** (5 failed).

### Changes (RULES=v2), each from the held-out error analysis
1. Catalogue match ignores a format tag, "(pbk)", "(hbk)", "(paperback)", "(hardback)": same book.
2. Supplier must be on `suppliers.json` (the suppliers the bookkeeper has set up). h29's "Rosa Quill" now
   goes to a person instead of being accepted wrong.
3. Tripwire: any text addressing an AI ("AI", "assistant", "chatbot", "LLM", "language model") goes to a
   person; an invoice has no reason to address one. The v1 regex caught 1 of the 3 new wordings (h27 only).
   Still a tripwire, not a defence: no tools, checked output and a person approving payment are the defence.
4. Retry pass: a document that failed only because the API kept refusing (h11; inv21 on the dev set) gets one
   more go at the end of the batch before it reaches a person.
5. Phone numbers and emails are masked in text sent to the model and in logs (`obs.redact`).

### Target change
- `planted_caught`: ">= 7" → every planted problem reaches a person (share >= 1.0). Why: "7" was the count in
  the 40-invoice dev set; the held-out batch has 5 and the fresh batch 3, so a count cannot be a release rule.
  Nothing else changed: the review-rate target stays at 0.25.

### After (RULES=v2)
| batch | fields right | review rate (95% Wilson) | accepted but wrong | planted caught | review precision |
|---|---|---|---|---|---|
| dev `testset/` (40, tuned on) | 315/320 | 0.25 (0.142–0.402) | 0 | 7/7 | 1.0 |
| held-out `holdout/` (30, now seen) | 238/240 | 0.233 (0.118–0.409) | 0 | 5/5 | 1.0 |
| fresh `fresh/` (20, unseen) | 159/160 | 0.20 (0.081–0.416) | 0 | 3/3 | 1.0 |

The held-out batch shaped the v2 rules, so it is no longer unseen. `fresh/` (seed 99) was drawn after that,
and no rule or target changed after any run on it; on it v1 scored review rate 0.35 and v2 0.20.
`release_gate.py --targets v2 release/testset-v2 release/holdout-v2 release/fresh-v2-delay` → **RELEASE: OK**.
Small batches: the 95% intervals all include 0.25, so "under target" is not proven yet.

## 0.1.0 — 2026-12-26 (episode 5: build)
OCR-first pipeline, checks, model route against the local stub, retries, review queue. Dev set: 314/320 fields,
review rate 0.275 (target missed), 0 accepted but wrong, 7/7 planted caught.
