import code, io, contextlib, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hybrid.py")).read()
SPAIN = 'q = "How long does delivery to Spain take?"'
CARD = 'q = "Card declined, what now?"'
sessions = {
 "ask": [SPAIN, 'g = "delivery-international"', 'rank(keyword(q), g)', 'rank(meaning(q), g)', 'meaning(q)[0]'],
 "card": [CARD, 'g = "known-issues"', 'keyword(q)[0]', 'rank(meaning(q), g)', 'meaning(q)[0]'],
 "keyword": [CARD, 'show(keyword(q))'],
 "meaning": ['E.shape', CARD, 'show(meaning(q))'],
 "scales": [SPAIN, 'g = "delivery-international"', 'round(float(keyword_scores(q).max()), 2)', 'round(float(meaning_scores(q).max()), 3)',
            'raw = keyword_scores(q) + meaning_scores(q)', 'rank(ranked(raw), g)'],
 "formula": ['round(1/(60+5) + 1/(60+2), 4)', 'round(1/(60+7) + 1/(60+1), 4)'],
 "fuse": [SPAIN, 'show(rrf(keyword(q), meaning(q)))'],
 "kvalue": ['round(1/(60+1), 4), round(1/(60+10), 4)', 'round(1/(2+1), 4), round(1/(2+10), 4)'],
 "card-fixed": [CARD, 'show(rrf(keyword(q), meaning(q)))', 'p = "student-discount"', 'rank(keyword(q), p), rank(meaning(q), p)'],
}
for name, lines in sessions.items():
    con = code.InteractiveConsole()
    exec(compile(src, "hybrid.py", "exec"), con.locals)
    print("=====", name)
    for l in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for sub in l.split("\n"):
                con.push(sub)
        print(">>> " + l.replace("\n", "\n... ").rstrip())
        print(buf.getvalue(), end="")
