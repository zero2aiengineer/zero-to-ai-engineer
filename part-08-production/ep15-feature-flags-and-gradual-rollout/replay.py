"""Replay each scene's REPL lines through code.InteractiveConsole against the
running helper and stub, and print exactly what Python shows."""
import code, io, sys, contextlib

PART1 = {
 "store": [
  'from client import *',
  'from flags import on',
  'print(FILE.read_text())',
  'on("recs", "C001")',
 ],
 "dark": [
    'recs("C001")',
  '[side(c) for c in CUSTOMERS]',
 ],
 "staff": [
  'set_flag("recs", allow=["ST01", "ST02"])',
  'recs("ST01")',
  'side("C001")',
 ],
 "hash": [
  '[bucket("recs", c) for c in CUSTOMERS]',
  '{bucket("recs", "C002") for _ in range(1000)}',
  'set_flag("recs", percent=25)',
  '[side(c) for c in CUSTOMERS]',
  '{side("C002") for _ in range(50)}',
 ],
 "split": [
  'ids = [f"U{i:05d}" for i in range(2000)]',
  'for p in (5, 25, 100):\n    set_flag("recs", percent=p)\n    print(p, share(ids))',
  'few = [i for i in ids if bucket("recs", i) < 5]',
  'all(bucket("recs", i) < 25 for i in few)',
  'set_flag("recs", percent=25)',
 ],
 "incident": [
  'stub_mode("bad")',
  'recs("C002")',
  'check_stock("Maps of the Sea")["in_stock"]',
 ],
 "kill": [
  'import time',
  'pid = get("/health")["pid"]',
  't0 = time.perf_counter()',
  'set_flag("recs", killed=True); r = recs("C002")',
  'round((time.perf_counter() - t0) * 1000, 1)',
  'r',
  'share(ids), side("ST01")',
  'get("/health")["pid"] == pid',
 ],
 "debt": [
  'stub_mode("good")',
  'set_flag("recs", killed=False, percent=100)',
  'share(ids)',
  'from check_flags import test_no_expired_flags',
  'test_no_expired_flags("2026-12-24")',
  'test_no_expired_flags("2027-02-01")',
 ],
}
PART2 = {
 "remove": [
  'from client import *',
  'from check_flags import test_no_expired_flags',
  'json.loads(FILE.read_text())',
  'recs("C001")',
  'test_no_expired_flags("2027-02-01")',
 ],
}
con = code.InteractiveConsole({})
for name, lines in (PART1 if sys.argv[1] == "1" else PART2).items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
