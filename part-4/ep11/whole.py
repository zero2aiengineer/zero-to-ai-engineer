from pantry import timed

t = timed("Plan a week of meals.")
print(round(t.ttft, 1), round(t.total, 1))
