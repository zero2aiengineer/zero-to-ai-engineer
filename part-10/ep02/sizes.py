"""Real sizes: file bytes, base64 bytes, visual tokens, and the resize.

count_image_tokens and resized_size are the reference implementation from
platform.claude.com (Coordinates and bounding boxes page), copied as is.
"""
import base64, io, math, os
from PIL import Image

LIMIT = 10 * 1024 * 1024   # docs: 10 MB per image, base64-encoded (Claude API)


def count_image_tokens(width: int, height: int) -> int:
    return math.ceil(width / 28) * math.ceil(height / 28)


def resized_size(width, height, max_edge=1568, max_tokens=1568):
    def fits(w, h):
        return (math.ceil(w / 28) * 28 <= max_edge
                and math.ceil(h / 28) * 28 <= max_edge
                and count_image_tokens(w, h) <= max_tokens)
    if fits(width, height):
        return (width, height)
    if height > width:
        rh, rw = resized_size(height, width, max_edge, max_tokens)
        return (rw, rh)
    ar = width / height
    lo, hi = 1, width
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if fits(mid, max(round(mid / ar), 1)):
            lo = mid
        else:
            hi = mid
    return (lo, max(round(lo / ar), 1))


def b64_len(path_or_bytes):
    raw = open(path_or_bytes, "rb").read() if isinstance(path_or_bytes, str) else path_or_bytes
    return len(raw), len(base64.b64encode(raw))


if __name__ == "__main__":
    print("check docs example:", resized_size(1075, 1520))
    for f in ["photo.png", "photo.jpg"]:
        raw, b64 = b64_len(f)
        print(f"{f}: {raw:,} bytes, base64 {b64:,} bytes, "
              f"{b64 / 1e6:.2f} MB, under 10 MB: {b64 <= LIMIT}")
    w, h = Image.open("photo.jpg").size
    print("tokens at full size:", count_image_tokens(w, h))
    std = resized_size(w, h)
    hi = resized_size(w, h, 2576, 4784)
    print("standard tier resize:", std, "tokens", count_image_tokens(*std))
    print("high-res tier resize:", hi, "tokens", count_image_tokens(*hi))
    small = Image.open("photo.jpg").resize(std, Image.LANCZOS)
    buf = io.BytesIO()
    small.save(buf, "JPEG", quality=85)
    small.save("photo_small.jpg", quality=85)
    raw, b64 = b64_len(buf.getvalue())
    print(f"resized jpg: {raw:,} bytes, base64 {b64:,} bytes")
    big = b64_len("photo.jpg")[1]
    print(f"base64 saving vs photo.jpg: {100 * (1 - b64 / big):.1f}%")
    print(f"base64 saving vs photo.png: {100 * (1 - b64 / b64_len('photo.png')[1]):.1f}%")
    pw, ph = Image.open("poor.jpg").size
    print("poor.jpg:", (pw, ph), "tokens", count_image_tokens(pw, ph))
