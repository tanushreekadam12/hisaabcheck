import streamlit as st

import cash_logic
from summary import payment_summary


def compare_upi(recorded_sales, reported_total):
    """Compare recorded UPI sales with the total the user reads from their UPI app."""
    return cash_logic.compare_cash(recorded_sales, reported_total)


def show_upi_check(entries):
    # The key keeps the section open after the app reruns.
    with st.expander("UPI check (optional)", key="upi_open", on_change="rerun"):
        _show_upi_body(entries)


def _show_upi_body(entries):
    with st.form("upi_check_form"):
        reported = st.number_input(
            "UPI app ya soundbox ke hisaab se aaj kitna aaya? (₹)",
            min_value=0,
            step=1,
            value=None,
        )
        upi_checked = st.form_submit_button("Check UPI")

    if upi_checked:
        if reported is None:
            st.warning("UPI app ka total likhiye.")
        else:
            st.session_state["upi_reported"] = int(reported)

    reported_total = st.session_state.get("upi_reported")
    if reported_total is None:
        st.caption(
            "UPI app ka aaj ka total dekhkar likhiye. HisaabCheck bank se apne "
            "aap nahi jodta."
        )
        return

    recorded = payment_summary(entries)["upi_sales"]
    result = compare_upi(recorded, reported_total)
    st.write(f"Likhi hui UPI sales: ₹{recorded}")
    st.write(f"UPI app ka total: ₹{reported_total}")

    if result["status"] == "match":
        st.success("UPI hisaab match ho gaya.")
    elif result["status"] == "short":
        st.error(f"UPI app mein ₹{result['difference']} kam hai.")
        st.write(
            "Shayad koi sale UPI likh di gayi jo cash mein hui thi, "
            "ya UPI ki entry galat hai."
        )
    else:
        st.error(f"UPI app mein ₹{result['difference']} zyada hai.")
        st.write(
            "Shayad koi UPI sale likhna reh gaya, ya koi UPI sale "
            "cash likh di gayi."
        )