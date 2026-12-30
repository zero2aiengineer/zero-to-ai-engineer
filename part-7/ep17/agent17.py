"""Agents #17: a computer-use loop over a local admin page.
Screenshots in, mouse and keyboard actions out. The browser (Playwright,
driving the installed Chrome) and the loop run for real; the model is a
local stub. Only 127.0.0.1 is reachable: every other request is aborted."""
import base64, json, os, sys, time, urllib.request, anthropic
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.environ.get("SHARED", "../shared"))
from shop import check_stock          # the shop's read-only tool

MODEL = os.environ["MODEL"]          # pick a current model ID from the models page
client = anthropic.Anthropic()       # key from ANTHROPIC_API_KEY, never in code
TOOLS = [{"type": "computer_toolset_20260801"}]
ADMIN = "http://127.0.0.1:8817"
TASK = "Set the stock of Maps of the Sea to 12 and save."

_pw = sync_playwright().start()
_browser = _pw.chromium.launch(channel="chrome", headless=True)
page = _browser.new_page(viewport={"width": 1280, "height": 800})
page.route("**/*", lambda r: r.continue_()
           if r.request.url.startswith(ADMIN + "/") else r.abort())
LOG = []                             # (action, milliseconds)
IMAGES = []                          # screenshots inside each request

def open_page(v):
    urllib.request.urlopen(ADMIN + "/reset").read()
    page.goto(f"{ADMIN}/?v={v}")

def state():                          # read the admin's memory (for checking)
    return json.loads(urllib.request.urlopen(ADMIN + "/state").read())

def screenshot():
    return page.screenshot()          # PNG bytes, 1280 x 800

def under(x, y):
    return page.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y);"
                         " return e.id || e.tagName.toLowerCase(); }", [x, y])

def run(name, inp):
    t = time.perf_counter()
    if name == "screenshot":
        data = base64.b64encode(screenshot()).decode()
        out = [{"type": "image", "source": {"type": "base64",
                "media_type": "image/png", "data": data}}]
    else:
        if name == "left_click":
            page.mouse.click(*inp["coordinate"])
        elif name == "triple_click":
            page.mouse.click(*inp["coordinate"], click_count=3)
        elif name == "type":
            page.keyboard.type(inp["text"])
        page.wait_for_timeout(300)      # let the page react
        page.wait_for_load_state()
        out = [{"type": "text", "text": "OK"}]
    LOG.append((name, round((time.perf_counter() - t) * 1000)))
    return out

ALLOWED = {"stock", "save"}   # this task only

def guard(name, inp):
    if "coordinate" not in inp:
        return None
    hit = under(*inp["coordinate"])
    if hit not in ALLOWED:
        return f"Blocked: {hit} is off-task. Ask a human."
    return None

def agent(v, max_steps=10, check=None):
    open_page(v)
    system = f"You are Bookshop Helper. The browser shows {ADMIN}/?v={v}"
    msgs, steps, LOG[:], IMAGES[:] = [{"role": "user", "content": TASK}], [], [], []
    for _ in range(max_steps):
        IMAGES.append(images_in(msgs))
        r = client.messages.create(model=MODEL, max_tokens=1024, system=system,
                                   tools=TOOLS, messages=msgs)
        msgs.append({"role": "assistant", "content": [b.model_dump() for b in r.content]})
        if r.stop_reason != "tool_use":
            return steps, r.content[0].text
        results = []
        for b in r.content:
            if b.type != "tool_use":
                continue
            stop = check and check(b.name, b.input)
            if stop:
                steps.append((b.name, "BLOCKED"))
                return steps, stop
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "toolset_name": "computer", "content": run(b.name, b.input)})
            steps.append((b.name, b.input.get("coordinate") or b.input.get("text")))
        msgs.append({"role": "user", "content": results})
    return steps, "Stopped: step limit"

def images_in(msgs):
    return sum(1 for m in msgs if isinstance(m["content"], list)
               for b in m["content"] if b.get("type") == "tool_result"
               for c in b["content"] if c["type"] == "image")

def close():
    _browser.close(); _pw.stop()
