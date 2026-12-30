"""Helpers for See and Hear #6 (speech to text). Real numpy maths; the model is in stt.py."""
import wave
import numpy as np


def load(path):
    """Read a 16-bit mono WAV: (sample rate, int16 samples)."""
    with wave.open(path) as w:
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)


def save(path, sr, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(x.astype(np.int16).tobytes())


def hz_to_mel(f):
    return 2595 * np.log10(1 + f / 700)


def mel_to_hz(m):
    return 700 * (10 ** (m / 2595) - 1)


def mel_filters(sr=16000, n_fft=400, n_mels=80):
    """Triangle filters, evenly spaced on the mel scale from 0 Hz to sr/2."""
    freqs = np.fft.rfftfreq(n_fft, 1 / sr)                 # 201 bins
    pts = mel_to_hz(np.linspace(0, hz_to_mel(sr / 2), n_mels + 2))
    fb = np.zeros((n_mels, len(freqs)))
    for i in range(n_mels):
        lo, mid, hi = pts[i], pts[i + 1], pts[i + 2]
        up = (freqs - lo) / (mid - lo)
        down = (hi - freqs) / (hi - mid)
        fb[i] = np.maximum(0, np.minimum(up, down))
    return fb


def frames(x, sr, win_ms=25, hop_ms=10):
    win, hop = int(sr * win_ms / 1000), int(sr * hop_ms / 1000)
    return np.lib.stride_tricks.sliding_window_view(x, win)[::hop]


def logmel(x, sr=16000, n_mels=80):
    """Log-mel spectrogram: 25 ms Hann windows, 10 ms hop, 80 mel bands, log10."""
    F = frames(x / 32768.0, sr)                           # (n, 400)
    power = np.abs(np.fft.rfft(F * np.hanning(F.shape[1]), axis=1)) ** 2
    mel = power @ mel_filters(sr, F.shape[1], n_mels).T   # (n, 80)
    return np.log10(np.maximum(mel, 1e-10)).T             # (80, n)


def add_noise(x, snr_db, seed=0):
    """White noise at a chosen signal-to-noise ratio (dB)."""
    rng = np.random.default_rng(seed)
    s = x.astype(float)
    p_sig = np.mean(s ** 2)
    noise = rng.normal(0, np.sqrt(p_sig / 10 ** (snr_db / 10)), len(s))
    return np.clip(s + noise, -32768, 32767).astype(np.int16)


def norm(s):
    """Lower case, drop punctuation except the hyphen in order ids."""
    return " ".join("".join(c for c in s.lower() if c.isalnum() or c in " -").split())

