price = 0.0000187    # USD per token, made up
answer = 40          # answer tokens
thinking = 1200      # thinking tokens, made up
n = 10_000           # questions a day
plain = answer * price * n
think = (answer + thinking) * price * n
print(f"answer only:       USD {plain:.2f}")
print(f"answer + thinking: USD {think:.2f}")
print(f"{think / plain:.0f}x the cost")
