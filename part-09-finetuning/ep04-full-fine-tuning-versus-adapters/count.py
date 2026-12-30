"""Count an adapter's parameters by formula and by torch."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import Adapter
d, m = 384, 16
one = sum(p.numel() for p in Adapter(d, m).parameters())
print("one adapter:", 2 * m * d + d + m, "by formula,", one, "by torch")
print("12 adapters:", 12 * one)
print("+ layer norms:", 6 * 2 * 2 * d, "+ head:", d * 6 + 6)
print("total:", 12 * one + 6 * 2 * 2 * d + d * 6 + 6)
