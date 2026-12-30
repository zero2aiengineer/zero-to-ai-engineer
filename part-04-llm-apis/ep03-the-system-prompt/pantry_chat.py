import os, anthropic
MODEL = os.environ["MODEL"]
client = anthropic.Anthropic()  # key from env
SYSTEM = """You are Pantry Chat, a kitchen helper.
Answer only from the pantry list below.
If an item is missing, say so.
Replies show on a phone; keep under 30 words.
<pantry>eggs 12 USD 3.20, milk 2 USD 1.10,
rice 1 USD 4.50</pantry>"""
def ask(q):
    msg = client.messages.create(model=MODEL,
        max_tokens=300, system=SYSTEM,
        messages=[{"role": "user", "content": q}])
    text = msg.content[0].text
    return text if len(text.split()) <= 30 else None
