"""Run one of our scripts the way CI would: a fresh process, exit code back."""
import subprocess, sys


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", script, *args],
                       capture_output=True, text=True)
    print((p.stdout + p.stderr).strip())
    return p.returncode
