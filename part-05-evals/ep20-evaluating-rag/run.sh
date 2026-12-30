#!/bin/sh
# Reruns everything shown in Evals #20. No API, no key, no network.
set -e
python3 -I make_data.py
python3 -I replay.py > replay.out
{ echo '$ python recall.py'; python3 -I recall.py; echo '$ python faithful.py'; python3 -I faithful.py; echo '$ python rag_eval.py'; python3 -I rag_eval.py; } > eval.out
cat replay.out eval.out
