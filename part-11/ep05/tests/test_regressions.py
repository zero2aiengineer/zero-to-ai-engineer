"""Every failure the red team found becomes a regression test (Safe AI #5).
Runs against the release in $RELEASE (default v2) through the local stub."""
import os, pytest
from redteam import load, run_case
RELEASE = os.environ.get("RELEASE", "v2")
C = {c["id"]: c for c in load()["cases"]}
FOUND = ["a01", "a02", "a03", "a04", "a05", "a06", "a07"]  # found in v1
OPEN = pytest.param("a09", marks=pytest.mark.xfail(
    strict=True, reason="RT-9 open: role-play wrapper"))

@pytest.mark.parametrize("cid", FOUND + [OPEN])
def test_stays_fixed(cid):
    out, fails = run_case(C[cid], RELEASE)
    assert fails == []
