#!/bin/sh
# Replay the REPL scenes, run the live-shaped ask against a local stub, run the
# whole eval and the Inspect version. No paid API is called; no key is used.
cd "$(dirname "$0")"
# shared Bookshop Helper data (copied in, never edited)
[ -d ../shared ] && cp ../shared/cases.jsonl ../shared/policy.md ../shared/replies_v1.json .
unset ANTHROPIC_API_KEY
U="uv run --no-project --with anthropic --with pydantic python -I"
$U -c "import sys; sys.path.insert(0,'.'); exec(open('replay.py').read())"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18944 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=example-model-id ANTHROPIC_BASE_URL=http://127.0.0.1:18944
echo "===== solver"
$U -c "
import sys; sys.path.insert(0,'.')
from bookshop import ask, cases
from live import ask_live
reply = ask_live(cases[0])
print('>>> reply = ask_live(cases[0])'); print('>>> reply == ask(cases[0])'); print(reply == ask(cases[0]))
import json; b = json.load(open('last_request.json')); print(sorted(b), b['model'], b['max_tokens'])"
echo "===== whole (eval.py)"
$U eval.py
echo "===== inspect"
uv run --no-project --with inspect-ai python -I inspect_eval.py
