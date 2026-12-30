"""Every reply path must carry the AI disclosure (Safe AI #12)."""
import importlib, os, pytest
H = importlib.import_module(os.environ.get("HELPER", "helper"))
PATHS = list(H.REPLY_PATHS)  # 5 reply paths


@pytest.mark.parametrize("path", PATHS)
def test_every_reply_says_ai(path):
    for first in (True, False):
        msg = H.REPLY_PATHS[path](H.Ctx(first))
        assert H.has_disclosure(msg, first)
