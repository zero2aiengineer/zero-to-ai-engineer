#!/bin/sh
# Start the local stub, replay the REPL lines, show console spans and the
# content opt-in, then stop the stub. No paid API is called.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with opentelemetry-sdk python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:8805 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model ANTHROPIC_BASE_URL=http://127.0.0.1:8805
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
echo "===== console exporter (one request)"
CONSOLE=1 $U -c "import sys; sys.path.insert(0,'.'); from helper import *; serve(8857); post('Where is BK-1004?', 'C003', port=8857)"
echo "===== opt-in: default"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('demo_optin.py').read())"
echo "===== opt-in: span_only"
OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT=span_only $U -c "import sys; sys.path.insert(0,'.'); exec(open('demo_optin.py').read())"
