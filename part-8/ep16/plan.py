"""Written BEFORE the test starts (Production #16). All numbers made up."""
PLAN = {
    "change": "help-v1 (A) vs help-v2 (B)",
    "unit": "customer",   # randomise users
    "primary": "resolved: no human asked for",
    "guardrails": ["USD per user", "p95 ms",
                   "complaints"],
    "baseline": 0.60,   # last month, made up
    "min_lift": 0.04,   # smallest lift worth it
    "alpha": 0.05, "power": 0.80,
    "users": 5000, "days": 14,  # then decide once
}
