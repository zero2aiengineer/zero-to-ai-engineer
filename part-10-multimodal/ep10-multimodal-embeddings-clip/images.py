"""Draw the film's pictures from the real arrays: training sheet, similarity matrices, loss curve, search hits, failures."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from draw import make
from lab import *
BG = (20, 24, 36); FG = (238, 241, 247); AMBER = (255, 181, 71)
mono = lambda px: ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", px)
up = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)

train = make(240, 30, seed=10)
sheet = Image.new("RGB", (6 * 192 + 5 * 16, 192), BG)
for j, i in enumerate([7, 3, 5, 6, 10, 2]):
    sheet.paste(up(train[i][0], 2), (j * 208, 0))
sheet.save("sheet.png")
print("sheet", [train[i][1] for i in [7, 3, 5, 6, 10, 2]])

pick = [7, 5, 12, 1, 0]
def matrix(m, name):
    I = embed_images(m, [images[i] for i in pick]); T = embed_texts(m, [captions[i] for i in pick])
    S = (I @ T.T).numpy()
    c, th = 110, 120  # cell size, thumbnail column width
    im = Image.new("RGB", (th + 5 * c, 60 + 5 * c), BG); d = ImageDraw.Draw(im)
    for j in range(5):
        d.text((th + j * c + c // 2, 30), f"T{j+1}", font=mono(30), fill=FG, anchor="mm")
    for r in range(5):
        im.paste(images[pick[r]].resize((c - 10, c - 10), Image.NEAREST), (5, 60 + r * c + 5))
        for j in range(5):
            v = float(S[r, j]); k = max(0.0, min(1.0, (v + 0.2) / 1.2))
            col = tuple(int(BG[q] + (AMBER[q] - BG[q]) * k) for q in range(3))
            x, y = th + j * c, 60 + r * c
            d.rectangle([x + 3, y + 3, x + c - 3, y + c - 3], fill=col)
            d.text((x + c // 2, y + c // 2), f"{v:.2f}", font=mono(28), fill=FG if k < 0.6 else BG, anchor="mm")
    im.save(name); print(name, S.round(2).tolist())
matrix(load(None), "sim_before.png"); matrix(load("toyclip.pt"), "sim_after.png")
print("pairs", [captions[i] for i in pick])

log = json.load(open("train_log.json"))
fig, ax = plt.subplots(figsize=(11, 3.6), dpi=100)
fig.patch.set_facecolor("#141824"); ax.set_facecolor("#141824")
ax.plot(range(1, len(log["loss"]) + 1), log["loss"], color="#ffb547", lw=3)
ax.axhline(np.log(32), color="#ff8fb1", lw=1.5, ls="--")
ax.set_xlabel("epoch", color="#eef1f7", fontsize=14); ax.set_ylabel("loss", color="#eef1f7", fontsize=14)
ax.tick_params(colors="#eef1f7", labelsize=12)
for s in ax.spines.values(): s.set_color("#4b5672")
fig.tight_layout(); fig.savefig("loss.png", facecolor=fig.get_facecolor()); plt.close(fig)

m = load("toyclip.pt")
hits = search(m, "a red book with a torn corner")
row = Image.new("RGB", (3 * 240 + 2 * 24, 240), BG)
for j, (i, s) in enumerate(hits):
    row.paste(images[i].resize((240, 240), Image.NEAREST), (j * 264, 0))
row.save("search.png"); print("search", hits)

four = make(60, 0, seed=13, counts=(4,))
f = Image.new("RGB", (3 * 192 + 2 * 16, 192), BG)
for j in range(3):
    f.paste(up(four[j][0], 2), (j * 208, 0))
f.save("four.png")
# the title as the model sees it, and 6x enlarged
crop = images[pick[1]].crop((0, 0, 96, 30))
t = Image.new("RGB", (96 * 6 * 2 + 40, 30 * 6), BG)
t.paste(up(crop, 6), (0, 0)); t.paste(up(big[pick[1]][0].crop((0, 0, 96, 30)), 6), (96 * 6 + 40, 0))
t.save("titles.png")
for n in ["sheet", "sim_before", "sim_after", "loss", "search", "four", "titles"]:
    p = n + ".png"; print(p, Image.open(p).size, os.path.getsize(p))

# real CLIP (openai/clip-vit-base-patch32, local cache): its top 3 for the same query
import realclip as clip
hits = clip.search("a red book with a torn corner")
row = Image.new("RGB", (3 * 240 + 2 * 24, 240), BG)
for j, (i, s) in enumerate(hits):
    row.paste(images[i].resize((240, 240), Image.NEAREST), (j * 264, 0))
row.save("search_real.png"); print("search_real", hits, os.path.getsize("search_real.png"))
