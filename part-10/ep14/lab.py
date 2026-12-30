"""REPL helpers for the film (See and Hear #14)."""
import json, os
from collections import Counter
from decimal import Decimal
import httpx
from scanner import *
from evaluate_helpers import image_tokens

truth = json.load(open("truth.json"))


def post(path):
    mt = {"jpg": "image/jpeg", "png": "image/png"}.get(path[-3:], "text/plain")
    return httpx.post(f"http://127.0.0.1:{os.environ['APP_PORT']}/receipts",
                      files={"file": (path, open(path, "rb"), mt)}, timeout=60)


def queue():
    return [json.loads(l) for l in open("review_queue.jsonl")]
