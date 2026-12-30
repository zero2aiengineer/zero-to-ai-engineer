"""Helpers for the episode: load the toy, pick a training image, compare images. Toy, not a real model."""
import numpy as np
import torch
from shapes import dataset, NAMES
from toy import Net

_X, _y = dataset(1000, seed=0)
_x = torch.tensor(_X, dtype=torch.float32)[:, None] / 127.5 - 1
_means = torch.stack([_x[_y == c].mean(0).flatten() for c in range(3)])   # one average image per class


def book():
    """The first training book, scaled to [-1, 1], shape (1, 1, 28, 28)."""
    return _x[:1].clone()


def load():
    net = Net(); net.load_state_dict(torch.load("toy.pt")); net.eval()
    return net


def similarity(a, b):
    """Correlation of two images: 1 = same pattern, 0 = unrelated."""
    a, b = a.flatten() - a.mean(), b.flatten() - b.mean()
    return round((a @ b / (a.norm() * b.norm())).item(), 3)


def nearest(img):
    """Which class average is this image most like? (a crude check, not a classifier)"""
    v = img.flatten() - img.mean()
    m = _means - _means.mean(1, keepdim=True)
    return NAMES[int((m @ v / m.norm(dim=1)).argmax())]


def match(xs, cls):
    return round(sum(nearest(x) == NAMES[cls] for x in xs) / len(xs), 2)


def spread(xs):
    """Mean distance between pairs of samples: lower = more alike (less variety)."""
    f = xs.flatten(1)
    d = torch.cdist(f, f)
    n = len(f)
    return round((d.sum() / (n * (n - 1))).item(), 2)


def png(tiles, path, scale=6, gap=12):
    """Save a row of 28 x 28 tensors in [-1, 1] as one enlarged grey PNG."""
    from PIL import Image
    ims = [((t.squeeze().clamp(-1, 1) + 1) * 127.5).round().byte().numpy() for t in tiles]
    h = 28 * scale
    out = Image.new("L", (len(ims) * h + (len(ims) - 1) * gap, h), 20)
    for i, a in enumerate(ims):
        out.paste(Image.fromarray(a).resize((h, h), Image.NEAREST), (i * (h + gap), 0))
    out.save(path, optimize=True)


def batch_loss(net, n=512, seed=0):
    """Average || eps - eps_theta ||^2 on a fixed batch of noised training images."""
    from toy import noisy, T
    g = torch.Generator().manual_seed(seed)
    i = torch.randint(0, len(_x), (n,), generator=g)
    t = torch.randint(1, T + 1, (n,), generator=g)
    eps = torch.randn(n, 1, 28, 28, generator=g)
    with torch.no_grad():
        guess = net(noisy(_x[i], t, eps), t, torch.tensor(_y[i]))
    return round(((guess - eps) ** 2).mean().item(), 3)
