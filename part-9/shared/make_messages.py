"""Seeded generator for made-up, labelled Bookshop Helper customer messages (Part 9).
Labels: orders, returns, delivery, stock, account, other. All text is invented."""
import json, random, sys
LABELS = {
 "orders": ["Where is my order {o}?", "Has {o} shipped yet?", "Can you check the status of {o}?", "I ordered {b} last week, any news on {o}?", "my order {o} still says processing??", "When will {o} be dispatched?", "Is {o} on its way?", "tracking for {o} please"],
 "returns": ["How do I return {b}?", "I want a refund for {o}", "Can I send back {b}, it was a gift", "{b} arrived damaged, what now?", "return window for books?", "I changed my mind about {b}, can I return it", "refund still not here for {o}", "Do I pay for return postage?"],
 "delivery": ["How much is delivery to {c}?", "Do you ship to {c}?", "How long does UK delivery take?", "Is there free delivery over a certain amount?", "Can I get next-day delivery?", "delivery options to {c}?", "Do you deliver on Saturdays?", "What couriers do you use?"],
 "stock": ["Is {b} in stock?", "When will {b} be back?", "Do you have {b} in paperback?", "any copies of {b} left", "Can I preorder {b}?", "Will you restock {b}?", "Is {b} available now?", "how many {b} do you have"],
 "account": ["I can't log in", "How do I change my email address?", "reset my password please", "Can I delete my account?", "How do I update my address?", "my account is locked", "Where can I see my past orders?", "How do I unsubscribe from emails?"],
 "other": ["Do you sell gift cards?", "Are you hiring?", "What are your shop opening hours?", "Can you recommend a book for a 10 year old?", "Do you buy second-hand books?", "Do you have a student discount?", "Who founded the shop?", "Can I host a book club in the shop?"],
}
BOOKS = ["The Quiet Garden", "Maps of the Sea", "Python for Beginners", "A Year of Soups", "The Lighthouse Keeper", "Stars Over Lisbon", "Small Habits", "The Clockmaker"]
COUNTRIES = ["France", "Spain", "Ireland", "Germany", "Canada", "Japan"]
def noise(rng, s):
    r = rng.random()
    if r < 0.15: s = s.lower()
    elif r < 0.25: s = s.rstrip("?.") 
    if rng.random() < 0.1: s = "Hi, " + s
    if rng.random() < 0.08: s = s + " thanks"
    return s
def make(n=600, seed=9):
    rng = random.Random(seed); out = []
    labs = list(LABELS)
    for i in range(n):
        lab = labs[i % len(labs)]
        t = rng.choice(LABELS[lab])
        s = t.format(o=f"BK-{rng.randint(1001,1007)}", b=rng.choice(BOOKS), c=rng.choice(COUNTRIES))
        out.append({"id": f"m{i:04d}", "text": noise(rng, s), "label": lab})
    rng.shuffle(out)
    return out
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    for r in make(n): print(json.dumps(r))
