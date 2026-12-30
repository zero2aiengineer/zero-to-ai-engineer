"""Pantry Chat, episode 7: structured output.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18717 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, anthropic
from pydantic import BaseModel, Field

MODEL = os.environ["MODEL"]     # your model ID
client = anthropic.Anthropic()  # key from env
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""


def user(prompt):
    return {"role": "user", "content": PANTRY + "\n\n" + prompt}


def ask(prompt):
    """Plain text request: no schema."""
    r = client.messages.create(model=MODEL, max_tokens=300,
                               messages=[user(prompt)])
    return r.content[0].text


# A hand-written JSON schema for one pantry line
SCHEMA = {
    "type": "object",
    "properties": {
        "item": {"type": "string"},
        "qty": {"type": "integer"},
        "usd": {"type": "number"},
    },
    "required": ["item", "qty", "usd"],
    "additionalProperties": False,
}


def send(schema, max_tokens=300):
    """Raw request with output_config.format."""
    return client.messages.create(
        model=MODEL, max_tokens=max_tokens,
        messages=[user("Give the eggs line.")],
        output_config={"format": {
            "type": "json_schema", "schema": schema}})


class Line(BaseModel):
    item: str
    qty: int
    usd: float = Field(ge=0)


class Pantry(BaseModel):
    lines: list[Line]


msg = user("List every pantry line.")


def extract(max_tokens=300):
    """SDK helper: sends the schema, validates the reply."""
    return client.messages.parse(
        model=MODEL, max_tokens=max_tokens,
        messages=[msg], output_format=Pantry)
