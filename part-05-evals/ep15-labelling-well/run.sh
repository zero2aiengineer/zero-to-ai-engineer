#!/bin/sh
# Reruns everything shown in Evals #15. No API, no key, no network beyond installing scikit-learn.
set -e
python3 make_data.py
uv run --no-project --with scikit-learn python -I replay.py > replay.out
for f in labels_r1.json labels_r2.json; do echo "\$ python agree.py $f"; uv run --no-project --with scikit-learn python -I agree.py $f; done > agree.out
cat replay.out agree.out
