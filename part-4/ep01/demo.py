# Runs each snippet shown on screen against the local stub and
# prints what the Python REPL would echo (repr of each expression).
import json, os
import anthropic

MODEL = os.environ["MODEL"]
PANTRY = "eggs 12 USD 3.20, milk 2 USD 1.10, rice 1 USD 4.50"
prompt = f"Pantry: {PANTRY}\nHow many eggs?"

def show(src, val):
    print(">>>", src); print(repr(val))

print("== key")
show('"ANTHROPIC_API_KEY" in os.environ', "ANTHROPIC_API_KEY" in os.environ)
show('os.environ["MODEL"]', os.environ["MODEL"])

print("== body")
body = {"model": MODEL, "max_tokens": 300,
        "messages": [{"role": "user", "content": prompt}]}
show("list(body)", list(body))
show('body["messages"][0]["role"]', body["messages"][0]["role"])
print(json.dumps(body)[:60])

print("== sdk / content")
client = anthropic.Anthropic()
msg = client.messages.create(model=MODEL, max_tokens=300,
    messages=[{"role": "user", "content": prompt}])
show("msg.content[0].type", msg.content[0].type)
show("msg.content[0].text", msg.content[0].text)
show("msg.stop_reason", msg.stop_reason)
show("msg.usage.input_tokens", msg.usage.input_tokens)
show("msg.usage.output_tokens", msg.usage.output_tokens)
cost = 40 * 1.80 / 1_000_000 + 7 * 9.00 / 1_000_000
show("40 * 1.80 / 1e6 + 7 * 9.00 / 1e6", 40 * 1.80 / 1e6 + 7 * 9.00 / 1e6)
show("round(cost, 6)", round(cost, 6))
print("== raw json")
raw = client.messages.with_raw_response.create(model=MODEL, max_tokens=300,
    messages=[{"role": "user", "content": prompt}])
print(json.dumps(json.loads(raw.http_response.text), indent=2))
print("== cutoff")
short = client.messages.create(model=MODEL, max_tokens=3,
    messages=[{"role": "user", "content": prompt}])
show("short.content[0].text", short.content[0].text)
show("short.stop_reason", short.stop_reason)
