import unittest

from upi_check import compare_upi


class UpiCheckTests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(compare_upi(800, 800), {"status": "match", "difference": 0})

    def test_app_shows_less_than_recorded(self):
        self.assertEqual(compare_upi(800, 600), {"status": "short", "difference": 200})

    def test_app_shows_more_than_recorded(self):
        self.assertEqual(compare_upi(800, 1000), {"status": "extra", "difference": 200})

    def test_no_upi_sales_recorded(self):
        self.assertEqual(compare_upi(0, 0)["status"], "match")


if __name__ == "__main__":
    unittest.main()