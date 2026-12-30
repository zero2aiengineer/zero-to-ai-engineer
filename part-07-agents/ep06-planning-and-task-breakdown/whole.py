# The whole idea in 15 lines (the "whole" scene). plan.execute() is the
# fuller version: it prints each step and returns a status.
plan = make_plan(REQ)              # model: JSON
if check_plan(plan, CUSTOMER):
    raise ValueError("bad plan")
done, todo, used = [], list(plan["steps"]), 0
while todo:
    step = todo.pop(0)
    out = TOOLS[step["tool"]](**step["args"])
    done.append({"step": step, "result": out})
    if "error" in out:
        if used == 2: break        # max_replans
        used += 1
        new = replan(done, out["error"])
        if check_plan(new, CUSTOMER): break
        todo = list(new["steps"])
print(write_reply(done))
