"""Local stand-in for the Messages API (Production #13). Never calls a real
model. POST /v1/messages returns a hand-written EXAMPLE REPLY, either as one
JSON body or, with "stream": true, as server-sent events in the documented
shape (message_start, content_block_start, ping, content_block_delta...,
content_block_stop, message_delta, message_stop).

ALL DELAYS ARE MADE UP (to make latency visible), not measured from any API:
  before the first token: 200 ms + 0.3 ms per input token + 0-100 ms jitter
  each request has a 5% chance of a "busy moment": + 1 to 3 s before the
    first token
  each text chunk after that: 30 ms
Input tokens are a rough stub estimate (characters / 4). Token counts in
replies are example values. Delays come from a seeded RNG (SEED)."""
import asyncio, json, os, random, re
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

app = FastAPI()
rng = random.Random(int(os.environ.get("SEED", "13")))


def est_tokens(body):
    text = body.get("system", "") + json.dumps(body["messages"])
    return len(text) // 4                      # rough stub estimate


def example_reply(body):                       # example reply, hand-written
    oid = re.search(r"BK-\d{4}", body["messages"][0]["content"])
    status = re.search(r'"status": ?"(\w+)"', body["system"])
    if not (oid and status):
        print("STUB: no order in request", body["messages"], body["system"][-200:], flush=True)
    words = (f"Your order {oid.group(0)} is {status.group(1)}. "
             "You can return physical books within 30 days of delivery, "
             "as long as they are unused.").split(" ")
    return [w + " " for w in words[:-1]] + [words[-1]]


@app.post("/v1/messages")
async def messages(req: Request):
    body = await req.json()
    tok = est_tokens(body)
    first = 0.200 + 0.0003 * tok + rng.uniform(0, 0.100)
    if rng.random() < 0.05:
        first += rng.uniform(1.0, 3.0)         # made-up busy moment
    chunks = example_reply(body)
    msg = {"id": "msg_ex13", "type": "message", "role": "assistant",
           "content": [], "model": body["model"], "stop_reason": None,
           "stop_sequence": None,
           "usage": {"input_tokens": tok, "output_tokens": 1}}
    if not body.get("stream"):
        await asyncio.sleep(first + 0.030 * len(chunks))
        msg["content"] = [{"type": "text", "text": "".join(chunks)}]
        msg["stop_reason"] = "end_turn"
        msg["usage"]["output_tokens"] = len(chunks)  # example value
        return JSONResponse(msg)

    def ev(name, data):
        return f"event: {name}\ndata: {json.dumps(data)}\n\n".encode()

    async def gen():
        yield ev("message_start", {"type": "message_start", "message": msg})
        yield ev("content_block_start", {"type": "content_block_start", "index": 0,
                 "content_block": {"type": "text", "text": ""}})
        yield ev("ping", {"type": "ping"})
        await asyncio.sleep(first)
        for i, c in enumerate(chunks):
            if i:
                await asyncio.sleep(0.030)
            yield ev("content_block_delta", {"type": "content_block_delta", "index": 0,
                     "delta": {"type": "text_delta", "text": c}})
        yield ev("content_block_stop", {"type": "content_block_stop", "index": 0})
        yield ev("message_delta", {"type": "message_delta",
                 "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                 "usage": {"output_tokens": len(chunks)}})   # example value
        yield ev("message_stop", {"type": "message_stop"})
    return StreamingResponse(gen(), media_type="text/event-stream")
