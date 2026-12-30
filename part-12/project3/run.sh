#!/bin/sh
# Capstone 3 (research agent), end to end:
# 1. rebuild the eval set from the data, check the plan, score the fixed-script baseline (episode 7);
# 2. run the agent on all 20 tasks over the local stdio MCP server, with model replies from a local stub
#    on 127.0.0.1 (example replies), score it, run the safety and budget tests, print one trace (episode 8);
# 3. score 12 held-out tasks with the frozen generic planner, run the injection tests on placeholder
#    documents, then the release gate, which exits 1 on any missed target (episode 9).
#    SMOL=1 ./run.sh also runs a real local model (cached SmolLM2-360M-Instruct) on 4 held-out tasks.
# No paid API, no real key (a placeholder), no network. Cached tokenizer only. Both servers stop at the end.
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
unset ANTHROPIC_BASE_URL
export ANTHROPIC_API_KEY=placeholder-not-a-key       # never a real key: the stub ignores it
export MODEL="${MODEL:-stub-model}"                  # pick a current model ID from the provider's models page
U="uv run --no-project --with pyyaml==6.0.2 --with jsonschema==4.23.0 --with tokenizers==0.21.1"
A="--with anthropic==2.25.0 --with mcp==2.4.1 --with opentelemetry-sdk==1.46.2"
$U python -B -m research "$@" || exit 1
$U $A python -B -m research.agent_eval || exit 1
$U python -B -m research.view results/agent_traces.jsonl t16
python3 data/make_test_docs.py > /dev/null
$U $A python -B -m research.ship_eval || exit 1
$U $A python -B -m research.inject_eval || exit 1
if [ "${SMOL:-0}" = 1 ]; then
  uv run --no-project --with pyyaml==6.0.2 --with jsonschema==4.23.0 $A --with torch==2.16.0 --with transformers==5.27.1 \
    python -B -m research.smol 2>&1 | grep -v "Loading weights"
fi
$U python -B -m research.gate
