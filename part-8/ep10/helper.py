"""Bookshop Helper as a FastAPI service on 127.0.0.1 (Production #10).

/ask/naive calls the model straight away, once per user.
/ask puts the question on a bounded asyncio.Queue; a fixed number of workers
take jobs, wait for the client-side token bucket, then call the model.
When the queue is full, /ask says "try later" (503 + Retry-After).
The model is a local stub (example replies); nothing paid is called.
"""
import asyncio, os, threading, time
from contextlib import asynccontextmanager
import anthropic, httpx, uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from bucket import Bucket

MODEL = os.environ["MODEL"]   # pick a current model ID from the models page
llm = anthropic.AsyncAnthropic(max_retries=0)   # key and base URL from env
QUEUE_SIZE, WORKERS = 8, 2
jobs = asyncio.Queue(maxsize=QUEUE_SIZE)
bucket = Bucket(rate=0.9, size=4)  # under 1/s, 5
BUSY = {"error": "Busy. Try again in 5 s."}


async def call_model(q):
    r = await llm.messages.create(
        model=MODEL, max_tokens=200,
        messages=[{"role": "user", "content": q}])
    return r.content[0].text


async def worker():
    while True:
        q, fut, t_in = await jobs.get()
        await bucket.atake()  # stay under
        waited = time.monotonic() - t_in
        try:
            text = await call_model(q)
            fut.set_result((text, waited))
        except Exception as e:
            fut.set_exception(e)
        jobs.task_done()


@asynccontextmanager
async def lifespan(app):
    for _ in range(WORKERS):
        asyncio.create_task(worker())
    yield

app = FastAPI(lifespan=lifespan)


@app.post("/ask/naive")
async def ask_naive(body: dict):
    try:
        return {"answer": await call_model(body["q"])}
    except anthropic.APIStatusError:
        return JSONResponse({"error": "Sorry, something went wrong."}, 500)


@app.post("/ask")
async def ask(body: dict):
    fut = asyncio.get_running_loop().create_future()
    job = (body["q"], fut, time.monotonic())
    try:
        jobs.put_nowait(job)
    except asyncio.QueueFull:  # backpressure
        return JSONResponse(
            BUSY, 503, headers={"Retry-After": "5"})
    text, waited = await fut
    return {"answer": text, "wait_s": waited}


def serve(port=8860):
    srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port,
                                        log_level="warning"))
    threading.Thread(target=srv.run, daemon=True).start()
    while not srv.started:
        time.sleep(0.05)
    print(f"# Bookshop Helper on 127.0.0.1:{port}")
    return srv


def rush(path, n, port=8860):
    """n shoppers ask at the same moment (one thread each)."""
    qs = [f"Where is BK-100{i % 7 + 1}?" for i in range(n)]
    out = [None] * n

    def one(i):
        out[i] = httpx.post(f"http://127.0.0.1:{port}{path}",
                            json={"q": qs[i]}, timeout=60)
    ts = [threading.Thread(target=one, args=(i,)) for i in range(n)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return out


def waited(rs):
    """Seconds each answered shopper waited in the queue, sorted."""
    return sorted(round(r.json()["wait_s"], 1)
                  for r in rs if r.status_code == 200)
