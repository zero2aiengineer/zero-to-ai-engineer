"""A tiny diffusion model (toy, not a real model), following Ho et al. 2020 (DDPM):
linear beta schedule 1e-4 .. 0.02, T = 1000, predict the noise (L_simple), Algorithm 2 sampling.
Class labels with classifier-free guidance as in Ho & Salimans 2022 (null label, p_uncond)."""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F

T = 1000
betas = torch.linspace(1e-4, 0.02, T)          # beta_1 .. beta_T
alphas = 1 - betas
abar = torch.cumprod(alphas, 0)                 # abar[t-1] is alpha-bar_t
NULL = 3                                        # the "no label" token


def noisy(x0, t, eps):
    """q(x_t | x_0): sqrt(abar_t) x0 + sqrt(1 - abar_t) eps, for t in 1..T."""
    a = abar[t - 1].view(-1, 1, 1, 1)
    return a.sqrt() * x0 + (1 - a).sqrt() * eps


def t_embed(t, dim=64):
    half = dim // 2
    f = torch.exp(-math.log(10000) * torch.arange(half) / half)
    a = t.float()[:, None] * f[None]
    return torch.cat([a.sin(), a.cos()], 1)


class Block(nn.Module):
    def __init__(s, cin, cout, e=128):
        super().__init__()
        s.n1, s.c1 = nn.GroupNorm(8, cin), nn.Conv2d(cin, cout, 3, padding=1)
        s.n2, s.c2 = nn.GroupNorm(8, cout), nn.Conv2d(cout, cout, 3, padding=1)
        s.e = nn.Linear(e, cout)
        s.skip = nn.Conv2d(cin, cout, 1) if cin != cout else nn.Identity()

    def forward(s, x, e):
        h = s.c1(F.silu(s.n1(x))) + s.e(e)[:, :, None, None]
        return s.c2(F.silu(s.n2(h))) + s.skip(x)


class Net(nn.Module):
    """Small U-Net-style network: noisy image + step t + label -> predicted noise."""
    def __init__(s, ch=32):
        super().__init__()
        s.temb = nn.Sequential(nn.Linear(64, 128), nn.SiLU(), nn.Linear(128, 128))
        s.lab = nn.Embedding(4, 128)
        s.inp = nn.Conv2d(1, ch, 3, padding=1)
        s.b1 = Block(ch, ch); s.d1 = nn.Conv2d(ch, 2 * ch, 4, 2, 1)          # 28 -> 14
        s.b2 = Block(2 * ch, 2 * ch); s.d2 = nn.Conv2d(2 * ch, 2 * ch, 4, 2, 1)  # 14 -> 7
        s.mid = Block(2 * ch, 2 * ch)
        s.u2 = nn.ConvTranspose2d(2 * ch, 2 * ch, 4, 2, 1); s.b3 = Block(4 * ch, 2 * ch)
        s.u1 = nn.ConvTranspose2d(2 * ch, ch, 4, 2, 1); s.b4 = Block(2 * ch, ch)
        s.out = nn.Conv2d(ch, 1, 3, padding=1)

    def forward(s, x, t, c):
        e = s.temb(t_embed(t)) + s.lab(c)
        h1 = s.b1(s.inp(x), e)
        h2 = s.b2(s.d1(h1), e)
        m = s.mid(s.d2(h2), e)
        h = s.b3(torch.cat([s.u2(m), h2], 1), e)
        h = s.b4(torch.cat([s.u1(h), h1], 1), e)
        return s.out(F.silu(h))


@torch.no_grad()
def sample(net, label, n=1, w=0.0, seed=0, keep=()):
    """DDPM Algorithm 2 with sigma_t^2 = beta_t; guided noise (1 + w) eps(x, c) - w eps(x, null)."""
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 1, 28, 28, generator=g)
    c = torch.full((n,), label); u = torch.full((n,), NULL)
    frames = {T: x.clone()} if T in keep else {}
    for t in range(T, 0, -1):
        tt = torch.full((n,), t)
        eps = net(x, tt, c)
        if w:
            eps = (1 + w) * eps - w * net(x, tt, u)
        z = torch.randn(x.shape, generator=g) if t > 1 else torch.zeros_like(x)
        x = (x - betas[t - 1] / (1 - abar[t - 1]).sqrt() * eps) / alphas[t - 1].sqrt() + betas[t - 1].sqrt() * z
        if t - 1 in keep:
            frames[t - 1] = x.clone()
    return x, frames
