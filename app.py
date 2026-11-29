import streamlit as st

import cash_logic
import database
from help_text import show_help
from sentence_parser import parse_sentence

TYPES = {"Cash sale (not udhaar)": "cash_sale", "Expense": "expense"}
PAYMENTS = {"Cash": "cash", "UPI": "upi"}
CATEGORIES = ["stock", "transport", "food", "rent", "utilities", "other"]
MISSING_LABELS = {
    "entry_type": "entry type",
    "amount": "amount",
    "payment_mode": "Cash ya UPI",
}

database.init_db()
database.init_cash_table()

st.title("HisaabCheck")
st.write("Voice account book that checks your cash box")

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

# ---------- Opening cash ----------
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

# ---------- New entry: sentence -> draft -> confirm ----------
st.subheader("Nayi entry")
st.write("Wispr Flow se boliye ya yahan type kijiye. Jaise: 300 transport cash")
show_help()

with st.form("sentence_form", clear_on_submit=True):
    sentence = st.text_area("Apna hisaab boliye")
    make_draft = st.form_submit_button("Draft banao")

if make_draft:
    if not sentence.strip():
        st.warning("Pehle kuch boliye ya type kijiye.")
    else:
        draft = parse_sentence(sentence)
        draft["original_text"] = sentence.strip()
        draft["n"] = st.session_state.get("draft_count", 0) + 1
        st.session_state["draft_count"] = draft["n"]
        st.session_state["draft"] = draft

draft = st.session_state.get("draft")

if draft:
    n = draft["n"]
    st.write("Aapne kaha:")
    st.info(draft["original_text"])
    if draft["warning"]:
        st.warning(draft["warning"])
    if draft["missing"]:
        names = ", ".join(MISSING_LABELS[key] for key in draft["missing"])
        st.warning(f"Ye samajh nahi aaya, neeche bhariye: {names}")
    st.write("Draft check kijiye. Galat ho to badal sakte hain.")

    type_labels = list(TYPES)
    type_index = None
    if draft["entry_type"] is not None:
        type_index = list(TYPES.values()).index(draft["entry_type"])
    payment_index = None
    if draft["payment_mode"] is not None:
        payment_index = list(PAYMENTS.values()).index(draft["payment_mode"])
    category_index = CATEGORIES.index(draft["category"] or "other")

    with st.form(f"draft_form_{n}"):
        type_label = st.selectbox("Entry type", type_labels, index=type_index)
        amount = st.number_input(
            "Amount (₹)", min_value=1, step=1, value=draft["amount"]
        )
        payment_label = st.radio(
            "Cash ya UPI?", list(PAYMENTS), index=payment_index
        )
        category = st.selectbox(
            "Category (sirf expense ke liye)", CATEGORIES, index=category_index
        )
        confirm = st.form_submit_button("Confirm aur save")
        cancel = st.form_submit_button("Cancel")

    if cancel:
        del st.session_state["draft"]
        st.rerun()

    if confirm:
        if type_label is None:
            st.warning("Entry type chuniye.")
        elif amount is None:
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
                draft["original_text"],
            )
            del st.session_state["draft"]
            st.session_state["flash"] = "Entry save ho gayi."
            st.rerun()

# ---------- Today's entries ----------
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

# ---------- Cash check ----------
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