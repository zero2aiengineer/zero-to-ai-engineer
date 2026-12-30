#!/bin/sh
# Runs everything shown in Evals #14. No API, no key, no network.
# The judge verdicts are hand-written example verdicts (verdicts_ep14.json); the counting code is real.
set -e
cp ../shared/pairs_ep14.json .
uv run --no-project python -I replay.py > replay.out
echo '$ python pairwise.py' > pairwise.out
uv run --no-project python -I pairwise.py >> pairwise.out
echo '$ MODEL=model-x JUDGE_MODEL=model-x python judge.py' > judge.out
MODEL=model-x JUDGE_MODEL=model-x uv run --no-project python -I judge.py >> judge.out 2>&1 || true
echo '$ MODEL=model-x JUDGE_MODEL=model-y python judge.py' >> judge.out
MODEL=model-x JUDGE_MODEL=model-y uv run --no-project python -I judge.py >> judge.out 2>&1
cat replay.out pairwise.out judge.out
