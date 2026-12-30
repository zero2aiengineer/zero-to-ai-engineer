"""Load the buyer's made-up data (built by data/make_data.py) and the shared shop files."""
import functools, json, os, pathlib, sys
PROJECT = pathlib.Path(__file__).resolve().parents[1]
DATA = PROJECT / "data"
SHARED = PROJECT.parent / "shared"
TODAY = "2026-12-24"            # the shop's fixed 'today' (shared/shop.py)
LAST_MONTH = "2026-11"

def _jsonl(p): return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]

@functools.cache
def catalogue(): return json.loads((DATA / "catalogue.json").read_text())
@functools.cache
def suppliers(): return json.loads((DATA / "suppliers.json").read_text())
@functools.cache
def sales(): return _jsonl(DATA / "sales.jsonl")
@functools.cache
def returns(): return _jsonl(DATA / "returns.jsonl")
def invoices():
    """The supplier invoices. Tests only (episode 9): RESEARCH_INVOICE_OVERLAY names a folder of test
    copies (placeholder documents) that replace invoices with the same id; unset in normal runs."""
    out = {p.stem: p.read_text() for p in sorted((DATA / "invoices").glob("*.txt"))}
    over = os.environ.get("RESEARCH_INVOICE_OVERLAY")
    if over:
        out.update({p.stem: p.read_text() for p in sorted(pathlib.Path(over).glob("*.txt")) if p.stem in out})
    return out
def book(isbn): return next(b for b in catalogue() if b["isbn"] == isbn)
def supplier(sid): return next(s for s in suppliers() if s["id"] == sid)

def shop():
    """The shared reference tools (shared/shop.py), imported without copying."""
    if str(SHARED) not in sys.path: sys.path.insert(0, str(SHARED))
    import shop as s
    return s
