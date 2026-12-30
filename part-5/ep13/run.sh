#!/bin/sh
# Reruns everything shown in Evals #13. No API, no key, no network.
set -e
uv run --no-project python -I make_data.py
uv run --no-project python -I replay.py > replay.out
echo '$ python judge_check.py' > judge_check.out
uv run --no-project python -I judge_check.py >> judge_check.out
cat replay.out judge_check.out
