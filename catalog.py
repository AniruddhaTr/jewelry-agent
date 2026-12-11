PRODUCTS = [
    {"id": "R101", "name": "Solitaire Gold Ring", "category": "ring", "price": 12999, "metal": "18k gold", "stock": 5},
    {"id": "R102", "name": "Minimal Band Ring", "category": "ring", "price": 6499, "metal": "14k gold", "stock": 12},
    {"id": "N201", "name": "Pendant Necklace", "category": "necklace", "price": 9999, "metal": "18k gold", "stock": 0},
    {"id": "N202", "name": "Layered Chain Necklace", "category": "necklace", "price": 14999, "metal": "18k gold", "stock": 3},
    {"id": "E301", "name": "Stud Earrings", "category": "earrings", "price": 4999, "metal": "14k gold", "stock": 20},
    {"id": "E302", "name": "Hoop Earrings", "category": "earrings", "price": 7999, "metal": "18k gold", "stock": 8},
]

ORDERS = {
    "ORD-1001": {"status": "shipped", "eta": "2026-11-22", "items": ["R101"]},
    "ORD-1002": {"status": "processing", "eta": "2026-11-26", "items": ["E301", "E302"]},
}

POLICIES = {
    "returns": "Returns accepted within 7 days of delivery for unworn items with original packaging.",
    "shipping": "Free shipping across India on orders above 5000 INR. Delivery takes 3-7 business days. No international shipping.",
    "notifications": "Order updates are sent by WhatsApp only.",
}

def get_policy(topic):
    return {"policy": POLICIES[topic]} if topic in POLICIES else {"error": "no policy found for this topic"}

def search_products(category=None, max_price=None):
    results = PRODUCTS
    if category:
        results = [p for p in results if p["category"] == category]
    if max_price is not None:
        results = [p for p in results if p["price"] <= max_price]
    return results

def get_order_status(order_id):
    order = ORDERS.get(order_id)
    if not order:
        return {"error": "order not found"}
    names = {p["id"]: p["name"] for p in PRODUCTS}
    return {**order, "items": [names[i] for i in order["items"]]}