"""Ask a vision model for fields, not text, then check them (See and Hear #4).

Runs the real anthropic SDK against the local stub (ANTHROPIC_BASE_URL).
Every model reply is an example reply from stub.py.
"""
import base64, json, os, sys
import anthropic
from pydantic import BaseModel

MODEL = os.environ["MODEL"]            # pick a current model ID; never hard-coded
ORDERS = {o["id"]: o for o in json.load(open(sys.argv[1]))}
client = anthropic.Anthropic()  # key from env

ASK = ("This is a bookshop order slip. Reply with JSON only: order_id, "
       "subtotal_gbp, postage_gbp, total_gbp (numbers).")


class Slip(BaseModel):
    order_id: str
    subtotal_gbp: float
    postage_gbp: float
    total_gbp: float


def read_slip(path, media_type):
    data = base64.b64encode(open(path, "rb").read()).decode()
    image = {"type": "image", "source": {"type": "base64",
             "media_type": media_type, "data": data}}
    r = client.messages.create(model=MODEL,
        max_tokens=200, messages=[{"role": "user",
        "content": [image, {"type": "text",          # image first, then the ask
                            "text": ASK}]}])
    return Slip.model_validate_json(r.content[0].text)


def check(s):
    parts = round(s.subtotal_gbp + s.postage_gbp, 2)
    if parts != round(s.total_gbp, 2):
        return "sums do not add up: ask a person"
    o = ORDERS.get(s.order_id)
    if o is None or o["total_gbp"] != s.total_gbp:
        return "not our order total: ask a person"
    return "ok"


if __name__ == "__main__":
    for path, mt in [("slip08.jpg", "image/jpeg"), ("slip03.png", "image/png")]:
        slip = read_slip(path, mt)
        print(f"{path} total_gbp: {slip.total_gbp}  # example reply")
        print("check:", check(slip))
