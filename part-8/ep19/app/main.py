"""Bookshop Helper as a FastAPI service (Production #19).
All config comes from environment variables; nothing secret is in the code.
The model is a local stub that returns example replies; nothing paid is called."""
import logging, os, socket
from contextlib import asynccontextmanager
from urllib.parse import urlparse
import anthropic
from fastapi import FastAPI
from fastapi.responses import JSONResponse

MODEL = os.environ["MODEL"]  # pick a model ID
BASE_URL = os.environ["ANTHROPIC_BASE_URL"]
# ANTHROPIC_API_KEY: the SDK reads it from env
log = logging.getLogger("uvicorn.error")
state = {"ready": False, "served": 0}


@asynccontextmanager
async def lifespan(app):
    app.state.llm = anthropic.AsyncAnthropic(
        base_url=BASE_URL, max_retries=0)
    state["ready"] = True
    log.info("startup: model=%s pid=%d", MODEL, os.getpid())
    yield                # serve requests
    state["ready"] = False
    await app.state.llm.close()
    log.info("shutdown: client closed, served=%d", state["served"])

app = FastAPI(lifespan=lifespan)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}   # the process is alive


def model_api_up():
    u = urlparse(BASE_URL)
    try:
        socket.create_connection((u.hostname, u.port), 1).close()
        return True
    except OSError:
        return False


def not_ready(why=None):
    body = {"ready": False} | ({"why": why} if why else {})
    return JSONResponse(body, 503)


@app.get("/readyz")
def readyz():
    if not state["ready"]:   # starting or stopping
        return not_ready()
    if not model_api_up():   # can we connect to it?
        return not_ready("model API unreachable")
    return {"ready": True}


@app.get("/ask")
async def ask(q: str):
    r = await app.state.llm.messages.create(
        model=MODEL, max_tokens=200,
        system="You are Bookshop Helper. Answer in one line.",
        messages=[{"role": "user", "content": q}])
    state["served"] += 1
    return {"answer": r.content[0].text, "model": r.model,
            "pid": os.getpid()}
