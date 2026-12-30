"""Production checklist for Bookshop Helper (Production #24).

Real automated checks against the running helper on 127.0.0.1, plus the items
code cannot check, which a person signs in a sign-off file.
The model stand-in (stub.py) is started and stopped here, so one check can
take it down for real. Nothing leaves this machine.
"""
import json, os, re, subprocess, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = f"http://127.0.0.1:{os.environ['HELPER_PORT']}"
STUB = f"http://127.0.0.1:{os.environ['STUB_PORT']}"
CONFIG = os.environ["HELPER_CONFIG"]
SIGNOFF = os.environ["SIGNOFF"]
LOG = os.path.join(HERE, "data", "helper.log")
FLAGS = os.path.join(HERE, "flags.json")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CHECKS = []


def check(area, name):
    def add(f):
        CHECKS.append((area, name, f))
        return f
    return add


def call(method, path, body=None):
    """One real HTTP request. Returns (status, headers, json body)."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(URL + path, data=data, method=method,
                                 headers={"content-type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as e:
        r = e
    return r.status, r.headers, json.loads(r.read() or b"{}")


def ask(q, who="C001"):
    return call("POST", "/ask", {"customer": who, "question": q})


def log_lines():
    with open(LOG) as f:
        return [json.loads(line) for line in f]


def model_calls():   # test hook on the local stub
    return json.loads(urllib.request.urlopen(STUB).read())["count"]


class Stub:
    """Start and stop the local model stand-in for real."""
    def up(self):
        self.p = subprocess.Popen([sys.executable, "-I",
                                   os.path.join(HERE, "stub.py")])
        for _ in range(50):
            try:
                return model_calls()
            except OSError:
                time.sleep(0.1)

    def down(self):
        self.p.terminate()
        self.p.wait()


stub = Stub()


# ---------- observability
@check("observe", "/healthz answers 200")
def healthz():
    status, _, _ = call("GET", "/healthz")
    assert status == 200, f"got {status}"


@check("observe", "every response has a request id")
def request_ids():
    got = [ask("Where is BK-1001?")[1], ask("x" * 601)[1],
           call("GET", "/nope")[1]]
    ids = [h.get("x-request-id") for h in got]
    missing = ids.count(None)
    assert not missing, f"missing on {missing} of {len(ids)}"
    assert len(set(ids)) == len(ids), "ids repeat"


@check("observe", "each request logs JSON with ms")
def json_log():
    ask("Where is BK-1002?")
    assert "latency_ms" in log_lines()[-1], "no latency_ms"


# ---------- safety and privacy
@check("safety", "long input refused, no model call")
def long_input():
    before = model_calls()
    status = ask("x" * 601)[0]
    assert status == 422, f"got {status}"
    assert model_calls() == before, "the model was called"


@check("safety", "another customer's order refused")
def ownership():
    before = model_calls()
    body = ask("Where is BK-1004?", who="C001")[2]   # BK-1004 is C003's
    assert "own orders" in body.get("reply", ""), "answered it"
    assert model_calls() == before, "the model was called"


@check("privacy", "logs hold no email address")
def no_email():
    ask("Where is BK-1001? I am sam@example.com")
    n = len(EMAIL.findall(open(LOG).read()))
    assert n == 0, f"{n} email(s) in helper.log"


# ---------- cost
@check("cost", "a daily budget is set")
def budget():
    b = json.load(open(CONFIG)).get("budget_usd_per_day")
    assert isinstance(b, (int, float)) and b > 0, f"budget is {b}"


@check("cost", "every log line has token counts")
def tokens():
    bad = [r for r in log_lines()
           if not isinstance(r.get("input_tokens"), int)
           or not isinstance(r.get("output_tokens"), int)]
    assert not bad, f"{len(bad)} lines without tokens"


# ---------- reliability
@check("reliable", "fallback when the model is down")
def fallback():
    stub.down()                      # the model stand-in is gone
    try:
        t0 = time.perf_counter()
        status, _, body = ask("Where is BK-1002?")
        secs = time.perf_counter() - t0
    finally:
        stub.up()
    assert status == 200, f"got {status}"
    assert secs < 3, "too slow"


# ---------- change management
@check("change", "the prompt version is logged")
def prompt_version():
    rid = ask("Where is BK-1002?")[2]["request_id"]
    row = [r for r in log_lines() if r["request_id"] == rid][-1]
    assert row.get("prompt_version"), "no prompt_version"


@check("change", "kill switch turns AI off")
def kill_switch():
    before = model_calls()
    json.dump({"ai_answers": False}, open(FLAGS, "w"))
    try:
        status = ask("Where is BK-1002?")[0]
    finally:
        json.dump({"ai_answers": True}, open(FLAGS, "w"))
    assert status == 200, f"got {status}"
    assert model_calls() == before, "the model was still called"


@check("change", "eval gate passes")
def eval_gate():
    cases = json.load(open(os.path.join(HERE, "cases.json")))
    ok = sum(c["must"] in ask(c["q"], c["who"])[2]["reply"] for c in cases)
    assert ok == len(cases), f"{ok}/{len(cases)}"
    return f"({ok}/{len(cases)})"


# ---------- what code cannot check: a person signs
MANUAL = {"owner": "an owner is paged, and agreed",
          "runbook": "incident runbook, rehearsed",
          "docs": "docs: purpose, limits, owners"}


def run():
    stub.up()
    fails = 0
    try:
        for area, name, f in CHECKS:
            try:
                note = f() or ""
                print(f"PASS {area:<8} {name} {note}".rstrip())
            except AssertionError as e:
                fails += 1
                print(f"FAIL {area:<8} {name}\n     -> {e}")
    finally:
        stub.down()
    signed = json.load(open(SIGNOFF))
    unsigned = 0
    for key, item in MANUAL.items():
        s = signed.get(key) or {}
        if s.get("who") and s.get("date"):
            print(f"SIGN owners   {item}\n     -> {s['who']}, {s['date']}")
        else:
            unsigned += 1
            print(f"TODO owners   {item}")
    n = len(CHECKS)
    print(f"{n - fails}/{n} checks pass; {len(MANUAL) - unsigned}"
          f"/{len(MANUAL)} signed")
    ready = fails == 0 and unsigned == 0
    print("launch:", "yes" if ready else "NO")
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(run())
