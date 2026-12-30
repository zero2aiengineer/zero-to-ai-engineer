"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows (RAG #18)."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "hook": ['from graphrag import *',
          'import graphrag as g',
          'q = "What are the main themes in our pages?"',
          'top(q)',
          'show(vector_answer(q))'],
 "local": ['q1 = "How long does UK delivery take?"',
           'top(q1)',
           'show(vector_answer(q1))'],
 "extract": ['x = extract("returns-books")',
             'x["entities"][0]'],
 "relations": ['s, t, d = x["relations"][0]',
               's, t', 'd',
               'g.calls = 0',
               'X = {p: extract(p) for p in text}',
               'len(X), g.calls',
               'sum(len(x["relations"]) for x in X.values())'],
 "graph": ['G = build(X)',
           'G.number_of_nodes(), G.number_of_edges()',
           'G["return"]["refund"]["weight"]',
           'G["return"]["refund"]["pages"]'],
 "communities": ['cs = find(G)',
                 '[len(c) for c in cs]',
                 'show(", ".join(hub(G, c) for c in cs))',
                 'show(", ".join(sorted(cs[0])))'],
 "summary": ['for l in links(G, cs[0])[:3]: print(l)\n',
             'sums = [summarise(G, c) for c in cs]',
             'show(sums[0])',
             'g.calls'],
 "mapstep": ['parts = [partial(q, s) for s in sums]',
             '[s for s, a in parts]',
             'best = sorted(parts, key=lambda p: -p[0])',
             'best[0]', 'best[-1]'],
 "reduce": ['a = global_answer(q, sums)',
            'show(a)',
            'cov = {p for c in cs for p in pages_of(G, c)}',
            'len(cov), len(text)'],
 "cost": ['sum(len(t.split()) for t in text.values())',
          'sum(len(s.split()) for s in sums)'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for sub in line.split("\n"):
                con.push(sub)
        print(">>> " + line.rstrip("\n"))
        sys.stdout.write(buf.getvalue())
