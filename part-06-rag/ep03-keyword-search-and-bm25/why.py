exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "bm25_help.py")).read())
q = "How long does delivery to Spain take?"
s = bm25.get_scores(tokens(q))
for j in s.argsort()[::-1][:5]:
    parts = [f"{w} {score(w, ids[j]):.2f}" for w in tokens(q)
             if w in bm25.doc_freqs[j]]
    print(f"{ids[j]:<23}" + "  ".join(parts))
print("spain" in bm25.idf)
