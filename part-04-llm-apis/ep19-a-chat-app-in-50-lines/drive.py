"""Run chat.py in a pseudo-terminal and type each line after the
"you> " prompt, so the transcript looks like a real terminal session.
Before some lines it sets the stub's plan (status codes to send)."""
import os, pty, sys, time, json, urllib.request

BASE = os.environ["ANTHROPIC_BASE_URL"]
LINES = [("How many eggs?", None), ("And milk?", None),
         ("And rice?", [529]), ("Any flour?", [529, 529, 529, 529]),
         ("quit", None)]


def plan(codes):
    req = urllib.request.Request(BASE + "/_plan", json.dumps(codes).encode(),
                                 {"content-type": "application/json"})
    urllib.request.urlopen(req).read()


pid, fd = pty.fork()
if pid == 0:
    os.execvp(sys.executable, [sys.executable, "-I", "chat.py"])
out, i, t0 = b"", 0, None
while True:
    try:
        b = os.read(fd, 1024)
    except OSError:
        break
    if not b:
        break
    out += b
    if out.endswith(b"you> ") and i < len(LINES):
        if t0:
            print(f"[drive: answer took {time.time() - t0:.1f} s]", file=sys.stderr)
        line, codes = LINES[i]
        if codes:
            plan(codes)
        time.sleep(0.2)
        os.write(fd, (line + "\n").encode())
        t0, i = time.time(), i + 1
os.waitpid(pid, 0)
sys.stdout.write(out.decode().replace("\r\n", "\n"))
