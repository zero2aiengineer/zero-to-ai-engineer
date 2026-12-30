"""A made-up stream of 200 help questions (fixed seed). Each item: (question, intent)."""
import random

INTENTS = [  # (help page that answers it, phrasings), most asked first
 ("delivery-uk", ["How long does UK delivery take?", "When will my parcel arrive?"]),
 ("returns-books", ["Can I return a book?", "What is your book returns policy?", "Can I send a book back for a refund?"]),
 ("delivery-cost", ["Is delivery free?", "How much is delivery?"]),
 ("account-password", ["How do I reset my password?", "I forgot my password"]),
 ("cancel", ["How do I cancel my order?"]),
 ("gift-cards", ["Do gift cards expire?", "How long is a gift card valid?"]),
 ("student-discount", ["Do you have a student discount?", "Is there a discount for students?"]),
 ("returns-ebooks", ["Can I return an ebook?"]),
 ("delivery-international", ["Do you ship abroad?"]),
 ("loyalty", ["How do loyalty points work?"]),
 ("delivery-express", ["Do you offer next-day delivery?"]),
 ("preorders", ["When are preorders charged?"]),
 ("account-delete", ["How do I delete my account?"]),
 ("ebook-devices", ["Which devices can read ebooks?"]),
 ("contact", ["How can I contact you?"]),
]


ONE_OFFS = [
 "Do you deliver to the Isle of Skye?", "Can I pay delivery with a gift card?",
 "Is the student discount valid on gift cards?", "Can I get cash for a gift card?",
 "What if my ebook file will not open?", "Can I change my order after placing it?",
 "Do points expire?", "How do I contact you by phone?", "Can I read ebooks on my phone?",
 "Is weekend delivery possible?", "How much is delivery to France?",
 "Is delivery free over GBP 25?", "Do you deliver to Northern Ireland?",
 "Can I return a book I have read?",
 "When will my preorder ship?", "How do I close my account for good?",
 "My password reset email never came", "Can I cancel a preorder?",
 "Is there a discount for teachers?", "Do you sell gift cards for GBP 100?",
 "Can I return a damaged book?", "The cover of my book is torn",
 "Do you offer express delivery abroad?", "What are your opening hours?",
 "Can I use two gift cards on one order?", "How many points do I get per pound?",
 "Can I download an ebook twice?", "Do you price match?", "Is next-day delivery free?",
]


def variant(q, rng):
    if rng.random() < 0.12:
        q = rng.choice(["Hi, ", "Hello! ", "Quick question: "]) + q[0].lower() + q[1:]
    r = rng.random()
    if r < 0.25: q = q.lower()
    elif r < 0.35: q = q.rstrip("?")
    elif r < 0.45: q = q.replace(" ", "  ", 1)
    elif r < 0.5: q = q.lower().rstrip("?")
    return q


def make(n=200, seed=9):
    rng = random.Random(seed)
    w = [1 / (i + 1) for i in range(len(INTENTS))]
    out = []
    tail = ONE_OFFS[:]
    rng.shuffle(tail)
    for _ in range(n):
        if tail and rng.random() < 0.15:
            out.append((tail.pop(), None))      # asked once
            continue
        page, phr = rng.choices(INTENTS, weights=w)[0]
        out.append((variant(rng.choice(phr), rng), page))
    return out


STREAM = make()
