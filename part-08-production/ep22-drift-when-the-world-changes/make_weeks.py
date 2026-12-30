"""Two made-up weeks of logged questions (seed 22). Nothing real.
Baseline week 2026-11-24..30; this week 2026-12-17..23, after the shop
started selling audiobooks on 2026-12-15 (made up)."""
import datetime, os, random, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topics import topic_of

TITLES = ["The Quiet Garden", "Night Trains", "Atlas of Rain", "Small Engines"]
T = {
 "delivery": ["How long does delivery take?", "When will my parcel arrive?",
   "Is delivery free?", "Do you deliver to {c}?", "How much is express delivery?",
   "Can you deliver on Saturday?", "Why has my delivery not arrived yet?",
   "What does shipping to {c} cost?"],
 "returns": ["How do I return {b}?", "Can I return an ebook?",
   "When will I get my refund?", "My copy of {b} arrived damaged.",
   "How long do I have to return a book?", "Can I send back a gift?",
   "Do I pay for the return postage?"],
 "orders": ["Where is my order?", "Can I cancel my order?",
   "How do I track order {o}?", "Can I change the address on my order?",
   "I ordered the wrong book, can I change my order?"],
 "other": ["Do you have gift cards?", "Is {b} in stock?",
   "How do I reset my password?", "Do students get a discount?",
   "When is {b} out in paperback?"],
 "audiobooks": ["Do you sell audiobooks?", "Is {b} available as an audiobook?",
   "How do I listen to my audiobook?", "Can I play an audiobook offline?",
   "Who narrates the audiobook of {b}?", "Can I return an audiobook?",
   "Which app do I need to listen?"],
}
C = ["France", "Ireland", "Spain", "Canada"]
BASE_W = {"delivery": 35, "returns": 25, "orders": 25, "other": 15, "audiobooks": 0}
NEW_W = {"delivery": 30, "returns": 20, "orders": 22, "other": 13, "audiobooks": 15}


def week(rng, start, n, weights, name):
    rows = []
    names = list(weights)
    for i in range(n):
        tp = rng.choices(names, [weights[k] for k in names])[0]
        q = rng.choice(T[tp]).format(b=rng.choice(TITLES), c=rng.choice(C),
                                     o=f"BK-{rng.randint(1001, 1007)}")
        day = start + datetime.timedelta(days=i * 7 // n)
        rows.append((name, day.isoformat(), q, topic_of(q)))
    return rows


if __name__ == "__main__":
    rng = random.Random(22)
    rows = (week(rng, datetime.date(2026, 11, 24), 600, BASE_W, "base")
            + week(rng, datetime.date(2026, 12, 17), 640, NEW_W, "now"))
    db = sqlite3.connect(sys.argv[1])
    db.execute("CREATE TABLE questions (week TEXT, day TEXT, question TEXT, topic TEXT)")
    db.executemany("INSERT INTO questions VALUES (?,?,?,?)", rows)
    db.commit()
    print(len(rows), "questions")
