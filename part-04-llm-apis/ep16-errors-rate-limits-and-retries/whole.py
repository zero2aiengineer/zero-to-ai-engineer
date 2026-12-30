import anthropic
from pantry import ask, plan, retryable, backoff, delay_for

plan(429, 529, 200)        # stub: two busy replies, then OK
client = anthropic.Anthropic(max_retries=4)
try:
    print(ask("How many eggs?", client))
except anthropic.APIStatusError as e:
    print(e.status_code, e.request_id)
