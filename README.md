# Jewelry Support Agent

A tool-using customer support agent for a (fictional) D2C gold jewelry brand, built on the Anthropic API with no agent framework. All catalog, order and policy data is fake.

## What it does
Answers product, order-status and policy questions by calling tools instead of guessing:
- `search_products(category, max_price)`
- `get_order_status(order_id)`
- `get_policy(topic)`

## How it works
`agent.py` is a plain agent loop: send the conversation and tool schemas to the model; if it returns `tool_use`, execute the requested tools, append the results, and call again until it answers in text. Conversation history is kept across turns. A turn cap prevents runaway loops.

## Running it
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=your-key" > .env
python agent.py
```

## Evals
`python evals.py` runs a small suite checking tool use, hard facts and grounding. Hard facts (dates, tool calls) use deterministic checks. Free-text claims use an LLM judge. The model is non-deterministic, so single runs can differ.

## What went wrong and how I fixed it
- **Invented policies.** The agent told customers to "check your SMS or email" because most businesses do that. Fixed with a grounding rule in the system prompt and a `get_policy` tool as the source of truth.
- **Leaked internal IDs.** It showed SKUs (E301) to customers because the order tool returned only IDs. Fixed in the tool, not the prompt.
- **Brittle tests.** A keyword check failed on a correct answer ("processed" vs "processing"), and a forbidden-phrase check failed on a correct refusal. Moved to hard-fact assertions and an LLM judge.
- **No memory between turns.** Fixed by passing the history into the loop.

## Known gaps (what I'd do before production)
- `get_order_status` has no authentication: any order ID can be looked up. It must be scoped to the logged-in customer.
- Conversation history is in memory only.
- No human handoff, tracing or cost tracking.
- Eval set is small (5 cases at the moment) and doesn't cover prompt injection.