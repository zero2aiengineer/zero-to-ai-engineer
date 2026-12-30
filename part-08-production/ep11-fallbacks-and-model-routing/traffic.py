"""200 made-up questions through the router; share per route from fallback.log."""
import sys, os, json, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from client import ask, config, outage

POOL = [  # made-up questions
    "Where is BK-1003?", "Is Maps of the Sea in stock?",
    "How long is UK delivery?", "Can I return a book?",
    "Do you sell gift cards?", "How do I reset my password?",
    "Is there a student discount?", "When does BK-1004 ship?",
    "Can I cancel BK-1007?", "How much is express delivery?",
    "BK-1001 and BK-1002 both show delivered but one never came",
    "Why was I charged twice for BK-1006?",
    "I got the wrong book in BK-1005, what now?",
    "My ebook opens on my phone but not on my e-reader, and I have "
    "already tried the steps on your help page twice, what else can I do?",
]
config(reset=True, route=True)
outage("primary", "ok"); outage("backup", "ok")
log = os.path.join(HERE, "helper", "fallback.log")
start = sum(1 for _ in open(log))
rng = random.Random(7)
for _ in range(200):
    ask(rng.choice(POOL))
rows = [json.loads(l) for l in open(log)][start:]
c = collections.Counter((r["route"], r["model"]) for r in rows)
print(f"{len(rows)} requests (made-up traffic)")
for (route, model), n in sorted(c.items()):
    print(f"{route:5} -> {model:12} {n:3d}  share {n / len(rows):.2f}")
