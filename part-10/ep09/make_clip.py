"""Draw a 20 s 'warehouse camera' clip at 10 fps with Pillow (See and Hear #9).

Made-up scene, drawn by code (far cleaner than real camera footage):
- 0 to 8 s: parcel BK-1004 slides along the shelf from left to the middle;
- 8 to 12.2 s: nothing moves except the camera clock;
- 12.2 to 12.8 s: a person icon steps in, takes the parcel (gone from 12.6 s), steps out.
Writes frames/f000.png ... f199.png and clip.gif (10 fps = 100 ms per frame).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SECS = 640, 360, 10, 20
N = FPS * SECS
MONO = "/System/Library/Fonts/Menlo.ttc"
small = ImageFont.truetype(MONO, 18)
tiny = ImageFont.truetype(MONO, 13)


def parcel_x(i):
    t = i / FPS
    return int(60 + min(t, 8) / 8 * 240)          # 60 px to 300 px


def person_x(i):
    """Person icon centre x, or None when not in view (frames 122 to 127)."""
    path = {122: 600, 123: 500, 124: 400, 125: 360, 126: 400, 127: 520}
    return path.get(i)


def frame(i):
    im = Image.new("RGB", (W, H), (58, 62, 70))      # back wall
    d = ImageDraw.Draw(im)
    d.rectangle([0, 300, W, H], fill=(84, 80, 74))    # floor
    for y in (120, 230):                              # two shelves
        d.rectangle([30, y, 610, y + 12], fill=(150, 120, 80))
    for x in (30, 598):
        d.rectangle([x, 60, x + 12, 300], fill=(120, 96, 64))
    if i < 126:                                       # parcel on the lower shelf
        x = parcel_x(i)
        d.rectangle([x, 176, x + 80, 230], fill=(196, 150, 96), outline=(90, 64, 36), width=2)
        d.text((x + 8, 196), "BK-1004", font=tiny, fill=(30, 30, 30))
    px = person_x(i)
    if px is not None:                                # person icon: head and body
        d.ellipse([px - 26, 120, px + 26, 172], fill=(232, 210, 120))
        d.rounded_rectangle([px - 40, 176, px + 40, 300], 18, fill=(70, 130, 200))
        if i >= 126:                                  # carrying the parcel
            d.rectangle([px - 40, 210, px + 40, 264], fill=(196, 150, 96), outline=(90, 64, 36), width=2)
    t = i / FPS
    d.rectangle([0, 0, 250, 30], fill=(0, 0, 0))
    d.text((8, 5), f"CAM 2  00:{int(t):02d}.{int(round(t * 10)) % 10}", font=small, fill=(240, 240, 240))
    return im


if __name__ == "__main__":
    os.makedirs("frames", exist_ok=True)
    frames = [frame(i) for i in range(N)]  # N = 200
    for i, f in enumerate(frames):
        f.save(f"frames/f{i:03d}.png")
    frames[0].save("clip.gif", save_all=True,
                   append_images=frames[1:],
                   duration=1000 // FPS, loop=0)
    print(N, "frames,", os.path.getsize("clip.gif"), "bytes in clip.gif")
