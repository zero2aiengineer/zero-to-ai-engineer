from shop import get_order, issue_refund


def test_get_order_ignores_case():
    assert get_order(" bk-1001 ")["id"] == "BK-1001"


def test_full_refund_allowed():
    r = issue_refund("BK-1001", 13.98)   # total is 13.98
    assert r.get("ok")


def test_refund_over_total_refused():
    r = issue_refund("BK-1001", 20.00)
    assert "error" in r
