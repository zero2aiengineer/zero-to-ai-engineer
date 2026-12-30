"""The whole pipeline in one script (See and Hear #6). Needs STT_MODEL; runs offline."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops it
import json, re
import jiwer
from lab import load, frames, logmel, norm
from stt import transcribe

sr, x = load("voice.wav")         # 16000 Hz, int16
F = frames(x, sr)                 # 25 ms, 10 ms hop
S = logmel(x, sr)                 # 80 mel bands
print(sr, len(x), F.shape, S.shape)
text = transcribe("voice.wav")    # whisper-tiny
ref = norm("Hi, where is order BK-1003?")
print(text, jiwer.wer(ref, norm(text)))
rows = json.load(open("orders.json"))
orders = {o["id"]: o for o in rows}
m = re.search(r"BK-?\d{4}\b", text)
if not m or m[0] not in orders:
    print("order id unclear: ask to confirm")
