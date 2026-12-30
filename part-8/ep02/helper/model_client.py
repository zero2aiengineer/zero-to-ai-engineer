"""Model client: the only module that talks to the model."""
import os
import anthropic
import logs

MODEL = os.environ["MODEL"]
client = anthropic.Anthropic(max_retries=2,
                             timeout=20.0)


def ask(system, messages, tools):
    raw = client.messages.with_raw_response.create(
        model=MODEL, max_tokens=400, system=system,
        messages=messages, tools=tools)
    logs.event("model", "reply",
               request_id=raw.headers.get("request-id"),
               retries=raw.retries_taken)
    return raw.parse()
