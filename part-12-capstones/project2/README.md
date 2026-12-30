# Project 2: supplier-invoice extraction (Bookshop Helper)

Part 12 of Zero to AI Engineer, capstone 2 of 4: turn supplier invoices (text PDFs and scans) into validated,
structured data for a made-up UK bookshop, and send anything doubtful to the bookkeeper.

- Episode 4: the plan, the labelled test set and a scored baseline. See `PLAN.md`.
- Episode 5: the pipeline, built and measured (`pipeline.py`, below).
- Episode 6: evaluated on unseen invoices, fixed, gated and packaged. See `CHANGELOG.md` and `SHIP.md`.

All data is made up and small. Shop amounts are GBP; cost maths uses made-up prices (USD 1.80 per million input
tokens, USD 9.00 per million output tokens): check the provider's pricing page. Education, not legal or tax advice.

## The pipeline (episode 5)

read → rules → validate → check → (model) → check → route

1. **Read.** pypdf's text layer for text PDFs. A page with no text is a scan: its page image goes to Apple Vision
   OCR (`vision_ocr.swift`, compiled with `swiftc`, as in Part 10 #4 and #14).
2. **Rules.** Regex rules for the six layouts turn the text into the 8 fields of `Invoice` (`schema.py`).
3. **Validate and check.** Pydantic `Invoice`, the sum rules in `problems()`, and every line must be in the
   shop's catalogue (book titles in `../shared/stock.json` plus five other items). A scan that fails is read
   again by tesseract (`--psm 6`).
4. **Model.** Still failing? The real `anthropic` SDK sends the page image as a base64 image block (scans) or the
   text fenced in `<document>` tags (text PDFs), with structured output (`output_config.format`, the
   `transform_schema(Invoice)` JSON schema). No tools. The reply is validated and checked like any other
   reader's, and its invoice number and date must match what OCR read.
5. **Route.** Accept only if valid with no problems; currency must be GBP; supplier + number not seen before;
   instruction-like text in a document goes to a person. Everything else goes to `review_queue.jsonl`
   (the 8 fields and the reasons, never the document text).
6. **Batch.** 4 documents read at once; routing runs in arrival order. Model calls retry 408, 409, 429 and 5xx
   (or follow `x-should-retry`), honour `retry-after`, else back off 0.5, 1, 2 s (max 8 s) with jitter; 4 tries,
   then review. The SDK's own retries are off (`max_retries=0`) so the counts are ours.

In this course there is no API key and no paid call: `run.sh` starts `stub/stub.py`, a local stand-in for the
Messages API on a free 127.0.0.1 port. Its replies are hand-written **example replies** (`stub/make_replies.py`),
three with a labelled mistake; it injects 529, 429 and 500 errors listed in `stub/faults.json`; token counts are
example values. Accuracy on the model route therefore tests the plumbing and the checks, not a model.
MODEL is read from the environment: pick a current model ID from the provider's models page.

`CATALOGUE_CHECK=0` switches the catalogue check off to show the failure it fixes (inv40, accepted and wrong).

## Run

Needs [uv](https://docs.astral.sh/uv/), tesseract (Homebrew) and `swiftc` (Xcode command-line tools).
Downloads only Python packages.

```sh
./run.sh     # test set, label check, baseline, then the pipeline against the local stub, scores, inv36 tests
```

Outputs: `testset/`, `baseline_results.json`, `baseline_scores.json`, `results.json`, `review_queue.jsonl`,
`batch_meta.json`, `scores.json`. Deterministic except timings (local, one machine).

| File | What it is |
|---|---|
| `plan.py`, `PLAN.md` | episode 4: users, targets, budget, risks |
| `schema.py` | `Invoice`, `LineItem`, `problems()` |
| `make_invoices.py`, `verify_testset.py`, `baseline.py` | test set, label check, baseline |
| `pipeline.py` | the pipeline (episode 5) |
| `vision_ocr.swift` | Apple Vision OCR helper (from Part 10) |
| `stub/` | local Messages API stand-in, example replies, injected faults |
| `score.py` | field accuracy, review rate, planted caught, cost, throughput vs `plan.TARGETS` |
| `test_injection.py` | inv36's note must not change behaviour (5 tests) |

## Evaluate and ship (episode 6)

Episode 5 tuned and scored on the same 40 invoices. Episode 6 scores on invoices the pipeline never saw.

- `make_holdout.py` draws `holdout/` (30 invoices, seed 66; new supplier G, a sole trader; new layout H for
  Northgate Books; 5 planted problems, 3 with a placeholder note aimed at an AI). `make_fresh.py` draws
  `fresh/` (20, seed 99), a second unseen batch for after the fixes. `verify_holdout.py [holdout|fresh]`
  re-reads every text PDF with pypdf and checks the labels.
- `batch.sh DOCS OUT [VAR=value ...]` runs one batch against the local stub with structured logs, then
  `score.py` and `evaluate.py` (per-field errors, slices, review precision and recall, 95% Wilson interval).
- `RULES=v2` switches on the episode 6 changes (see `CHANGELOG.md`); the default stays `v1`, so episode 5
  reproduces exactly. `OCR=tesseract` reads scans without Apple Vision (as in the container).
- `release_gate.py [--targets plan|v2] RUN_DIR ...` checks every target and the safety tests
  (`test_injection_ep06.py`, `test_pii.py`); exit code 1 blocks the release.
- `cost.py RUN_DIR`: cost per document and a monthly projection (made-up prices and volumes).
- `obs.py`: JSON-lines logs, allow-listed keys, phones and emails masked. `retention.py`: purge old files.
- `STUB_DELAY` (seconds, made up) makes the stub wait before each answer, so throughput is not measured at zero.

### Run it

```sh
./run.sh                          # episodes 4-6 end to end; ends with the release gate
./batch.sh fresh release/fresh-v2 RULES=v2 STUB_DELAY=2.5
uv run --no-project --with pypdf==7.4.2 --with pydantic==2.14.4 --with anthropic==2.25.0 --with pillow==13.0.0 \
  python -I release_gate.py --targets v2 release/fresh-v2
```

To deploy: copy `.env.example` to `.env` (never commit it), and see `Dockerfile` (text only in this course:
never built here, no image pulled). In this course the model route only ever calls a local stub on 127.0.0.1;
going live means changing that guard on purpose and rerunning every eval with the real model.

| File | What it is |
|---|---|
| `make_holdout.py`, `make_fresh.py`, `verify_holdout.py` | unseen batches and their label check |
| `suppliers.json` | suppliers the bookkeeper has set up (v2 rule) |
| `evaluate.py`, `cost.py`, `release_gate.py` | per-field eval, cost dashboard, release gate |
| `obs.py`, `retention.py` | structured logs with redaction, retention purge |
| `test_injection_ep06.py`, `test_pii.py` | 4 injection tests, 5 personal-data tests |
| `batch.sh`, `release/` | one scored batch; the runs the gate read |
| `Dockerfile`, `Dockerfile.dockerignore`, `.env.example` | packaging (text only) |
| `CHANGELOG.md`, `SHIP.md` | what changed and why; the ship checklist |
| `stub/replies_ep06.json`, `stub/faults_ep06.json` | example replies and injected errors for the new batches |
