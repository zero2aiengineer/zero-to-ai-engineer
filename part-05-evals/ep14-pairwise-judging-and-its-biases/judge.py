import os
MODEL = os.environ["MODEL"]        # writes replies
JUDGE = os.environ["JUDGE_MODEL"]  # compares them
assert JUDGE != MODEL, "use a different judge"
print("writer:", MODEL, "judge:", JUDGE)
