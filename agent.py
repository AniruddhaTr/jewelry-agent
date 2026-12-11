import json
from dotenv import load_dotenv
import anthropic
from catalog import search_products, get_order_status, get_policy

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-sonnet-5-5"

SYSTEM = (
    "You are a shopping assistant for a D2C gold jewelry brand. "
    "Use the tools to look up products and orders. Never invent products, prices or order details. "
    "Prices are in INR. Be concise and warm."
    "Only state facts that came from tool results or this prompt. "
    "Do not mention policies, notifications (SMS/email), refunds, discounts, shipping rules or timelines unless a tool returned them. "
    "If you don't know, say so and suggest contacting customer support."
)

TOOLS = [
    {
        "name": "search_products",
        "description": "Search the catalog. Filter by category (ring, necklace, earrings) and/or max price in INR.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["ring", "necklace", "earrings"]},
                "max_price": {"type": "number"},
            },
        },
    },
    {
        "name": "get_order_status",
        "description": "Get the status and ETA of an order by its order ID, e.g. ORD-1001.",
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
        {
        "name": "get_policy",
        "description": "Get the store's official policy text. Use for any question about returns, shipping or order notifications.",
        "input_schema": {
            "type": "object",
            "properties": {"topic": {"type": "string", "enum": ["returns", "shipping", "notifications"]}},
            "required": ["topic"],
        },
    },
]

TOOL_FUNCS = {"search_products": search_products, "get_order_status": get_order_status, "get_policy": get_policy}


def run_agent(user_message, max_turns=8):
    messages = [{"role": "user", "content": user_message}]
    calls = []
    for _ in range(max_turns):
        response = client.messages.create(
            model=MODEL, max_tokens=1024, system=SYSTEM, tools=TOOLS, messages=messages
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text"),calls

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                calls.append(block.name)
                print(f"  [tool] {block.name}({block.input})")
                result = TOOL_FUNCS[block.name](**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": tool_results})

    return "Sorry, I couldn't finish that request.", calls


if __name__ == "__main__":
    while True:
        q = input("\nYou: ")
        if q.strip().lower() in {"quit", "exit"}:
            break
        print("Agent:", run_agent(q)[0])