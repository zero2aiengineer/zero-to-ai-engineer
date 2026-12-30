"""Teacher scores for one test question, and softmax over the 20 pages at temperature T = 1 and T = 2."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from distil import *
q = "How much is postage in the UK?"
teacher = AutoModelForSequenceClassification.from_pretrained(TEACHER).eval()
s = score(teacher, [q])[0]
top = s.argsort(descending=True)[:3].tolist()
print("question:", q)
for i in top: print(f"{PID[i]:<16} {s[i]:6.2f}")
print("lowest", PID[int(s.argmin())], round(float(s.min()), 2), "mean", round(float(s.mean()), 2))
for T in (1, 2, 4):
    p = torch.softmax(s / T, 0)
    print(f"T={T}  " + "  ".join(f"{PID[i].replace('delivery-', '')} {p[i]:.3f}" for i in top) + f"  rest {1 - p[top].sum():.3f}")
