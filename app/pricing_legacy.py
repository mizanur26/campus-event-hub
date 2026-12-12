"""Initial naive pricing helper (intentionally rejected in PR #2 in favor of Strategy pattern)."""


def calculate_ticket_total(base_price: float, quantity: int, discount_type: str) -> float:
    subtotal = base_price * quantity
    if discount_type == "early_bird":
        return round(subtotal * 0.85, 2)
    elif discount_type == "student":
        return round(subtotal * 0.80, 2)
    elif discount_type == "group":
        if quantity >= 5:
            return round(subtotal * 0.75, 2)
        return round(subtotal, 2)
    else:
        return round(subtotal, 2)
