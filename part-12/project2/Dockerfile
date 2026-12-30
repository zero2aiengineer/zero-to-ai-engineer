# Invoice extractor (Capstone #6). TEXT ONLY in this course: this file was never built and no image was pulled.
# Build context is the code/ folder (the catalogue lives in ../shared/stock.json):
#   docker build -f project2/Dockerfile -t invoice-extractor .
#   docker run --rm --env-file project2/.env -v "$PWD/inbox:/app/project2/inbox" invoice-extractor
# Linux has no Apple Vision, so the container reads scans with tesseract (OCR=tesseract). On a Mac that mode
# passed the same release gate on the fresh batch; the gate has not been run inside a built image.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pypdf==7.4.2 pydantic==2.14.4 anthropic==2.25.0 pillow==13.0.0 fpdf2==2.9.0
WORKDIR /app
COPY shared/stock.json /app/shared/stock.json
COPY project2/ /app/project2/
WORKDIR /app/project2
ENV RULES=v2 OCR=tesseract DOCS=inbox OUT_DIR=/app/project2/out LOG_FILE=/app/project2/out/log.jsonl
RUN useradd --create-home app && mkdir -p out inbox && chown -R app /app/project2
USER app
# MODEL and ANTHROPIC_API_KEY come from the environment at run time (--env-file), never from this file.
CMD ["python", "-I", "-B", "pipeline.py"]
