"""Run both OCR engines on the three image pages and save the text to ocr.json.

tesseract: default settings (page segmentation mode 3).
Apple Vision: VNRecognizeTextRequest, accurate, through the small Swift program vision_ocr.
Lines are kept in the order each engine returned them.
"""
import json, subprocess, time

IMAGES = ["delivery_zones.png", "returns_flow.png", "size_table.png"]


def tesseract(path):
    out = subprocess.run(["tesseract", path, "-"], capture_output=True, text=True).stdout
    return [l.strip() for l in out.splitlines() if l.strip()]


def vision(path):
    out = subprocess.run(["./vision_ocr", "accurate", path], capture_output=True, text=True).stdout
    return [x["text"] for x in json.loads(out)["lines"]]


if __name__ == "__main__":
    res = {}
    for p in IMAGES:
        t0 = time.perf_counter(); tl = tesseract(p); t1 = time.perf_counter(); vl = vision(p); t2 = time.perf_counter()
        res[p] = {"tesseract": tl, "vision": vl}
        print(p, f"tesseract {len(tl)} lines {1000 * (t1 - t0):.0f} ms, vision {len(vl)} lines {1000 * (t2 - t1):.0f} ms")
    json.dump(res, open("ocr.json", "w"), indent=1)
