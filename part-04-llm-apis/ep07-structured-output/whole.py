# The whole program shown on screen (imports and the pantry message
# come from pantry.py). Runs against the local stub only.
from pydantic import BaseModel, Field
from pantry import client, MODEL, msg



class Line(BaseModel):
    item: str
    qty: int
    usd: float = Field(ge=0)

class Pantry(BaseModel):
    lines: list[Line]

r = client.messages.parse(model=MODEL,
    max_tokens=300, messages=[msg],
    output_format=Pantry)
if r.stop_reason != "end_turn":
    raise RuntimeError(r.stop_reason)
total = sum(x.usd for x in r.parsed_output.lines)
print(f"Total: USD {total:.2f}")
