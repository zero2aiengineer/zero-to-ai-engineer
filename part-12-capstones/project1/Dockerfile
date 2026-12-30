# Text only: this course never builds or pulls container images.
# The service: python -m support.serve on port 8000. No key in the image: pass it at run time.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 \
    HOST=0.0.0.0 PORT=8000 HELP_DIR=/app/help
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# The embedding and reranker models must already be in this folder (copied from a cache you trust);
# HF_HUB_OFFLINE=1 stops any download at start-up.
COPY hf-cache/ /root/.cache/huggingface/
COPY help/ /app/help/
COPY plan/ /app/plan/
COPY support/ /app/support/
RUN useradd --create-home app
USER app
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["python", "-m", "support.serve"]
# This course's assistant.client() accepts only a 127.0.0.1 base URL (the local stub): going live
# means removing that check on purpose and re-running the eval suite with the real model first.
# Run (example): docker run --env-file .env -p 127.0.0.1:8000:8000 bookshop-helper
