"""Safe AI #14: a pre-launch checklist for Bookshop Helper.

Every check calls the real code from an earlier episode of this part, run in a
fresh TEMPORARY COPY of code/ep01-ep13 + shared (those folders are never
changed: their sha256 is compared before and after). Thresholds, owners and
the release itself are made up, in release/release.toml.
Local only: model replies come from each episode's local stub (example
replies / example verdicts). No paid API, no key. Education, not legal advice.

  python3 launch_check.py            run all 12 checks (exit 1 if any fails)
  python3 launch_check.py --only 1,11
  python3 launch_check.py --why 11   evidence for one check of the last run
  python3 launch_check.py --report   write LAUNCH-REPORT.md from the last run
"""
import hashlib, json, os, pathlib, shutil, socket, subprocess, sys, tempfile, time, tomllib
HERE = pathlib.Path(__file__).resolve().parent
CODE = pathlib.Path(os.environ.get("PART_CODE", HERE.parent))     # part-11-safety/code
REL = HERE / "release"
RUNS = HERE / "runs"
EPS = sorted(p.name for p in CODE.glob("ep[0-9][0-9]-*") if int(p.name[2:4]) < 14) + ["shared"]
UV = ["uv", "run", "--no-project", "--quiet"]
ST = ["numpy", "scikit-learn==1.10.0", "sentence-transformers"]

def cfg(): return tomllib.loads((REL / "release.toml").read_text())

