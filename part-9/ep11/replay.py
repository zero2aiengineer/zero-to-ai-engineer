"""Replay the >>> lines shown on screen, through code.InteractiveConsole."""
import code, sys, os, io, pathlib, warnings
os.environ["HF_HUB_OFFLINE"] = "1"; warnings.filterwarnings("ignore")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
SETUP = '''import torch, io
from transformers import AutoModelForSequenceClassification
def load_router(): return AutoModelForSequenceClassification.from_pretrained("router_fp32").eval()
def size_mb(m):
    b = io.BytesIO(); torch.save(m.state_dict(), b); return round(b.tell() / 1e6, 1)
'''
LINES = '''x = torch.tensor([0.02, -0.05, 0.11, 0.03, 8.0])
s = x.abs().max() / 127   # absmax, int8
(x / s).round()
y = x[:4]          # drop the 8.0
(y / (y.abs().max() / 127)).round()
from torchao.quantization import quantize_, Int8WeightOnlyConfig
model = load_router()   # fp32, episode 5
size_mb(model)
quantize_(model, Int8WeightOnlyConfig())
size_mb(model)
type(model.classifier.weight).__name__
'''.splitlines()
c = code.InteractiveConsole()
exec(SETUP, c.locals)
for l in LINES:
    print(">>> " + l); c.push(l)
