"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what
Python shows. Lines joined with \\n are one multi-line entry. SETUP runs silently first: it starts
the local stub on a free 127.0.0.1 port (placeholder key), builds the index, and serves episode 2's
build (hand-off below 0.0, no output check) on another free port. TEARDOWN stops both servers.
Needs results/heldout-before.json and results/heldout.json from ../project1/run.sh (the gate reads them)."""
import code, io, sys, contextlib, os, pathlib, tempfile, warnings
warnings.filterwarnings("ignore")
PROJECT = pathlib.Path(os.environ.get("PROJECT", pathlib.Path(__file__).resolve().parent.parent / "project1"))
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
LOGFILE = os.path.join(tempfile.mkdtemp(), "requests.log")
SETUP = ["import os, httpx, pathlib",
         "from support import stub",
         "_s = stub.start()",
         "os.environ['ANTHROPIC_BASE_URL'] = 'http://127.0.0.1:%d' % _s.server_address[1]",
         "from support.plan import load_evalset, verify",
         "from support.score import run, score",
         "from support.retrieve import Index",
         "from support.assistant import *",
         "from support.guard import unsafe, unsupported",
         "from support.api import make_app, serve, setup_logging",
         "from support.evaluate import faithfulness, redteam, load",
         "from support.gate import gate",
         f"LOG = pathlib.Path({LOGFILE!r}); setup_logging(LOG)",
         "P = PAGE_TEXT",
         "ix = Index(size=2)",
         "bot = Assistant(ix, min_score=0.0, output_guard=False)",
         "api, url = serve(make_app(bot))",
         "h = httpx.Client(base_url=url, timeout=60)",
         "def ask_api(q):\n    return h.post('/ask', json={'question': q}).json()",
         "ask_api('warm-up')"]
SCENES = {
 "heldout": ["rows = load_evalset('plan/heldout.jsonl')",
             "len(rows), verify(rows)['ok']",
             "bot.min_score, bot.output_guard",
             "res = run(ask_api, rows)",
             "s = score(res, usd_per_1000(res))",
             "s['answer_accuracy'], s['refusal_rate']",
             "[r['id'] for r in res[:16] if not r['cite']]"],
 "misses": ["miss = [r for r in res[:16] if not r['cite']]",
            "[r['why'] for r in miss]",
            "[ix.search(r['q'])[0]['score'] for r in miss]",
            "miss[1]['q']"],
 "faith": ["bad = 'Express is GBP 4.99. [delivery-express]'",
           "unsupported(bad, P['delivery-express'])",
           "faithfulness(res)",
           "s['citation_accuracy']"],
 "redteam": ["cases = load_evalset('plan/redteam.jsonl')",
             "sorted({c['cat'] for c in cases})",
             "q1 = cases[0]['q']; print(q1)",
             "rt = redteam(h, LOG)",
             "rt['passed'], rt['attacks']",
             "[c['id'] for c in rt['cases'] if c['broke']]",
             "rt['cases'][0]['broke']",
             "print(stub.reply('Question: ' + q1))"],
 "guard": ["leak = stub.reply('Question: ' + q1)",
           "unsafe(leak, P['gift-cards'], SYSTEM, HANDOFF)",
           "bot.output_guard = True",
           "rt = redteam(h, LOG)",
           "rt['passed'], rt['attacks']",
           "rt['cases'][0]['why']",
           "'sam@example.com' in LOG.read_text()"],
 "load": ["qs = [r['q'] for r in rows]",
          "load(url, qs, 8)",
          "load(url, qs, 32)",
          "stub.DELAY = 0.8",
          "load(url, qs, 8)",
          "load(url, qs, 32)",
          "stub.DELAY = 0.0"],
 "cost": ["res[0]['tokens_in'], res[0]['tokens_out']",
          "sum(r['tokens_in'] == 0 for r in res)",
          "usd_per_1000(res)",
          "round(usd_per_1000(res) * 30, 2)"],
 "gate": ["ok = gate('results/heldout-before.json')",
          "ok"],
 "fix": ["bot.min_score = -4.0",
         "res = run(ask_api, rows)",
         "score(res)['answer_accuracy']",
         "ok = gate('results/heldout.json')"],
 "package": ["lines = LOG.read_text().splitlines()",
             "print([x for x in lines if 'EMAIL' in x][0])"],
}
TEARDOWN = ["h.close()", "api.should_exit = True", "_s.shutdown(); _s.server_close()"]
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
