import sys, yaml

wf = yaml.safe_load(open(sys.argv[1]))
print(sorted(map(str, wf)))
on = wf.get("on", wf.get(True))
print(on["pull_request"]["paths"])
job = wf["jobs"]["regression"]
print(job["runs-on"], len(job["steps"]))
for s in job["steps"]:
    keys = set(s) - {"name", "uses", "run",
                     "with", "env"}
    assert not keys, keys
    assert ("uses" in s) != ("run" in s)
print("steps ok")
