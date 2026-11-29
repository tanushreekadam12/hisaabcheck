def total_cash(entries, entry_type):
    """Add up the cash amounts for one entry type. UPI is left out."""
    return sum(
        entry["amount"]
        for entry in entries
        if entry["entry_type"] == entry_type and entry["payment_mode"] == "cash"
    )


def cash_breakdown(opening_cash, entries):
    cash_sales = total_cash(entries, "cash_sale")
    cash_expenses = total_cash(entries, "expense")
    return {
        "opening": opening_cash,
        "cash_sales": cash_sales,
        "cash_expenses": cash_expenses,
        "expected": opening_cash + cash_sales - cash_expenses,
    }


def compare_cash(expected, counted):
    difference = counted - expected
    if difference == 0:
        status = "match"
    elif difference < 0:
        status = "short"
    else:
        status = "extra"
    return {"status": status, "difference": abs(difference)}