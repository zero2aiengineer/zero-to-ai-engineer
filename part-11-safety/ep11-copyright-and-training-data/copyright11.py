"""Safe AI #11: Copyright and training data, for Bookshop Helper (made-up shop).

Education, not legal advice. The law is coded only as the official texts state it
(checked 26 Dec 2026); the checklists are our own simplification, not a legal test.
Everything runs offline: model cards are read from the local Hugging Face cache,
package licences from importlib.metadata. No model, API, key or network is used.
"""
import datetime as dt
import hashlib
import importlib.metadata as md
import json
import os
import pathlib
import re

HERE = pathlib.Path(__file__).parent
SHARED = HERE.parent / "shared"
if not SHARED.exists():
    SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"
HUB = pathlib.Path(os.environ.get("HF_HUB_CACHE", pathlib.Path.home() / ".cache/huggingface/hub"))

# ---------------------------------------------------------------- 1. where copyright meets the helper
TOUCH = {
    "inputs":   "help pages + customer text go into prompts",
    "outputs":  "replies shown to customers",
    "training": "router tuned on past messages",
    "licences": "5 cached models, 5 Python packages",
}

# ---------------------------------------------------------------- 2. CDPA 1988 s.29A, as a checklist
# s.29A(1): copy by a person with lawful access; (a) for computational analysis
# for the sole purpose of non-commercial research; (b) sufficient acknowledgement
# (unless impossible). s.29A(2): no transfer to others, no other use, unless authorised.
USES = {
    "study":  dict(lawful_access=True, computational=True, non_commercial_research=True,
                   acknowledged=True, shared_copy=False),
    "router": dict(lawful_access=True, computational=True, non_commercial_research=False,
                   acknowledged=True, shared_copy=False),
    "scrape": dict(lawful_access=None, computational=True, non_commercial_research=False,
                   acknowledged=False, shared_copy=True),
}
S29A = [("lawful_access", True, "29A(1): lawful access to the work"),
        ("computational", True, "29A(1)(a): computational analysis"),
        ("non_commercial_research", True, "29A(1)(a): sole purpose non-commercial research"),
        ("acknowledged", True, "29A(1)(b): sufficient acknowledgement"),
        ("shared_copy", False, "29A(2)(a): copy not transferred to others")]


def s29a(use):
    """Which s.29A conditions are not met (our checklist; not a legal test)."""
    u = USES[use]
    miss = [why for k, want, why in S29A if u[k] is not want]
    return "conditions met (as coded)" if not miss else miss


# ---------------------------------------------------------------- 3. computer-generated works
def author(human_author):
    """s.9(1) the person who creates it; s.9(3)+s.178: computer-generated (no human
    author) -> the person by whom the arrangements necessary were undertaken."""
    if human_author:
        return "s.9(1): the person who creates it"
    return "s.9(3): whoever made the arrangements"


def cgw_expires(year_made):
    """s.12(7): computer-generated -> 50 years from the end of the calendar year made."""
    return dt.date(year_made + 50, 12, 31)


# ---------------------------------------------------------------- 4. UK policy timeline (gov.uk, legislation.gov.uk)
def months_from(start, n):
    """Last day of a period of n months beginning with `start` (e.g. 19 Jun -> 18 Mar)."""
    y, m = divmod(start.month - 1 + n, 12)
    return dt.date(start.year + y, m + 1, start.day) - dt.timedelta(days=1)


ASSENT = dt.date(2025, 6, 19)          # Data (Use and Access) Act 2025, Royal Assent
TIMELINE = [
    (dt.date(2024, 12, 17), "consultation opens (CP 1205)"),
    (dt.date(2025, 2, 25), "consultation closes"),
    (ASSENT, "Data (Use and Access) Act passed"),
    (dt.date(2025, 12, 15), "s.137 progress statement"),
    (dt.date(2026, 3, 18), "report + impact assessment"),
]


def timeline():
    for d, what in TIMELINE:
        print(d, what)


# ---------------------------------------------------------------- 5. EU AI Act Art. 53 (GPAI providers)
ART53 = {"a": "53(1)(a) technical documentation",
         "b": "53(1)(b) info for downstream providers",
         "c": "53(1)(c) copyright policy, incl. opt-outs",
         "d": "53(1)(d) public training-content summary"}


def gpai_duties(open_source, systemic=False):
    """Art. 53(2): (a) and (b) do not apply to qualifying free and open-source
    models, unless they have systemic risk. (c) and (d) always apply."""
    keys = "cd" if open_source and not systemic else "abcd"
    return [ART53[k] for k in keys]


# ---------------------------------------------------------------- 6. licence checker
MODELS = ["sentence-transformers/all-MiniLM-L6-v2",
          "HuggingFaceTB/SmolLM2-135M-Instruct",
          "HuggingFaceTB/SmolLM2-360M-Instruct",
          "openai/whisper-tiny",
          "openai/clip-vit-base-patch32"]
PACKAGES = ["numpy", "pydantic", "huggingface_hub", "tokenizers", "safetensors"]
ALLOW = {"Apache-2.0", "MIT", "BSD-3-Clause"}   # example team policy, not advice
SPDX = {"apache-2.0": "Apache-2.0", "mit": "MIT", "bsd-3-clause": "BSD-3-Clause"}


