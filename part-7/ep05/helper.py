"""Bookshop Helper, Agents #5: ReAct, reason then act.

Thought / Action / Observation, in the text format of Yao et al. 2022
(arXiv 2210.03629). Runs against the local stub (stub.py), never a paid
API: run.sh sets ANTHROPIC_BASE_URL to http://127.0.0.1:8855 and a
placeholder key. MODEL: pick a current model ID from the provider's
models page. Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import get_order, check_stock  # real tools

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
TOOLS = {"get_order": get_order, "check_stock": check_stock}
LOG = []                         # every line of the last run
CALLS = []                       # "model" or a tool name, in order

TOOL_DOC = ("Tools: get_order[order_id], check_stock[title], "
            "finish[answer].")
REACT = ("MODE REACT. Answer with a Thought: line, then one Action: "
         "line. " + TOOL_DOC)
ACT = "MODE ACT. Answer with one Action: line only. " + TOOL_DOC
COT = ("MODE COT. No tools. Think step by step in Thought: lines, "
       "then give an Answer: line.")

ACTION = re.compile(r"Action: (\w+)\[(.*)\]")


def user(c):
    return {"role": "user", "content": c}


def assistant(c):
    return {"role": "assistant", "content": c}


def think(messages, system):
    """One model call. It stops before writing its own Observation."""
    CALLS.append("model")
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        system=system, messages=messages,
        stop_sequences=["Observation:"])
    return r.content[0].text.strip()


def run(name, arg):
    """Run a real tool; its result becomes the Observation."""
    CALLS.append(name)
    return json.dumps(TOOLS[name](arg))


def react(q, system=REACT, max_steps=6):
    LOG.clear(); CALLS.clear()
    messages = [user(q)]
    for _ in range(max_steps):
        reply = think(messages, system)
        LOG.extend(reply.splitlines())
        name, arg = ACTION.search(reply).groups()
        if name == "finish": return arg
        obs = "Observation: " + run(name, arg)
        LOG.append(obs)
        messages += [assistant(reply), user(obs)]
    return "Stopped: step limit reached."


def act_only(q):
    """The same loop with the thoughts taken out."""
    return react(q, system=ACT)


def reason_only(q):
    """Thoughts, no actions: one call, no tools."""
    LOG.clear(); CALLS.clear()
    reply = think([user(q)], COT)
    LOG.extend(reply.splitlines())
    return reply.splitlines()[-1]


def counts():
    m = CALLS.count("model")
    return {"model_calls": m, "tool_calls": len(CALLS) - m}


def show(width=60):
    """Print the log, long observations cut at width."""
    for line in LOG:
        print(line if len(line) <= width else line[:width - 3] + "...")
