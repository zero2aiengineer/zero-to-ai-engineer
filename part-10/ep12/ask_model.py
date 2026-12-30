"""Path (b): ask a vision model for the fields as JSON (See and Hear #12).

Runs the real anthropic SDK against the local stub (ANTHROPIC_BASE_URL).
Every reply is a hand-written example reply from stub.py. Writes model_out.json.
"""
import base64, json, os
import anthropic
from pydantic import BaseModel

MODEL = os.environ["MODEL"]          # pick a current model ID; never hard-coded
client = anthropic.Anthropic()       # key from the environment, never in code
ASK = ("This is a bookshop receipt. Reply with JSON only: merchant, date "
       "(YYYY-MM-DD), order_id, items (title, qty, line_gbp), postage_gbp, total_gbp.")


class Item(BaseModel):
    title: str
    qty: int
    line_gbp: float


class Receipt(BaseModel):
    merchant: str
    date: str
    order_id: str
    items: list[Item]
    postage_gbp: float
    total_gbp: float


def read(path):
    mt = "image/jpeg" if path.endswith("jpg") else "image/png"
    image = {"type": "image", "source": {"type": "base64", "media_type": mt,
             "data": base64.b64encode(open(path, "rb").read()).decode()}}
    text = {"type": "text", "text": ASK}
    r = client.messages.create(
        model=MODEL, max_tokens=400,
        messages=[{"role": "user",
        "content": [image, text]}])          # image first, then the ask
    return Receipt.model_validate_json(
        r.content[0].text)


if __name__ == "__main__":
    out = {n: read("receipts/" + n).model_dump() for n in json.load(open("truth.json"))}
    json.dump(out, open("model_out.json", "w"), indent=1)
    print(len(out), "receipts read  # example replies")
