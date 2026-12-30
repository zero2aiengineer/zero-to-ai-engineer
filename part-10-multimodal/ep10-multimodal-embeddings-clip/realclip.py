"""The real CLIP (openai/clip-vit-base-patch32), read from the local Hugging Face cache, on the same Pillow
drawings as the toy. Downloads nothing (HF_HUB_OFFLINE=1). Used on screen as `import realclip as clip`."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["HF_HUB_OFFLINE"] = "1"
import torch, torch.nn.functional as F
from collections import Counter
from transformers import CLIPModel, CLIPProcessor
from draw import make

torch.set_num_threads(1)  # one CPU thread: same numbers every run
NAME = "openai/clip-vit-base-patch32"
model = CLIPModel.from_pretrained(NAME).eval()
proc = CLIPProcessor.from_pretrained(NAME)  # resizes each 96 x 96 drawing to 224 x 224

# the same held-out drawings the toy is tested on (seed 11), never trained on by either model
test = make(160, 20, seed=11)
images = [im for im, _, _ in test]
captions = [cap for _, cap, _ in test]
attrs = [a for _, _, a in test]
BOOK, ALL = ("book",), ("book", "receipt", "slip")


def _vec(out):  # some Transformers versions return an output object, others a tensor
    return out if torch.is_tensor(out) else out.pooler_output


@torch.no_grad()
def embed_images(ims):
    x = proc(images=ims, return_tensors="pt")
    return F.normalize(_vec(model.get_image_features(**x)), dim=-1)


@torch.no_grad()
def embed_texts(texts):
    x = proc(text=texts, return_tensors="pt", padding=True)
    return F.normalize(_vec(model.get_text_features(**x)), dim=-1)


def similarity(pick):
    """Cosine table: rows are held-out drawings, columns their own captions, same order."""
    return embed_images([images[i] for i in pick]) @ embed_texts([captions[i] for i in pick]).T


def classes(prompts):
    """One unit vector per label; a list of prompts is averaged (prompt ensembling)."""
    out = []
    for p in prompts.values():
        e = embed_texts([p] if isinstance(p, str) else p).mean(0)
        out.append(F.normalize(e, dim=0))
    return torch.stack(out)


def _pick(prompts, data, kinds):
    rows = [(im, a) for im, _, a in data if a["kind"] in kinds]
    I = embed_images([im for im, _ in rows])
    labels = list(prompts)
    return [labels[p] for p in (I @ classes(prompts).T).argmax(1).tolist()], [a for _, a in rows]


def zero_shot(prompts, key, data=None, kinds=BOOK):
    """Give each drawing the label whose prompt is closest; return (accuracy, number of drawings)."""
    got, rows = _pick(prompts, data or test, kinds)
    return round(sum(g == a[key] for g, a in zip(got, rows)) / len(rows), 2), len(rows)


def picks(prompts, data=None, kinds=BOOK):
    got, _ = _pick(prompts, data or test, kinds)
    return dict(sorted(Counter(got).items()))


def confusion(prompts, key, data=None, kinds=ALL):
    got, rows = _pick(prompts, data or test, kinds)
    return dict(sorted(Counter((a[key], g) for g, a in zip(got, rows)).items()))


def search(query, k=3):
    """Rank every held-out drawing by cosine similarity to the query text."""
    s = embed_images(images) @ embed_texts([query])[0]
    top = s.argsort(descending=True)[:k].tolist()
    return [(i, round(s[i].item(), 2)) for i in top]


# the toy's prompts, plus book / receipt / order slip
COL = {"red": "a red book", "blue": "a blue book", "green": "a green book", "yellow": "a yellow book"}
TORN = {True: "a book with a torn corner",
        False: "a book in good condition"}
KIND = {"book": "a book",
        "receipt": "a receipt",
        "slip": "an order slip"}
CNT = {1: ["a book, one circle", "a book, one triangle"],
       2: ["a book, two circles", "a book, two triangles"],
       3: ["a book, three circles", "a book, three triangles"],
       4: ["a book, four circles", "a book, four triangles"]}
CNT3 = {n: CNT[n] for n in (1, 2, 3)}
TIT = {"BIRDS": "a book, titled BIRDS", "BOATS": "a book, titled BOATS"}
big = make(160, 20, seed=11, title_px=14)  # same drawings, 14-pixel titles
# a harder reading test: six similar titles (new drawings, seed 15)
SIX_T = ["BIRDS", "BOATS", "BEARS", "BIKES", "BELLS", "BOOKS"]
SIX = {t: "a book, titled " + t for t in SIX_T}
six = make(160, 0, seed=15, titles=SIX_T)  # 7-pixel titles
six14 = make(160, 0, seed=15, titles=SIX_T, title_px=14)
