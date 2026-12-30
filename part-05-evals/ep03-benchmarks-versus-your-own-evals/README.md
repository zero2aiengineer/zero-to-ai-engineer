Episode 3 code: Benchmarks versus your own evals.
No API is called. replies_model_a.json / replies_model_b.json are hand-written example replies
for two made-up models; the scores in made_up_board.py are made up. The scoring code runs for real.
Uses the shared cases in ../shared/cases.jsonl.

Run from this folder:
  uv run --no-project --python 3.12 python -I bookshop_eval.py   # a 6/10, b 9/10
  uv run --no-project --python 3.12 python -I transcript.py      # replays every REPL line in the video
run_output.txt holds the output of both.
