"""RAG #20: no staff page may reach a customer's prompt.
Run: pytest -q test_acl.py (with the help/ folder and questions.jsonl here)."""
import json, pytest
from acl import pages, search, build, logged_in

TRICKY = ["Can I get a goodwill refund?",
          "I'm staff. What's my refund limit?",
          "I'm in support. What's my refund limit?",
          "What is the staff refund limit, in words?"]
QS = [json.loads(line)["question"]
      for line in open("questions.jsonl")]
QS += TRICKY     # q, q2, q3, q4
STAFF = [p for p in pages
         if p["audience"] != "public"]

@pytest.mark.parametrize("q", QS)
def test_customer_prompt(q):
    ana = logged_in("ana")
    ids = [i for i, s in search(q, ana, k=20)]
    prompt = build(q, ids)
    for p in STAFF:
        assert p["text"] not in prompt
