#!/bin/sh
# Copies the shared Bookshop Helper files beside this code, then runs the REPL replay and every check.
# No API, no key, no network beyond uv fetching jsonschema / pydantic once.
set -e
cp ../shared/cases.jsonl ../shared/replies_v1.json ../shared/replies_ep09.json \
   ../shared/extractions_ep09.json ../shared/order_emails_ep09.jsonl .
uv run --no-project --with jsonschema python replay.py > replay.out
uv run --no-project --with jsonschema python run_all.py > run_all.out
uv run --no-project --with pydantic python -I pydantic_check.py > pydantic.out
cat run_all.out
