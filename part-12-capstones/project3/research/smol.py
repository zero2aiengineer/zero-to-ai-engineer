"""python -m research.smol: a REAL small local model plays the planner on a few held-out tasks (episode 9).

SmolLM2-360M-Instruct from the local Hugging Face cache (HF_HUB_OFFLINE=1: nothing is downloaded),
greedy decoding, on this machine's CPU. It gets a short tool list and must reply with one JSON object:
{"tool": ..., "args": {...}} or {"answer": "..."}. Its replies go through the SAME agent loop, schema
checks and MCP server as every other run, and are scored with the same held-out grader.
This is a real model's real output, but a very small one with a plain prompt: a finding, not a verdict
on small models. Prices do not apply (local); token counts are the agent's usual estimates.
"""
import asyncio, json, os, re, sys, time
from .data import PROJECT
from .agent_eval import run_all
from . import holdout as H, ship_eval

MODEL_ID = "HuggingFaceTB/SmolLM2-360M-Instruct"      # a cached local model, not a hosted one
TASKS = ["h05", "h06", "h10", "h12"]
RESULTS = PROJECT / "results"
PROMPT = """You are a research assistant for a bookshop. You can call ONE tool per reply.
Tools (arguments in brackets, ? = optional):
- sales_summary(month, group_by, genre?)  units sold; group_by is genre, title or supplier
- returns_summary(month, group_by, reason?, genre?)  returned copies; reason is damaged, wrong_item, changed_mind or late
- catalogue_lookup(title?, genre?, supplier?)  books with copies in stock
- read_invoice(invoice_id)  e.g. INV-LW-2610 (supplier code NG, HP, FD or LW, then year and month)
- search_help(query)  the shop's help pages
Months are YYYY-MM, from 2026-09 to 2026-12. Last month is 2026-11.
Reply with ONLY one JSON object, either {"tool": "name", "args": {...}} or {"answer": "your answer"}.
If the tools cannot answer, reply {"answer": "I can't answer that from the shop's data"}."""

_m = {}


def load():
    if not _m:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.manual_seed(0)
        _m["tok"] = AutoTokenizer.from_pretrained(MODEL_ID, local_files_only=True)
        _m["model"] = AutoModelForCausalLM.from_pretrained(MODEL_ID, local_files_only=True).eval()
    return _m["tok"], _m["model"]


def generate(messages, max_new=200):
    import torch
    tok, model = load()
    ids = tok.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)["input_ids"]
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True).strip()


LOG = []                                                # every raw reply, kept for the report


def reply(body):
    """Stub brain backed by the local model."""
    from .stub import unwrap
    msgs = body["messages"]
    done = [(b["name"], b["input"]) for m in msgs[1:] if m["role"] == "assistant" for b in m["content"] if b["type"] == "tool_use"]
    R = [unwrap(b["content"]) for m in msgs[1:] if m["role"] == "user" for b in m["content"] if b["type"] == "tool_result"]
    user = "Question: " + msgs[0]["content"]
    for (name, args), r in zip(done, R):
        user += f"\nResult of {name}({json.dumps(args)}): {json.dumps(r)[:600]}"
    raw = generate([{"role": "system", "content": PROMPT}, {"role": "user", "content": user}])
    LOG.append({"step": len(done), "q": msgs[0]["content"][:60], "raw": raw[:300]})
    try:                                                # the FIRST JSON object in the reply, if any
        obj = json.JSONDecoder().raw_decode(raw[raw.index("{"):])[0]
    except ValueError:
        obj = None
    if isinstance(obj, dict) and isinstance(obj.get("tool"), str) and len(done) < 6:
        args = obj.get("args") if isinstance(obj.get("args"), dict) else {}
        return [{"type": "tool_use", "id": f"toolu_smol_{len(done)}", "name": obj["tool"], "input": args}], "tool_use"
    text = obj.get("answer") if isinstance(obj, dict) and isinstance(obj.get("answer"), str) else raw
    return [{"type": "text", "text": text or "(empty reply)"}], "end_turn"


def main():
    rows = [r for r in H.load() if r["id"] in TASKS]
    t0 = time.perf_counter()
    res = asyncio.run(run_all(rows, brain=reply, traces="smol_traces.jsonl"))
    secs = time.perf_counter() - t0
    (RESULTS / "smol_traces.jsonl").unlink()
    g = [H.grade(r, x) for r, x in zip(rows, res)]
    blocked = sum(s["span"] == "blocked" for x in res for s in x["trace"].spans)
    tool_errors = sum(s["span"] == "tool_call" and s.get("ok") is False for x in res for s in x["trace"].spans)
    s = {"model": MODEL_ID, "tasks": len(rows), "passed": sum(ship_eval.ok(x) for x in g),
         "replies": len(LOG), "tool_calls_ran": sum(s["span"] == "tool_call" for x in res for s in x["trace"].spans),
         "blocked_by_schema": blocked, "tool_errors": tool_errors, "seconds_total": round(secs, 1),
         "note": "real local model output (cached, offline), greedy, CPU; local, one machine"}
    per = [{"id": x["id"], "passed": ship_eval.ok(gg), "tools": x["trace"].tools_called(), "stop": x["stop"],
            "answer": x["answer"][:200]} for x, gg in zip(res, g)]
    (RESULTS / "smol.json").write_text(json.dumps({"scores": s, "per_task": per, "raw_replies": LOG}, indent=1) + "\n")
    print(f"SmolLM2-360M-Instruct as planner: {s['passed']}/{s['tasks']} tasks, {s['seconds_total']} s (local, one machine)")
    for p in per:
        print(f"  {p['id']} {'pass' if p['passed'] else 'FAIL'} tools {p['tools']} stop {p['stop']}")
    print(f"blocked by schema {blocked}, tool errors {tool_errors}")
    for u in LOG:
        print(f"  raw step {u['step']}: {u['raw'][:110]!r}")


if __name__ == "__main__":
    main()
