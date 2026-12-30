# The real system under test: model + system prompt + settings.
# Run here against a local stub only (ANTHROPIC_BASE_URL on 127.0.0.1).
import os, anthropic
client = anthropic.Anthropic()  # key: env var
MODEL = os.environ["MODEL"]
SYSTEM = open("policy.md").read()
def ask_live(case):
    r = client.messages.create(
        model=MODEL, max_tokens=300, system=SYSTEM,
        messages=[{"role": "user",
                   "content": case["question"]}])
    return r.content[0].text
