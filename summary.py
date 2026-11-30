import streamlit as st


def payment_summary(entries):
    """Add up today's sales and expenses, split by Cash and UPI."""
    totals = {}
    for entry in entries:
        key = (entry["entry_type"], entry["payment_mode"])
        totals[key] = totals.get(key, 0) + entry["amount"]
    return {
        "cash_sales": totals.get(("cash_sale", "cash"), 0),
        "upi_sales": totals.get(("cash_sale", "upi"), 0),
        "cash_expenses": totals.get(("expense", "cash"), 0),
        "upi_expenses": totals.get(("expense", "upi"), 0),
    }


def show_summary(entries):
    if not entries:
        return
    s = payment_summary(entries)
    st.subheader("Aaj ka total")
    st.dataframe(
        [
            {
                "Type": "Sales",
                "Cash (₹)": s["cash_sales"],
                "UPI (₹)": s["upi_sales"],
                "Total (₹)": s["cash_sales"] + s["upi_sales"],
            },
            {
                "Type": "Expenses",
                "Cash (₹)": s["cash_expenses"],
                "UPI (₹)": s["upi_expenses"],
                "Total (₹)": s["cash_expenses"] + s["upi_expenses"],
            },
        ],
        hide_index=True,
    )
    st.caption(
        "Sirf Cash galle ke hisaab mein ginta hai. UPI ka paisa bank mein jata "
        "hai, isliye cash check mein nahi judta."
    )