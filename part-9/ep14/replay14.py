"""Run the film's >>> lines through a real interactive console and print exactly what Python prints."""
import code, io, contextlib, torch
blocks = {
 "surprise": ["flop_per_token = 2 * 361_821_120", "round(flop_per_token * 174.8 / 1e9, 1)", "round(126.5 / 5462.5 * 100, 1)"],
 "matmul": ["n = 4096", "n * n", "2 * n ** 3"],
 "intensity": ["n, B = 4096, 4", "moved = 3 * n * n * B", "round(2 * n**3 / moved, 1)", "round(n * n / moved, 3)", "round(5462.5 / 221.9)"],
 "pertoken": ["n = 361_821_120", "round(n * 2 / 1e9 * 174.8, 1)", "round(n * 4 / 1e9 * 117.1, 1)", "round(174.8 / 117.1, 2)"],
 "dtypes": ["import torch", "for dt in [torch.float32, torch.bfloat16,\n           torch.float16, torch.int8]:\n    print(dt, torch.zeros(1, dtype=dt).element_size())\n",
            "torch.tensor(70000.0, dtype=torch.float16)", "torch.tensor(70000.0, dtype=torch.bfloat16)"],
 "sizing": ["weights = 8e9 * 2 / 1e9", "kv_tok = 2 * 32 * 8 * 128 * 2", "kv = kv_tok * 8192 * 4 / 1e9", "round(weights, 1), kv_tok, round(kv, 1)"],
}
for name, lines in blocks.items():
    print("==", name); con = code.InteractiveConsole()
    for src in lines:
        print(">>> " + src.rstrip("\n").replace("\n", "\n... "))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): con.push(src) if "\n" not in src else [con.push(l) for l in src.split("\n")]
        if buf.getvalue(): print(buf.getvalue(), end="")
