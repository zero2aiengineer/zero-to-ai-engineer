#!/bin/sh
# RAG #20: start the local stub, replay every REPL line, run the test
# (and the same test against a copy with the filter removed), run the
# recap, stop the stub. No real API, no key, no paid call. Downloads
# all-MiniLM-L6-v2 from Hugging Face on first run (free).
cd "$(dirname "$0")"
[ -e help ] || cp -r ../shared/help ./help
[ -e questions.jsonl ] || cp ../shared/questions.jsonl .
unset ANTHROPIC_API_KEY
export TQDM_DISABLE=1 HF_HUB_DISABLE_PROGRESS_BARS=1 HF_HUB_VERBOSITY=error TRANSFORMERS_VERBOSITY=error
U="uv run --no-project --with sentence-transformers --with qdrant-client --with anthropic --with pytest python -I"
$U stub.py & S=$!
trap 'kill $S' EXIT
for i in $(seq 1 20); do lsof -ti tcp:8820 >/dev/null && break; sleep 1; done
export ANTHROPIC_API_KEY=placeholder-not-a-key MODEL=stub-model ANTHROPIC_BASE_URL=http://127.0.0.1:8820
$U replay.py > replay.out 2>replay.err
echo "===== pytest" >> replay.out
$U -m pytest -q -p no:cacheprovider test_acl.py >> replay.out 2>>replay.err
echo "===== pytest, filter removed" >> replay.out
rm -rf bug && mkdir bug && cp test_acl.py questions.jsonl bug/ && ln -s ../help bug/help
grep -v '        query_filter=for_user(user),' acl.py > bug/acl.py   # the bug: filter line deleted
(cd bug && $U -m pytest -q -p no:cacheprovider --tb=no test_acl.py) >> replay.out 2>>replay.err
rm -rf bug
echo "===== whole.py" >> replay.out
$U whole.py >> replay.out 2>>replay.err
