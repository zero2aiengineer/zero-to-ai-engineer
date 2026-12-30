import os, sys, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qlora_toy as Q
Q.VERBOSE = False
orig = torch.manual_seed
for seed in (1, 2, 3):
    Q.torch.manual_seed = lambda _s, seed=seed: orig(seed)
    print(seed, "fp32", Q.run(False), "4bit", Q.run(True))
