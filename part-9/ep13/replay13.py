"""Print the >>> lines shown on screen (against our running server)."""
import os, sys, json, urllib.request
from openai import OpenAI
port = sys.argv[1]; MODEL = os.environ["MODEL"]
client = OpenAI(base_url=f"http://127.0.0.1:{port}/v1", api_key="placeholder")
msgs = [{"role": "system", "content": "You are Bookshop Helper. Answer in one short sentence."},
        {"role": "user", "content": "Where is my order BK-1012?"}]
r = client.chat.completions.create(model=MODEL, max_tokens=32, messages=msgs)
def show(expr, val): print(">>> " + expr); print(repr(val))
show("r.object", r.object)
show("r.choices[0].finish_reason", r.choices[0].finish_reason)
show("r.usage.prompt_tokens, r.usage.completion_tokens", (r.usage.prompt_tokens, r.usage.completion_tokens))
print("content:", r.choices[0].message.content)
req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
    data=json.dumps({"model": MODEL, "max_tokens": 32, "messages": msgs}).encode(),
    headers={"Content-Type": "application/json"})
raw = json.load(urllib.request.urlopen(req))
show("list(raw)", list(raw))
show("raw['choices'][0]['message']['role']", raw['choices'][0]['message']['role'])
