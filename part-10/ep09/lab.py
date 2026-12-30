"""Helpers for See and Hear #9 (video understanding). Real maths; no model."""
import math
import numpy as np
from PIL import Image, ImageSequence


def load_clip(path="clip.gif"):
    """Every frame as a grey numpy array, plus frames per second."""
    im = Image.open(path)
    fps = 1000 / im.info["duration"]
    frames = [np.asarray(f.convert("L"), dtype=np.int16)
              for f in ImageSequence.Iterator(im)]
    return frames, fps


def every(n_frames, fps, step_s=1.0):
    """Fixed-rate sampling: one frame every step_s seconds."""
    return list(range(0, n_frames, int(fps * step_s)))


def diff(a, b):
    """Mean absolute pixel difference, 0 (same) to 255."""
    return round(float(np.abs(a - b).mean()), 2)


def changes(frames, thresh):
    """Scene-change detection: keep a frame when it differs enough
    from the last frame we kept."""
    keep = [0]
    for i in range(1, len(frames)):
        if diff(frames[i], frames[keep[-1]]) > thresh:
            keep.append(i)
    return keep


def tokens(w, h):
    """Claude's documented visual-token count (vision docs, at the time of writing)."""
    return math.ceil(w / 28) * math.ceil(h / 28)


def usd(n_tokens, per_million):
    return n_tokens / 1_000_000 * per_million


def stamp(i, fps):
    """Frame index to MM:SS.s"""
    t = i / fps
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def load_wav(path="track.wav"):
    import wave
    with wave.open(path) as w:
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)


def loud(x, sr, thresh=1000, win_s=0.1):
    """Start times (s) of 0.1 s windows whose RMS loudness is over thresh."""
    n = int(sr * win_s)
    w = x[: len(x) // n * n].astype(float).reshape(-1, n)
    rms = np.sqrt((w ** 2).mean(axis=1))
    return [round(float(i) * win_s, 1) for i in np.flatnonzero(rms > thresh)]


def png_b64(i):
    import base64
    return base64.b64encode(open(f"frames/f{i:03d}.png", "rb").read()).decode()


def blocks(keep, fps):
    """One timestamp text block, then that frame as an image block."""
    out = []
    for i in keep:
        out.append({"type": "text", "text": f"[{stamp(i, fps)}]"})
        out.append({"type": "image", "source": {"type": "base64",
                    "media_type": "image/png", "data": png_b64(i)}})
    return out


def last():
    import json
    return json.load(open("last.json"))
