#!/bin/sh
# See and Hear #12: build the test set, run both readers, score, check, route, WER; stub on a free local port.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY OPENAI_API_KEY
U="uv run --no-project --python 3.12 --with pillow --with numpy --with anthropic --with pydantic --with jiwer --with requests --with scikit-learn python -I"
[ -f ../shared/orders_ep12.json ] || $U make_orders.py ../shared/orders.json ../shared/orders_ep12.json
cp ../shared/orders_ep12.json orders_ep12.json
mkdir -p receipts
$U make_receipts.py orders_ep12.json
./make_voice.sh
$U make_replies.py
echo "===== ocr_rules.py"; $U ocr_rules.py
STUB_PORT=$(python3 -I -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print(s.getsockname()[1])")
export STUB_PORT
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:$STUB_PORT >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:$STUB_PORT
export STT_URL=http://127.0.0.1:$STUB_PORT/v1/audio/transcriptions STT_API_KEY=placeholder-not-a-key
echo "===== ask_model.py"; $U ask_model.py
echo "===== score.py"; $U score.py
echo "===== checks.py"; $U checks.py orders_ep12.json
echo "===== wer.py"; $U wer.py
echo "===== replay.py"; $U replay.py orders_ep12.json
echo "===== whole.py"; $U whole.py orders_ep12.json
