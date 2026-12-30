"""Today's router: one call per customer message to a large hosted model.
Here base_url points at the local stub, so every reply is a hand-written EXAMPLE REPLY.
A real call would also send an x-api-key header read from an environment variable, never from code."""
import json, os, time, urllib.request
from .data import PROJECT, LABELS

SYSTEM = (PROJECT / "plan" / "system_prompt.txt").read_text()
MODEL = os.environ["MODEL"]          # pick a current model ID from the provider's models page

def request(text):
    return {"model": MODEL, "max_tokens": 20, "system": SYSTEM,
            "messages": [{"role": "user", "content": text}]}

def parse(reply):
    """The label if the reply is the JSON we asked for with one of the six labels, else None."""
    try:
        label = json.loads(reply)["label"]
    except (ValueError, KeyError, TypeError):
        return None
    return label if label in LABELS else None

def route(text, base_url):
    data = json.dumps(request(text)).encode()
    req = urllib.request.Request(base_url + "/v1/messages", data=data, method="POST",
                                 headers={"content-type": "application/json", "anthropic-version": "2023-06-01"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    ms = (time.perf_counter() - t0) * 1000
    reply = body["content"][0]["text"]
    return {"text": text, "reply": reply, "label": parse(reply), "ms": ms,
            "in": body["usage"]["input_tokens"], "out": body["usage"]["output_tokens"]}
