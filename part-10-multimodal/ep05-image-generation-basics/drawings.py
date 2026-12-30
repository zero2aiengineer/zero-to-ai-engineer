"""Save a few of the toy training drawings (made by code) as one PNG: three books, three Bs, three stars."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, ".")
from shapes import dataset
X, y = dataset(1000, seed=0)
pick = [X[i] for c in range(3) for i in (c * 1000, c * 1000 + 1, c * 1000 + 2)]
s, gap = 4, 8
out = Image.new("L", (9 * 28 * s + 8 * gap, 28 * s), 20)
for k, a in enumerate(pick):
    out.paste(Image.fromarray(a).resize((28 * s, 28 * s), Image.NEAREST), (k * (28 * s + gap), 0))
out.save("drawings.png", optimize=True)
print(X.shape, X.dtype, len(set(y.tolist())), "classes")
