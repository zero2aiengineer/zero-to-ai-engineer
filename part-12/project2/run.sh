#!/bin/sh
# Capstone #4-#6 (document extraction): draw the test set, verify its labels, score the baseline (episode 4),
# then run the pipeline (episode 5) against a local stub on a free 127.0.0.1 port, score it, test inv36, stop the stub.
# Needs uv, tesseract (Homebrew) and swiftc (Xcode tools, for Apple Vision OCR). Downloads nothing but Python
# packages; no paid API, no real key: the stub returns hand-written example replies.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN
U="uv run -q --no-project --python 3.12 --with fpdf2==2.9.0 --with pypdf==7.4.2 --with pillow==13.0.0 --with pydantic==2.14.4 --with anthropic==2.25.0 python -I -B"
rm -rf testset results.json review_queue.jsonl batch_meta.json scores.json
$U make_invoices.py
$U verify_testset.py
$U baseline.py
echo "===== episode 5: the pipeline"
[ -x vision_ocr ] || swiftc -O vision_ocr.swift -o vision_ocr
$U stub/make_replies.py
free() { python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])"; }
export STUB_PORT=$(free)
lsof -ti tcp:$STUB_PORT >/dev/null && { echo "port $STUB_PORT busy"; exit 1; }
$U stub/stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
export ANTHROPIC_API_KEY="sk-ant-..." MODEL="${MODEL:-stub-model}" ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
for i in $(seq 1 60); do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 0.5; done
echo "stub on 127.0.0.1:$STUB_PORT (checked free)"
$U pipeline.py
$U score.py
$U test_injection.py
kill $S 2>/dev/null
echo "===== episode 6: unseen batches, v1 then v2, the release gate"
$U make_holdout.py
$U verify_holdout.py holdout | grep -E 'values_missing|labels_agree'
$U make_fresh.py
$U verify_holdout.py fresh | grep -E 'values_missing|labels_agree'
$U stub/make_replies_ep06.py
rm -rf release
for set in testset holdout fresh; do for r in v1 v2; do ./batch.sh $set release/$set-$r RULES=$r || exit 1; done; done
./batch.sh fresh release/fresh-v2-delay RULES=v2 STUB_DELAY=2.5
./batch.sh fresh release/fresh-v2-tesseract RULES=v2 OCR=tesseract
$U cost.py release/fresh-v2-delay
echo "--- gate, plan targets, held-out v1 (expected to block)"
$U release_gate.py --targets plan release/holdout-v1
echo "--- gate, v2 targets"
$U release_gate.py --targets v2 release/testset-v2 release/holdout-v2 release/fresh-v2-delay
