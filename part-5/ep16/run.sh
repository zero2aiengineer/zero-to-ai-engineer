#!/bin/sh
# Runs everything shown in Evals #16. No API, no key; uv may download numpy/statsmodels once.
# scores_ep16.json holds hand-made example verdicts; all statistics below run for real.
set -e
cp ../shared/scores_ep16.json .
echo '$ python errbars.py' > output.txt
uv run --no-project python -I errbars.py >> output.txt
echo '$ python simulate.py' >> output.txt
uv run --no-project --with numpy python -I simulate.py >> output.txt
uv run --no-project --with numpy --with statsmodels python -I repl.py >> output.txt
cat output.txt
