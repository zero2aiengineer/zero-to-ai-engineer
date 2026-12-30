#!/bin/sh
# Reruns everything shown in Evals #25. No API, no key, no network.
set -e
python3 make_data.py
python3 replay.py > replay.out
python3 refuse_all.py
{ echo '$ python redteam_eval.py'; python3 redteam_eval.py; echo '$ python redteam_eval.py replies_refuse.json'; python3 redteam_eval.py replies_refuse.json; } > eval.out
cat replay.out eval.out
{ echo '$ python whole.py'; python3 whole.py; } >> eval.out
