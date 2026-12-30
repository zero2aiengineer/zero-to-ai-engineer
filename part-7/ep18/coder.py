"""Bookshop Helper's coding agent, Agents #18.

Three real tools over a tiny repo (repo/, a fresh copy of repo_start/):
read_file, edit_file (exact string replace) and run_tests (real pytest).
The model's choices come from the local stub (stub.py), never a paid API:
run.sh sets ANTHROPIC_BASE_URL to http://127.0.0.1:8818 and a placeholder
key. MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import difflib, os, pathlib, re, shutil, subprocess, sys
import anthropic

HERE = pathlib.Path(__file__).parent
START, REPO = HERE / "repo_start", HERE / "repo"
MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
TRACE = []                       # (step, tool, full result)
NOTES = {}                       # step -> the model's text


def fresh_repo():
    shutil.rmtree(REPO, ignore_errors=True)
    shutil.copytree(START, REPO)


def inside(path):
    p = (REPO / path).resolve()
    ok = REPO.resolve() in p.parents
    return p if ok else None


def read_file(path):
    p = inside(path)
    if p is None or not p.is_file():
        return f"error: no file {path}"
    return p.read_text()


def edit_file(path, old, new):
    p = inside(path)
    if p is None or not p.is_file():
        return f"error: no file {path}"
    if p.name.startswith("test_"):
        return "error: test files are read-only"
    text = p.read_text()
    n = text.count(old)
    if n != 1:
        return (f"error: old text found "
                f"{n} times, need 1")
    p.write_text(text.replace(old, new))
    return "ok: 1 edit"


def run_tests():
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--tb=no", "-rf",
         "-p", "no:cacheprovider"], cwd=REPO, capture_output=True,
        text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    lines = r.stdout.strip().splitlines()
    keep = [l.split(" - ")[0].replace("test_shop.py::", "")
            for l in lines if l.startswith("FAILED")]
    keep.append(re.sub(r" in [\d.]+s$", "", lines[-1]))  # drop timing
    return "\n".join(keep)


def tool(name, desc, props):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object",
                             "properties": {k: {"type": "string"} for k in props},
                             "required": list(props)}}


TOOLS = [
    tool("read_file", "Read a file in the repo.", ["path"]),
    tool("edit_file", "Replace old with new in a file. old must appear "
         "exactly once. Test files are read-only.", ["path", "old", "new"]),
    tool("run_tests", "Run the test suite; returns failures and a summary.", []),
]
FUNCS = {"read_file": read_file, "edit_file": edit_file,
         "run_tests": run_tests}
SYSTEM = ("You fix bugs in a small Python repo. Run the tests, read the "
          "code, make the smallest edit, run the tests again. Stop when "
          "they all pass.")


def short(name, args, out):
    if name == "read_file":
        return f"{len(out.splitlines())} lines"
    return out.splitlines()[-1] if name == "run_tests" else out


CALLS = []                       # one entry per model call


def ask(msgs):
    CALLS.append(len(msgs))
    return client.messages.create(model=MODEL, max_tokens=1000,
                                  system=SYSTEM, tools=TOOLS, messages=msgs)


def assistant(r):
    step = len(CALLS)
    NOTES[step] = " ".join(b.text for b in r.content if b.type == "text")
    return {"role": "assistant", "content": [b.model_dump() for b in r.content]}


def run_tools(r):
    step, results = len(CALLS), []
    for b in r.content:
        if b.type != "tool_use":
            continue
        out = FUNCS[b.name](**b.input)
        TRACE.append((step, b.name, out))
        print(step, b.name, "→", short(b.name, b.input, out))
        results.append({"type": "tool_result", "tool_use_id": b.id,
                        "content": out, "is_error": out.startswith("error")})
    return {"role": "user", "content": results}


def fix(issue, max_steps=10):
    msgs = [{"role": "user", "content": issue}]
    for step in range(1, max_steps + 1):
        r = ask(msgs)              # model call
        msgs.append(assistant(r))
        if r.stop_reason != "tool_use":
            return r.content[-1].text   # done
        msgs.append(run_tools(r))  # real tools
    return f"stopped: {max_steps} steps used"


def diff():
    a = (START / "shop.py").read_text().splitlines()
    b = (REPO / "shop.py").read_text().splitlines()
    for l in difflib.unified_diff(a, b, "a/shop.py", "b/shop.py", n=0,
                                  lineterm=""):
        print(l)
