"""Call our local server with the official openai client and time it (local, one machine).

python bench13.py PORT seq|conc LABEL [mixed]
"""
import json, os, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI

port, how, label = sys.argv[1], sys.argv[2], sys.argv[3]
mixed = len(sys.argv) > 4
client = OpenAI(base_url=f"http://127.0.0.1:{port}/v1", api_key="placeholder")  # no real key
MODEL = os.environ["MODEL"]
SYSTEM = "You are Bookshop Helper. Answer in one short sentence."
MSGS = ["Where is my order BK-1012?", "Can I return a damaged book?",
        "Do you have Stars Over Lisbon in paperback?", "reset my password please",
        "How long does delivery to Leeds take?", "What are your shop opening hours?",
        "My parcel says delivered but it is not here", "Can I change my delivery address?"]

def ask(i):
    n = 64 if (mixed and i == 0) else (8 if mixed else 32)
    t0 = time.perf_counter()
    r = client.chat.completions.create(model=MODEL, max_tokens=n, messages=[
        {"role": "system", "content": SYSTEM}, {"role": "user", "content": MSGS[i]}])
    return time.perf_counter() - t0, r

client.chat.completions.create(model=MODEL, max_tokens=4, messages=[{"role": "user", "content": "hi"}])  # warm-up
t0 = time.perf_counter()
if how == "seq":
    res = [ask(i) for i in range(len(MSGS))]
else:
    with ThreadPoolExecutor(len(MSGS)) as ex:
        res = list(ex.map(ask, range(len(MSGS))))
wall = time.perf_counter() - t0
lat = [x for x, _ in res]
toks = sum(r.usage.completion_tokens for _, r in res)
out = {"label": label, "requests": len(res), "wall_s": round(wall, 2), "tokens": toks,
       "tok_per_s": round(toks / wall, 1), "lat_mean_s": round(statistics.mean(lat), 2),
       "lat_min_s": round(min(lat), 2), "lat_max_s": round(max(lat), 2),
       "lat_each": [round(x, 2) for x in lat],
       "usage_each": [[r.usage.prompt_tokens, r.usage.completion_tokens] for _, r in res],
       "answers": [r.choices[0].message.content for _, r in res],
       "first": {"q": MSGS[0], "a": res[0][1].choices[0].message.content,
                 "finish": res[0][1].choices[0].finish_reason, "usage": res[0][1].usage.model_dump()}}
print(json.dumps(out))
