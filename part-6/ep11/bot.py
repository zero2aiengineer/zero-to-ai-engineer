"""Bookshop Helper's answer step, sent to the local stub (stub.py)."""
import os
import anthropic
import find

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic()


def ask(question, hits):
    text = "\n\n".join(find.LAST[i] for i, _ in hits)
    prompt = f"Answer using these help pages:\n\n{text}\n\nQuestion: {question}"
    r = client.messages.create(
        model=MODEL, max_tokens=200,
        messages=[{"role": "user", "content": prompt}])
    return r.content[0].text
