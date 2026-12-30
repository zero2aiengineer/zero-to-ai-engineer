"""Small helpers for the episode: OCR at a size (tesseract), and what the stub received."""
import json, subprocess
from PIL import Image


def find(w, h, word):
    """Shrink the receipt to w x h, run tesseract (classic OCR) on it, return the line with `word`."""
    Image.open("receipt.png").resize((w, h)).save(f"r_{w}x{h}.png")
    text = subprocess.run(["tesseract", f"r_{w}x{h}.png", "-", "--psm", "6"],
                          capture_output=True, text=True).stdout
    return next((l for l in text.splitlines() if word in l), "")


def last():
    return json.load(open("last.json"))
