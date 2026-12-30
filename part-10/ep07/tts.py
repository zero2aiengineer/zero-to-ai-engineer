"""Helpers around macOS `say` and `afinfo` (See and Hear #7). Everything runs locally."""
import os, re, subprocess, time, http.client, urllib.parse

VOICE = "Daniel"          # an en_GB voice already installed on this Mac


def speak(text, out, rate=None, voice=VOICE):
    """Write text as speech to an audio file. Returns seconds taken."""
    cmd = ["say", "-v", voice, "-o", out]
    if rate:
        cmd += ["-r", str(rate)]
    t0 = time.perf_counter()
    subprocess.run(cmd + [text], check=True)
    return round(time.perf_counter() - t0, 2)


def length(path):
    """Audio length in seconds, as afinfo reports it."""
    info = subprocess.run(["afinfo", path], capture_output=True, text=True).stdout
    return round(float(re.search(r"estimated duration: ([\d.]+)", info).group(1)), 2)


# ---- text normalisation: write out what the voice should say ----
ONES = ("zero one two three four five six seven eight nine ten eleven twelve "
        "thirteen fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
MONTHS = ("January February March April May June July August September "
          "October November December").split()
ODD = {"one": "first", "two": "second", "three": "third", "five": "fifth",
       "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def words(n):
    """0..99 as words."""
    if n < 20:
        return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + (f"-{ONES[o]}" if o else "")


def ordinal(n):
    """1..31 as an ordinal: 24 -> twenty-fourth."""
    w = words(n)
    head, _, last = w.rpartition("-")
    if last in ODD:
        last = ODD[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last += "th"
    return f"{head}-{last}" if head else last


def say_id(code):
    """'BK-1003' -> 'B K one zero zero three': letters, then digit by digit."""
    letters, digits = code.split("-")
    return " ".join(list(letters) + [ONES[int(d)] for d in digits])


def say_money(gbp):
    """12.99 -> 'twelve pounds ninety-nine' (under 100 pounds)."""
    pounds, pence = divmod(round(gbp * 100), 100)
    out = f"{words(pounds)} pound{'s' * (pounds != 1)}"
    return out + (f" {words(pence)}" if pence else "")


def say_date(iso):
    """'2026-12-24' -> 'the twenty-fourth of December, twenty twenty-six'."""
    y, m, d = map(int, iso.split("-"))
    year = f"{words(y // 100)} {words(y % 100)}"
    return f"the {ordinal(d)} of {MONTHS[m - 1]}, {year}"


# ---- listening to a stream: when does the first audio arrive? ----
def listen(url):
    """GET url; return (seconds to first bytes, seconds to last, bytes)."""
    u = urllib.parse.urlsplit(url)
    con = http.client.HTTPConnection(u.hostname, u.port)
    t0 = time.perf_counter()
    con.request("GET", u.path)
    r = con.getresponse()
    first, n = None, 0
    while chunk := r.read1(65536):
        first = first or time.perf_counter() - t0
        n += len(chunk)
    return round(first, 2), round(time.perf_counter() - t0, 2), n


def secs(text):
    """Speak text to a scratch file; return the audio length in seconds."""
    speak(text, "t.aiff")
    return length("t.aiff")


def update(o, say=False):
    """Bookshop Helper's order update, as text or written out for speaking."""
    oid, total = o["id"], f"£{o['total_gbp']:.2f}"
    if say:
        oid, total = say_id(oid), say_money(o["total_gbp"])
    return f"Order {oid}, {o['items'][0]['title']}, was {o['status']}. Total {total}."
