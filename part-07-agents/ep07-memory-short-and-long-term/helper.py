"""Bookshop Helper, Agents #7: memory, short and long term.

Short-term memory: the messages list, resent in full on every call.
Long-term memory: saved facts in a small SQLite file, read back in a
later session. Runs against the local stub (stub.py), never a paid API:
run.sh sets ANTHROPIC_BASE_URL to http://127.0.0.1:8807 and a
placeholder key. MODEL: pick a current model ID from the provider's
models page. Keys live in environment variables, never in code.
"""
import json, os, sys, sqlite3, pathlib
import anthropic
from tokenizers import Tokenizer

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
from shop import get_order, check_stock, TODAY  # real tools

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
SYSTEM = "You are Bookshop Helper for a small UK bookshop."
CUSTOMER = "C003"                # the logged-in customer (app knows it)
BUDGET = 1000                    # a toy budget (estimated tokens)

# Token estimate: a real local tokenizer (all-MiniLM-L6-v2), not the
# model's own. Real counts differ by model.
TOK = Tokenizer.from_file(os.environ["TOKENIZER_JSON"])
TOK.no_truncation(); TOK.no_padding()   # count everything


def tokens(messages, system=SYSTEM):
    """Estimated tokens in what we send: system prompt + messages."""
    sent = json.dumps({"system": system,
                       "messages": messages})
    enc = TOK.encode(sent, add_special_tokens=False)
    return len(enc.ids)


# ---- long-term memory: a small SQLite store -------------------------
DB = sqlite3.connect(os.environ.get("MEMORY_DB", "memory.db"))
DB.execute("CREATE TABLE IF NOT EXISTS facts (customer TEXT,"
           " key TEXT, value TEXT, saved TEXT,"
           " PRIMARY KEY (customer, key))")


def remember(key, value, customer=CUSTOMER):
    DB.execute("INSERT OR REPLACE INTO facts"
               " VALUES (?, ?, ?, ?)",
               (customer, key, value, TODAY))
    DB.commit()
    return {"ok": True, "saved": key}


def recall(customer=CUSTOMER):
    rows = DB.execute("SELECT key, value FROM facts WHERE customer = ?"
                      " ORDER BY key", (customer,))
    return dict(rows.fetchall())


def system_with_memory(customer=CUSTOMER):
    facts = recall(customer)
    lines = [f"- {k}: {v}" for k, v in facts.items()]
    return SYSTEM + "\nSaved facts about this customer:\n" + "\n".join(lines)


# ---- tools -----------------------------------------------------------
def tool(name, desc, props):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object",
                             "properties": {p: {"type": "string"} for p in props},
                             "required": props}}


TOOLS = [
    tool("get_order", "Look up one order by id, e.g. BK-1001.", ["order_id"]),
    tool("check_stock", "Copies in stock of a book, by title.", ["title"]),
    tool("remember", "Save a fact about this customer for later chats.",
         ["key", "value"]),
]
FUNCS = {"get_order": get_order, "check_stock": check_stock,
         "remember": remember}
SENT = []   # estimated tokens sent on each model call
MAX_STEPS = 6


def user(content):
    return {"role": "user", "content": content}


def assistant(r):
    return {"role": "assistant",
            "content": [b.model_dump(exclude_none=True) for b in r.content]}


def call(messages, system=SYSTEM):
    SENT.append(tokens(messages, system))
    return client.messages.create(model=MODEL, max_tokens=500,
        system=system, tools=TOOLS, messages=messages)


def tool_results(r):
    """Run every tool the reply asked for, for real."""
    return user([{"type": "tool_result", "tool_use_id": b.id,
                  "content": json.dumps(FUNCS[b.name](**b.input))}
                 for b in r.content if b.type == "tool_use"])


def chat(messages, text, system=SYSTEM):
    """One user turn: append it, run the tool loop, append each reply."""
    messages.append(user(text))
    for _ in range(MAX_STEPS):
        r = call(messages, system)  # sends it all
        messages.append(assistant(r))
        if r.stop_reason != "tool_use":
            return r.content[-1].text
        messages.append(tool_results(r))
    return "Stopped: step limit reached."


# ---- when it fills: trim or summarise -------------------------------
def turn_starts(messages):
    """Indexes of user messages that hold typed text (not tool results)."""
    return [i for i, m in enumerate(messages)
            if m["role"] == "user" and isinstance(m["content"], str)]


def trim(messages, keep=2):
    """Keep the last turns; cut at a turn start."""
    return messages[turn_starts(messages)[-keep]:]


SUMMARISE = ("MODE SUMMARY. Summarise this chat. "
             "Keep ids, names and preferences.")


def ask_model(system, messages):
    """One plain model call over a transcript; returns its text."""
    r = client.messages.create(model=MODEL, max_tokens=200,
        system=system, messages=[user(json.dumps(messages))])
    return r.content[0].text


def summarise(messages, keep=2):
    cut = turn_starts(messages)[-keep]
    note = ask_model(SUMMARISE, messages[:cut])
    return note, messages[cut:]


TURNS = ["Hi, I'm Jo Kim, customer C003.",
         "Please contact me by email, never by phone.",
         "My order BK-1005 arrived with a damaged cover.",
         "Is Bread Every Day in stock?",
         "And when does Maps of the Sea come back?"]
ASK = "What can you do about the damaged cover?"
LATER = "Jo again. Any news on my damaged cover?"
