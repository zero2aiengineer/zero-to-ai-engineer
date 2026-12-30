"""Write card.md for Bookshop Helper: hand-written parts from card_meta.json,
the rest read from the files the system really runs on."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datetime, inspect, json, os, pathlib, re
from registry import Registry

HERE = pathlib.Path(__file__).parent
SHOP = pathlib.Path(os.environ["SHOP_DIR"])
EV = HERE / "evidence"


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def front(p):
    head = p.read_text().split("---", 2)[1]
    return dict(l.split(": ", 1) for l in head.strip().splitlines())


def data_lines():
    pages = [front(p) for p in sorted((SHOP / "help").glob("*.md"))]
    live = [m for m in pages if m.get("status") != "archived"
            and m.get("audience") != "staff"]
    import sys; sys.path.insert(0, str(SHOP))
    import shop
    tools = [n for n, f in inspect.getmembers(shop, inspect.isfunction)
             if not n.startswith("_")]
    orders = json.loads((SHOP / "orders.json").read_text())
    return [f"help pages: {len(live)} of {len(pages)}"
            " (archived, staff skipped)",
            f"tools: {', '.join(tools)}",
            f"orders: {len(orders)}, each tied to a customer id"]


def evals():
    ev = (EV / "evals_ep17.out").read_text()
    ver = re.search(r"on (help-v\d+)", ev).group(1)
    rate = re.search(r"pass rate: (\d+/\d+)", ev).group(1)
    g = (EV / "guardrail_ep06.out").read_text()
    n = dict(re.findall(r"(TP|FP|FN|TN)=(\d+)", g))
    fp = f"{n['FP']}/{int(n['FP']) + int(n['TN'])}"
    fn = f"{n['FN']}/{int(n['FN']) + int(n['TP'])}"
    inj = re.search(r"attacks blocked: (\d+/\d+)", last_run()).group(1)
    return ver, [f"returns evals: {rate} on {ver} (Production #17)",
                 f"input guard: false pos {fp}, false neg {fn} (#6)",
                 f"injection: {inj} blocked, all layers on (#8)"]


def last_run():
    runs = (EV / "injection_ep08.out").read_text()
    return runs.split("===== layers: ")[-1]  # all five layers on


def limits():
    g = (EV / "guardrail_ep06.out").read_text().splitlines()
    missed = [l[4:] for l in g if l.startswith("FN")]
    fails = re.findall(r"^\s*(A\d+) FAIL", last_run(), re.M)
    return ([f"guard missed: {m}" for m in missed]
            + [f"injection case {a} gets through (#8)" for a in fails])


def ops_lines():
    flags = json.loads((HERE / "flags.json").read_text())
    f = [f"flag {k}: owner {v['owner']}, expires {v['expires']}"
         for k, v in flags.items()]
    b = re.search(r'"DAILY_BUDGET_USD", "([\d.]+)"',
                  (EV / "budget_ep12.py").read_text()).group(1)
    return f + [f"budget: USD {b} a day, made up (#12)"]


def build():
    meta = json.loads((HERE / "card_meta.json").read_text())
    reg = Registry(HERE / "registry.db")
    v = reg.version_of("help", "production")
    ver, ev = evals()
    gap = [] if ver == f"help-v{v}" else [
        f"evals ran on {ver}, production is help-v{v}"]
    S = {"Intended use": meta["intended_use"],
         "Out of scope": meta["out_of_scope"],
         "Data": data_lines() + meta["data_handling"],
         "Model": [f"model: env MODEL = {os.environ['MODEL']}",
                   f"prompt: help-v{v} (registry alias production)",
                   f"see also: {meta['provider_card']}"],
         "Evals": ev,
         "Known limits": gap + limits() + meta["known_limits"],
         "Operations": ops_lines(),
         "Owners": [f"{k}: {w}" for k, w in meta["owners"].items()],
         "Review": [f"review by: {meta['review_by']}"]}
    out = [f"# {meta['name']}: system card", f"generated: {now()}",
           "made by make_card.py; do not edit by hand"]
    for h, lines in S.items():
        out += ["", f"## {h}"] + [f"- {l}" for l in lines]
    return "\n".join(out) + "\n"


def section(card, name):
    part = card.split(f"## {name}\n", 1)[1]
    print(f"## {name}\n" + part.split("\n\n", 1)[0])


if __name__ == "__main__":
    (HERE / "card.md").write_text(build())
    print("wrote card.md")
