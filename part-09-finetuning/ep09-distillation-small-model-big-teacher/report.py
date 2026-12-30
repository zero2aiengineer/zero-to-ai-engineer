"""Print the numbers shown in the film from results.jsonl and bench.out (no model runs here)."""
import json, sys
R = {(d["which"], d["loss"]): d for d in map(json.loads, open("results.jsonl"))}
B = [json.loads(l) for l in open("bench.out")]
te, m0, kl, raw, l2 = R["teacher", "mse"], R["cut01", "mse0"], R["cut01", "kl"], R["cut01", "mse"], R["l2", "mse0"]
what = sys.argv[1]
if what == "transfer":
    print(f"transfer set: {te['transfer_q']} questions x {te['pages']} pages = {te['transfer_pairs']} pairs")
    print(f"teacher scored them in {te['teacher_label_s']} s")
    print(f"test: {te['test_q']} held-out help questions")
if what == "before":
    print(f"student: 2 layers, {m0['params']:,} weights")
    print(f"rank corr. with teacher {m0['before'][0]}")
    print(f"top-1 page match        {m0['before'][1]}/40")
if what == "train":
    l = [f"{x:.2f}" for x in m0["loss_log"]]
    print("loss by epoch:", " ".join(l[:5])); print("              ", " ".join(l[5:]))
    print(f"train time {m0['train_s']} s (CPU, local, one machine)")
if what == "agree":
    print("loss     rank corr.  top-1 match")
    print(f"before   {m0['before'][0]:.3f}       {m0['before'][1]:>2}/40")
    for name, d in (("mse0", m0), ("kl T=2", kl), ("mse", raw)):
        print(f"{name:<8} {d['after'][0]:.3f}       {d['after'][1]:>2}/40")
if what == "right":
    print(f"teacher (6 layers)    {te['teacher_right']}/40")
    print(f"student before         {m0['before_right']}/40")
    print(f"student after (mse0)  {m0['after_right']}/40")
if what == "cost":
    print("model       weights  layers  file      ms/q")
    for b, mb in zip(B[:2], (te["mb"], m0["mb"])):
        name = "teacher 6L" if b["layers"] == 6 else "student 2L"
        print(f"{name:<11} {b['params']/1e6:.1f}M    {b['layers_params']/1e6:>4.1f}M   {mb} MB  {b['ms_per_query']:>4}")
    print(f"word table (embeddings) in both: {B[0]['embeddings']/1e6:.1f}M")
if what == "l2":
    b = B[2]
    print(f"as published: {l2['before'][0]:.3f}, {l2['before'][1]}/40 top-1")
    print(f"distilled:    {l2['after'][0]:.3f}, {l2['after'][1]}/40 top-1")
    print(f"right page: {l2['before_right']}/40 before, {l2['after_right']}/40 after")
    print(f"{b['params']:,} weights, {l2['mb']} MB, {b['ms_per_query']} ms/q")
