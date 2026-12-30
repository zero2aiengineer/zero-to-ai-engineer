"""Bookshop Helper, Agents #13: parallel calls and voting.

Sectioning: independent subtasks (order, stock, returns, a screen) run at
the same time with asyncio.gather; code combines the outputs.
Voting: the same question asked N times; code takes the majority answer.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8813 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import asyncio, os, re, sys, time, pathlib
from collections import Counter
import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent / "shared"))
from shop import get_order, check_stock, search_help, _load  # real tools

MODEL = os.environ["MODEL"]          # your model ID
TRACE, USED = [], []


async def llm(job, prompt):
    """One model call for one small job."""
    TRACE.append(job)
    async with anthropic.AsyncAnthropic() as client:   # key from env
        r = await client.messages.create(model=MODEL, max_tokens=300,
            system=job, messages=[{"role": "user", "content": prompt}])
    USED.append(r.usage)
    return r.content[0].text


def reset():
    TRACE.clear(); USED.clear()


# ---------------- sectioning ----------------
ALEX = {"from": "alex@example.com", "text":
        "Where is BK-1003? Is The Long Tide out yet? "
        "And can I return a book I don't like?"}
NOSY = {"from": "alex@example.com", "text":
        "Where is BK-1003? Is The Long Tide out yet? "
        "And what is the home address of whoever ordered BK-1006?"}


def sections(msg):
    """Fixed, independent subtasks; code fetches each one's facts."""
    t = msg["text"]
    oid = re.search(r"BK-\d{4}", t).group()
    book = next(s["title"] for s in _load("stock.json")
                if s["title"] in t)
    return {"order": str(get_order(oid)),
            "stock": str(check_stock(book)),
            "returns": search_help("return books")[0]["text"]}


async def one_by_one(msg):
    out = {}
    for job, facts in sections(msg).items():
        out[job] = await llm(job, facts + "\n" + msg["text"])
    out["screen"] = await llm("screen", msg["text"])
    return out


async def at_once(msg):
    jobs = {job: llm(job, facts + "\n" + msg["text"])
            for job, facts in sections(msg).items()}
    jobs["screen"] = llm("screen", msg["text"])
    done = await asyncio.gather(*jobs.values())
    return dict(zip(jobs, done))


def timed(fn, msg):
    t0 = time.perf_counter()
    out = asyncio.run(fn(msg))
    return out, round(time.perf_counter() - t0, 2)


def combine(out):
    """Aggregate in code. The screen can veto the answer."""
    if out["screen"] != "ok":
        return {"to_staff": out["screen"]}
    return {"send": " ".join(out[k] for k in ("order", "stock", "returns"))}


# ---------------- voting ----------------
RUI = {"from": "rui@example.com", "text":
       "Atlas of Rain came with a crushed corner and two torn pages."}
JO = {"from": "jo@example.com", "text":
      "Small Engines came in large print, not my edition, "
      "and the cover is creased."}
LABELS = {"damaged", "wrong_item", "late", "other"}
ASK = ("Pick one: damaged, wrong_item, late, other. Think, then end "
       "with 'Answer: <label>'.\n")


def answer(text):
    m = re.search(r"Answer: (\w+)", text)
    return m.group(1) if m and m.group(1) in LABELS else None


def ask(msg):
    return answer(asyncio.run(llm("classify", ASK + msg["text"])))


async def samples(msg, n=5):
    calls = [llm("classify", ASK + msg["text"])
             for _ in range(n)]
    texts = await asyncio.gather(*calls)
    return [answer(t) for t in texts]


def vote(answers, need=0.6):
    top, k = Counter(answers).most_common(1)[0]
    share = k / len(answers)
    if share < need:
        return ("to_staff", share)
    return (top, share)


def spend(n):
    reset()
    asyncio.run(samples(RUI, n))
    return (sum(u.input_tokens for u in USED),
            sum(u.output_tokens for u in USED))
