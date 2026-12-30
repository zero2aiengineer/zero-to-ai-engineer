# Cost budget per task (estimate)

Tokens counted with the cached SmolLM2-135M-Instruct tokenizer: an estimate, every provider has its own tokenizer.
Made-up prices: USD 1.80 per million input tokens, USD 9.00 per million output tokens. Check the provider's pricing page.

Method: one model call per tool call the baseline really made, plus a final answer; each call re-sends the system prompt, tool definitions, question and everything so far. Output per call is an assumption (60 tokens per tool step, 150 for the answer).

- fixed part (system prompt + tool definitions): {'system': 175, 'tools': 1147, 'total': 1322}
- per task: {'fixed_tokens': 1322, 'mean_input': 5486, 'max_input': 27490, 'mean_usd': 0.0124, 'max_usd': 0.0568}
- hard cap per task (budgets.yaml): USD 0.06
