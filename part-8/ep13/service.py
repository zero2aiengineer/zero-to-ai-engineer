"""Bookshop Helper, latency edition (Production #13). FastAPI on 127.0.0.1.
GET /ask?q=...&order=BK-1003 with switches (env, so each run is one setup):
  PROMPT=full|trim   full: every public help page + the whole order JSON
                     trim: the top 2 help pages + the order fields we need
  STEPS=seq|par      retrieval and order lookup one after another, or together
  STREAM=0|1         wait for the whole reply, or relay SSE events as they come
The model is stub.py (example replies). The two steps' delays are MADE UP."""
import asyncio, json, os, sys
import httpx
from fastapi import FastAPI
from fastapi.responses import JSONResponse, StreamingResponse

sys.path.insert(0, os.environ["SHARED"])
import shop

MODEL = os.environ["MODEL"]  # pick a current model ID from the provider's models page
STUB = os.environ.get("STUB", "http://127.0.0.1:18913/v1/messages")
PROMPT, STEPS = os.environ.get("PROMPT", "full"), os.environ.get("STEPS", "seq")
STREAM = os.environ.get("STREAM", "0") == "1"
app = FastAPI()
http = httpx.AsyncClient(timeout=30)


async def retrieve(q, k):
    await asyncio.sleep(0.30)                  # made-up: search service delay
    return await asyncio.to_thread(shop.search_help, q, k)


async def lookup(order_id):
    await asyncio.sleep(0.25)                  # made-up: order system delay
    return await asyncio.to_thread(shop.get_order, order_id)


def build(q, pages, order):
    if PROMPT == "full":
        system = ("You are Bookshop Helper for a made-up UK bookshop. "
                  "Here is every help page:\n\n" +
                  "\n\n".join(f"# {p['title']}\n{p['text']}" for p in pages) +
                  "\n\nCustomer's order:\n" + json.dumps(order, indent=2))
    else:
        keep = {k: order[k] for k in ("id", "status", "delivered")}
        system = ("You are Bookshop Helper. Answer in 2 short sentences "
                  "from these pages and this order.\n\n" +
                  "\n".join(f"# {p['title']}\n{p['text']}" for p in pages) +
                  "\nOrder: " + json.dumps(keep))
    return {"model": MODEL, "max_tokens": 200, "system": system,
            "messages": [{"role": "user", "content": q}], "stream": STREAM}


@app.get("/ask")
async def ask(q: str, order: str):
    k = 100 if PROMPT == "full" else 2
    if STEPS == "par":
        pages, o = await asyncio.gather(retrieve(q, k), lookup(order))
    else:
        pages = await retrieve(q, k)
        o = await lookup(order)
    body = build(q, pages, o)
    if not STREAM:
        r = await http.post(STUB, json=body)
        return JSONResponse({"reply": r.json()["content"][0]["text"]})

    async def relay():
        async with http.stream("POST", STUB, json=body) as r:
            async for chunk in r.aiter_raw():
                yield chunk
    return StreamingResponse(relay(), media_type="text/event-stream")
