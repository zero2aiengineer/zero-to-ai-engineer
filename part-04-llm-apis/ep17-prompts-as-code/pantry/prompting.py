"""Load prompt templates from prompts/ and fill them in."""
from pathlib import Path
from string import Template

HERE = Path(__file__).parent / "prompts"
PANTRY = "eggs 12 USD 3.20\nmilk 2 USD 1.10\nrice 1 USD 4.50"


def load(name):
    path = HERE / f"{name}.txt"
    return Template(path.read_text())


def render(name, **values):
    return load(name).substitute(**values)
