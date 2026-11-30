import unittest

from summary import payment_summary


def entry(entry_type, amount, mode):
    return {"entry_type": entry_type, "amount": amount, "payment_mode": mode}


class SummaryTests(unittest.TestCase):
    def test_splits_cash_and_upi(self):
        entries = [
            entry("cash_sale", 2500, "cash"),
            entry("cash_sale", 800, "upi"),
            entry("expense", 300, "cash"),
            entry("expense", 150, "upi"),
            entry("cash_sale", 200, "upi"),
        ]
        self.assertEqual(
            payment_summary(entries),
            {"cash_sales": 2500, "upi_sales": 1000,
             "cash_expenses": 300, "upi_expenses": 150},
        )

    def test_empty_day_is_all_zero(self):
        self.assertEqual(
            payment_summary([]),
            {"cash_sales": 0, "upi_sales": 0, "cash_expenses": 0, "upi_expenses": 0},
        )


if __name__ == "__main__":
    unittest.main()