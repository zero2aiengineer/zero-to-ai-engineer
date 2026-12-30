import tiktoken
from pantry import PANTRY, send
enc = tiktoken.get_encoding("o200k_base")
before = len(enc.encode(PANTRY))  # rough guide
IN, OUT = 1.80, 9.00   # made-up USD per million
def cost(usage):
    return (usage.input_tokens * IN
            + usage.output_tokens * OUT
            ) / 1_000_000
def monthly(per_call, per_day, days=30):
    return round(per_call * per_day * days, 2)
r = send("How many eggs are there?")
per_call = cost(r.usage)
print(before, per_call, monthly(per_call, 20_000))
