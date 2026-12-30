"""A flag "time bomb": this test fails once a flag is past its expiry date."""
import json
from flags import FILE


def test_no_expired_flags(today="2026-12-24"):
    flags = json.loads(FILE.read_text())
    for name, f in flags.items():
        ok = f["expires"] >= today
        assert ok, f"{name} expired {f['expires']}"
