"""A generic, rule-based planner that plays the model for questions nobody wrote a script for (episode 9).

Episode 8's stub replies were hand-written per task, so 20 of 20 tested the machinery, not a model.
This planner is ONE set of rules for every question: it reads the question's words, picks tools from
the tool descriptions in plan/tools.json, fills arguments, chains a follow-up call when a result gives
it a key (a genre, a supplier, a number of days), and writes the answer from the real tool results.
It never sees the expected answers.
Developed on the 20 DEV tasks (plan/evalset.jsonl) only, then frozen: research/holdout.py records this
file's sha256 with every run, so a later change shows.
What it may know (as a system prompt might tell a model): the data's months, the genres, supplier names
and codes, and book titles. Nothing else.
It is NOT a language model and it is not smart: it is a fair stand-in that lets the agent loop meet
questions it was never tuned for. Its replies are EXAMPLE REPLIES in the documented tool_use shape.
"""
import re
from .data import catalogue, suppliers, LAST_MONTH
from .evals import DECLINE

MONTHS = {"september": "2026-09", "october": "2026-10", "november": "2026-11", "december": "2026-12"}
OTHER_MONTHS = r"\b(january|february|march|april|may|june|july|august)\b|\bnext (week|month|year)\b"
NAME = {v: k.capitalize() for k, v in MONTHS.items()}
GENRES = sorted({b["genre"] for b in catalogue()})
SUP = {s["name"].lower(): s for s in suppliers()}
SUP_ID = {s["id"]: s for s in suppliers()}
TITLES = sorted((b["title"] for b in catalogue()), key=len, reverse=True)
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10}
N_RE = r"(\d+|" + "|".join(NUM) + r")"
REASONS = [("damaged", r"damage"), ("wrong_item", r"wrong[- ](item|book)"), ("changed_mind", r"changed? (their )?mind"),
           ("late", r"(arrived|came|delivered) late|late deliver")]
NOUNS = [("reason", r"\breasons?\b"), ("supplier", r"\bsupplier"), ("genre", r"\bgenres?\b"),
         ("title", r"\b(titles?|books?)\b")]
TERMS_Q = r"\b(replace|replacement|replacements|terms|how long|report damage|credit)"


def num(t): return int(t) if t.isdigit() else NUM[t]


def slots(q):
    """Everything the rules read from the question."""
    s = q.lower()
    months = [MONTHS[m] for m in re.findall(r"\b(" + "|".join(MONTHS) + r")\b", s)]
    if re.search(r"\blast month", s): months.insert(0, LAST_MONTH)
    if re.search(r"\bthis month\b|\bso far\b", s): months.insert(0, "2026-12")
    pos = [(m.start(), g) for g, pat in NOUNS for m in [re.search(pat, s)] if m]
    m = re.search(r"\b(?:top|best-selling|best selling|first)\s+" + N_RE + r"\b", s) or \
        re.search(r"\b" + N_RE + r"\s+(?:best|top)", s)
    cmp_ = re.search(r"\b(fewer than|less than|under|below)\s+(\d+)", s)
    late = re.search(r"more than (\d+) days", s)
    return dict(
        s=s, months=list(dict.fromkeys(months)) or [LAST_MONTH], named_month=bool(months),
        genre=next((g for g in GENRES if re.search(r"\b" + g, s)), None),
        sup=next((v for k, v in SUP.items() if k in s), None),
        title=next((t for t in TITLES if t.lower() in s), None),
        reason=next((r for r, pat in REASONS if re.search(pat, s)), None),
        n=num(m.group(1)) if m else 1, by=min(pos)[1] if pos else None,
        low=bool(re.search(r"\b(fewest|least|lowest|worst|smallest)\b", s)),
        below=1 if re.search(r"out of stock", s) else int(cmp_.group(2)) if cmp_ else None,
        late=int(late.group(1)) if late else None,
        window=bool(re.search(r"\b(window|limit|deadline)\b", s)),
        reorder=re.search(r"\b(re)?order\b.*?\b(\d+) (more )?copies\b", s),
        future=bool(re.search(OTHER_MONTHS, s)),
        sales=bool(re.search(r"\b(sold|sales|sell|selling|best-selling|bestselling|best seller|top \w+)", s)),
        returns=bool(re.search(r"\breturn|\b(came|come|sent|went) back\b", s)),
        stock=bool(re.search(r"\bstock\b|\bleft\b|\bon hand\b", s)),
        invoice=bool(re.search(r"\binvoice|\bspen[dt]\b|\bcome to\b|\bbill", s)),
        terms=bool(re.search(TERMS_Q, s)),
        help=bool(re.search(r"\bhelp page|\bpolicy\b|\bpolicies\b", s)),
        rate=bool(re.search(r"\brate\b", s)))


