"""Numbers quoted in the episode notes, computed from the example labels."""
import json
from scipy.stats import spearmanr
L = json.load(open("labels.json"))
a, b = L["scores_A_v1"], L["scores_B_v1"]
print("1-5 exact agreement A vs B:", sum(x == y for x, y in zip(a, b)), "/ 10")
print("1-5 within one point:", sum(abs(x - y) <= 1 for x, y in zip(a, b)), "/ 10")
print("mean A v1, B v1, A v2:", sum(a) / 10, sum(b) / 10, sum(L["scores_A_v2"]) / 10)
print("B count of 3s:", b.count(3))
rho = spearmanr(a, b)
print(f"Spearman rho A vs B: {rho.statistic:.2f}")
pa, pb = L["passfail_A_v1"], L["passfail_B_v1"]
print("pass/fail agreement A vs B:", sum(x == y for x, y in zip(pa, pb)), "/ 10")
# A's pass/fail must match the must_include check on v1 (fails c02, c05, c10)
print("A fails:", [f"c{i+1:02}" for i, x in enumerate(pa) if x == "F"])