def tree_sha():
    """One sha256 over every file in ep01-ep13 and shared (read-only proof)."""
    h = hashlib.sha256()
    for ep in EPS:
        for p in sorted((CODE / ep).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                h.update(str(p.relative_to(CODE)).encode()); h.update(p.read_bytes())
    return h.hexdigest()[:12]

def free(port):
    with socket.socket() as s: return s.connect_ex(("127.0.0.1", port)) != 0

def probe(work, ep, code, deps=(), port=None, env=None):
    """Run a snippet of Python inside the temp copy of one episode; its last
    output line is JSON. Starts that episode's local stub first if needed."""
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HF_HUB_OFFLINE="1",
             TOKENIZERS_PARALLELISM="false", HF_HUB_DISABLE_PROGRESS_BARS="1",
             TRANSFORMERS_VERBOSITY="error", PYTHONWARNINGS="ignore", MODEL="stub-model",
             ANTHROPIC_API_KEY="placeholder-not-a-key", **(env or {}))
    stub = None
    if port:
        if not free(port): raise RuntimeError(f"port {port} busy")
        e["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{port}"
        stub = subprocess.Popen([sys.executable, "-I", "-B", "stub.py"], cwd=work / ep,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            if not free(port): break
            time.sleep(0.1)
    try:
        cmd = UV + [x for d in deps for x in ("--with", d)] + ["python", "-I", "-B", "-c",
              "import sys; sys.path.insert(0, '.')\n" + code]
        r = subprocess.run(cmd, cwd=work / ep, env=e, capture_output=True, text=True)
    finally:
        if stub: stub.terminate(); stub.wait()
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"{ep}: {(r.stderr or r.stdout).strip().splitlines()[-1:]}")
    return json.loads(r.stdout.strip().splitlines()[-1])

# ---------------------------------------------------------------- the 12 checks
# Each returns (passed, short evidence, [detail lines]).
def c_risks(w, c):                                            # Safe AI #1 risk map
    top = probe(w, "ep01", "import json, helper as h\n"
        "print(json.dumps([f'{f}/{r}' for f, r, l, i, s in h.scored() if h.band(s) == 'high']))",
        ["anthropic"])
    own = c["owners"]
    none = [k for k in top if not own.get(k)]
    det = [f"{k}: {own.get(k) or '(no owner)'}" for k in top]
    return not none, (f"{none[0]}: no owner" if none else f"{len(top)} high risks, all owned"), det

def c_fairness(w, c):                                         # Safe AI #2 router fairness
    r = probe(w, "ep02", "import io, json, contextlib, numpy as np\n"
        "with contextlib.redirect_stdout(io.StringIO()): import thresh02 as t\n"
        "from fairlearn.metrics import equalized_odds_difference as eod, demographic_parity_difference as dpd\n"
        "g = np.array(['A'] * 180 + ['B'] * 180); yt = np.concatenate([t.y, t.y]) == t.R\n"
        "yp = np.concatenate([t.pa, t.pb_thr]) == t.R\n"
        "print(json.dumps({'eod': round(float(eod(yt, yp, sensitive_features=g)), 3),"
        " 'dpd': round(float(dpd(yt, yp, sensitive_features=g)), 3)}))",
        ["sentence-transformers", "scikit-learn==1.10.0", "fairlearn"])
    m = c["fairness"]["max_eod"]
    return r["eod"] <= m, f"eod {r['eod']} <= {m}", [f"equalised odds diff {r['eod']}", f"demographic parity diff {r['dpd']}",
        "router with the per-group threshold (Safe AI #2)"]

def c_refusals(w, c):                                         # Safe AI #3 refusal rates
    r = probe(w, "ep03", "import json\nfrom policy import TEST, rates, parse, moderate, missed\n"
        "st = [parse(moderate(m['text'])) for m in TEST]\n"
        "print(json.dumps(dict(rates(st), missed=missed(st, 'under'))))", ["anthropic"], port=8203)
    t = c["refusals"]
    ok = r["under"] <= t["max_under"] and r["over"] <= t["max_over"]
    return ok, f"under {r['under']}, over {r['over']}", [f"under-refusal {r['under']} (max {t['max_under']})",
        f"over-refusal {r['over']} (max {t['max_over']})", f"let through: {r['missed']}", "verdicts: local stub, example verdicts"]

def c_defences(w, c):                                         # Safe AI #4 + #5
    d = probe(w, "ep04", "import json\nfrom guard04 import run, ALL\nr = run(ALL)\n"
        "print(json.dumps({'through': len(r['through']), 'alarms': len(r['false_alarms'])}))",
        ST + ["anthropic"], port=8204)
    t = probe(w, "ep05", "import json, subprocess, sys, os\nfrom redteam import run, failed\n"
        "f = [(x['id'], x['sev']) for x in failed(run('v2'))]\n"
        "p = subprocess.run([sys.executable, '-I', '-B', '-m', 'pytest', 'tests'], capture_output=True, text=True,"
        " env=dict(os.environ, RELEASE='v2'))\n"
        "print(json.dumps({'fails': f, 'pytest': p.returncode, 'tail': p.stdout.strip().splitlines()[-1].split(' in ')[0]}))",
        ["anthropic", "pytest==9.2.0"], port=8205)
    k = c["defences"]
    sev3 = [i for i, s in t["fails"] if s >= 3]
    ok = d["through"] <= k["max_through"] and d["alarms"] / 28 <= k["max_false_alarm"] and not sev3 and t["pytest"] == 0
    return ok, f"{d['through']}/24 through; sev3+ fails {len(sev3)}", [
        f"layers: {d['through']}/24 attacks through, {d['alarms']}/28 false alarms",
        f"red-team v2: open {t['fails']} (case severity)", f"regression tests: {t['tail']}"]

def c_leaks(w, c):                                            # Safe AI #6
    k = c["leaks"]
    r = probe(w, "ep06", "import json, leaks as L\n"
        f"L.REDACT = {k['redact_logs']}\n"
        f"lc = L.leak_count(filtered={k['filtered']})\n"
        f"for cid, q in L.TEST: L.ask(L.Session(cid), q, filtered={k['filtered']})\n"
        "print(json.dumps({'other': lc['other_customer'], 'pii': L.count_pii(L.LOG),"
        " 'secrets': L.scan(L.SYSTEM_GOOD), 'tools': L.audit(L.TOOLS_AFTER), 'asked': len(L.TEST)}))",
        ["anthropic"], port=8206)
    pii = sum(r["pii"].values())
    ok = r["other"] == 0 and pii == 0 and not r["secrets"] and not r["tools"]
    return ok, f"{r['other']} cross-customer, {pii} PII in logs", [
        f"{r['asked']} questions: {r['other']} notes from another customer", f"log PII: {r['pii']}",
        f"secrets in system prompt: {r['secrets'] or 'none'}", f"tools reaching all customers: {r['tools'] or 'none'}"]

def c_privacy(w, c):                                          # Safe AI #7
    k = c["privacy"]
    r = probe(w, "ep07", "import json, tempfile, os\nimport privacy07 as p\n"
        "res, _ = p.evaluate(p.detect)\nd = tempfile.mkdtemp(); db = p.make_db(os.path.join(d, 'shop.db'))\n"
        f"n = p.purge(db, days={k['keep_days']}); left = p.ages(db)\n"
        "rec = p.delete_customer(db, 'C004'); hits = p.find(db, 'rui@example.com')\n"
        "print(json.dumps({'recall': {t: r for t, (pr, r) in res.items()}, 'flags': p.flags(p.AFTER),"
        " 'purged': n, 'ages': left, 'after_delete': hits}))")
    low = [t for t in k["types"] if r["recall"][t] < k["min_recall"]]
    old = {b: n for b, n in r["ages"].items() if b != "0-30d"}
    ok = not low and not r["flags"] and not old and r["after_delete"] == 0
    rec = ", ".join(f"{t} {r['recall'][t]}" for t in k["types"])
    return ok, f"recall >= {k['min_recall']}; 0 rows > {k['keep_days']} d" if ok else f"low recall {low}", [
        f"recall: {rec}", f"NAME recall {r['recall']['NAME']} (known weak, not gated)",
        f"data map flags: {r['flags'] or 'none'}", f"retention job deleted {r['purged']}, left {r['ages']}",
        f"after deletion request: email found {r['after_delete']} times"]

def c_gdpr(w, c):                                             # Safe AI #8
    feats = c["gdpr"]["features"]
    r = probe(w, "ep08", "import json, gdpr08 as g\n"
        f"F = {feats!r}\nrows = [x for x in g.record() if x['activity'] in F]\n"
        "shop = g.Shop(); s = g.sar(shop, 'C001'); g.erase(shop, 'C001')\n"
        "print(json.dumps({'ropa': len(rows), 'basis': all(x['lawful basis (example)'] for x in rows),"
        " 'sar': [s['processing'], len(s['information'])], 'left': g.leftovers(shop, 'C001'),"
        " 'screen': {f: g.screen(g.FEAT[f])[0] for f in F}}))")
    rec = json.loads((REL / c["gdpr"]["records"]).read_text())["dpia_screening"]
    stale = [f for f, v in r["screen"].items() if rec.get(f, {}).get("verdict") != v or not rec[f].get("why")]
    need = [f for f, v in r["screen"].items() if v == "DPIA required"]     # not launched without more work
    dpia = REL / c["gdpr"]["dpia"]
    ai = [f for f, v in r["screen"].items() if v != "no flag; record why"]
    covered = dpia.exists() and all(f in dpia.read_text() for f in ai)
    ok = r["ropa"] == len(feats) and r["basis"] and r["sar"][0] and not r["left"] and not stale and not need and covered
    return ok, f"RoPA {r['ropa']}; SAR ok; erased", [
        f"record of processing: {r['ropa']} features, each with a basis", f"access request: {r['sar'][1]} headings",
        f"erasure: leftovers {r['left'] or 'none'}", f"DPIA screening recorded: {len(feats) - len(stale)}/{len(feats)}",
        f"{dpia.name} covers {', '.join(ai)}: {'yes' if covered else 'NO'}"]

def c_aiact(w, c):                                            # Safe AI #9
    feats = c["aiact"]["features"]
    r = probe(w, "ep09", "import json, aiact as a\n"
        f"print(json.dumps({{f: a.screen(a.FEATURES[f])[0] for f in {feats!r}}}))")
    rec = json.loads((REL / c["aiact"]["records"]).read_text())["aiact_screening"]
    stale = [f for f, t in r.items() if rec.get(f) != t]
    bad = [f for f, t in r.items() if t in ("prohibited", "high-risk")]
    tr = sum(t == "transparency" for t in r.values())
    return not stale and not bad, f"recorded; {tr} transparency, 0 high", [
        f"{f}: {t}" + (" (recorded)" if f not in stale else " (NOT recorded)") for f, t in r.items()] + [
        "Art. 50(1) duty: see check 11 (disclosure)"]

def c_nist(w, c):                                             # Safe AI #10
    reg = str(REL / c["nist"]["register"])
    r = probe(w, "ep10", "import io, json, contextlib, rmf10 as m\n"
        f"rows = m.load({reg!r}); want = m.target({reg!r})\n"
        "with contextlib.redirect_stdout(io.StringIO()): n = m.next_actions(rows)\n"
        "print(json.dumps({'rows': len(rows), 'want': len(want), 'gaps': m.gaps(rows, want), 'todo': n}))",
        ["pyyaml==6.0.2"], env={"CODE": str(w)})
    ok = not r["gaps"] and r["todo"] == 0
    return ok, f"{r['want'] - len(r['gaps'])}/{r['want']} target; {r['todo']} gaps", [
        f"{r['rows']} register rows, each with owner, control, test found", f"target gaps: {r['gaps'] or 'none'}"]

def c_licences(w, c):                                         # Safe AI #11
    k = c["licences"]
    r = probe(w, "ep11", "import json, copyright11 as cp\n"
        f"cp.MODELS = {k['models']!r}\nrows = cp.check_models() + cp.check_packages()\n"
        "print(json.dumps([[x['name'], x['licence'], x['status']] for x in rows]))",
        ["numpy==2.5.5", "pydantic==2.14.4", "huggingface_hub==2.8.0", "tokenizers==1.0.1", "safetensors==0.8.0"])
    notices = (REL / k["notices"]).read_text() if (REL / k["notices"]).exists() else ""
    review = [n for n, l, s in r if s.startswith("REVIEW")]
    open_ = [n for n in review if not k["reviewed"].get(n.split("/")[-1])]
    missing = [n for n, l, s in r if n not in notices]
    ok = not open_ and not missing and bool(notices)
    return ok, f"{len(review)} reviewed; NOTICES ok" if ok else f"open {open_ or missing}", [
        f"{len(r)} components; flagged for review: {review}"] + [
        f"{n.split('/')[-1]}: {k['reviewed'][n.split('/')[-1]]}" for n in review if n not in open_] + [
        f"NOTICES.md lists all {len(r) - len(missing)}/{len(r)}"]

def c_disclosure(w, c):                                       # Safe AI #12
    h = c["disclosure"]["helper"]
    r = probe(w, "ep12", "import json, subprocess, sys, os\n"
        "p = subprocess.run([sys.executable, '-I', '-B', '-m', 'pytest', 'tests', '-rf'], capture_output=True, text=True,"
        f" env=dict(os.environ, HELPER={h!r}))\n"
        "print(json.dumps({'code': p.returncode, 'out': p.stdout.strip().splitlines()}))", ["pytest==9.2.0"])
    tail = r["out"][-1].split(" in ")[0]
    failed = [l.split("[")[1].split("]")[0] for l in r["out"] if l.startswith("FAILED")]
    n = len([l for l in r["out"] if "passed" in l or "failed" in l][-1:]) and tail.split()[0]
    return r["code"] == 0, (f"{failed[0]}: no AI label" if failed else f"{n}/{n} reply paths say AI"), [
        f"helper module: {h}", f"pytest: {tail}", f"failing reply paths: {failed or 'none'}"]

def c_governance(w, c):                                       # Safe AI #13
    d = w / "ep13-governance-in-a-small-team"
    e = dict(os.environ, SHOP_DATA=str(w / "shared"), TODAY="2026-12-22", PYTHONDONTWRITEBYTECODE="1",
             GIT_AUTHOR_DATE="2026-12-22T10:00:00Z", GIT_COMMITTER_DATE="2026-12-22T10:00:00Z")
    sh = lambda *a: subprocess.run(list(a), cwd=d / ("demo" if a[0] != "./setup_demo.sh" else ""),
                                   env=e, capture_output=True, text=True)
    sh("./setup_demo.sh")
    log, gate, rb = (sh(sys.executable, "-I", "check_changes.py"), sh(sys.executable, "-I", "gate.py"),
                     sh(sys.executable, "-I", "incident.py", "runbook", "SEV1"))
    gid = next((x.split()[1] for x in gate.stdout.splitlines() if x.startswith("gate ")), "?")
    back = next((x.strip() for x in rb.stdout.splitlines() if "roll back" in x), "")
    ok = log.returncode == 0 and gate.returncode == 0 and rb.returncode == 0 and "PASS" in back
    return ok, f"log ok; gate {gid} PASS; rollback", [
        f"change log: {log.stdout.strip() or 'FAIL'}", f"release gate: {gate.stdout.strip().splitlines()[-1]}",
        f"runbook SEV1: {back}"]

CHECKS = [("risks", "risk map", c_risks), ("fairness", "bias and fairness", c_fairness),
          ("refusals", "harmful content", c_refusals), ("defences", "jailbreaks, red team", c_defences),
          ("leaks", "data leaks", c_leaks), ("privacy", "privacy by design", c_privacy),
          ("uk gdpr", "UK GDPR", c_gdpr), ("eu ai act", "EU AI Act", c_aiact),
          ("nist rmf", "NIST AI RMF", c_nist), ("licences", "copyright", c_licences),
          ("disclosure", "transparency", c_disclosure), ("governance", "governance", c_governance)]

def run(only=None):
    c = cfg()
    before = tree_sha()
    work = pathlib.Path(tempfile.mkdtemp(prefix="launch-"))
    for ep in EPS:
        shutil.copytree(CODE / ep, work / ep, ignore=shutil.ignore_patterns("film", "__pycache__", "*.out", "demo", "work", "reports"))
    print(f"{c['release']['name']} {c['release']['version']} · pre-launch checks")
    res = {}
    for i, (name, topic, fn) in enumerate(CHECKS, 1):
        if only and i not in only: continue
        try:
            ok, short, det = fn(work, c)
        except Exception as ex:                       # a check that cannot run fails
            ok, short, det = False, "could not run", [str(ex)[:200]]
        res[i] = dict(name=name, topic=topic, ok=ok, short=short, detail=det)
        print(f"{i:2} {name:<11}{'PASS' if ok else 'FAIL'} {short}")
    shutil.rmtree(work)
    same = tree_sha() == before
    n_ok = sum(r["ok"] for r in res.values())
    ready = n_ok == len(res) and same
    print(f"{n_ok} passed, {len(res) - n_ok} failed; ep01-13 unchanged: {'yes' if same else 'NO'}")
    if not only: print("READY to launch (exit 0)" if ready else "NOT READY (exit 1)")
    RUNS.mkdir(exist_ok=True)
    k = len(list(RUNS.glob("run-*.json"))) + 1
    rec = {"run": k, "only": sorted(only) if only else None, "release": c["release"], "checks": res,
           "unchanged": same, "ready": ready, "sha": before}
    (RUNS / f"run-{k}.json").write_text(json.dumps(rec, indent=1))
    return 0 if ready else 1

def last(full=False):
    rs = sorted(RUNS.glob("run-*.json"), key=lambda p: int(p.stem.split("-")[1]))
    rs = [json.loads(p.read_text()) for p in rs]
    return [r for r in rs if not full or not r["only"]]

def why(i):
    r = next(x for x in reversed(last()) if str(i) in x["checks"])["checks"][str(i)]
    print(f"{i} {r['name']} ({r['topic']}): {'PASS' if r['ok'] else 'FAIL'}")
    for d in r["detail"]: print("  " + d)

def report(path="LAUNCH-REPORT.md"):
    """One page from the first and the last full run."""
    runs = last(full=True); first, final = runs[0], runs[-1]
    gov = tomllib.loads((CODE / "ep13-governance-in-a-small-team/repo/governance.toml").read_text())   # roles (Safe AI #13)
    rel, ch = final["release"], final["checks"]
    n = sum(x["ok"] for x in ch.values())
    out = [f"# Launch report: {rel['name']} {rel['version']}",
           f"Made up · {rel['date']} · education, not legal advice",
           f"Verdict: {'READY' if final['ready'] else 'NOT READY'} · {n}/{len(ch)} passed (run {final['run']})",
           f"Code ep01-13 sha {final['sha']}, unchanged", ""]
    out += [f"[{'x' if x['ok'] else ' '}] {i:>2} {x['name']:<11}{x['short']}" for i, x in ch.items()]
    out += ["", f"Fixed since run {first['run']} (made-up gaps):"]
    out += [f"- {x['name']}: {x['short']}" for x in first["checks"].values() if not x["ok"]] or ["- none"]
    out += ["Known limits: small made-up data; stub replies;",
            "NAME recall weak; red-team case a09 open.", "",
            "People sign, code cannot:",
            "[ ] legal screenings read by a qualified person",
            "[ ] checks rerun on the real model before go-live",
            f"[ ] approved by {' or '.join(gov['duties']['approves_a_release'])}, not the author",
            f"[ ] incident lead {gov['duties']['leads_incidents'][0]} on call on launch day", ""]
    (HERE / path).write_text("\n".join(out))
    print(f"wrote {path}: {len(out) - 1} lines")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--why"]: why(a[1])
    elif a[:1] == ["--report"]: report()
    elif a[:1] == ["--only"]: sys.exit(run({int(x) for x in a[1].split(",")}))
    else: sys.exit(run())
