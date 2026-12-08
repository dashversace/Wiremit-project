from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(
    ("amount", "expected_fee"),
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("67.17", "2.02"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_calculate_fee(amount: str, expected_fee: str):
    assert calculate_fee(Decimal(amount)) == Decimal(expected_fee)


@pytest.mark.parametrize("amount", ["9.99", "1000.01", "10.001", "NaN"])
def test_calculate_fee_rejects_invalid_amounts(amount: str):
    with pytest.raises(ValueError):
        calculate_fee(Decimal(amount))


def test_calculate_fee_rejects_float():
    with pytest.raises(TypeError):
        calculate_fee(10.00)  # type: ignore[arg-type]
