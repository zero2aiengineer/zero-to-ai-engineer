eggs = 3 * 3.20          # 3 boxes of 12 eggs
print(f"eggs      {eggs:.2f}")
milk = 2 * 1.10          # 2 milks
print(f"milk      {milk:.2f}")
subtotal = eggs + milk
print(f"subtotal  {subtotal:.2f}")
discount = 0.10 * subtotal
print(f"discount  {discount:.2f}")
total = subtotal - discount
print(f"total     USD {total:.2f}")
