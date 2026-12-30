"""Plot the toy's real training loss (loss.json) as a dark PNG for the film."""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
L = np.array(json.load(open("loss.json"))["loss"])
avg = np.convolve(L, np.ones(50) / 50, mode="valid")
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=100)
fig.patch.set_facecolor("#0b0e16"); ax.set_facecolor("#0b0e16")
ax.plot(np.arange(1, len(L) + 1), L, color="#5ad1a8", alpha=0.25, lw=0.6)
ax.plot(np.arange(50, len(L) + 1), avg, color="#ffb547", lw=2.2)
ax.set_yscale("log"); ax.set_xlim(0, len(L))
ax.set_xlabel("training step", color="#eef1f7", fontsize=13)
ax.set_ylabel("loss (log scale)", color="#eef1f7", fontsize=13)
ax.tick_params(colors="#eef1f7", labelsize=11)
for s in ax.spines.values(): s.set_color("#4b5672")
fig.tight_layout(); fig.savefig("loss.png", facecolor=fig.get_facecolor())
print(round(L[0], 3), round(L[-500:].mean(), 3))
