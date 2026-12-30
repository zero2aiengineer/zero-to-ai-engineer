"""Replay every REPL line shown in Fine-tuning #3. Usage: replay.py <part>"""
import code, os, sys, warnings
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); os.chdir(HERE)
LINES = {
 "hook": [
  "from prep import *",
  "rows = load()",
  "len(rows)",
  "score(rows)  # random 5-fold split, all 600",
  "leaks(rows, key=str)  # test rows copied word for word",
 ],
 "look": [
  "from prep import *",
  "from datasets import load_dataset",
  "F = 'messages.jsonl'",
  "ds = load_dataset('json', data_files=F)['train']",
  "ds.num_rows, ds.column_names",
  "counts(ds)",
  "lengths(ds)  # words per message",
  "ds[:3]['text']",
  "len(ds.unique('text'))",
  "rows = load()",
  "norm('Hi, Where is my order BK-1003?')",
  "len(dedupe(rows, key=str)), len(dedupe(rows))",
  "clean = dedupe(rows)",
  "a = 'reset my password please'",
  "cosine(a, 'Hi, ' + a)",
  "cosine('Is Small Habits in stock?', 'Are you hiring?')",
  "pairs = near_pairs(clean)  # cosine >= 0.9",
  "len(pairs), len(set(groups(clean)))",
  "cross_label(clean, pairs)  # pairs with two labels",
 ],
 "split": [
  "from prep import *",
  "clean = dedupe(load())",
  "leaks(clean)",
  "straddle(clean)  # near twins across the split",
  "score(clean)  # deduped, random split",
  "straddle(clean, split='group')",
  "score(clean, split='group')",
 ],
 "fix": [
  "from prep import *",
  "clean = dedupe(load())",
  "counts(clean)",
  "score(clean, split='group')",
  "score(clean, split='group', weights='balanced')",
  "best = dict(split='group', weights='balanced')",
  "score(clean, **best, noise=0.1, seeds=5)",
  "score(clean, **best, noise=0.1, to='other', seeds=5)",
  "score(clean, **best, test_noise=0.1, seeds=5)",
 ],
 "write": [
  "from prep import *",
  "from datasets import Dataset",
  "train, test = group_split(dedupe(load()))",
  "len(train), len(test)",
  "rec = [to_chat(r) for r in train]",
  "Dataset.from_list(rec).to_json('router_train.jsonl')",
  "rec = [to_chat(r) for r in test]",
  "Dataset.from_list(rec).to_json('router_test.jsonl')",
  "import json",
  "json.loads(open('router_train.jsonl').readline())",
 ],
}
con = code.InteractiveConsole()
more = False
for line in LINES[sys.argv[1]]:
    print(("... " if more else ">>> ") + line)
    more = con.push(line)
