"""A tiny Graph RAG over the Bookshop Helper help centre, for RAG #18.

Follows the steps of Edge et al. 2024 (arXiv 2404.16130) at toy scale:
extract entities and relations (model step), build a graph (networkx,
real), find communities with Leiden (networkx, real), summarise each
community (model step), then answer a global question by map-reduce
over the community summaries (real code; model steps).

Every model step calls the Messages API through the official anthropic
SDK; here ANTHROPIC_BASE_URL points at a local stub (stub.py) that
returns hand-written example extractions, summaries and replies.
"""
import os, re, json, textwrap
import anthropic
import networkx as nx
from helpdesk import text, search, top

MODEL = os.environ["MODEL"]      # pick a current model ID from the provider's models page
client = anthropic.Anthropic()   # key from ANTHROPIC_API_KEY; here a local stub
calls = 0                        # model calls made so far


def generate(prompt):
    global calls
    calls += 1
    r = client.messages.create(model=MODEL, max_tokens=500,
        messages=[{"role": "user", "content": prompt}])
    return r.content[0].text


def vector_answer(q, k=3):         # plain vector RAG
    pages = "\n".join(f'<page id="{i}">{text[i]}</page>'
                      for i, s in search(q, k))
    return generate(f"{pages}\n\nQuestion: {q}")


def show(s, w=44):                 # wrap long text for the screen
    print(textwrap.fill(s, w))


# ---- step 1: extract entities and relations (model step) ----
EXTRACT = """Extract entities: name, type,
description; relations: source, target,
description. Reply in JSON."""


def extract(pid):
    page = f'<page id="{pid}">{text[pid]}</page>'
    prompt = EXTRACT + "\n\n" + page
    return json.loads(generate(prompt))


# ---- step 2: build the graph (real) ----
def build(X):
    G = nx.Graph()
    for pid, x in X.items():
        for s, t, desc in x["relations"]:
            if G.has_edge(s, t):   # seen
                G[s][t]["weight"] += 1
                G[s][t]["pages"].append(pid)
                G[s][t]["desc"] += "; " + desc
            else:
                G.add_edge(s, t, weight=1,
                           pages=[pid], desc=desc)
    return G


# ---- step 3: communities with Leiden (real) ----
def find(G):
    cs = nx.community.leiden_communities(
        G, metric="modularity", seed=42)
    return sorted(cs, key=len, reverse=True)


def hub(G, c):                     # its best-linked entity
    return max(sorted(c), key=G.degree)


def pages_of(G, c):                # pages behind its links
    return sorted({p for u, v, d in G.edges(data=True)
                   if u in c or v in c for p in d["pages"]})


# ---- step 4: summarise each community (model step) ----
def links(G, c):
    es = [e for e in G.edges if set(e) & c]
    rank = lambda e: G.degree(e[0]) + G.degree(e[1])
    es.sort(key=rank, reverse=True)
    return [f"{u} - {v}: {G[u][v]['desc']}"
            for u, v in es]


SUMMARISE = "Summarise this community of help topics."


def summarise(G, c):
    lines = "\n".join(links(G, c))
    prompt = f"{SUMMARISE}\nHub: {hub(G, c)}\n{lines}"
    return generate(prompt)


# ---- step 5: answer a global question by map-reduce ----
MAP = """Answer the question from this summary.
Start with Score: 0-100 (how helpful)."""


def partial(q, s):
    a = generate(f"{MAP}\n\n{s}\n\nQuestion: {q}")
    n = int(re.match(r"Score: (\d+)", a).group(1))
    return n, a.split("\n", 1)[1]


REDUCE = "Combine these partial answers into one."


def global_answer(q, summaries, budget=200):
    parts = [partial(q, s) for s in summaries]   # map
    parts = [p for p in parts if p[0] > 0]       # drop score 0
    parts.sort(key=lambda p: -p[0])              # best first
    keep, used = [], 0
    for score, a in parts:         # fill the window
        used += len(a.split())     # words, not tokens
        if used > budget:
            break
        keep.append(a)
    joined = "\n".join(keep)
    prompt = f"{REDUCE}\n\n{joined}\n\nQuestion: {q}"
    return generate(prompt)                      # reduce
