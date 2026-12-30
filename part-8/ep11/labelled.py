"""Check the router against 20 made-up questions labelled by hand (Production #11)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helper"))
from fallback import difficulty

LABELLED = [  # (hand label, made-up question)
    ("easy", "Where is BK-1003?"), ("easy", "Is Maps of the Sea in stock?"),
    ("easy", "How long is UK delivery?"), ("easy", "Can I return a book?"),
    ("easy", "Do you sell gift cards?"), ("easy", "How do I reset my password?"),
    ("easy", "Is there a student discount?"), ("easy", "When does BK-1004 ship?"),
    ("easy", "Compare UK and express delivery prices"),
    ("easy", "Can I pay by card but not save it?"),
    ("easy", "What are your opening hours?"), ("easy", "Do you ship to Ireland?"),
    ("hard", "Why was I charged twice for BK-1006?"),
    ("hard", "BK-1001 and BK-1002 both show delivered but one never came"),
    ("hard", "I got the wrong book in BK-1005, what now?"),
    ("hard", "The cover of my book arrived torn and the pages are stuck "
             "together, I want a replacement and money back"),
    ("hard", "My refund for BK-1002 never arrived"),
    ("hard", "Can a staff member make an exception for my late return?"),
    ("hard", "My ebook opens on my phone but not on my e-reader, and I have "
             "already tried the steps on your help page twice, what else?"),
    ("hard", "I was told one thing by chat and another by email"),
]
wrong = [(lab, q) for lab, q in LABELLED if difficulty(q) != lab]
print(f"router agrees with the hand label on {20 - len(wrong)}/20")
for lab, q in wrong:
    short = q if len(q) <= 40 else q[:37] + "..."
    print(f"  labelled {lab}, routed {difficulty(q)}: {short}")