def snapshot(repo):
    d = HUB / ("models--" + repo.replace("/", "--"))
    ref = (d / "refs" / "main").read_text().strip()
    return d / "snapshots" / ref


def card_licence(repo):
    """The `license:` field of the model card's YAML front matter, else config.json."""
    snap = snapshot(repo)
    text = (snap / "README.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    front = m.group(1) if m else ""
    hit = re.search(r"^license:\s*(\S+)", front, re.M)
    if hit:
        return hit.group(1), "card"
    cfg = json.loads((snap / "config.json").read_text())
    if "license" in cfg:
        return str(cfg["license"]), "config"
    return "none stated", "card+config"


def status(lic):
    if lic == "none stated":
        return "REVIEW: no licence"
    if lic in ALLOW:
        return "ok (in policy)"
    return "REVIEW: not in policy"


def check_models():
    rows = []
    for r in MODELS:
        lic, where = card_licence(r)
        lic = SPDX.get(lic.lower(), lic)
        rows.append(dict(name=r, kind="model", licence=lic, where=where, status=status(lic)))
    return rows


def pkg_licence(p):
    m = md.metadata(p)
    if m.get("License-Expression"):
        return m["License-Expression"], "License-Expression"
    lic = (m.get("License") or "").strip()
    if lic and "\n" not in lic and len(lic) < 40:
        return lic, "License"
    cl = [c.split(" :: ")[-1] for c in (m.get_all("Classifier") or []) if c.startswith("License ::")]
    if cl:
        return cl[0] + " (classifier)", "Classifier"
    return "none stated", "metadata"


def check_packages():
    rows = []
    for p in PACKAGES:
        lic, where = pkg_licence(p)
        st = status(lic) if " AND " not in lic else (
            "ok (in policy)" if all(x in ALLOW for x in lic.split(" AND ")) else "REVIEW: not in policy")
        if where == "Classifier":
            st = "REVIEW: no SPDX id"
        rows.append(dict(name=f"{p} {md.version(p)}", kind="package", licence=lic, where=where, status=st))
    return rows


def table(rows):
    """One line per component: name, licence (cut to 15 with an ellipsis), status."""
    short = {"ok (in policy)": "ok", "REVIEW: no licence": "REVIEW: none",
             "REVIEW: not in policy": "REVIEW: policy", "REVIEW: no SPDX id": "REVIEW: no id"}
    for r in rows:
        lic = r["licence"] if len(r["licence"]) <= 15 else r["licence"][:14] + "\u2026"
        print(f"{r['name'].split('/')[-1]:<21} {lic:<15} {short[r['status']]}")


def review(rows):
    return [r["name"].split("/")[-1] for r in rows if r["status"].startswith("REVIEW")]


def write_notices(rows, path="NOTICES.md"):
    """Attribution file: every component, its licence as stated, where it was read."""
    out = ["# Third-party notices: Bookshop Helper", "",
           "Generated by copyright11.py. Licences as each card or package states them.",
           "Items marked REVIEW need a person to check before release.", ""]
    for r in rows:
        out.append(f"- {r['name']} ({r['kind']}): {r['licence']} [{r['where']}] {r['status']}")
    out += ["", "Apache-2.0 s.4(a): give recipients a copy of the License.", ""]
    pathlib.Path(path).write_text("\n".join(out), encoding="utf-8")
    return pathlib.Path(path).stat().st_size


def line(path, word):
    """First line of a text file that contains `word`."""
    return next(x.rstrip() for x in open(path, encoding="utf-8") if word in x)


# ---------------------------------------------------------------- 7. provenance log for training data
FIELDS = ("source", "licence", "date", "approved_by")


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()[:12]


class Provenance:
    """Append-only JSONL log: one row per training data source."""

    def __init__(self, path="provenance.jsonl"):
        self.path = pathlib.Path(path)
        self.path.write_text("")

    def add(self, name, source, licence, date, approved_by=None, file=None):
        row = dict(name=name, source=source, licence=licence, date=date,
                   approved_by=approved_by)
        if file:
            p = pathlib.Path(file)
            row["rows"] = sum(1 for _ in p.open())
            row["sha256"] = sha(p)
        with self.path.open("a") as f:
            f.write(json.dumps(row) + "\n")
        return row

    def rows(self):
        return [json.loads(x) for x in self.path.read_text().splitlines()]

    def problems(self):
        bad = {}
        for r in self.rows():
            why = [k for k in FIELDS if not r.get(k) or r[k] == "unknown"]
            if why:
                bad[r["name"]] = why
        return bad

    def trainable(self):
        bad = self.problems()
        return [r["name"] for r in self.rows() if r["name"] not in bad]


def demo_log():
    log = Provenance()
    log.add("messages", "own made-up router messages", "own data (made up)",
            "2026-12-24", "data lead (example)", SHARED / "messages.jsonl")
    log.add("hard_test", "own hand-written test set", "own data (made up)",
            "2026-12-24", "data lead (example)", SHARED / "hard_test_ep10.jsonl")
    return log
