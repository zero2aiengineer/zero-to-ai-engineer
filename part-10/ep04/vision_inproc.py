"""Apple Vision time inside one process, after a warm-up (See and Hear #4).
Median of 3 per slip, recognition only, local, one machine."""
import json, statistics, subprocess
paths = list(json.load(open("truth.json")))
out = subprocess.run(["./vision_ocr", "accurate", paths[0]] + paths * 3,
                     capture_output=True, text=True).stdout.splitlines()
ms = {}
for line in out[1:]:                       # first line is the warm-up
    r = json.loads(line); ms.setdefault(r["file"], []).append(r["ms"])
for p in paths:
    print(p, round(statistics.median(ms[p])), "ms")
