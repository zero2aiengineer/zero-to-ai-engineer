"""Render the cost dashboard (text and HTML) from logs.db. Made-up prices."""
from costs import COST_SQL, by

BUDGET = 1.68   # made-up daily budget, USD


def daily(db):
    q = (f"SELECT substr(ts,1,10), ROUND(SUM({COST_SQL}),2) FROM calls"
         " GROUP BY 1 ORDER BY 1")
    return db.execute(q).fetchall()


def text(db):
    lines = ["day         USD   (made-up prices)"]
    for day, usd in daily(db):
        flag = "  ALERT 80%" if usd >= 0.8 * BUDGET else ""
        lines.append(f"{day[5:]}  {usd:5.2f}  " + "#" * round(usd * 10) + flag)
    return "\n".join(lines)


def html(db):
    rows = "".join(
        f"<tr><td>{d}</td><td>{u:.2f}</td>"
        f"<td><div style='width:{u * 100:.0f}px;height:14px;background:#5ad1a8'></div></td></tr>"
        for d, u in daily(db))
    feats = "".join(f"<tr><td>{f}</td><td>{n}</td><td>{u:.2f}</td></tr>"
                    for f, n, u in by(db, "feature"))
    return ("<!doctype html><title>Bookshop Helper cost</title>"
            "<h1>Cost per day (USD, made-up prices)</h1>"
            f"<table>{rows}</table><h2>By feature</h2>"
            f"<table><tr><th>feature</th><th>requests</th><th>USD</th></tr>{feats}</table>")
