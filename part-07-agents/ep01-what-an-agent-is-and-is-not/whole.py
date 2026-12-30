from agent import run

for q in ["Where is my order BK-1003?",
          "Compare BK-1003 and BK-1007"]:
    text, steps = run(q)
    print(steps, "steps:", text)
print(run("Check all my orders", max_steps=3))
