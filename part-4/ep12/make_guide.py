"""Write guide.txt: Pantry Chat's long, fixed instructions (exactly 2,000 words).
The stub counts one word as one token, so this is a 2,000-token prefix there."""
HEAD = ("You answer questions about this pantry. Pantry: eggs 12 USD 3.20, "
        "milk 2 USD 1.10, rice 1 USD 4.50. Each price is for the whole line. "
        "Answer in one short sentence. Recipes you may suggest:")
DISHES = ["omelette", "rice pudding", "fried rice", "pancakes", "custard",
          "egg fried rice", "milk rice", "scrambled eggs", "frittata", "congee"]
words = HEAD.split()
i = 1
while len(words) < 2000:
    d = DISHES[i % len(DISHES)]
    words += f"Recipe {i}: {d}, uses what the pantry has, ready in {10 + i % 30} minutes.".split()
    i += 1
open("guide.txt", "w").write(" ".join(words[:2000]))
print(len(words[:2000]))
