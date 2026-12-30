"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, contextlib
SCENES = {
 "hook": ['import json',
  'R = json.load(open("results_ep17.json"))',
  'sum(R["old"].values()) / 200',
  'sum(R["new"].values()) / 200'],
 "overlap": ['def half(p, n):\n    return round(1.96*(p*(1-p)/n)**0.5, 3)\n',
  'half(0.75, 200), half(0.81, 200)'],
 "pair": ['old, new = R["old"], R["new"]',
  'old.keys() == new.keys()', 'len(old)',
  'ids = sorted(old)',
  'a = [old[i] for i in ids]',
  'b = [new[i] for i in ids]'],
 "diff": ['d = [y - x for x, y in zip(a, b)]',
  'd.count(1), d.count(-1), d.count(0)',
  'sum(d) / len(d)'],
 "se": ['from statistics import stdev',
  'def se(xs): return stdev(xs) / len(xs) ** 0.5\n',
  'round(se(d), 4)'],
 "ci": ['m, s = sum(d) / len(d), se(d)',
  'round(m - 1.96 * s, 3), round(m + 1.96 * s, 3)'],
 "unpaired": ['s2 = (se(a) ** 2 + se(b) ** 2) ** 0.5',
  'round(s2, 4)',
  'round(m - 1.96*s2, 3), round(m + 1.96*s2, 3)'],
 "corr": ['from statistics import correlation',
  'r = correlation(a, b)', 'round(r, 2)',
  'x = se(a)**2 + se(b)**2 - 2*r*se(a)*se(b)',
  'round(x ** 0.5, 4)'],
 "zero": ['def verdict(lo, hi):\n    if lo > 0: return "better"\n    if hi < 0: return "worse"\n    return "can\'t tell yet"\n',
  'verdict(0.017, 0.103)', 'verdict(-0.021, 0.141)', 'verdict(-0.09, -0.01)'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.split("\n")):
            if l or i == 0:
                print((">>> " if i == 0 else "... ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
