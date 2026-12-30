from pantry import build, ask, tokens, RECEIPTS, Q
hits = [r for r in RECEIPTS if "rice" in r]
p = build(hits, Q)
print(tokens(p), "example tokens (stub counts words)")
print(p)
print(ask(p))
