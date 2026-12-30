"""Check that no eval case was copied into the prompt's examples.
Word 4-grams (four words in a row) shared between a case and the
examples flag a leak."""
import json

CASES = "../shared/cases.jsonl"
cases = [json.loads(l) for l in open(CASES)]
EXAMPLES = open("prompt_examples.txt").read()

def grams(text, n=4):
    w = text.lower().split()
    return {tuple(w[i:i + n])
            for i in range(len(w) - n + 1)}

def leaked(case, examples, n=4):
    return bool(grams(case, n) & grams(examples, n))
