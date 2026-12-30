"""Little helpers the REPL uses to talk to the service, the stub and the logs."""
import os, subprocess, sys, time
import httpx
from service import BASE


def calls():
    return httpx.get(os.environ["ANTHROPIC_BASE_URL"] + "/calls").json()["n"]


def start_worker():
    return subprocess.Popen([sys.executable, "worker.py"])


def tail(n=3, has="", path="worker.log"):
    lines = [l for l in open(path).read().splitlines() if has in l]
    for line in lines[-n:]:
        print(line)


def wait_until(jid, done, step=0.05):
    while httpx.get(f"{BASE}/jobs/{jid}").json()["done"] < done:
        time.sleep(step)
