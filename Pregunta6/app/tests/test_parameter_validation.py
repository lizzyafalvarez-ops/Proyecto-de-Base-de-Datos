import pytest
from datetime import date

from app.services.procedures import validate_id, validate_dates
from app.services.products import validate_price
from app.services.species import build_species_filter


def test_validate_id():
    assert validate_id(1) == 1
    for invalid in (0, -1, True, "1"):
        with pytest.raises(ValueError):
            validate_id(invalid)


def test_validate_dates():
    validate_dates(date(2026, 1, 1), date(2026, 1, 31))
    with pytest.raises(ValueError):
        validate_dates(date(2026, 2, 1), date(2026, 1, 31))


@pytest.mark.parametrize("value", ["0", "-1", "nan", "1000001"])
def test_reject_invalid_price(value):
    with pytest.raises(ValueError):
        validate_price(value)


def test_accept_valid_price():
    assert str(validate_price("18.50")) == "18.50"


def test_species_filter_is_safe():
    result = build_species_filter("neon", "Pez", "Agua dulce tropical")
    assert "$or" in result
    with pytest.raises(ValueError):
        build_species_filter("'); drop database")
