from pantry import ask, final, Q, EX, STEPS

reply = ask(EX + "\nQ: " + Q + "\n" + STEPS)
print(final(reply))
