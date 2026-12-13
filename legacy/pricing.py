"""Order discounts are applied to lines, then customer, then promotion."""

BULK_QUANTITY = 10
BULK_RATE = 0.05
LOW_THRESHOLD = 500
HIGH_THRESHOLD = 1000
CUSTOMER_RATES = {"regular": (0.05, 0.10), "vip": (0.10, 0.15), "staff": (0.15, 0.20)}
WELCOME_RATE = 0.05
SPRING_THRESHOLD = 300
SPRING_CREDIT = 50
SHIPPING_THRESHOLD = 800
NATIONAL_FEE = 60
INTERNATIONAL_FEE = 150
REDUCED_FEE = 100


def _subtotal(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if quantity <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * quantity
        if quantity >= BULK_QUANTITY:
            line -= line * BULK_RATE
        total += line
    return total


def _customer_discount(total, customer_type):
    if customer_type not in CUSTOMER_RATES or total <= LOW_THRESHOLD:
        return total
    low, high = CUSTOMER_RATES[customer_type]
    rate = high if total > HIGH_THRESHOLD else low
    return total - total * rate


def _delivery(total, region):
    if region == "local":
        return 0
    reduced = total > SHIPPING_THRESHOLD
    if region == "national":
        return 0 if reduced else NATIONAL_FEE
    return REDUCED_FEE if reduced else INTERNATIONAL_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = _customer_discount(_subtotal(items), customer_type)
    if promo_code == "WELCOME":
        total -= total * WELCOME_RATE
    elif promo_code == "SPRING" and total > SPRING_THRESHOLD:
        total -= SPRING_CREDIT
    return round(max(0, total + _delivery(total, region)), 2)
