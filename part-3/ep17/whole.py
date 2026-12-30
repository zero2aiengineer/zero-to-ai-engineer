# Pantry Chat, one step per line
eggs = 3 * 3.20                  # 3 boxes of 12
milk = 2 * 1.10
subtotal = eggs + milk
total = subtotal - 0.10 * subtotal
print(f"USD {total:.2f}")        # USD 10.62
# thinking tokens are billed too
price = 0.0000187                # made up, USD
answer, thinking = 40, 1200      # tokens
n = 10_000                       # questions
print(f"USD {answer * price * n:.2f}")
# USD 7.48
print(f"USD {(answer + thinking) * price * n:.2f}")
# USD 231.88
