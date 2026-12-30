#!/bin/sh
# Evals #8: builds the Bookshop Helper dataset and replays every REPL line shown in the video.
# Copies the shared cases.jsonl beside this code. No API, no key, no network.
set -e
cp ../shared/cases.jsonl .
uv run --no-project python -I make_cases.py
uv run --no-project python -I replay.py > replay.out
(echo '$ python build_dataset.py'; uv run --no-project python -I build_dataset.py; echo '$ wc -l dev.jsonl held_out.jsonl'; wc -l dev.jsonl held_out.jsonl) > build.out
cat build.out
