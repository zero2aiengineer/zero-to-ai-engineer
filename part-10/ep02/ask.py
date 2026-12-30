"""Bookshop Helper reads a customer's damaged-book photo (See and Hear #2).

Runs the real anthropic SDK against the local stub (ANTHROPIC_BASE_URL).
Every model reply is an example reply from stub.py.
"""
import base64, json, os, sys
from typing import Literal
import urllib.request
import anthropic
from pydantic import BaseModel, Field
from sizes import resized_size

MODEL = os.environ["MODEL"]          # pick a current model ID; never hard-coded
ORDERS = {o["id"]: o for o in json.load(open(sys.argv[1]))}
SENDER = "C003"                      # the customer who sent the photo
LIMIT = 10 * 1024 * 1024             # docs: 10 MB per image, base64-encoded


def image_block(path):
    data = base64.b64encode(open(path, "rb").read()).decode()
    return {"type": "image",
            "source": {"type": "base64", "media_type": "image/jpeg", "data": data}}


class DamageReport(BaseModel):
    damage_type: Literal["torn_cover", "crushed_corner", "water_damage",
                         "missing_pages", "no_damage"]
    order_id: str = Field(pattern=r"^BK-\d{4}$")


QUESTION = ("A customer sent this photo. What damage do you see, and which "
            "order id is on the slip? Answer with the JSON fields only.")

client = anthropic.Anthropic()        # key and base URL from environment


def last_request():                  # what the stub received, as it saw it
    url = os.environ["ANTHROPIC_BASE_URL"] + "/last"
    return json.load(urllib.request.urlopen(url))


def ask(path):
    block = image_block(path)
    size = len(block["source"]["data"])
    if size > LIMIT:
        return print(f"{path}: base64 {size:,} bytes: too big, not sent")
    r = client.messages.parse(
        model=MODEL, max_tokens=200, output_format=DamageReport,
        messages=[{"role": "user", "content": [
            block,                                   # image first
            {"type": "text", "text": QUESTION}]}])  # then the question
    print(f"{path}: request body {last_request()['body_bytes']:,} bytes")
    return r.parsed_output


def check(rep):
    o = ORDERS.get(rep.order_id)
    if o is None:
        return "no such order: ask the customer"
    if o["customer"] != SENDER:
        return f"{rep.order_id} belongs to {o['customer']}, not {SENDER}: ask the customer"
    return f"ok: {o['items'][0]['title']}, {o['status']}"


if __name__ == "__main__":
    print("url block:", json.dumps({"type": "image", "source": {
        "type": "url", "url": "https://example.com/photo.jpg"}}))
    b = image_block("photo_small.jpg")
    b["source"]["data"] = b["source"]["data"][:12] + "..."
    print("base64 block:", json.dumps(b))
    print("resize to:", resized_size(4032, 3024))
    for path in ["photo.png", "photo.jpg", "photo_small.jpg", "poor.jpg"]:
        if path.endswith(".png"):   # a PNG: check size before sending
            n = len(base64.b64encode(open(path, "rb").read()))
            print(f"{path}: base64 {n:,} bytes, over 10 MB: {n > LIMIT}: not sent")
            continue
        rep = ask(path)
        print("  # example reply, parsed:", repr(rep))
        print("  check:", check(rep))
    print("last request (seen by stub):", last_request())
