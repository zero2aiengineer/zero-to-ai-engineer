#!/bin/sh
# Runs everything shown in Evals #21. No API, no key, no model.
# traces_ep21.json holds hand-written example traces; all scoring runs for real.
set -e
cp ../shared/traces_ep21.json .
echo '$ python agent_eval.py' > output.txt
python3 -I agent_eval.py >> output.txt
python3 -I repl.py >> output.txt
cat output.txt
