"""Character error rate (CER), written out (See and Hear #4).

CER = (substitutions + deletions + insertions) / characters in the truth,
the fewest single-character edits that turn the OCR text into the truth.
"""
import re


def norm(text):
    return re.sub(r"\s+", " ", text).strip()   # line breaks and runs of spaces -> one space


def edits(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1,                 # delete
                           cur[j - 1] + 1,              # insert
                           prev[j - 1] + (ca != cb)))   # substitute (or match)
        prev = cur
    return prev[-1]


def cer(truth, ocr):
    t, o = norm(truth), norm(ocr)
    return edits(t, o) / len(t)


if __name__ == "__main__":
    print(edits("Total GBP 38.98", "Total GaP 28.98"))
    print(round(cer("Total GBP 38.98", "Total GaP 28.98"), 3))
