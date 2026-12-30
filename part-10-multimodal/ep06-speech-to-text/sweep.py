"""Real whisper-tiny transcripts as added white noise grows (3 noise seeds per level), plus a
comparison of our NumPy log-mel with Whisper's own feature extractor. Prints only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops it
import re, json
import numpy as np, jiwer
from lab import load, save, add_noise, logmel, norm
from stt import PROC, transcribe

sr, x = load("voice.wav")
ref = norm("Hi, where is order BK-1003?")
orders = {o["id"] for o in json.load(open("orders.json"))}
for snr in [20, 10, 5, 0, -5, -10]:
    for seed in [0, 1, 2]:
        save("sweep.wav", sr, add_noise(x, snr, seed))
        t = transcribe("sweep.wav")
        m = re.search(r"BK-?\d{4}\b", t)
        print(f"{snr:>4} dB seed {seed}  WER {jiwer.wer(ref, norm(t)):.2f}  "
              f"id {m[0] if m else None!s:8} in orders {bool(m) and m[0] in orders}  {t!r}")
os.remove("sweep.wav")
f = PROC.feature_extractor(x / 32768, sampling_rate=sr).input_features[0]
S = logmel(x, sr)
print("whisper features", f.shape, "ours", S.shape)
print("pad value after the speech:", round(float(f[:, 320:].min()), 3), round(float(f[:, 320:].max()), 3))
print("correlation, first 315 frames:", round(float(np.corrcoef(S.ravel(), f[:, :315].ravel())[0, 1]), 3))
print("Whisper's own text normaliser:", repr(PROC.tokenizer.normalize(transcribe("voice.wav"))),
      "vs", repr(PROC.tokenizer.normalize("Hi, where is order BK-1003?")))
print("parameters:", sum(p.numel() for p in transcribe.__globals__["MODEL"].parameters()))
