"""Draw the waveform and log-mel spectrograms of the voice message (real data)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I drops it
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from lab import load, logmel

BG, FG, AMB = "#1b2030", "#c9d1e3", "#ffb547"
plt.rcParams.update({"font.size": 13, "text.color": FG, "axes.labelcolor": FG,
                     "xtick.color": FG, "ytick.color": FG, "axes.edgecolor": "#4a5370"})


def fig(w=11, h=3.2):
    f, ax = plt.subplots(figsize=(w, h), dpi=100, facecolor=BG)
    ax.set_facecolor(BG)
    return f, ax


sr, x = load("voice.wav")
t = np.arange(len(x)) / sr
f, ax = fig()
ax.plot(t, x, color=AMB, lw=0.5)
ax.set_xlim(0, t[-1]); ax.set_ylim(-32768, 32767)
ax.set_xlabel("time (s)"); ax.set_ylabel("sample value")
f.tight_layout(); f.savefig("waveform.png", facecolor=BG); plt.close(f)

for name, path in [("spectrogram.png", "voice.wav"), ("spectrogram_noisy.png", "voice_noisy.wav")]:
    sr, y = load(path)
    S = logmel(y, sr)
    f, ax = fig(11, 3.6)
    ax.imshow(S, origin="lower", aspect="auto", cmap="magma",
              extent=[0, len(y) / sr, 0, 80], vmin=S.max() - 8, vmax=S.max())
    ax.set_xlabel("time (s)"); ax.set_ylabel("mel band")
    f.tight_layout(); f.savefig(name, facecolor=BG); plt.close(f)

import os
for n in ["waveform.png", "spectrogram.png", "spectrogram_noisy.png"]:
    print(n, os.path.getsize(n), "bytes")