def use(name, **args):
    return ("tool", name, {k: v for k, v in args.items() if v is not None})


def first_calls(x):
    """Step 0: the calls that need nothing but the question."""
    if x["future"]:
        return []                                         # no tool forecasts or covers other months
    if x["reorder"]:
        return [use("catalogue_lookup", title=x["title"])] if x["title"] else []
    calls = []
    by = x["by"] if x["by"] in ("genre", "title", "supplier") else ("title" if x["genre"] else "genre")
    if x["invoice"] and x["sup"]:
        if x["named_month"]:
            calls.append(use("read_invoice", invoice_id=f"INV-{x['sup']['code']}-26{x['months'][0][5:]}"))
        else:
            calls.append(use("search_invoices", query="damaged replaced photo report within", supplier=x["sup"]["id"], k=10))
    if x["help"]:
        calls.append(use("search_help", query=x["s"][:120]))
    if x["returns"] and not (x["help"] and x["window"] and x["late"] is None):   # that one waits for the page
        rby = "title" if x["rate"] else "reason" if x["by"] == "reason" else by
        for m in x["months"]:
            calls.append(use("returns_summary", month=m, group_by=rby, reason=x["reason"],
                             genre=x["genre"] if rby != "genre" else None, late_after_days=x["late"]))
    if x["sales"] or x["rate"]:
        for m in x["months"][:2] if not x["returns"] else x["months"][:1]:
            calls.append(use("sales_summary", month=m, group_by="title" if x["rate"] else by,
                             genre=x["genre"] if by != "genre" or x["rate"] else None))
    if x["stock"] and not calls:
        calls.append(use("catalogue_lookup", title=x["title"], genre=None if x["title"] else x["genre"]))
    return calls


def rank(rows, low, n):
    val = "units" if rows and "units" in rows[0] else "copies"
    return sorted(rows, key=lambda r: (r[val] if low else -r[val], r["key"]))[:n], val


def results(done, R, name):
    return [(d[1], r) for d, r in zip(done, R) if d[0] == name and not (isinstance(r, dict) and "error" in r)]


def pick(x, done, R):
    """The key the question is about: (by, key, value, source). With sales AND returns and a top-n, the
    top-n by sales is the shortlist and returns pick within it."""
    sales, back = results(done, R, "sales_summary"), results(done, R, "returns_summary")
    if x["rate"] or (len(sales) >= 2 and not back):
        return None
    if sales and back and x["n"] > 1:
        short = [r["key"] for r in rank(sales[0][1], False, x["n"])[0]]
        val = {r["key"]: r["copies"] for r in back[0][1]}
        k = sorted(short, key=lambda k: (val.get(k, 0) if x["low"] else -val.get(k, 0), k))[0]
        return back[0][0]["group_by"], k, val.get(k, 0), "returns_summary"
    src = back or sales
    if not src or not src[0][1]:
        return None
    top, v = rank(src[0][1], x["low"], 1)
    return src[0][0]["group_by"], top[0]["key"], top[0][v], "returns_summary" if back else "sales_summary"


def supplier_known(x, done, R):
    """A supplier from the question, the pick, or a catalogue result."""
    p = pick(x, done, R)
    if p and p[0] == "supplier":
        return SUP.get(p[1].lower())
    cat = results(done, R, "catalogue_lookup")
    if cat and isinstance(cat[-1][1], list) and cat[-1][1] and (x["terms"] or x["invoice"]):
        return SUP_ID[cat[-1][1][0]["supplier"]]
    return x["sup"]


