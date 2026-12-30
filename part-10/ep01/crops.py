"""Cut the 'Order BK-1001' line out of each shrunk receipt (made by lab.find) for the film."""
from PIL import Image
for w, h, k in [(448, 672, 1), (224, 336, 2), (112, 168, 4)]:
    box = (24 // k, 132 // k, 424 // k, 172 // k)
    c = Image.open(f"r_{w}x{h}.png").crop(box)
    c.save(f"crop_{w}.png", optimize=True)
    print(w, h, c.size)
