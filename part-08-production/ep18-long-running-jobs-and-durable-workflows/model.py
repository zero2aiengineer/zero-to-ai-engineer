"""One model call: summarise one help page (replies come from the local stub)."""
import os
import anthropic

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic(max_retries=0)  # key and base URL from env


def summarise(page):
    msg = client.messages.create(
        model=MODEL, max_tokens=100,
        messages=[{"role": "user", "content":
                   f"Summarise in one line.\nTitle: {page['title']}\n{page['text']}"}])
    return msg.content[0].text
