"""Clean the noisy slip before tesseract: a median filter (See and Hear #4)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter
from cer import cer

truth = "\n".join(json.load(open("truth.json"))["slip06.png"]["text"])
im = Image.open("slip06.png")
for size in [3, 5]:
    im.filter(ImageFilter.MedianFilter(size)).save(f"slip06_median{size}.png")
    out = subprocess.run(["tesseract", f"slip06_median{size}.png", "stdout", "--psm", "6"],
                         capture_output=True, text=True).stdout
    print(f"median {size}: CER {cer(truth, out):.3f}")