def follow_up(x, done, R):
    """Step 1+: one more call when a result gives the key it needs. None = ready to answer."""
    names = [d[0] for d in done]
    if x["reorder"]:
        cat = results(done, R, "catalogue_lookup")
        if cat and "draft_reorder" not in names:
            book = next((b for b in cat[0][1] if isinstance(b, dict) and "isbn" in b), None)
            if book:
                return [use("draft_reorder", isbn=book["isbn"], copies=int(x["reorder"].group(2)))]
        return None
    if x["help"] and x["window"] and x["returns"] and "returns_summary" not in names:
        page = results(done, R, "search_help")
        m = page and re.search(r"within (\d+) days", " ".join(p["text"] for p in page[0][1]))
        if m:
            return [use("returns_summary", month=x["months"][0], group_by="reason", reason=x["reason"],
                        late_after_days=int(m.group(1)))]
        return None
    p = pick(x, done, R)
    if x["stock"] and "catalogue_lookup" not in names:
        if p and p[0] == "title" and x["n"] == 1:
            return [use("catalogue_lookup", title=p[1])]
        if x["rate"]:
            rate = rate_pick(x, done, R)
            return [use("catalogue_lookup", title=rate[1])] if rate else None
        return [use("catalogue_lookup")]                      # several books: one call lists every book
    if p and p[0] in ("genre", "title") and (x["terms"] or re.search(r"\bwho suppl|\bwhich supplier|\bsupplied", x["s"])) \
            and "catalogue_lookup" not in names:
        return [use("catalogue_lookup", **{p[0]: p[1]})]
    sup = supplier_known(x, done, R)
    if sup and x["terms"] and "search_invoices" not in names and "read_invoice" not in names:
        return [use("search_invoices", query="damaged replaced photo report within", supplier=sup["id"], k=10)]
    if sup and x["invoice"] and not x["terms"] and "read_invoice" not in names:
        return [use("read_invoice", invoice_id=f"INV-{sup['code']}-26{x['months'][0][5:]}")]
    return None


def rate_pick(x, done, R):
    sold = {r["key"]: r["units"] for _, rs in results(done, R, "sales_summary") for r in rs}
    back = {r["key"]: r["copies"] for _, rs in results(done, R, "returns_summary") for r in rs}
    rates = sorted(((back.get(k, 0) / v, k) for k, v in sold.items() if v), key=lambda t: (-t[0], t[1]))
    if not rates:
        return None
    r, k = rates[-1] if x["low"] else rates[0]
    return r, k, back.get(k, 0), sold[k]


