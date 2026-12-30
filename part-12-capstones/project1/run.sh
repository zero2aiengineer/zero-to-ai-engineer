#!/bin/sh
# Capstone 1 (support assistant).
# Episode 1: check the plan, write plan/budget.md, score the keyword baseline (results/baseline.json).
# Episode 2: build the assistant (hybrid search + reranker, guardrails, FastAPI /ask) and score it
#            through the API against the local stub (results/build.json).
# Episode 3: eval suite (held-out set, faithfulness, red-team, load test, cost) and the release gate,
#            first on episode 2's build (blocked), then with the fixes in CHANGELOG.md (go).
# No paid API, no real key, no network: the model is a local stub with hand-written example replies,
# and the cached embedding and reranker models load with HF_HUB_OFFLINE=1.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL
export HF_HUB_OFFLINE=1 ANTHROPIC_API_KEY=placeholder-not-a-key MODEL="${MODEL:-example-model}"
uv run --no-project --with pyyaml==6.0.2 --with rank-bm25==0.2.2 \
  --with tokenizers==0.21.1 python -B -m support "$@" || exit 1
uv run --no-project --with pyyaml==6.0.2 --with rank-bm25==0.2.2 --with sentence-transformers==6.3.0 \
  --with anthropic==2.25.0 --with fastapi==0.168.5 --with uvicorn==0.58.0 --with httpx==0.29.0 \
  python -B -m support.build 2>&1 | grep -v -E "Loading weights|Warning: You are|Could not reach the Hub"
run3() {
  uv run --no-project --with pyyaml==6.0.2 --with rank-bm25==0.2.2 --with sentence-transformers==6.3.0 \
    --with anthropic==2.25.0 --with fastapi==0.168.5 --with uvicorn==0.58.0 --with httpx==0.29.0 \
    python -B -m "$@" 2>&1 | grep -v -E "Loading weights|Warning: You are|Could not reach the Hub"
}
echo "== episode 3, run 1: episode 2's build"
run3 support.evaluate --before-fix
run3 support.gate results/heldout-before.json | tee results/gate-before.txt
echo "== episode 3, run 2: with the fixes in CHANGELOG.md"
run3 support.evaluate
run3 support.gate | tee results/gate.txt
grep -q "RELEASE: go" results/gate.txt
