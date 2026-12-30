"""Message Batches helpers: one request per review, poll, read a tag."""
import time
from model import MODEL, client


def req(r):
    msg = {"role": "user",
           "content": "Tag this review: " + r["text"]}
    return {"custom_id": r["id"],
            "params": {"model": MODEL, "max_tokens": 5,
                       "messages": [msg]}}


def wait_for(bid, every=1):
    while True:
        b = client.messages.batches.retrieve(bid)
        if b.processing_status == "ended":
            return b
        time.sleep(every)


def tag(x):
    return x.result.message.content[0].text
