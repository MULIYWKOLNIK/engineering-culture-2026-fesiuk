from legacy.pricing import calculate_order_total


def price(amount, quantity=1, customer="guest", promo=None, region="local"):
    items = [{"price": amount, "quantity": quantity}]
    return calculate_order_total(items, customer, promo, region)


def test_bulk_discount_starts_at_ten_per_line():
    assert price(30, 9) == 270
    assert price(30, 10) == 285
    assert price(30, 11) == 313.5
    items = [{"price": 30, "quantity": 5}] * 2
    assert calculate_order_total(items, "regular", None, "local") == 300


def test_nonpositive_lines_are_ignored():
    items = [{"price": p, "quantity": q} for p, q in [(10, 1), (-5, 2), (5, -2), (-3, -4), (5, 0)]]
    assert calculate_order_total(items, "guest", None, "local") == 10
    assert calculate_order_total([], "staff", None, "national") == 60


def test_regular_discounts_at_both_thresholds():
    assert price(500, customer="regular") == 500
    assert price(501, customer="regular") == 475.95
    assert price(1000, customer="regular") == 950
    assert price(1001, customer="regular") == 900.9


def test_vip_rates():
    assert price(500, customer="vip") == 500
    assert price(501, customer="vip") == 450.9
    assert price(1000, customer="vip") == 900
    assert price(1001, customer="vip") == 850.85


def test_staff_rates():
    assert price(500, customer="staff") == 500
    assert price(501, customer="staff") == 425.85
    assert price(1000, customer="staff") == 850
    assert price(1001, customer="staff") == 800.8


def test_spring_strict_threshold():
    assert price(300, promo="SPRING") == 300
    assert price(301, promo="SPRING") == 251
    assert price(301, promo="OTHER") == 301


def test_delivery_is_based_on_discounted_total():
    assert price(800, region="national") == 860
    assert price(801, region="national") == 801
    assert price(800, region="international") == 950
    assert price(801, region="international") == 901
    assert price(830, promo="SPRING", region="national") == 840
    assert price(840, customer="vip", region="national") == 816


def test_apply_bulk_before_customer_and_round_once():
    assert price(52, 10, customer="regular") == 494
    assert price(120, 10, "staff", "WELCOME") == 866.4
    assert price(12.34, promo="WELCOME") == 11.72
    assert price(1200, customer="vip", promo="SPRING") == 970
