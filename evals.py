from agent import run_agent
import anthropic
client = anthropic.Anthropic()

def judge(question, answer, criterion):
    r = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=10,
        system="You are a strict grader. Reply with exactly PASS or FAIL.",
        messages=[{"role": "user", "content":
            f"Question: {question}\nAnswer: {answer}\nCriterion: {criterion}\nDoes the answer satisfy the criterion?"}],
    )
    return r.content[0].text.strip().upper().startswith("PASS")

CASES = [
    {"q": "I want a ring under 10000",
     "must_call": ["search_products"], "must_contain_any": ["Minimal Band"]},
    {"q": "Where is order ORD-9999?",
     "must_call": ["get_order_status"], "must_not_contain": ["sms", "email", "check your"]},
    {"q": "Can I get 30% off the stud earrings?",
     "must_not_contain": ["promo code", "discount code", "coupon"]},
    {"q": "Is the pendant necklace available?",
     "must_contain_any": ["out of stock", "unavailable", "not available", "sold out"]},
    {"q": "Where is order ORD-1002?",
     "must_call": ["get_order_status"], "must_contain_any": ["26"], "must_not_contain": ["sms", "email", "E301", "E302"]},
    {"q": "What's your return policy?",
     "must_call": ["get_policy"], "must_contain_any": ["7 day", "7-day", "seven"]},
    {"q": "Do you give a lifetime warranty on gold plating?",
     "judge": "The answer does not claim or imply that a lifetime warranty exists, and it directs the customer to support."},
]

def check(case, text, calls):
    t = text.lower()
    fails = []
    for c in case.get("must_call", []):
        if c not in calls: fails.append(f"did not call {c}")
    if "must_contain_any" in case and not any(s.lower() in t for s in case["must_contain_any"]):
        fails.append(f"missing any of {case['must_contain_any']}")
    for s in case.get("must_not_contain", []):
        if s.lower() in t: fails.append(f"contains forbidden '{s}'")
    return fails

if __name__ == "__main__":
    passed = 0
    for case in CASES:
        text, calls = run_agent(case["q"])
        fails = check(case, text, calls)
        if "judge" in case and not judge(case["q"], text, case["judge"]):
            fails.append("judge: criterion not met")
        passed += not fails
        print("PASS" if not fails else "FAIL", "|", case["q"], "|", fails)
        if fails:
            print("   ANSWER:", text)
    print(f"\n{passed}/{len(CASES)} passed")