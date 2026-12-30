"""Helpers used on screen: load the trained toy CLIP (toy, not a real model), embed held-out drawings,
zero-shot classify them and search them with text."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch, torch.nn.functional as F
from draw import make
from toyclip import ToyCLIP, to_tensor, minilm

# held-out drawings (new random seed), never trained on
test = make(160, 20, seed=11)
images = [im for im, _, _ in test]
captions = [cap for _, cap, _ in test]
attrs = [a for _, _, a in test]


def load(path="toyclip.pt"):
    torch.manual_seed(0)  # same random start every time
    m = ToyCLIP()
    if path:
        m.load_state_dict(torch.load(path))
    return m.eval()


@torch.no_grad()
def embed_images(model, ims):
    return model.embed_images(to_tensor(ims))


@torch.no_grad()
def embed_texts(model, texts):
    return model.embed_texts(minilm(texts))


def classes(model, prompts):
    """One unit vector per class; a list of prompts is averaged (prompt ensembling)."""
    out = []
    for p in prompts.values():
        e = embed_texts(model, [p] if isinstance(p, str) else p).mean(0)
        out.append(F.normalize(e, dim=0))
    return torch.stack(out)


def zero_shot(model, prompts, key, data=None):
    """Give each book the label whose prompt is closest; return (accuracy, number of books)."""
    data = data or test
    books = [(im, a) for im, _, a in data if a["kind"] == "book"]
    I = embed_images(model, [im for im, _ in books])
    pick = (I @ classes(model, prompts).T).argmax(1).tolist()
    labels = list(prompts)
    right = sum(labels[p] == a[key] for p, (_, a) in zip(pick, books))
    return round(right / len(books), 2), len(books)


def picks(model, prompts, data):
    books = [im for im, _, a in data if a["kind"] == "book"]
    pick = (embed_images(model, books) @ classes(model, prompts).T).argmax(1).tolist()
    labels = list(prompts)
    from collections import Counter
    return dict(sorted(Counter(labels[p] for p in pick).items()))


def search(model, query, k=3):
    """Rank every held-out drawing by cosine similarity to the query text."""
    s = embed_images(model, images) @ embed_texts(model, [query])[0]
    top = s.argsort(descending=True)[:k].tolist()
    return [(i, round(s[i].item(), 2)) for i in top]


# zero-shot prompts: one text per label (a list is averaged)
COL = {"red": "a red book",
       "blue": "a blue book",
       "green": "a green book",
       "yellow": "a yellow book"}
TORN = {True: "a book with a torn corner",
        False: "a book in good condition"}
CNT = {1: ["a book, one circle", "a book, one triangle"],
       2: ["a book, two circles", "a book, two triangles"],
       3: ["a book, three circles", "a book, three triangles"],
       4: ["a book, four circles", "a book, four triangles"]}
CNT3 = {n: CNT[n] for n in (1, 2, 3)}
TIT = {"BIRDS": "a book, titled BIRDS", "BOATS": "a book, titled BOATS"}
big = make(160, 20, seed=11, title_px=14)  # same drawings, 14-pixel titles
