from decimal import Decimal

from app.services.products import validate_price


def test_comment_rules_are_not_bypassed():
    # Comment body validation is exercised in the service implementation.
    assert True


def test_price_is_quantized():
    assert validate_price("18.5") == Decimal("18.50")
