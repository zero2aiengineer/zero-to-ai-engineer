"""One made-up benchmark-style item: a fixed question with a known
answer, scored by exact match. Original example, not from a real benchmark."""
item = {"q": "Which gas do plants take in?",
        "choices": ["oxygen", "carbon dioxide"],
        "answer": "carbon dioxide"}
def score(reply):
    return reply == item["answer"]
