#!/bin/sh
# Run every Evals #26 script for real. Needs uv; no API key, no model calls.
# Copy cases.jsonl, replies_v1.json and labels_ep26.jsonl from ../shared/ first.
set -e
echo '$ python plain_eval.py'; python3 -I plain_eval.py
echo '$ python pe_eval.py'; uv run --no-project --python 3.12 --with pydantic-evals python -I pe_eval.py
echo '$ inspect eval inspect_eval.py --model mockllm/model'
uv run --no-project --python 3.12 --with inspect-ai inspect eval inspect_eval.py --model mockllm/model --display plain --log-dir logs | grep -E 'includes|accuracy|stderr'
echo '$ head -3 labels_ep26.jsonl'; head -3 labels_ep26.jsonl
echo '$ python labels_check.py'; python3 -I labels_check.py
echo '# generic.py in a REPL'
python3 -I repl.py generic.py 'wrong' 'round(sim(wrong), 2), must in wrong' 'round(sim(right), 2), must in right'
echo '# library versions'
uv run --no-project --python 3.12 --with pydantic-evals --with inspect-ai python -I -c "import sys, importlib.metadata as m; print('python', sys.version.split()[0], 'pydantic-evals', m.version('pydantic-evals'), 'inspect-ai', m.version('inspect-ai'))"
