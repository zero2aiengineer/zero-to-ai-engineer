import base64
from pantry import client, MODEL, Q

# --- the recap shown on screen (whole scene) ---
def source(mime, path):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return {"type": "base64", "media_type": mime,
            "data": data}
def ask(block, question):
    text = {"type": "text", "text": question}
    msg = {"role": "user", "content": [block, text]}
    r = client.messages.create(model=MODEL,
        max_tokens=300, messages=[msg])
    return r.content[0].text
photo = source("image/png", "receipt.png")
print(ask({"type": "image", "source": photo}, Q))
pdf = source("application/pdf", "pantry.pdf")
print(ask({"type": "document", "source": pdf}, Q))
