#!/bin/sh
# Runs the two workflow steps locally, as the runner would, against the
# local stub (no paid API, no real key). Arg: which example replies the stub
# serves (replies_good.json or replies_bad.json).
unset ANTHROPIC_API_KEY
U="uv run --no-project --python 3.12 --with anthropic --with pytest python -I"
STUB_REPLIES=$1 $U stub.py & S=$!
trap 'kill $S' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do lsof -ti tcp:18923 >/dev/null && break; sleep 1; done
export API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:18923
set -e
echo "\$ python make_replies.py"; $U make_replies.py
echo "\$ pytest -q"; REPLIES=replies.json $U -m pytest -q -p no:cacheprovider test_bookshop.py
