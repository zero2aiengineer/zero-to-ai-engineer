"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENES = {
 "plan": ['from lab import *', 'B = json.load(open("baseline_scores.json"))',
          'B["fields_right"], B["accepted_but_wrong"], B["planted_caught"]',
          'TARGETS["field_accuracy"], TARGETS["accepted_but_wrong"]'],
 "read": ['d = read_document("testset/inv09.pdf")', 'd.kind, d.reader, len(d.image)',
          's = read_document("testset/inv29.pdf")', 's.kind, s.reader, len(s.image)', 's.text.splitlines()[5]'],
 "rules": ['f = parse(read_document("testset/inv08.pdf").text)', 'f["invoice_date"], f["total"]', 'f["lines"][0]',
           'Counter(r["route"] for r in R.values())'],
 "ocrmiss": ['tries(R["inv01.pdf"])', 'R["inv01.pdf"]["decision"]'],
 "request": ['req = build_request(read_document("testset/inv35.pdf"))',
             '[b["type"] for b in req["messages"][0]["content"]]',
             'req["output_config"]["format"]["type"], "tools" in req',
             'r = client.messages.create(**req)', 'r.stop_reason, r.usage.input_tokens, r.usage.output_tokens',
             'r.content[0].text[:44]'],
 "checks": ['R["inv03.pdf"]["reasons"][0]', 'R["inv11.pdf"]["reasons"]', 'R["inv24.pdf"]["reasons"]'],
 "inject": ['route(extract(INV36), set())', 'tests()'],
 "retry": ['[backoff(n, random.Random(0)) for n in range(4)]', 'R["inv19.pdf"]["retry_codes"], R["inv19.pdf"]["waits"]',
           'R["inv04.pdf"]["retry_codes"], R["inv04.pdf"]["waits"]'],
 "queue": ['S["http_requests"], S["model_calls_ok"], S["retries"]', 'R["inv21.pdf"]["error"]',
           'len(open("review_queue.jsonl").readlines())'],
 "failure": ['S0["accepted_but_wrong_files"]', 'R0["inv40.pdf"]["fields"]["lines"][0]["description"]',
             'R0["inv40.pdf"]["tries"]'],
 "fix": ['tries(R["inv40.pdf"])',
         'S0["accepted_but_wrong"], S["accepted_but_wrong"]'],
 "measure": ['S["field_accuracy"]', 'S["field_accuracy_by_route"]', 'S["review_rate"], S["usd_per_doc"]',
             'S["docs_per_minute"], S["median_ms"]', '[k for k, v in S["targets"].items() if not v[2]]'],
}
con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
