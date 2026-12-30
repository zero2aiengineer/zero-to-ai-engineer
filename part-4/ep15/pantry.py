"""Pantry Chat, episode 15: choosing a model.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18947 and a placeholder key.
"model-a/b/c" are made-up names: in real code, pick current model IDs
from the provider's models page. Keys live in environment variables.
"""
import anthropic

client = anthropic.Anthropic()  # key from env
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""
RULES = ("Reply with only the answer, like 12 or rice. "
         "Money: two decimals, like 4.50. "
         "If it is not in the list, reply NOT IN LIST.")


def send(question, model):
    text = PANTRY + "\n\n" + RULES + "\n\nQuestion: " + question
    return client.messages.create(
        model=model, max_tokens=50,
        messages=[{"role": "user", "content": text}])


def ask(question, model):
    return send(question, model).content[0].text
