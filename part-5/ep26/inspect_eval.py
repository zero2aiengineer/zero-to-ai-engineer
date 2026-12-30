import json
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ModelOutput
from inspect_ai.scorer import includes
from inspect_ai.solver import solver

cases = [json.loads(l) for l in open("cases.jsonl")]
REPLIES = json.load(open("replies_v1.json"))
SAMPLES = [Sample(id=c["id"], input=c["question"],
                  target=c["must_include"])
           for c in cases]

@solver
def saved_reply():              # no model call
    async def solve(state, generate):
        text = REPLIES[state.sample_id]
        state.output = ModelOutput.from_content(
            "mockllm/model", text)
        return state
    return solve

@task
def bookshop():
    return Task(dataset=SAMPLES,
                solver=saved_reply(),
                scorer=includes())
