#!/bin/sh
# See and Hear #3: draw the invoice, the scan and the chart, start the local
# stub, replay every REPL line on screen, stop the stub. No real API, no key.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic --with pypdf --with fpdf2 --with pillow --with matplotlib python -I -B -u"
export ANTHROPIC_API_KEY=placeholder-not-a-key ANTHROPIC_BASE_URL=http://127.0.0.1:8103 MODEL=stub-model
lsof -ti tcp:8103 >/dev/null && { echo "port 8103 busy"; exit 1; }
$U make_invoice.py && $U make_scan.py && $U make_chart.py
$U stub.py & S=$!
trap 'kill $S 2>/dev/null' EXIT
for i in $(seq 1 30); do lsof -ti tcp:8103 >/dev/null && break; sleep 1; done
$U replay.py > replay.out 2>&1
