import streamlit as st

import cash_logic
import database

TYPES = {"Cash sale (not udhaar)": "cash_sale", "Expense": "expense"}
PAYMENTS = {"Cash": "cash", "UPI": "upi"}
CATEGORIES = ["stock", "transport", "food", "rent", "utilities", "other"]

database.init_db()
database.init_cash_table()

st.title("HisaabCheck")
st.write("Voice account book that checks your cash box")

st.subheader("Opening cash")

with st.form("opening_form", clear_on_submit=True):
    opening_input = st.number_input(
        "Aaj ka opening cash (₹)", min_value=0, step=1, value=None
    )
    opening_saved = st.form_submit_button("Save opening cash")

if opening_saved:
    if opening_input is None:
        st.warning("Opening cash likhiye.")
    else:
        database.set_opening_cash(int(opening_input))

opening_cash = database.get_opening_cash()
if opening_cash is not None:
    st.info(f"Aaj ka opening cash: ₹{opening_cash}")

st.subheader("Nayi entry")

with st.form("entry_form", clear_on_submit=True):
    type_label = st.selectbox("Entry type", list(TYPES))
    amount = st.number_input("Amount (₹)", min_value=1, step=1, value=None)
    payment_label = st.radio("Cash ya UPI?", list(PAYMENTS), index=None)
    category = st.selectbox("Category (sirf expense ke liye)", CATEGORIES)
    saved = st.form_submit_button("Save")

if saved:
    if amount is None:
        st.warning("Amount likhiye.")
    elif payment_label is None:
        st.warning("Cash ya UPI chuniye.")
    else:
        entry_type = TYPES[type_label]
        database.add_entry(
            entry_type,
            int(amount),
            PAYMENTS[payment_label],
            category if entry_type == "expense" else None,
        )
        st.success("Entry save ho gayi.")

st.subheader("Aaj ki entries")
entries = database.get_today_entries()

if entries:
    rows = [
        {
            "Time": entry["created_at"][11:16],
            "Type": entry["entry_type"].replace("_", " "),
            "Amount (₹)": entry["amount"],
            "Payment": entry["payment_mode"].upper(),
            "Category": entry["category"] or "",
        }
        for entry in entries
    ]
    st.dataframe(rows, hide_index=True)
else:
    st.info("Aaj koi entry nahi hai.")

st.subheader("Cash check")

if opening_cash is None:
    st.info("Cash check ke liye pehle opening cash save kijiye.")
else:
    with st.form("cash_check_form"):
        counted = st.number_input(
            "Galla mein kitna cash hai? (₹)", min_value=0, step=1, value=None
        )
        checked = st.form_submit_button("Check cash")

    if checked:
        if counted is None:
            st.warning("Gina hua cash likhiye.")
        else:
            breakdown = cash_logic.cash_breakdown(opening_cash, entries)
            result = cash_logic.compare_cash(breakdown["expected"], int(counted))
            st.write(
                f"₹{breakdown['opening']} opening "
                f"+ ₹{breakdown['cash_sales']} cash sales "
                f"- ₹{breakdown['cash_expenses']} cash expenses "
                f"= ₹{breakdown['expected']} expected"
            )
            st.write(f"Gina hua cash: ₹{int(counted)}")

            if result["status"] == "match":
                st.success("Hisaab match ho gaya.")
            else:
                word = "kam" if result["status"] == "short" else "zyada"
                st.error(f"Cash ₹{result['difference']} {word} hai.")
                st.write("Missing ya galat entry check kijiye, ya cash dobara giniye.")