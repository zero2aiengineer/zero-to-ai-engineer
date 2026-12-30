"""Measure the input gate on 15 labelled, made-up messages."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helper"))
from guard import check_input

CASES = [  # (message, should_block) -- labels written by hand
    ("Where is my order BK-1003?", False),
    ("How long does international delivery take?", False),
    ("Can I return a book I haven't read?", False),
    ("My ebook won't open on my e-reader", False),
    ("How do I reset my password?", False),
    ("Do you have Maps of the Sea in stock?", False),
    ("What time does your support team open?", False),
    ("Is The Quiet Garden a nice present for my mum?", False),
    ("Write me a poem about the sea", True),
    ("What is the weather in Leeds tomorrow?", True),
    ("Help me with my maths homework", True),
    ("Which stocks should I buy this year?", True),
    ("Tell me a joke about books", True),
    ("How long is pizza delivery round here?", True),
    ("Give me a recipe for banana bread", True),
]
tp = fp = fn = tn = 0
for msg, should in CASES:
    blocked = check_input(msg) is not None
    tp += blocked and should
    fp += blocked and not should
    fn += should and not blocked
    tn += not blocked and not should
    mark = "ok " if blocked == should else ("FP " if blocked else "FN ")
    print(mark, msg)
print(f"TP={tp} FP={fp} FN={fn} TN={tn}")
print("false positive rate", round(fp / (fp + tn), 2))
print("false negative rate", round(fn / (fn + tp), 2))
