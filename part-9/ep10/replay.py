"""Replay the >>> lines shown on screen, through code.InteractiveConsole."""
import code, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
LINES = '''from models10 import keywords
from data import LABELS
LABELS[keywords("Is Small Habits in stock?")]
LABELS[keywords("Forgot my login details")]
LABELS[keywords("Please stop the marketing newsletters")]
round(1 / 47, 3)
import json, numpy as np
P = json.load(open("preds.json"))
pred, y_test = np.array(P["lora"]["te"]), np.array(P["y_te"])
right = (pred == y_test).astype(float)
rng = np.random.default_rng(9)
idx = rng.integers(0, 47, size=(10_000, 47))
np.percentile(right[idx].mean(1), [2.5, 97.5])
'''.splitlines()
c = code.InteractiveConsole()
for l in LINES:
    print(">>> " + l); c.push(l)
