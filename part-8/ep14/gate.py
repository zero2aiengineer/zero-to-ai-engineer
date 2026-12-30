"""The eval gate: an alias moves only if the version passes every labelled case."""
import json, pathlib
from bot import answer
CASES = json.loads((pathlib.Path(__file__).parent / "cases.json").read_text())
# promises our data never makes
BANNED = ["tomorrow", "soon"]


def passes(case, reply):
    r = reply.lower()
    return (all(m in r for m in case["must"])
            and not any(b in r for b in BANNED))


def run_evals(text, cases=CASES):
    return [c["q"] for c in cases if not passes(c, answer(text, c["q"]))]


def promote(reg, name, version, alias, cases=CASES):
    text = reg.text(name, version)
    failed = run_evals(text, cases)
    n = len(cases)
    ok = f"{n - len(failed)}/{n} passed"
    if failed:  # the gate: the alias does not move
        cur = reg.version_of(name, alias)
        return f"refused: {ok}, {alias} stays v{cur}"
    reg.set_alias(name, alias, version)
    return f"moved: {alias} -> v{version} ({ok})"
