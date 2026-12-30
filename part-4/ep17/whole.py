from prompting import render, PANTRY
from pantry import ask

prompt = render("total", pantry=PANTRY,
                question="Total cost?")
print(ask(prompt))
