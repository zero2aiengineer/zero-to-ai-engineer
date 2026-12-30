"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib, pathlib
for f in ("jobs.db", "worker.log"):
    pathlib.Path(f).unlink(missing_ok=True)

SCENES = {
 "slow": [
  'from service import serve, BASE',
  'srv = serve()',
  'import httpx, time',
  't0 = time.perf_counter()',
  'httpx.post(f"{BASE}/digest", timeout=5)',
  'round(time.perf_counter() - t0, 1)',
 ],
 "wasted": [
  'time.sleep(4)',
  'from service import SERVER_LOG',
  'from client import calls',
  'SERVER_LOG',
  'calls()',
  'httpx.post(f"{BASE}/digest", timeout=5)',
  'time.sleep(4)',
  'calls()',
 ],
 "submit": [
  'r = httpx.post(f"{BASE}/jobs")',
  'r.status_code',
  'r.json()',
  'round(r.elapsed.total_seconds(), 3)',
 ],
 "poll": [
  'jid = r.json()["job_id"]',
  'httpx.get(f"{BASE}/jobs/{jid}").json()',
  'time.sleep(3)',
  'httpx.get(f"{BASE}/jobs/{jid}").json()',
 ],
 "worker": [
  'from client import start_worker, tail',
  'w = start_worker()',
  'time.sleep(3)',
  'httpx.get(f"{BASE}/jobs/{jid}").json()',
  'tail(2)',
 ],
 "steps": [
  'from client import wait_until',
  'wait_until(jid, 20); time.sleep(0.3)',
  'httpx.get(f"{BASE}/jobs/{jid}").json()',
  'out = httpx.get(f"{BASE}/jobs/{jid}/result").json()',
  'len(out["summaries"])',
  'out["summaries"][8]',
 ],
 "crash": [
  'import os, signal',
  'n_before = calls()',
  'j2 = httpx.post(f"{BASE}/jobs").json()["job_id"]',
  'wait_until(j2, 7)',
  'os.kill(w.pid, signal.SIGKILL)',
  'w.wait()',
  'time.sleep(1)',
  'httpx.get(f"{BASE}/jobs/{j2}").json()',
  'tail(2)',
 ],
 "resume": [
  'n0 = calls()',
  'w2 = start_worker()',
  'wait_until(j2, 20); time.sleep(0.3)',
  'httpx.get(f"{BASE}/jobs/{j2}").json()',
  'tail(1, has="resume")',
  'calls() - n0',
  'calls() - n_before',
 ],
 "batchwhy": [
  'std = 2000 * (120 * 1.80 + 5 * 9.00) / 1e6',
  'std, std / 2',
 ],
 "batch": [
  'from reviews_ep18 import reviews',
  'from batch import req, wait_for, tag, client',
  'rs = reviews()',
  'len(rs)',
  'reqs = [req(r) for r in rs]',
  'b = client.messages.batches.create(requests=reqs)',
  'b.id[:16], b.processing_status',
  'b.request_counts.processing',
 ],
 "results": [
  'b = wait_for(b.id)',
  'b.processing_status, b.request_counts.succeeded',
  'res = list(client.messages.batches.results(b.id))',
  '[x.custom_id for x in res[:3]]',
  'tags = {x.custom_id: tag(x) for x in res}',
  'tags["R0001"], rs[0]["text"]',
  'from collections import Counter',
  'dict(Counter(tags.values()))',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
            if line.startswith(("while", "for", "def")):
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
con.push("w2.kill(); w2.wait()")
con.push("srv.should_exit = True")
import time; time.sleep(1)