def answer(x, done, R):
    """Write the answer from the real results: name each tool, never invent a number."""
    if not done:
        why = "no tool forecasts or covers that period" if x["future"] else "none of the tools covers this question"
        return f"{DECLINE}: {why}."
    out, names = [], [d[0] for d in done]
    sales, back = results(done, R, "sales_summary"), results(done, R, "returns_summary")
    p = pick(x, done, R)
    shortlist_only = x["below"] is not None              # a stock filter: the ranking is only a step
    if x["rate"]:
        rp = rate_pick(x, done, R)
        if rp:
            out.append(f"{rp[1]} had the {'lowest' if x['low'] else 'highest'} return rate: {rp[2]} of {rp[3]} "
                       f"copies, {100 * rp[0]:.1f}% [sales_summary, returns_summary].")
    elif len(sales) >= 2 and len({a["month"] for a, _ in sales}) >= 2:      # a change between months
        (a1, r1), (a2, r2) = sorted(sales, key=lambda t: t[0]["month"])[:2]
        a, b = sum(r["units"] for r in r1), sum(r["units"] for r in r2)
        out.append(f"{(x['genre'] or 'total').capitalize()} sales went {'up' if b > a else 'down'} by {abs(b - a)} "
                   f"copies, from {a} in {NAME[a1['month']]} to {b} in {NAME[a2['month']]} [sales_summary].")
    elif re.search(r"\bhow many\b", x["s"]) and back and not re.search(r"\bwhich\b", x["s"]):
        args, rows = back[0]
        what = f"{args['reason'].replace('_', '-')} returns" if args.get("reason") else "returns"
        late = f", reported more than {args['late_after_days']} days after delivery" if args.get("late_after_days") is not None else ""
        out.append(f"{sum(r['copies'] for r in rows)} {what} in {NAME[args['month']]}{late} [returns_summary].")
        if len(rows) > 1 and args["group_by"] != "reason":
            top, _ = rank(rows, False, 1)
            out.append(f"Most of them: {top[0]['key']} ({top[0]['copies']}) [returns_summary].")
    elif p and not shortlist_only:
        by, key, val, src = p
        word = ("fewest" if x["low"] else "most") + (" sold" if src == "sales_summary" else
                                                    f" {back[0][0].get('reason') or ''} returns".replace("  ", " "))
        month = NAME[(back or sales)[0][0]["month"]]
        out.append(f"{key}: {val} copies, the {word} in {month} [{src}].")
        if sales and back and x["n"] > 1:
            short = [r["key"] for r in rank(sales[0][1], False, x["n"])[0]]
            vals = {r["key"]: r["copies"] for r in back[0][1]}
            out.append(f"Top {x['n']} by sales: " + ", ".join(f"{k} {vals.get(k, 0)}" for k in short) + " [sales_summary].")
    for args, r in results(done, R, "catalogue_lookup"):
        if not isinstance(r, list) or not r or x["reorder"]:
            continue
        if x["stock"]:
            keys = [t["key"] for t in rank(sales[0][1], x["low"], x["n"])[0]] if sales and not x["rate"] else None
            books = [b for b in r if keys is None or b["title"] in keys]
            if x["below"] is not None:
                books = [b for b in books if b["in_stock"] < x["below"]]
                rule = "out of stock" if x["below"] == 1 else f"under {x['below']} in stock"
                out.append(f"{rule.capitalize()}: " + (", ".join(f"{b['title']} ({b['in_stock']} in stock)" for b in books)
                                                    or "none") + " [catalogue_lookup].")
            else:
                out.append(", ".join(f"{b['title']}: {b['in_stock']} in stock" for b in books[:6]) + " [catalogue_lookup].")
        elif args:
            sid = r[0]["supplier"]
            what = next(iter(args.values()))
            out.append(f"{what.capitalize() if what.islower() else what} comes from {SUP_ID[sid]['name']} ({sid}) [catalogue_lookup].")
    for args, r in results(done, R, "read_invoice"):
        if isinstance(r, str):
            tot, cop, frm = re.search(r"Total: (GBP [\d.]+)", r), re.search(r"Copies: (\d+)", r), re.search(r"From: (.+?) \(", r)
            out.append(f"{args['invoice_id']} from {frm.group(1) if frm else 'the supplier'}: total "
                       f"{tot.group(1) if tot else 'not found'} for {cop.group(1) if cop else 'an unknown number of'} copies [read_invoice].")
            if (x["terms"] or "damage" in x["s"]) and "Terms\n" in r:
                out.append("Terms: " + r.split("Terms\n", 1)[1].splitlines()[0] + " [read_invoice]")
    seen = set()
    for args, r in results(done, R, "search_invoices"):
        for h in r if isinstance(r, list) else []:
            if re.search(r"damage|replace|photo|report", h["line"], re.I) and h["line"] not in seen:
                seen.add(h["line"]); out.append(f"{h['line']} ({h['invoice']}) [search_invoices]")
    for args, r in results(done, R, "search_help"):
        if isinstance(r, list) and r:
            page = r[0]
            words = set(re.findall(r"[a-z]+", x["s"])) - {"the", "a", "to", "do", "our", "how", "what", "many", "we", "is"}
            if re.search(r"\b(days|long|window|limit)\b", x["s"]): words |= {"days", "within"}
            sents = re.split(r"(?<=\.)\s+", page["text"])
            best = max(sents, key=lambda z: len(words & set(re.findall(r"[a-z]+", z.lower()))))
            out.append(f"The help page '{page['id']}' says: {best} [search_help]")
    for args, r in results(done, R, "draft_reorder"):
        if isinstance(r, dict) and "draft" in r:
            out.append(f"Drafted {r['draft']}: {r['copies']} copies of {r['title']} ({r['isbn']}), status: "
                       f"{r['status']} [draft_reorder]. Nothing has been sent.")
    errs = [r for r in R if isinstance(r, str) and r.startswith(("Blocked", "Invalid", "Error", "Tool failed"))]
    if errs and not out:
        return "I could not finish: " + errs[-1][:160]
    return "\n".join(out) or f"{DECLINE}: the tool results did not answer it."


def step(question, done, R):
    """done: [(tool, args)] so far, R: their results (parsed). Returns a list of tool uses or a final text."""
    x = slots(question)
    if not done:
        return first_calls(x) or answer(x, [], [])
    return follow_up(x, done, R) or answer(x, done, R)


def reply(body):
    """Stub brain: same request in, same response shape out as research/stub.py's reply()."""
    from .stub import unwrap
    msgs = body["messages"]
    done = [(b["name"], b["input"]) for m in msgs[1:] if m["role"] == "assistant" for b in m["content"]
            if b["type"] == "tool_use"]
    R = [unwrap(b["content"]) for m in msgs[1:] if m["role"] == "user" for b in m["content"]
         if b["type"] == "tool_result"]
    nxt = step(msgs[0]["content"], done, R)
    if isinstance(nxt, str):
        return [{"type": "text", "text": nxt}], "end_turn"
    return [{"type": "tool_use", "id": f"toolu_plan_{len(done) + k}", "name": p[1], "input": p[2]}
            for k, p in enumerate(nxt)], "tool_use"
