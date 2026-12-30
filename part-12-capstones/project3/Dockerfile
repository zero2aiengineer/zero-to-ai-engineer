# Text only: the course never built or pulled this image. Build context = code/ (the parent folder):
#   docker build -f project3/Dockerfile -t research-agent .
#   docker run --rm -it --env-file project3/.env research-agent "Which science books are out of stock?"
# No key in the image: build arguments and ENV values end up stored in the image (Docker docs), so the
# key comes from --env-file at run time only.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1
RUN pip install --no-cache-dir anthropic==2.25.0 mcp==2.4.1 opentelemetry-sdk==1.46.2 \
    pyyaml==6.0.2 jsonschema==4.23.0 tokenizers==0.21.1
RUN useradd --create-home agent
WORKDIR /app/project3
COPY shared/shop.py /app/shared/shop.py
COPY shared/help/ /app/shared/help/
COPY project3/research/ research/
COPY project3/plan/ plan/
COPY project3/data/catalogue.json project3/data/suppliers.json project3/data/sales.jsonl project3/data/returns.jsonl data/
COPY project3/data/invoices/ data/invoices/
RUN mkdir results && chown agent results
USER agent
# Stub mode needs the local SmolLM2-135M tokenizer for its example token counts; a real run does not.
ENTRYPOINT ["python", "-I", "-m", "research.ask"]
