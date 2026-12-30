"""Read an A/B test from the helper's sqlite log (Production #16)."""
import math, statistics


def sample_size(p, delta):
    """Users per variant: n = 16 s^2 / delta^2 (95% confidence, 80% power,
    Kohavi et al. 2009, eq. 2). For a rate, s^2 = p (1 - p)."""
    return math.ceil(16 * p * (1 - p) / delta ** 2)


def results(db, exp, last_day=14):
    """Per variant: users, and users resolved (never asked for a human)."""
    q = """SELECT variant, COUNT(DISTINCT customer),
      COUNT(DISTINCT CASE WHEN kind = 'human' THEN customer END)
      FROM events WHERE exp = ? AND day <= ? GROUP BY variant"""
    out = {}
    for v, users, human in db.execute(q, (exp, last_day)):
        out[v] = (users - human, users)
    return out


def ztest(xa, na, xb, nb):
    """Two-proportion z-test of B - A, and a 95% confidence interval."""
    pa, pb = xa / na, xb / nb
    pool = (xa + xb) / (na + nb)
    se0 = math.sqrt(pool * (1 - pool)
                    * (1 / na + 1 / nb))
    z = (pb - pa) / se0
    p = math.erfc(abs(z) / math.sqrt(2))  # 2-sided
    se = math.sqrt(pa * (1 - pa) / na
                   + pb * (1 - pb) / nb)
    lo, hi = pb - pa - 1.96 * se, pb - pa + 1.96 * se
    return {"diff": round(pb - pa, 4), "ci": (round(lo, 4), round(hi, 4)),
            "z": round(z, 2), "p": round(p, 4)}


def guardrails(db, exp):
    """Cost per user (USD, made-up prices), p95 latency, complaint rate."""
    out = {}
    for v in ("A", "B"):
        rows = db.execute("SELECT ms, usd, customer FROM events WHERE exp = ?"
                          " AND variant = ? AND kind = 'ask'", (exp, v)).fetchall()
        users = len({c for *_, c in rows})
        ms = [r[0] for r in rows]
        bad = db.execute("SELECT COUNT(DISTINCT customer) FROM events WHERE"
                         " exp = ? AND variant = ? AND kind = 'complaint'",
                         (exp, v)).fetchone()[0]
        out[v] = (round(sum(r[1] for r in rows) / users, 4),   # USD/user
                  round(statistics.quantiles(ms, n=20)[18], 1),  # p95 ms
                  f"{bad}/{users}")                              # complaints
    return out


def srm(na, nb):
    """Sample ratio check: is a 50/50 split this uneven by chance?"""
    from scipy.stats import chisquare
    return round(float(chisquare([na, nb]).pvalue), 3)
