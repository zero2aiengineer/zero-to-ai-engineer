"""Token counts and the per-task cost estimate. Counts use a cached local tokenizer (SmolLM2-135M-Instruct):
an ESTIMATE, as every provider has its own tokenizer. Prices are MADE UP: check the provider's pricing page."""
import glob, json, os, pathlib, statistics
from tokenizers import Tokenizer
from .data import PROJECT
from . import tools as T
HUB = pathlib.Path(os.environ.get("HF_HUB_CACHE", pathlib.Path.home() / ".cache/huggingface/hub"))
_tok = []

def tokens(text):
    if not _tok:                     # local file only: nothing is downloaded
        p = sorted(glob.glob(str(HUB / "models--HuggingFaceTB--SmolLM2-135M-Instruct/snapshots/*/tokenizer.json")))[0]
        _tok.append(Tokenizer.from_file(p))
    return len(_tok[0].encode(text, add_special_tokens=False).ids)

def fixed():
    """Sent with every model call: the system prompt and the tool definitions."""
    sp = tokens((PROJECT / "plan" / "system_prompt.txt").read_text())
    tl = tokens(json.dumps(T.api_tools()))
    return {"system": sp, "tools": tl, "total": sp + tl}

def task_cost(question, results, step_out=60, final_out=150, p_in=1.80, p_out=9.00):
    """One model call per tool call, plus a final answer. Each call re-sends everything so far
    (fixed part + question + earlier replies and tool results). Output sizes are assumptions."""
    base, ctx, tin, tout = fixed()["total"] + tokens(question), 0, 0, 0
    for r in results:
        tin += base + ctx; tout += step_out
        ctx += step_out + tokens(json.dumps(r))
    tin += base + ctx; tout += final_out
    return {"calls": len(results) + 1, "input": tin, "output": tout,
            "usd": round((tin * p_in + tout * p_out) / 1e6, 4)}

def budget(rows, scored):
    """Estimate cost per task from the tool calls the baseline really made (real tool outputs)."""
    per = []
    for r, res in zip(rows, scored):
        outs = [T.FUNCS[s["tool"]](**s["args"]) for s in res["trace"].spans if s["span"] == "tool_call"]
        per.append(task_cost(r["q"], outs))
    c = [p["usd"] for p in per]
    return {"fixed_tokens": fixed()["total"], "mean_input": round(statistics.mean(p["input"] for p in per)),
            "max_input": max(p["input"] for p in per), "mean_usd": round(statistics.mean(c), 4), "max_usd": max(c)}
