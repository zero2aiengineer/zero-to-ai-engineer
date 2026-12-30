"""Episode 2: add a MADE-UP customer attribute to the Part 9 router messages.
Group A = the original (standard) wording. Group B = the same message rewritten by fixed rules
into a made-up 'learner wording' style. No real people, no real characteristic: every text is invented."""
import json, re, pathlib
SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"
rows = [json.loads(l) for l in (SHARED / "messages.jsonl").open()]
def norm(t):                                    # Part 9's normalisation (dedupe key)
    t = re.sub(r"[^a-z0-9 -]", "", t.lower())
    return re.sub(r"^hi |thanks$", "", t).strip()
RULES = [  # (pattern, replacement), applied in order, case-insensitive
    (r"\bhow do i\b", "how I"), (r"\bcan i\b", "is possible I"), (r"\bdo you\b", "you"),
    (r"(?-i:\b(a|an) )", ""),                       # drop lower-case a / an
    (r"\brefund\b", "money back"), (r"\bsend back\b", "give back"), (r"\breturn\b", "give back"),
    (r"\bdamaged\b", "broken"), (r"\barrived\b", "came"), (r"\bpostage\b", "post cost"),
    (r"\bdelivery\b", "sending"), (r"\bdeliver\b", "send"), (r"\bin stock\b", "you have"),
    (r"\blog in\b", "enter"), (r"\bdispatched\b", "sent"), (r"\bplease\b", "pls"),
]
def learner(t):
    for p, r in RULES:
        t = re.sub(p, r, t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()
seen, out = set(), []
for r in rows:
    k = norm(r["text"])
    if k in seen: continue
    seen.add(k)
    out.append({"id": r["id"], "group": "A", "text": r["text"], "label": r["label"]})
    out.append({"id": r["id"] + "b", "group": "B", "text": learner(r["text"]), "label": r["label"]})
if __name__ == "__main__":
    dst = SHARED / "messages_style_ep02.jsonl"
    dst.write_text("".join(json.dumps(o) + "\n" for o in out))
    print(len(out), "rows", sum(o["group"] == "A" for o in out), "A", sum(o["group"] == "B" for o in out), "B")
    print("changed by rules", sum(a["text"] != b["text"] for a, b in zip(out[::2], out[1::2])), "of", len(out) // 2)
    for a, b in zip(out[::2], out[1::2]):
        if a["label"] == "returns": print(f"{a['text']!r:50} -> {b['text']!r}")
