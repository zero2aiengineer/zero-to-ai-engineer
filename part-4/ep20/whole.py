# The whole program shown on screen (Invoice, extract, check, score
# and TRUTH come from invoices.py). Runs against the local stub only.
from invoices import FILES, FIELDS, TRUTH, extract, check, score

right = 0
for f in FILES:
    inv = extract(f)      # example reply
    print(f, check(inv))  # sums add up?
    right += sum(score(inv, TRUTH[f]).values())
n = len(FILES) * len(FIELDS)
print(f"{right}/{n} fields correct")
