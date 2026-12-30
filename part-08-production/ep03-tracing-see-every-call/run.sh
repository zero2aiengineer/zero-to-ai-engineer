#!/bin/sh
# Two local services, one question, the real span tree; then the fix.
cd "$(dirname "$0")"
SHARED="${SHARED:-$(cd ../shared && pwd)}"
U="uv run --no-project --with opentelemetry-sdk python -I"
export MODEL=stub-model
rm -f spans-*.jsonl helper.log; mkdir -p run1
up() { for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:$1 >/dev/null && break; sleep 1; done; }
search() { $U -c "import sys; sys.path.insert(0,'.'); sys.argv=['s','$SHARED/help']; exec(open('search_service.py').read())" & A=$!; up 8832; }
search
$U -c "import sys; sys.path.insert(0,'.'); sys.argv=['h','$SHARED']; exec(open('helper_service.py').read())" > helper.log & B=$!
trap 'kill $A $B' EXIT
up 8833
ask() { curl -s 127.0.0.1:8833/ask -d '{"question": "Can I still return BK-1001?"}'; echo; sleep 0.3; tail -1 helper.log; }
echo "===== run 1 (as shipped)"
ask
$U tree.py spans-helper.jsonl spans-search.jsonl
cp spans-helper.jsonl spans-search.jsonl run1/
echo "===== run 2 (search skips archived pages)"
kill $A; wait $A 2>/dev/null; rm spans-search.jsonl
SKIP_ARCHIVED=1 SEED=4 search
ask
$U tree.py --last spans-helper.jsonl spans-search.jsonl
$U -c "import json; print([json.loads(l)['attributes'] for l in open('spans-search.jsonl') if 'score' in l])"
echo "===== replay"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
