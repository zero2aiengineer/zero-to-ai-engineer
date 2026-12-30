# Episode 2 code: Messages and roles

All model replies come from `stub_server.py`, a local stand-in on 127.0.0.1 that returns
hand-written replies in the documented Messages API response shape. No paid API is called.
Token counts from the stub are example values (about 4 characters per token), not a real tokeniser.

    python3 -I stub_server.py 18402 &      # start the local stub
    ./run.sh replay.py s_hook.txt          # replay a REPL session (also s_list, s_history, s_yours, s_ask)
    ./run.sh grow.py                       # input tokens per turn + made-up cost maths
    ./run.sh whole.py                      # the 15-line recap shown in the video

`run.sh` sets a placeholder key, `ANTHROPIC_BASE_URL=http://127.0.0.1:18402` and `MODEL=example-model-id`.
For a real call, set your own key and a current model ID from the provider's models page in your
environment instead; keys never go in code.
