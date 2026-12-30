# How many cases for a given margin? Basic maths from the 95% interval p ± 1.96·sqrt(p(1−p)/n).
import math
def margin(p, n, z=1.96):        # half-width of the 95% interval
    return z * math.sqrt(p * (1 - p) / n)
def cases_needed(p, m, z=1.96):   # solve margin(p, n) = m for n
    return math.ceil(z**2 * p * (1 - p) / m**2)
p = 0.8                           # guess from a pilot run
for m in (0.10, 0.05, 0.03, 0.02, 0.01):
    print(f"±{m*100:.0f} points: {cases_needed(p, m)} cases")
print("worst case p=0.5, ±5:", cases_needed(0.5, 0.05))
