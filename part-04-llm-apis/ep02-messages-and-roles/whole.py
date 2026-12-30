import os, anthropic
MODEL = os.environ["MODEL"]
client = anthropic.Anthropic()
PANTRY = ("Pantry: eggs 12 USD 3.20, "
          "milk 2 USD 1.10, rice 1 USD 4.50.")
def ask(chat, text):
    chat.append({"role": "user", "content": text})
    reply = client.messages.create(
        model=MODEL, max_tokens=200, messages=chat)
    chat.append({"role": "assistant",
                 "content": reply.content})
    return reply.content[0].text
chat = []
print(ask(chat, PANTRY + " How many eggs?"))
print(ask(chat, "How much do they cost?"))
