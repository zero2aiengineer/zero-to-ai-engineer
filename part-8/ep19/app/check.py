"""Docker HEALTHCHECK: exit 0 if /healthz answers, else exit 1."""
import sys, urllib.request
try:
    urllib.request.urlopen("http://127.0.0.1:8000/healthz", timeout=1)
except OSError:
    sys.exit(1)
