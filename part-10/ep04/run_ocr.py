"""Run tesseract and Apple Vision on every slip; CER and time (See and Hear #4).

Times are wall-clock per command, start-up included, median of 3 runs after
one warm-up call (local, one machine).
"""
import json, os, statistics, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our cer.py (python -I drops it)
from cer import cer

TRUTH = json.load(open("truth.json"))


def timed(cmd):
    subprocess.run(cmd, capture_output=True)            # warm-up
    runs = []
    for _ in range(3):
        t0 = time.perf_counter()
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
        runs.append(time.perf_counter() - t0)
    return out, statistics.median(runs) * 1000


def tesseract(path):
    # docs: "Assume a single uniform block of text."
    return timed(["tesseract", path, "stdout",
                  "--psm", "6"])


def rows(lines):         # Vision gives separate boxes: rebuild rows by position
    lines = sorted(lines, key=lambda l: -(l["box"][1] + l["box"][3] / 2))
    out = []
    for l in lines:
        y = l["box"][1] + l["box"][3] / 2
        if out and abs(out[-1][0] - y) < l["box"][3] / 2:
            out[-1][1].append(l)
        else:
            out.append([y, [l]])
    return "\n".join(" ".join(x["text"] for x in sorted(r, key=lambda l: l["box"][0]))
                     for _, r in out)


def vision(path, level="accurate"):
    out, ms = timed(["./vision_ocr", level, path])
    return rows(json.loads(out)["lines"]), ms


if __name__ == "__main__":
    results = {}
    print(f"{'slip':<24}{'tess CER':>9}{'ms':>6}{'vision CER':>11}{'ms':>6}")
    for path, t in TRUTH.items():
        truth = "\n".join(t["text"])
        tt, tms = tesseract(path)
        vt, vms = vision(path)
        r = {"name": t["name"], "tess": round(cer(truth, tt), 3), "tess_ms": round(tms),
             "vision": round(cer(truth, vt), 3), "vision_ms": round(vms),
             "tess_text": tt, "vision_text": vt}
        results[path] = r
        print(f"{path[:7]} {t['name']:<16}{r['tess']:>9.3f}{r['tess_ms']:>6}"
              f"{r['vision']:>11.3f}{r['vision_ms']:>6}")
    json.dump(results, open("results.json", "w"), indent=1, ensure_ascii=False)
