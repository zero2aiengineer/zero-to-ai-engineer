import os
import anthropic

MODEL = os.environ["MODEL"]
PANTRY = ("eggs 12 USD 3.20, milk 2 USD 1.10, "
          "rice 1 USD 4.50")
prompt = f"Pantry: {PANTRY}\nHow many eggs?"

client = anthropic.Anthropic()  # reads the key
msg = client.messages.create(
    model=MODEL, max_tokens=300,
    messages=[{"role": "user", "content": prompt}])
print(msg.content[0].text)
print(msg.stop_reason, msg.usage.output_tokens)
