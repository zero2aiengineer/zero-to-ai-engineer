"""Replay every REPL line shown in Production #11 against the running service."""
import code, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "helper")]
LINES = [
    "# outage",
    "from client import ask, outage, config, stats",
    "qs = ['Where is BK-1003?', 'Can I return a book?']",
    "[ask(q, path='/ask-naive')[0] for q in qs]",
    "outage('primary', 529)  # made-up outage",
    "[ask(q, path='/ask-naive')[0] for q in qs]",
    "ask(qs[0], path='/ask-naive')[1]",
    "# timeout",
    "import time, anthropic",
    "from fallback import primary, PRIMARY, once",
    "anthropic.DEFAULT_TIMEOUT",
    "outage('primary', 'slow')  # made-up 5 s delay",
    "q = 'Where is BK-1003?'",
    "t0 = time.perf_counter()",
    "try: once(primary, PRIMARY, q)\nexcept anthropic.APITimeoutError as e: print(type(e).__name__)\n",
    "round(time.perf_counter() - t0, 1)",
    "# retry",
    "from fallback import call_with_retry",
    "outage('primary', [529, 529])",
    "trail = []",
    "text = call_with_retry(primary, PRIMARY, q, trail=trail)",
    "trail",
    "outage('primary', [400])",
    "trail = []",
    "try: call_with_retry(primary, PRIMARY, q, trail=trail)\nexcept anthropic.BadRequestError as e: print(e.status_code)\n",
    "trail",
    "# backoff",
    "from fallback import backoff",
    "[round(backoff(n), 2) for n in range(5)]",
    "outage('primary', [429])",
    "trail = []",
    "_ = call_with_retry(primary, PRIMARY, q, trail=trail)",
    "trail",
    "# backup",
    "config(reset=True)",
    "outage('primary', 529)",
    "r = ask('Where is BK-1003?')[1]",
    "r['source'], r['model']",
    "r['trail']",
    "r['reply']",
    "# canned",
    "outage('backup', 529)",
    "r = ask('Where is BK-1003?')[1]",
    "r['source'], r['trail']",
    "r = ask('Can I pay by cheque?')[1]",
    "r['source']",
    "r['reply']",
    "# breaker",
    "config(reset=True); outage('backup', 'ok')",
    "for i in range(5):\n    r = ask(q)[1]\n    print(r['source'], r['ms'], r['trail'])\n",
    "stats()['breaker']",
    "outage('primary', 'ok'); time.sleep(5)",
    "stats()['breaker']",
    "r = ask(q)[1]",
    "r['source'], stats()['breaker']",
    "# route",
    "from fallback import difficulty",
    "difficulty('Is Maps of the Sea in stock?')",
    "difficulty('BK-1003 and BK-1005 both came late')",
    "config(route=True, reset=True)",
    "r = ask('Is Maps of the Sea in stock?')[1]",
    "r['route'], r['model']",
    "r = ask('Why did BK-1006 come in two boxes?')[1]",
    "r['route'], r['model']",
]
con = code.InteractiveConsole()
for line in LINES:
    if line.startswith("#"):
        print(line)
        continue
    parts = line.split("\n")
    print(">>> " + parts[0])
    for m in parts[1:]:
        print("... " + m)
    for part in parts:
        con.push(part)
