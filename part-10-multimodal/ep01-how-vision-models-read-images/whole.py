"""The whole episode in one script (needs the stub running; see run.sh).
The film's recap card shows the lines marked # shown."""
import base64, os, sys, anthropic
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from lab import find
rng = np.random.default_rng(0)
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]
raw = open("receipt.png", "rb").read()

img = np.array(Image.open("receipt.png"))
lost = find(112, 168, "Order")  # ''
print(repr(lost))
P = 16
N = (672 // P) * (448 // P)  # 1176 patches
grid = img.reshape(42, P, 28, P, 3)
X = grid.swapaxes(1, 2).reshape(N, 768)
Wt = rng.normal(0, 0.02, (768, 8))  # toy
pos = rng.normal(0, 0.02, (N, 8))   # toy
Z = (X / 255) @ Wt + pos       # (1176, 8)
data = base64.b64encode(raw).decode()
src = {"type": "base64", "media_type": "image/png", "data": data}
block = {"type": "image", "source": src}
ask = {"type": "text", "text": "What is the total?"}
msg = client.messages.create(
    model=MODEL, max_tokens=300,
    messages=[{"role": "user",
               "content": [block, ask]}])
print(img.shape, N, X.shape, Z.shape)
print(msg.content[0].text)  # example reply
