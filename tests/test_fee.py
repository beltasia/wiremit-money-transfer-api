
from decimal import Decimal
from app.fee import calculate_fee


def test_fee_calculation():
    test_cases = [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ]

    for amount, expected_fee in test_cases:
        result = calculate_fee(Decimal(amount))

        assert result == Decimal(expected_fee)
