from decimal import Decimal, ROUND_HALF_UP


MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
MIN_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")
CENT = Decimal("0.01")


def calculate_fee(amount: Decimal) -> Decimal:
    if not isinstance(amount, Decimal):
        raise TypeError("amount must be a Decimal")
    if not amount.is_finite():
        raise ValueError("amount must be finite")
    if not MIN_AMOUNT <= amount <= MAX_AMOUNT:
        raise ValueError("amount must be between 10.00 and 1000.00 USD")
    if amount.as_tuple().exponent < -2:
        raise ValueError("amount must have no more than two decimal places")

    percentage_fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(MIN_FEE, percentage_fee)
