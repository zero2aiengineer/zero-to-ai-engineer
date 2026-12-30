import os, anthropic

MODEL = os.environ["MODEL"]
client = anthropic.Anthropic()
GUIDE = open("guide.txt").read()  # stable text
block = {"type": "text", "text": GUIDE,
         "cache_control": {"type": "ephemeral"}}

def ask(q):
    return client.messages.create(
        model=MODEL, max_tokens=300,
        system=[block],            # cached prefix
        messages=[{"role": "user",
                   "content": q}])  # new part

for q in ["How many eggs?", "Any rice?"]:
    u = ask(q).usage
    print(u.cache_creation_input_tokens,
          u.cache_read_input_tokens, u.input_tokens)
