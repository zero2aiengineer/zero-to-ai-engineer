import json
from dataclasses import dataclass
from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import Evaluator

cases = [json.loads(l) for l in open("cases.jsonl")]
REPLIES = json.load(open("replies_v1.json"))

def saved_reply(case_id: str) -> str:  # no model
    return REPLIES[case_id]

@dataclass
class MustInclude(Evaluator):
    def evaluate(self, ctx) -> bool:
        return ctx.metadata["must"] in ctx.output

ds = Dataset(name="bookshop",
    cases=[Case(name=c["id"], inputs=c["id"],
            metadata={"must": c["must_include"]})
           for c in cases],
    evaluators=[MustInclude()])
report = ds.evaluate_sync(saved_reply, progress=False)
fails = [r.name for r in report.cases
         if not r.assertions["MustInclude"].value]
print("fail", fails)
print("pass rate", report.averages().assertions)
