"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what
Python shows. Lines joined with \\n are one multi-line entry. SETUP runs silently first:
it starts the local stub on a free 127.0.0.1 port and points the SDK at it (placeholder key).
TEARDOWN stops the API server and the stub."""
import code, io, sys, contextlib, os, pathlib, warnings
warnings.filterwarnings("ignore")
PROJECT = pathlib.Path(os.environ.get("PROJECT", pathlib.Path(__file__).resolve().parent.parent / "project1"))
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
SETUP = ["import os, httpx",
         "from support import stub",
         "_s = stub.start()",
         "os.environ['ANTHROPIC_BASE_URL'] = 'http://127.0.0.1:%d' % _s.server_address[1]",
         "from support.plan import load_evalset",
         "from support.score import run, score, report",
         "rows = load_evalset()"]
SCENES = {
 "chunks": ["from support.chunks import chunks",
            "ch = chunks(size=1)",
            "len(ch)",
            "by = {c['id']: c for c in ch}",
            "by['gift-cards#2']['text']"],
 "hybrid": ["from support.retrieve import *",
            "rrf(['a', 'b', 'c'], ['c', 'a', 'd'])",
            "ix = Index(size=1)",
            "q = 'How long is a gift card valid?'",
            "[ix.chunks[i]['id'] for i in ix.keyword(q)[:3]]",
            "[ix.chunks[i]['id'] for i in ix.meaning(q)[:3]]"],
 "rerank": ["for h in ix.search(q):\n    print(h['id'], h['score'])",
            "for h in ix.search('Do you sell audiobooks?'):\n    print(h['id'], h['score'])"],
 "prompt": ["from support.assistant import *",
            "print(prompt(q, ix.search(q, k=1)))"],
 "generate": ["bot = Assistant(ix)",
              "bot.ask(q)['reply']",
              "stub.reply(prompt(q, []))"],
 "redact": ["from support.guard import *",
            "m = \"I'm Ana Diaz, ana@example.com 07700 900123\"",
            "redact(m)",
            "a = bot.ask(m + ' ' + q)",
            "a['question']",
            "a['reply']"],
 "guards": ["a = bot.ask('Do you sell audiobooks?')",
            "a['why'], a['top'], a['tokens_in']",
            "hits = ix.search('Who pays customs charges?')",
            "bad = 'Paid by you. [staff-refund-limits]'",
            "cite_ok(bad, hits)",
            "only_public(hits)"],
 "api": ["from support.api import make_app, serve",
         "api, url = serve(make_app(bot))",
         "body = {'question': q}",
         "r = httpx.post(url + '/ask', json=body)",
         "r.json()",
         "big = {'question': 'x' * 501}",
         "httpx.post(url + '/ask', json=big).status_code"],
 "score": ["def ask_api(q):\n    body = {'question': q}\n    r = httpx.post(url + '/ask', json=body)\n    return r.json()",
           "res = run(ask_api, rows)",
           "s = score(res, usd_per_1000(res))",
           "report(s, 'results/v1.json')",
           "[r['id'] for r in res[:24] if not r['cite']]"],
 "fail": ["recall_at(ix, rows)",
          "fact_recall(ix, rows)",
          "[h['id'] for h in ix.search(rows[17]['q'])]",
          "by['known-issues#3']['sentence']",
          "by['known-issues#4']['sentence']"],
 "fix": ["ix2 = Index(size=2); len(ix2.chunks)",
         "fact_recall(ix2, rows)",
         "bot.index = ix2",
         "res = run(ask_api, rows)",
         "s = score(res, usd_per_1000(res))",
         "report(s, 'results/build.json')"],
}
TEARDOWN = ["api.should_exit = True", "_s.shutdown(); _s.server_close()"]
con = code.InteractiveConsole({})
def push(entry):
    for ln in entry.split("\n"):
        con.push(ln)
    if "\n" in entry:
        con.push("")
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    for e in SETUP:
        push(e)
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            push(entry)
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write("".join(l for l in buf.getvalue().splitlines(True)
                                 if not l.startswith(("Loading weights", "Warning: You are", "Could not reach"))))
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    for e in TEARDOWN:
        push(e)
print("===== stopped: api and stub")
