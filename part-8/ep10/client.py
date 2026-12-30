"""Direct calls to the (stub) Messages API with the anthropic SDK."""
import os, threading, time
from collections import Counter
import anthropic
from bucket import Bucket

MODEL = os.environ["MODEL"]
# retries off: see every 429
client = anthropic.Anthropic(max_retries=0)
Q = "Where is BK-1004?"


def ask(q=Q):
    r = client.messages.create(model=MODEL, max_tokens=200,
                               messages=[{"role": "user", "content": q}])
    return r.content[0].text


def status(q=Q):
    try:
        ask(q)
        return 200
    except anthropic.RateLimitError as e:
        return e.status_code


def burst(n):
    """n requests leave at the same moment, one thread each."""
    codes = [None] * n
    def one(i):
        codes[i] = status()
    ts = [threading.Thread(target=one, args=(i,)) for i in range(n)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return codes
