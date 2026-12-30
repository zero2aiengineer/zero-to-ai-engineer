"""A MADE-UP week of Bookshop Helper traffic with feedback (Production #17).
Seeded (17). Questions are hand-written templates; replies are the stub's
hand-written example replies. Every rate below is a made-up assumption."""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from store import connect, topic_of
from stub import reply_for, OLD

rng = random.Random(17)
DAYS = [f"2026-12-{d}" for d in range(17, 24)]
Q = {
    "delivery": ["How long does UK delivery take?", "Is delivery free?",
                 "Can you ship to France?", "When will express arrive?"],
    "returns": ["Can I send back a book I bought?",
                "How do I send this paperback back?",
                "Can I return a hardback?", "Can I return an ebook?",
                "When will my refund arrive?", "My book arrived damaged"],
    "orders": ["Where is my order?", "Can I cancel my order?"],
    "other": ["Do you sell gift cards?", "Do you have a student discount?"],
}
TOPICS, WEIGHTS = list(Q), [35, 25, 25, 15]
P_VOTE = 0.03                    # made-up: about 3 in 100 people click


def version(topic, day):
    if topic == "returns":       # help-v3 shipped on 2026-12-20
        return "help-v3" if day >= "2026-12-20" else "help-v2"
    return {"orders": "order-v1"}.get(topic, "help-v2")


def main(path):
    db = connect(path)
    n = 0
    for day in DAYS:
        for _ in range(rng.randint(280, 320)):
            n += 1
            topic = rng.choices(TOPICS, WEIGHTS)[0]
            q = rng.choice(Q[topic])
            assert topic_of(q) == topic
            v = version(topic, day)
            reply = reply_for(v, q)
            rid, ts = f"wk-{n:05d}", f"{day}T{rng.randint(8, 21):02d}:{rng.randint(0, 59):02d}"
            ch = "email" if rng.random() < 0.2 else "chat"
            db.execute("INSERT INTO requests VALUES (?,?,?,?,?,?,?,?)",
                       (rid, ts, f"s{n}", ch, topic, v, q, reply))
            bad = reply == OLD or rng.random() < 0.04
            r = rng.random()
            if ch == "chat":
                p_re, p_hu = (0.45, 0.25) if bad else (0.04, 0.02)
                kind = ("rephrase" if r < p_re else
                        "asked_human" if r < p_re + p_hu else None)
                if kind:
                    db.execute("INSERT INTO signals VALUES (?,?,?,?)",
                               (rid, ts, kind, ""))
            elif r < (0.85 if bad else 0.06):
                sim = rng.uniform(0.2, 0.6) if bad else rng.uniform(0.6, 0.88)
                db.execute("INSERT INTO signals VALUES (?,?,?,?)",
                           (rid, ts, "staff_edit", f"similarity={sim:.2f}"))
            if rng.random() < P_VOTE:
                down = rng.random() < (0.85 if bad else 0.15)
                db.execute("INSERT INTO feedback VALUES (?,?,?)",
                           (rid, ts, "down" if down else "up"))
    db.commit()
    print("requests:", n)


if __name__ == "__main__":
    main(sys.argv[1])
