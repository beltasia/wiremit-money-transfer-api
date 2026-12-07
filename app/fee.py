
from decimal import Decimal, ROUND_HALF_UP


def calculate_fee(amount: Decimal) -> Decimal:
    """
    Calculate Wiremit's transfer fee.

    Fee is 3% of the transfer amount,
    with a minimum fee of USD 2.00.
    """

    amount = Decimal(str(amount))

    fee = amount * Decimal("0.03")

    fee = max(fee, Decimal("2.00"))

    return fee.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )
