import code, io, contextlib, sys
src = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "bm25_help.py")).read()
sessions = {
 "tokens": ['tokens("What does error BK-1042 mean?")', 'tokens("Delivery is FREE over GBP 25.")'],
 "index": ['len(docs)', 'docs[ids.index("known-issues")][:5]', 'round(bm25.avgdl, 1)', 'bm25.k1, bm25.b'],
 "topk": ['search("What does error BK-1042 mean?")'],
 "idf": ['for w in ["bk-1042", "delivery", "the"]:\n    print(w, round(bm25.idf[w], 2))\n'],
 "saturation": ['score("error", "known-issues")', 'score("bk-1042", "known-issues")'],
 "length": ['score("physical", "returns-books-2025")', 'score("physical", "student-discount")', 'score("physical", "returns-books")',
            'flat = BM25Okapi(docs, b=0)', 'flat.get_scores(["physical"]).round(2).max()', '[round(float(x),2) for x in flat.get_scores(["physical"]) if x]'],
 "spain": ['q = "How long does delivery to Spain take?"', 'search(q, 5)', '"spain" in bm25.idf'],
}
for name, lines in sessions.items():
    con = code.InteractiveConsole()
    exec(compile(src, "bm25_help.py", "exec"), con.locals)
    print("=====", name)
    for l in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for sub in l.split("\n"):
                con.push(sub)
        print(">>> " + l.replace("\n", "\n... ").rstrip())
        print(buf.getvalue(), end="")
