# Part 5 · Episode 23: Evals in CI

The code from this episode, as it runs in the video.

- Watch and read: https://zero2aiengineer.com/part-5/23-evals-in-ci.html
- Channel: https://www.youtube.com/@zero2aiengineer

## Run it

From this folder:

    sh pipeline.sh
    sh run.sh

No API key or payment is needed: the scripts talk to a small local stand-in (`stub_*.py`) that sends back an example reply in the real response shape. Point them at the real API when you are ready.

Files: `.github/workflows/evals.yml`, `cases.jsonl`, `check_yaml.py`, `eval.py`, `make_replies.py`, `output.txt`, `pipeline.sh`, `prompts/system.md`, `replies_bad.json`, `replies_good.json`, `run.sh`, `stub.py` and more
