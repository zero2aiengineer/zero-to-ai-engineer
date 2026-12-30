"""Faithfulness and answer relevance, in the shape Es et al. (2023) define.
The two LLM steps (verify claims, write questions) go to a model client;
here that client points at a local stub with hand-written examples."""
import os, re
import anthropic
from helpcentre import embed

MODEL = os.environ["MODEL"]  # pick a current model ID from the provider's models page
client = anthropic.Anthropic()  # key from ANTHROPIC_API_KEY, never in code

def ask(prompt):
    r = client.messages.create(model=MODEL, max_tokens=400,
        messages=[{"role": "user", "content": prompt}])
    return r.content[0].text

# stand-in: RAGAS uses an LLM for this step
def split_claims(answer):
    claims = []
    for s in re.split(r"(?<=[.!?])\s+", answer):
        claims += [c.strip(" .")
                   for c in s.split(", and ")]
    return [c for c in claims if c]

VERIFY = """Consider the context and the statements below. For each statement,
decide whether it is supported by the information in the context.
Give a brief explanation, then a verdict: Yes or No.

<context>
{context}
</context>

Statements:
{statements}"""

def judge(claims, context):
    lines = "\n".join(f"{i}. {c}" for i, c in enumerate(claims, 1))
    return ask(VERIFY.format(context=context, statements=lines))

def verdicts(claims, context):
    return re.findall(r"Verdict: (Yes|No)", judge(claims, context))

def faithfulness(answer, context):
    claims = split_claims(answer)
    v = verdicts(claims, context)
    assert len(v) == len(claims)
    return v.count("Yes") / len(claims)

QUESTIONS = """Generate {n} questions for the given answer, one per line.

Answer: {answer}"""

def gen_questions(answer, n=3):
    text = ask(QUESTIONS.format(n=n, answer=answer))
    return [l.strip() for l in text.splitlines() if l.strip()][:n]

def cosines(question, gen):
    q, g = embed([question]), embed(gen)
    return [round(float(x), 3) for x in g @ q[0]]

def relevance(question, answer, n=3):
    gen = gen_questions(answer, n)
    sims = cosines(question, gen)
    return round(sum(sims) / len(sims), 2)
