#!/bin/sh
# Evals #23: copy the shared example replies, run the eval, the pytest
# regression suite on both versions (exit codes shown), the YAML check, and
# the two workflow steps locally against a stub on 127.0.0.1.
# No paid API, no real key. The workflow itself is shown, not run.
cd "$(dirname "$0")"
cp ../shared/cases.jsonl .
cp ../shared/replies_ep23_good.json replies_good.json
cp ../shared/replies_ep23_bad.json replies_bad.json
P="uv run --no-project --python 3.12 --with pytest python -I -m pytest -q -p no:cacheprovider"
for v in good bad; do
  echo "\$ python eval.py replies_$v.json"; python3 -I eval.py replies_$v.json
  echo "\$ REPLIES=replies_$v.json pytest -q"; REPLIES=replies_$v.json $P test_bookshop.py
  echo "exit code: $?"
done
uv run --no-project --python 3.12 --with pyyaml python -I check_yaml.py .github/workflows/evals.yml
for v in good bad; do ./pipeline.sh replies_$v.json; echo "step exit code: $?"; done
