"""Ideas for why cash is short. These are possibilities, never conclusions.

Nothing here touches the database. It only suggests a question and a possible
correction. The app applies a correction only after the user confirms it.
"""

SUPPORTED_ACTIONS = ("set_payment", "delete_entry")


def _entry_label(entry):
    label = f"₹{entry['amount']} sale"
    created_at = entry.get("created_at")
    if created_at:
        label += f" ({created_at[11:16]})"
    return label


def find_suggestions(entries, short_by):
    """Suggest checks for a cash shortage of `short_by` rupees.

    Only cash sales whose amount equals the shortage are suggested:
    1. the later one of two identical sales may have been entered twice;
    2. a sale may really have been paid by UPI.
    """
    if short_by <= 0:
        return []

    matches = sorted(
        (
            entry
            for entry in entries
            if entry["entry_type"] == "cash_sale"
            and entry["payment_mode"] == "cash"
            and entry["amount"] == short_by
        ),
        key=lambda entry: entry["id"],
    )

    suggestions = []

    if len(matches) >= 2:
        later = matches[-1]
        suggestions.append(
            {
                "kind": "maybe_duplicate",
                "entry_id": later["id"],
                "amount": short_by,
                "question": (
                    f"Kya {_entry_label(later)} do baar likh di gayi? "
                    "Ek jaisi sale pehle bhi likhi hui hai."
                ),
                "if_yes": (
                    "Ye entry hata di jayegi. Expected cash "
                    f"₹{short_by} kam ho jayega."
                ),
                "action": {"type": "delete_entry", "entry_id": later["id"]},
            }
        )

    for entry in matches:
        suggestions.append(
            {
                "kind": "maybe_upi",
                "entry_id": entry["id"],
                "amount": short_by,
                "question": (
                    f"Kya {_entry_label(entry)} asal mein UPI se aayi thi?"
                ),
                "if_yes": (
                    "Ye entry Cash se UPI ho jayegi, kyunki UPI ka paisa galle "
                    f"mein nahi jata. Expected cash ₹{short_by} kam ho jayega."
                ),
                "action": {
                    "type": "set_payment",
                    "entry_id": entry["id"],
                    "payment_mode": "upi",
                },
            }
        )

    return suggestions


def preview_action(entries, action):
    """Return a corrected copy of the entries. The originals are not changed."""
    if action["type"] == "set_payment":
        return [
            {**entry, "payment_mode": action["payment_mode"]}
            if entry["id"] == action["entry_id"]
            else dict(entry)
            for entry in entries
        ]
    if action["type"] == "delete_entry":
        return [dict(entry) for entry in entries if entry["id"] != action["entry_id"]]
    raise ValueError(f"Unknown action: {action['type']}")