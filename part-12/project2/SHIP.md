# Ship checklist — invoice extractor (project 2)

Checked 2026-12-26 on made-up data, one Mac. Ticked items have evidence in `release/` or a test.
Education, not legal or tax advice.

## Evaluate
- [x] Scored on a held-out batch before any change (`release/holdout-v1`: review rate 0.333, 1 accepted wrong)
- [x] Scored on a second, unseen batch after the changes (`release/fresh-v2-delay`)
- [x] Field-level accuracy and a per-field error table (`eval.json`: field_errors, slices)
- [x] Review-queue precision and recall (v1 held-out 0.6 / 0.75; v2 1.0 / 1.0 on all three batches)
- [x] Release gate fails the build on any missed target (`release_gate.py`, exit code 1)
- [ ] Bigger test sets: on 20–30 invoices the 95% interval for review rate is 0.29 to 0.34 wide

## Safety
- [x] Injection tests on new placeholder documents (h09, h21 scan, h27 in a line, f11): 4 tests pass
- [x] The model has no tools; document text is fenced as data; a person approves every payment
- [ ] Red-team by someone who did not write the rules (OWASP LLM01:2026: test against adaptive attackers)

## Personal data
- [x] Logs are JSON lines with allow-listed keys only; no document text; phones and emails masked (`test_pii.py`)
- [x] Phones and emails masked in text sent to the model (text PDFs)
- [x] Retention job (`retention.py`) with a written policy (periods made up for the demo)
- [ ] Scans still go to the model as whole page images, contact details included: mask or decide
- [ ] Real retention periods agreed with whoever owns the records

## Cost and speed
- [x] Cost per document and a monthly projection (`cost.py`): USD 0.0028 a document, USD 0.73 a month at 260
      invoices, USD 5.61 at 2,000 (made-up prices and volumes, example token counts)
- [x] Throughput with a made-up 2.5 s stub delay per answer: 135.9 documents a minute (local, one machine)
- [ ] Rules for layouts G and H: half of the fresh batch needs a model call today

## Package
- [x] `README.md` run instructions; `run.sh` rebuilds everything; `batch.sh` for one batch
- [x] `Dockerfile` (text only, never built here) and `Dockerfile.dockerignore`
- [x] `.env.example` with placeholders; keys only from the environment
- [x] `CHANGELOG.md` records every rule and target change
- [ ] Build the image and run the gate inside it (OCR=tesseract passed the gate on a Mac only)
- [ ] Swap the stub for a real model deliberately (the course guard only calls 127.0.0.1) and rerun every eval
- [ ] Monitoring: a person checks a weekly sample of accepted invoices (Part 5 #24)
