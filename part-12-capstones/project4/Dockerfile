# Text only: this course never builds or pulls container images.
# The router service: FastAPI POST /route and GET /health on port 8000 (distil/serve.py).
# No key in the image: ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL and MODEL are passed at run time.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 HF_HOME=/app/hf-cache \
    ROUTER_MODE=small_with_fallback
# Build context: code/ (the folder above project4), so the shared message files can be copied too.
COPY project4/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# all-MiniLM-L6-v2 must already be in this folder (copied from a cache you trust);
# HF_HUB_OFFLINE=1 stops any download at start-up.
COPY project4/hf-cache/ /app/hf-cache/
# distil.data reads these two made-up files at import (it sits beside the project, as in this repo)
COPY shared/messages.jsonl shared/hard_test_ep10.jsonl /shared/
COPY project4/plan/ /app/plan/
COPY project4/distil/ /app/distil/
COPY project4/models/router.json project4/models/router_a_head.pt /app/models/
RUN useradd --create-home app && mkdir -p /app/results && chown app /app/results
USER app
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["python", "-m", "uvicorn", "distil.app:app", "--host", "0.0.0.0", "--port", "8000"]
# Rollback (ROLLOUT.md): run the same image with -e ROUTER_MODE=large_only; no rebuild, no retraining.
# This course's large_client() accepts only a 127.0.0.1 base URL (the local stub): going live means removing
# that check on purpose and re-running the whole eval suite with the real model first.
# Build (example, not run here): docker build -f project4/Dockerfile -t bookshop-router code/
# Run (example): docker run --env-file .env -p 127.0.0.1:8000:8000 bookshop-router
