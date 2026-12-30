# Part 8 · Episode 19: Deploying a model API

The code from this episode, as it runs in the video.

- Watch and read: https://zero2aiengineer.com/part-8/19-deploying-a-model-api.html
- Channel: https://www.youtube.com/@zero2aiengineer

## Run it

From this folder:

    sh pids.sh
    sh run.sh
    sh check_secrets.sh

No API key or payment is needed: the scripts talk to a small local stand-in (`stub_*.py`) that sends back an example reply in the real response shape. Point them at the real API when you are ready.

Files: `.dockerignore`, `.env`, `.env.b`, `Dockerfile`, `Dockerfile.bad`, `Dockerfile.shell`, `app/__init__.py`, `app/check.py`, `app/main.py`, `check_secrets.sh`, `pids.sh`, `replay.out` and more
