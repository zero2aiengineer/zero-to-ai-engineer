import torch
for dt in [torch.float32, torch.bfloat16, torch.float16, torch.int8]:
    t = torch.zeros(1, dtype=dt)
    info = torch.finfo(dt) if dt.is_floating_point else torch.iinfo(dt)
    print(str(dt).split('.')[1], t.element_size(), info.max)
print(torch.tensor(70000.0, dtype=torch.float16))
print(torch.tensor(70000.0, dtype=torch.bfloat16))
print(torch.tensor(1/3, dtype=torch.bfloat16).item(), torch.tensor(1/3, dtype=torch.float16).item())
