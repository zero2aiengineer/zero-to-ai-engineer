"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows (Production #9)."""
import code, io, os, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SCENES = {
 "repeat": [
  'from helper import *',
  'from stream import STREAM',
  'srv = serve()',
  't = time.perf_counter(); res = run(STREAM)',
  'secs(t)',
  'keys = {normalise(q) for q, _ in STREAM}',
  'calls["model"], len(keys)',
  'usd()',
 ],
 "key": [
  'normalise("Is delivery FREE?")',
  'normalise("is  delivery free")',
  'normalise("Hi, is delivery free?")',
 ],
 "ttl": [
  'clock = Clock()',
  'c = AnswerCache(ttl=3600, clock=clock)',
  'c.put("Is delivery free?", "Free over GBP 25.")',
  'c.get("is delivery free")',
  'clock.t += 3601',
  'print(c.get("is delivery free"))',
 ],
 "stream": [
  'use("exact", ttl=3600)',
  't = time.perf_counter(); res = run(STREAM)',
  'secs(t)',
  'answers.hits, answers.misses, calls["model"]',
  'round(answers.hits / len(STREAM), 3), usd()',
 ],
 "embed": [
  'e = EmbedCache(mini, "all-MiniLM-L6-v2")',
  't = time.perf_counter()',
  'v = [mini.encode(q) for q, _ in STREAM]',
  'ms(t)',
  't = time.perf_counter()',
  'v = [e.embed(q) for q, _ in STREAM]',
  'ms(t)',
  'e.misses, e.hits',
  'len(v[0])',
 ],
 "semantic": [
  'use("semantic", threshold=0.8)',
  'post("Do you have a student discount?")["cache"]',
  'r = post("Is there a discount for students?")',
  'r["cache"], r["score"]',
  'use("semantic", threshold=0.8)',
  'res = run(STREAM)',
  'calls["model"], len(STREAM) - calls["model"]',
 ],
 "wrong": [
  'bad = wrong(STREAM, res)',
  'q, r = bad[0]',
  'len(bad), q',
  'r["near"], r["score"]',
  'show(r["answer"])',
  'use("semantic", threshold=0.9)',
  'res = run(STREAM)',
  'calls["model"], len(wrong(STREAM, res))',
 ],
 "stale": [
  'show(post("Can I return a book?")["answer"])',
  'edit_page("returns-books", "30 days", "14 days")',
  'r = post("Can I return a book?")',
  'r["cache"]; show(r["answer"])',
 ],
 "invalid": [
  'n = emb.misses',
  'page_changed("returns-books")',
  'r = post("Can I return a book?")',
  'r["cache"]; show(r["answer"])',
  'emb.misses - n',
  'srv.shutdown()',
 ],
}

with contextlib.redirect_stderr(io.StringIO()):
    import helper          # load the model once, quietly; the REPL import is then instant
con = code.InteractiveConsole()
for scene, lines in SCENES.items():
    print(f"=== {scene}")
    for line in lines:
        print(">>> " + line)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        out = buf.getvalue()
        if out:
            print(out, end="")
