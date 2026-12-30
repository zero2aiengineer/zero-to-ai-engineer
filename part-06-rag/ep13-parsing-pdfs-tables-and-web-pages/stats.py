"""The terminal card in "Right page back" (first two lines), then checks for the notes."""
import json, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "parse.py")).read())
qs = [json.loads(l) for l in open("questions.jsonl")]
res = {}
for name, page_text in [("raw", text), ("clean", clean_html(html))]:
    d = docs | {"track-order": page_text}
    res[name] = [search(d, q["question"]) for q in qs]
for name in res:
    n = sum("track-order" in r for r in res[name])
    print(f"{name + ':':6} in the top 3 for {n} of 12 questions")
print("--- notes")
for name, rs in res.items():
    first = sum(r[0] == "track-order" for r in rs)
    gold3 = sum(q["gold"][0] in r for q, r in zip(qs, rs))
    print(f"{name}: tracking page first for {first}/12; gold page in top 3 for {gold3}/12")
print("track question, raw:", search(docs | {"track-order": text}, "How do I track my order?"))
print("track question, clean:", search(docs | {"track-order": clean_html(html)}, "How do I track my order?"))
q = "How long does delivery to Europe take?"
print("layout text as one page:", search(docs | {"pdf": pdf_text(page)}, q))
print("plain text as one page:", search(docs | {"pdf": plain}, q))
print("clutter lines:", len(text.splitlines()) - len(clean_html(html).splitlines()), "of", len(text.splitlines()))
