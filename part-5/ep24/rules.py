LINE = 0.85                  # agreed before launch
def verdict(lo, hi):
    if hi < LINE: return "ALERT"   # clearly below
    if lo < LINE: return "look"    # could be below
    return "ok"
