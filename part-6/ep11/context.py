"""Write a short context for each chunk, as in Anthropic's
"Introducing Contextual Retrieval" (19 Sep 2024): one model call per
chunk, with the whole document and the chunk in the prompt.
In this course the client talks to a local stub (stub.py) that returns
hand-written EXAMPLE contexts. Keys live in environment variables."""
import os
import anthropic

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic()

PROMPT = """<document>
{doc}
</document>
Here is the chunk we want to situate within the whole document
<chunk>
{chunk}
</chunk>
Please give a short succinct context to situate this chunk within the overall document for the purposes of improving search retrieval of the chunk. Answer only with the succinct context and nothing else."""


def context(doc, chunk):
    r = client.messages.create(
        model=MODEL, max_tokens=200,
        messages=[{"role": "user",
                   "content": PROMPT.format(doc=doc, chunk=chunk)}])
    return r.content[0].text


def contextualise(doc, chunks):
    """Prepend each chunk's context, before BM25 and embedding."""
    return [context(doc, c) + "\n\n" + c
            for c in chunks]
