"""Pantry Chat, episode 16: errors, rate limits and retries.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18416 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, time, json, urllib.request
import anthropic

MODEL = os.environ["MODEL"]          # your model ID
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""
client = anthropic.Anthropic(max_retries=0)  # no SDK retries yet


def ask(q, c=None):
    c = c or client
    msg = {"role": "user", "content": PANTRY + "\n\n" + q}
    r = c.messages.create(model=MODEL, max_tokens=300, messages=[msg])
    return r.content[0].text


RETRY = {408, 409, 429}


def retryable(code):
    return code in RETRY or code >= 500


def backoff(n):
    return min(0.5 * 2 ** n, 8.0)


def delay_for(e, n):
    wait = e.response.headers.get("retry-after")
    return float(wait) if wait else backoff(n)


def with_retries(q, tries=4):
    for n in range(tries):
        try:
            return ask(q)
        except anthropic.APIStatusError as e:
            last = n == tries - 1
            if last or not retryable(e.status_code):
                raise
            d = delay_for(e, n)
            print(f"{e.status_code}: wait {d}s")
            time.sleep(d)


# --- stub controls (only for the demo) ---
BASE = os.environ["ANTHROPIC_BASE_URL"]


def plan(*steps):
    """Tell the local stub what its next replies are."""
    data = json.dumps([str(s) for s in steps]).encode()
    req = urllib.request.Request(BASE + "/_plan", data=data,
                                 headers={"content-type": "application/json"})
    urllib.request.urlopen(req).read()


def hits():
    return json.loads(urllib.request.urlopen(BASE + "/_hits").read())["hits"]
