import unittest

import cash_logic
from mismatch_logic import SUPPORTED_ACTIONS, find_suggestions, preview_action


def sale(entry_id, amount, mode="cash"):
    return {"id": entry_id, "entry_type": "cash_sale", "amount": amount,
            "payment_mode": mode, "created_at": "2026-11-29T10:00:00+05:30"}


def expense(entry_id, amount, mode="cash"):
    return {"id": entry_id, "entry_type": "expense", "amount": amount,
            "payment_mode": mode, "created_at": "2026-11-29T11:00:00+05:30"}


def check(opening, entries, counted):
    breakdown = cash_logic.cash_breakdown(opening, entries)
    return cash_logic.compare_cash(breakdown["expected"], counted)


class MismatchHelperTests(unittest.TestCase):
    def test_sale_really_paid_by_upi(self):
        entries = [sale(1, 2500), expense(2, 300), sale(3, 200)]
        result = check(500, entries, 2700)
        self.assertEqual(result, {"status": "short", "difference": 200})

        suggestions = find_suggestions(entries, result["difference"])
        self.assertEqual([s["kind"] for s in suggestions], ["maybe_upi"])
        self.assertEqual(suggestions[0]["entry_id"], 3)

        fixed = preview_action(entries, suggestions[0]["action"])
        self.assertEqual(check(500, fixed, 2700)["status"], "match")

    def test_possible_duplicate_sale(self):
        entries = [sale(1, 200), sale(2, 200)]
        result = check(500, entries, 700)
        self.assertEqual(result["difference"], 200)

        suggestions = find_suggestions(entries, result["difference"])
        self.assertEqual(suggestions[0]["kind"], "maybe_duplicate")
        self.assertEqual(suggestions[0]["entry_id"], 2)

        fixed = preview_action(entries, suggestions[0]["action"])
        self.assertEqual(len(fixed), 1)
        self.assertEqual(check(500, fixed, 700)["status"], "match")

    def test_no_suggestion_when_nothing_fits(self):
        entries = [sale(1, 2500), expense(2, 300)]
        self.assertEqual(find_suggestions(entries, 150), [])

    def test_upi_sales_and_expenses_are_not_suggested(self):
        entries = [sale(1, 200, "upi"), expense(2, 200)]
        self.assertEqual(find_suggestions(entries, 200), [])

    def test_no_suggestion_without_a_shortage(self):
        entries = [sale(1, 200)]
        self.assertEqual(find_suggestions(entries, 0), [])
        self.assertEqual(find_suggestions(entries, -50), [])

    def test_preview_does_not_change_the_original(self):
        entries = [sale(1, 200), sale(2, 200)]
        preview_action(entries, {"type": "delete_entry", "entry_id": 2})
        preview_action(
            entries, {"type": "set_payment", "entry_id": 1, "payment_mode": "upi"}
        )
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["payment_mode"], "cash")

    def test_only_fix_actions_are_ever_suggested(self):
        entries = [sale(1, 200), sale(2, 200), sale(3, 200)]
        for suggestion in find_suggestions(entries, 200):
            self.assertIn(suggestion["action"]["type"], SUPPORTED_ACTIONS)

    def test_unknown_action_is_rejected(self):
        with self.assertRaises(ValueError):
            preview_action([sale(1, 200)], {"type": "add_entry"})


if __name__ == "__main__":
    unittest.main()