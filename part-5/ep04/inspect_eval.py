# The same four parts in Inspect, run offline: no model is called.
# The solver hands back the saved example replies.
import json
from inspect_ai import Task, task, eval
from inspect_ai.dataset import FieldSpec, json_dataset
from inspect_ai.model import ModelOutput
from inspect_ai.scorer import includes
from inspect_ai.solver import solver

REPLIES = json.load(open("replies_v1.json"))

@solver
def saved_replies():
    async def solve(state, generate):
        state.output = ModelOutput.from_content(
            "saved", REPLIES[state.sample_id])
        return state
    return solve

@task
def bookshop():
    return Task(
        dataset=json_dataset("cases.jsonl",
            FieldSpec(input="question",
                      target="must_include",
                      id="id")),
        solver=saved_replies(),
        scorer=includes())  # target in output

if __name__ == "__main__":
    log = eval(bookshop(), model="mockllm/model", display="none")[0]
    m = log.results.scores[0].metrics
    print("accuracy", m["accuracy"].value)
    print("failed", [s.id for s in log.samples
                     if s.scores["includes"].value != "C"])
