"""Bookshop Helper, the script version: one question, one model call."""
import os, re, sys, anthropic
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
from shop import get_order, search_help

MODEL = os.environ["MODEL"]      # pick a current model ID from the provider's models page
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from the environment
SYSTEM = "You are Bookshop Helper. Answer from the facts. Be brief."

def ask(question, user="me"):
    facts = search_help(question, k=1)
    m = re.search(r"BK-\d{4}", question.upper())
    if m:
        facts.append(get_order(m.group()))
    return client.messages.create(
        model=MODEL, max_tokens=300, system=SYSTEM,
        metadata={"user_id": user},
        messages=[{"role": "user",
                   "content": f"Facts: {facts}\nQuestion: {question}"}])

if __name__ == "__main__":
    print(ask(sys.argv[1]).content[0].text)
