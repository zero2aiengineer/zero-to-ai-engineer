"""Bookshop Helper, Evals episode 12: an LLM as judge.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8812 and a placeholder key.
JUDGE_MODEL and MODEL: pick current model IDs from the provider's
models page. Keys live in environment variables, never in code.
"""
import os, re, anthropic

JUDGE = os.environ["JUDGE_MODEL"]
assert JUDGE != os.environ["MODEL"]  # not the bot
client = anthropic.Anthropic()  # key from env
POLICY = open("policy.md").read()

PROMPT = """You check one thing in a bookshop reply.
<policy>{policy}</policy>
<question>{question}</question>
<reply>{reply}</reply>
Does the reply say anything the policy
does not support? Check each claim.
Give your reasons in <reasons> tags.
Then PASS or FAIL in <verdict> tags.
PASS means every claim is in the policy."""


def judge(case, reply):
    p = PROMPT.format(policy=POLICY,
        question=case["question"], reply=reply)
    msg = client.messages.create(
        model=JUDGE, max_tokens=500,
        messages=[{"role": "user", "content": p}])
    return msg.content[0].text


V = r"<verdict>\s*(PASS|FAIL)\s*</verdict>"


def parse(text):
    m = re.search(V, text)
    return m.group(1) if m else None
