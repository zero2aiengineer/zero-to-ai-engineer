import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common16 import *
tok, t, d = load()
a, b = sum(p.numel() for p in t.parameters()), sum(p.numel() for p in d.parameters())
print("target", a, "draft", b, "ratio", round(a / b, 2))
