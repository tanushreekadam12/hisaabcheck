import streamlit as st

import database

TYPES = {"Cash sale (not udhaar)": "cash_sale", "Expense": "expense"}
PAYMENTS = {"Cash": "cash", "UPI": "upi"}
CATEGORIES = ["stock", "transport", "food", "rent", "utilities", "other"]

database.init_db()

st.title("HisaabCheck")
st.write("Voice account book that checks your cash box")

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