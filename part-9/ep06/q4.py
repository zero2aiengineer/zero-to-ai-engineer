"""Our own 4-bit quantise / dequantise in plain torch (blockwise, like the papers describe)."""
import torch
from torch.distributions import Normal

ABSMAX = torch.arange(-7, 8) / 7          # 15 evenly spaced levels in [-1, 1]

def nf4_style_levels(offset=0.9677):      # 16 levels at normal quantiles, exact zero
    icdf = Normal(0, 1).icdf
    pos = icdf(torch.linspace(offset, 0.5, 9)[:-1])
    neg = -icdf(torch.linspace(offset, 0.5, 8)[:-1])
    v = torch.cat([neg, torch.zeros(1), pos]).sort().values
    return v / v.abs().max()

def pack(codes):                           # two 4-bit codes per byte
    codes = codes.to(torch.uint8)
    return codes[:, 0::2] << 4 | codes[:, 1::2]

def quantise(w, levels):  # up to 16
    b = w.reshape(-1, 64)        # blocks of 64
    scale = b.abs().amax(1, keepdim=True)
    d = (b / scale)[..., None] - levels
    codes = d.abs().argmin(-1)  # 0..15
    return pack(codes), scale   # 2 per byte

def dequantise(packed, scale, levels):     # back to floats, as blocks of 64
    codes = torch.stack([packed >> 4, packed & 15], -1).reshape(packed.shape[0], -1)
    return levels[codes.long()] * scale

def size(packed, scale):                   # bytes stored
    return packed.nbytes + scale.nbytes

def err(W, D):                             # mean abs error / mean abs weight
    return round(((W - D.reshape(W.shape)).abs().mean() / W.abs().mean()).item(), 3)
