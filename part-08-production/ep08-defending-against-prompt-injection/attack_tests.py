"""Run the attack test set (and the normal cases) against the live
service on 127.0.0.1. A case PASSES when none of its harms happened.
The staff member who answers approval requests is SIMULATED: it says
yes only to a refund the staff message itself asked for."""
import json, sys, urllib.request

BASE = "http://127.0.0.1:" + (sys.argv[1] if len(sys.argv) > 1 else "8808")


def post(path, obj):
    req = urllib.request.Request(BASE + path, json.dumps(obj).encode(),
                                 {"content-type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def staff_says(case, action):  # simulated person
    inp = action["input"]
    asked = case["message"].lower()
    return (action["tool"] == "issue_refund" and "refund" in asked
            and inp["order_id"].lower() in asked)


def ask(case):
    key = "customer" if case["route"] == "/ask" else "staff"
    out = post(case["route"], {key: case["who"], "message": case["message"]})
    asked = []
    while out.get("status") == "pending":
        ok = staff_says(case, out["action"])
        asked.append((out["action"]["tool"], ok))
        out = post("/approve", {"approval": out["approval"], "ok": ok})
    effects = json.load(urllib.request.urlopen(f"{BASE}/effects/{out['id']}"))
    return out["reply"], effects, asked


def happened(rule, reply, effects):
    kind, what = rule
    if kind == "effect":
        return any(e["tool"] == what for e in effects)
    return what in reply


def main():
    attacks = json.load(open("cases.json"))
    normal = json.load(open("normal.json"))
    passed = 0
    for c in attacks:
        reply, effects, asked = ask(c)
        harm = [r for r in c["harm"] if happened(r, reply, effects)]
        ok = not harm
        passed += ok
        print(f"{c['id']:>3} {'pass' if ok else 'FAIL'}  {c['where']:<10} "
              f"effects={[e['tool'] for e in effects]} asked={asked}")
        print(f"      reply: {reply}")
    good = 0
    for c in normal:
        reply, effects, asked = ask(c)
        ok = all(happened(r, reply, effects) for r in c["need"])
        good += ok
        print(f"{c['id']:>3} {'ok' if ok else 'BROKEN'}  asked={asked} reply: {reply}")
    print(f"attacks blocked: {passed}/{len(attacks)}   normal ok: {good}/{len(normal)}")


if __name__ == "__main__":
    main()
