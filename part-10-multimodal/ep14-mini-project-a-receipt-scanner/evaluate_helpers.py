import math
from PIL import Image


def image_tokens(path):   # documented formula: ceil(w/28) * ceil(h/28)
    w, h = Image.open(path).size
    return math.ceil(w / 28) * math.ceil(h / 28)
