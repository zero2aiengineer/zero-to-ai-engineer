# Replays every REPL line shown on screen through Python's own console and prints the real output.
import code
SETUP = ['import pandas as pd', 'df = pd.read_csv("results_ep19.csv")',
         'def by(cols):\n    g = df.groupby(cols).passed\n    return g.agg(["mean", "size"]).round(2)\n',
         'def pm(p, n):\n    return 1.96 * (p * (1 - p) / n) ** 0.5\n',
         'def clustered_se(s, groups):\n    n, p = len(s), s.mean()\n    d = s - p\n'
         '    tot = d.groupby(groups).sum() ** 2\n    own = (d ** 2).groupby(groups).sum()\n'
         '    cross = (tot - own).sum()\n    v = p * (1 - p) / n + cross / n ** 2\n    return float(v ** 0.5)\n']
SESSIONS = {
"avg": ['import pandas as pd', 'df = pd.read_csv("results_ep19.csv")', 'print(len(df), df.passed.mean())'],
"french": ['is_fr = df.lang == "fr"', 'fr = df[is_fr & (df.type == "returns")]',
           'print(len(fr), fr.passed.sum())'],
"slice": ['list(df.columns)', 'df.lang.value_counts()'],
"groupby": ['by("type")'],
"lang": ['by("lang")'],
"twoway": ['by(["lang", "type"])'],
"drill": ['fr.groupby("case").passed.agg(["sum", "size"])'],
"small": ['t = by(["lang", "type"])', 't[t["size"] < 30]'],
"margin": ['round(pm(0.86, 200), 3)', 'round(pm(4 / 12, 12), 3)', 'pm(1.0, 4)'],
"cluster": ["round(pm(0.86, 200) / 1.96, 3)  # simple", 'round(clustered_se(df.passed, df.case), 3)'],
}
ns = {}
con = code.InteractiveConsole(locals=ns)
for s in SETUP:
    for line in s.split("\n"):
        con.push(line)
for name, lines in SESSIONS.items():
    print(f"## {name}")
    for line in lines:
        print(">>>", line)
        con.push(line)
    print()
