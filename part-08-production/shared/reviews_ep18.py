"""2,000 made-up book reviews for Production #18, built the same way every time
(seed 18). All made up: no real shoppers, no real reviews."""
import json, pathlib, random

TITLES = [s["title"] for s in json.loads(
    (pathlib.Path(__file__).parent / "stock.json").read_text())]
GOOD = ["Loved it.", "A lovely read.", "Great gift, well packed."]
BAD = ["Arrived late.", "Cover was bent.", "Not for me."]
MIXED = ["Good book, slow delivery.", "Nice story, thin paper."]


def reviews(n=2000, seed=18):
    rng = random.Random(seed)
    out = []
    for i in range(1, n + 1):
        kind = rng.choices(["good", "bad", "mixed"], [6, 2, 2])[0]
        text = rng.choice({"good": GOOD, "bad": BAD, "mixed": MIXED}[kind])
        out.append({"id": f"R{i:04d}", "title": rng.choice(TITLES), "text": text})
    return out
