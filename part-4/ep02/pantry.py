import os
import anthropic

MODEL = os.environ["MODEL"]
client = anthropic.Anthropic()  # key from env

PANTRY = ("Pantry: eggs 12 USD 3.20, "
          "milk 2 USD 1.10, rice 1 USD 4.50.")


def send(chat):
    return client.messages.create(
        model=MODEL, max_tokens=200, messages=chat)


def ask_once(text):
    reply = send([{"role": "user", "content": text}])
    return reply.content[0].text


def ask(chat, text):
    chat.append({"role": "user", "content": text})
    reply = client.messages.create(
        model=MODEL, max_tokens=200, messages=chat)
    chat.append({"role": "assistant",
                 "content": reply.content})
    return reply.content[0].text
