"""Our own small OpenAI-shaped server (NOT vLLM): FastAPI + Transformers on 127.0.0.1.

MODE=single  one request at a time (a lock; others queue)
MODE=naive   every request runs its own generate() at once, in threads
MODE=static  requests that arrive within WINDOW_MS are padded into one batch
Greedy decoding, CPU, float32. Prints one log line per generate() call.
"""
import asyncio, os, threading, time, uuid
import torch
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = os.environ["MODEL"]          # e.g. HuggingFaceTB/SmolLM2-135M-Instruct (local cache)
MODE = os.environ.get("MODE", "single")
WINDOW_MS = int(os.environ.get("WINDOW_MS", "50"))
MAX_BATCH = int(os.environ.get("MAX_BATCH", "8"))
torch.manual_seed(9)
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
tok = AutoTokenizer.from_pretrained(MODEL)
tok.padding_side = "left"           # decoder models pad on the left for batched generation
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()
app = FastAPI()
lock = threading.Lock()

class Msg(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: list[Msg]
    max_tokens: int = 32

def prompt_of(req):
    return tok.apply_chat_template([m.model_dump() for m in req.messages],
                                   tokenize=False, add_generation_prompt=True)

def generate(reqs):
    """One generate() call for a list of requests (padded if more than one)."""
    enc = tok([prompt_of(r) for r in reqs], return_tensors="pt", padding=True)
    n_max = max(r.max_tokens for r in reqs)
    t0 = time.perf_counter()
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=n_max, do_sample=False,
                             pad_token_id=tok.pad_token_id)
    dt = time.perf_counter() - t0
    width = enc["input_ids"].shape[1]
    pads = int((enc["attention_mask"] == 0).sum())
    results = []
    for i, r in enumerate(reqs):
        new = out[i, width:].tolist()[: r.max_tokens]
        finish = "length"
        if tok.eos_token_id in new:
            new = new[: new.index(tok.eos_token_id)]
            finish = "stop"
        results.append((tok.decode(new, skip_special_tokens=True).strip(), finish,
                        int(enc["attention_mask"][i].sum()), len(new)))
    print(f"generate batch={len(reqs)} width={width} pad_tokens={pads} "
          f"new_max={n_max} steps={out.shape[1] - width} secs={dt:.2f}", flush=True)
    return results

# ---- static batching: a queue, filled for WINDOW_MS, then one padded generate() ----
queue: list = []
qlock = asyncio.Lock()

async def batcher():
    while True:
        await asyncio.sleep(0.005)
        if not queue:
            continue
        await asyncio.sleep(WINDOW_MS / 1000)          # wait for more requests to arrive
        async with qlock:
            batch = queue[:MAX_BATCH]; del queue[:MAX_BATCH]
        res = await asyncio.to_thread(generate, [r for r, _ in batch])
        for (_, fut), x in zip(batch, res):
            fut.set_result(x)

@app.on_event("startup")
async def start():
    if MODE == "static":
        asyncio.create_task(batcher())

def run_one(req):
    if MODE == "single":
        with lock:
            return generate([req])[0]
    return generate([req])[0]          # naive: no lock, threads compete for the CPU

@app.post("/v1/chat/completions")
async def chat(req: ChatRequest):
    if MODE == "static":
        fut = asyncio.get_running_loop().create_future()
        async with qlock:
            queue.append((req, fut))
        text, finish, p, c = await fut
    else:
        text, finish, p, c = await asyncio.to_thread(run_one, req)
    return {"id": "chatcmpl-" + uuid.uuid4().hex[:12], "object": "chat.completion",
            "created": int(time.time()), "model": req.model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": text},
                         "finish_reason": finish}],
            "usage": {"prompt_tokens": p, "completion_tokens": c, "total_tokens": p + c}}

@app.get("/health")
def health():
    return {"status": "ok", "mode": MODE}
