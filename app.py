import streamlit as st

import cash_logic
import database
from answer_parser import parse_answer
from help_text import show_help
from mismatch_logic import find_suggestions, preview_action
from sentence_parser import parse_sentence
from style import show_header, step_heading
from summary import show_summary
from upi_check import show_upi_check

TYPES = {"Sale": "cash_sale", "Expense": "expense"}
TYPE_NAMES = {value: label for label, value in TYPES.items()}
PAYMENTS = {"Cash": "cash", "UPI": "upi"}
CATEGORIES = ["stock", "transport", "food", "rent", "utilities", "other"]
MISSING_LABELS = {
    "entry_type": "entry type",
    "amount": "amount",
    "payment_mode": "Cash ya UPI",
}

database.init_db()
database.init_cash_table()

st.set_page_config(page_title="HisaabCheck")

show_header()

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

# The key keeps the chosen tab open after the app reruns.
entry_tab, book_tab, check_tab = st.tabs(
    ["Entry", "Hisaab", "Galla check"], key="main_tab", on_change="rerun"
)

with entry_tab:
    # ---------- Opening cash ----------
    step_heading(1, "Opening cash")

    with st.form("opening_form", clear_on_submit=True):
        col_input, col_save = st.columns([3, 1], vertical_alignment="bottom")
        opening_input = col_input.number_input(
            "Aaj ka opening cash (₹)", min_value=0, step=1, value=None
        )
        opening_saved = col_save.form_submit_button(
            "Save opening cash", width="stretch"
        )

    if opening_saved:
        if opening_input is None:
            st.warning("Opening cash likhiye.")
        else:
            database.set_opening_cash(int(opening_input))

    opening_cash = database.get_opening_cash()
    if opening_cash is not None:
        st.info(f"Aaj ka opening cash: ₹{opening_cash}")

    # ---------- New entry: speak/type a sentence, or fill the form directly ----------
    step_heading(2, "Nayi entry")
    st.write("Wispr Flow se boliye ya yahan type kijiye. Jaise: 300 transport cash")
    show_help()

    with st.form("sentence_form", clear_on_submit=True):
        sentence = st.text_area("Apna hisaab boliye")
        make_draft = st.form_submit_button("Draft banao", type="primary")

    if make_draft:
        if not sentence.strip():
            st.warning("Pehle kuch boliye ya type kijiye.")
        else:
            new_draft = parse_sentence(sentence)
            new_draft["original_text"] = sentence.strip()
            st.session_state["draft"] = new_draft
            # A new form id gives fresh widgets, so the draft's values show up.
            st.session_state["form_id"] = st.session_state.get("form_id", 0) + 1

    form_id = st.session_state.get("form_id", 0)
    draft = st.session_state.get("draft")

    if draft:
        st.write("Aapne kaha:")
        st.info(draft["original_text"])
        if draft["warning"]:
            st.warning(draft["warning"])
        if draft["missing"]:
            names = ", ".join(MISSING_LABELS[key] for key in draft["missing"])
            st.warning(f"Ye samajh nahi aaya, neeche bhariye: {names}")
        st.write("Draft check kijiye. Galat ho to badal sakte hain.")
    else:
        st.write("Ya seedha yahan bhariye:")

    defaults = draft or {
        "entry_type": None,
        "amount": None,
        "payment_mode": None,
        "category": None,
        "original_text": None,
    }

    type_index = None
    if defaults["entry_type"] is not None:
        type_index = list(TYPES.values()).index(defaults["entry_type"])
    payment_index = None
    if defaults["payment_mode"] is not None:
        payment_index = list(PAYMENTS.values()).index(defaults["payment_mode"])
    category_index = CATEGORIES.index(defaults["category"] or "other")

    with st.form(f"entry_form_{form_id}"):
        type_label = st.selectbox(
            "Entry type", list(TYPES), index=type_index, key=f"type_{form_id}"
        )
        amount = st.number_input(
            "Amount (₹)",
            min_value=1,
            step=1,
            value=defaults["amount"],
            key=f"amount_{form_id}",
        )
        payment_label = st.radio(
            "Cash ya UPI?", list(PAYMENTS), index=payment_index, key=f"payment_{form_id}"
        )
        category = st.selectbox(
            "Category (sirf expense ke liye)",
            CATEGORIES,
            index=category_index,
            key=f"category_{form_id}",
        )
        confirm = st.form_submit_button("Confirm aur save", type="primary")
        cancel = st.form_submit_button("Cancel" if draft else "Clear")

    if cancel:
        st.session_state.pop("draft", None)
        st.session_state["form_id"] = form_id + 1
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
                defaults["original_text"],
            )
            st.session_state.pop("draft", None)
            st.session_state["form_id"] = form_id + 1
            st.session_state["flash"] = "Entry save ho gayi."
            st.rerun()

with book_tab:
    # ---------- Today's entries ----------
    st.subheader("Aaj ki entries")
    entries = database.get_today_entries()

    if entries:
        with st.container(border=True, gap="xxsmall", key="entries_card"):
            widths = [2, 2, 2, 2, 3, 1]
            headings = ["Time", "Type", "Amount", "Payment", "Category", ""]
            for column, heading in zip(st.columns(widths), headings):
                if heading:
                    column.markdown(f"**{heading}**")

            for entry in entries:
                values = [
                    entry["created_at"][11:16],
                    TYPE_NAMES[entry["entry_type"]],
                    f"₹{entry['amount']}",
                    entry["payment_mode"].upper(),
                    entry["category"] or "",
                ]
                columns = st.columns(widths, vertical_alignment="center")
                for column, value in zip(columns, values):
                    column.write(value)
                if columns[-1].button(
                    "✕", key=f"remove_{entry['id']}", help="Entry hatayein", type="tertiary"
                ):
                    st.session_state["pending_delete"] = entry["id"]

                # Deleting needs a second tap, so one wrong tap cannot lose an entry.
                if st.session_state.get("pending_delete") == entry["id"]:
                    st.warning(
                        f"₹{entry['amount']} ki ye entry delete karein? "
                        "Ye wapas nahi aayegi."
                    )
                    col_delete, col_keep = st.columns(2)
                    if col_delete.button("Haan, delete karo", key="delete_yes"):
                        done = database.delete_entry(entry["id"])
                        st.session_state.pop("pending_delete")
                        st.session_state.pop("helper", None)
                        st.session_state["flash"] = (
                            "Entry delete ho gayi."
                            if done
                            else "Entry nahi mili, kuch nahi badla."
                        )
                        st.rerun()
                    if col_keep.button("Rehne do", key="delete_no"):
                        st.session_state.pop("pending_delete")
                        st.rerun()
    else:
        st.info("Aaj koi entry nahi hai.")

    show_summary(entries)

with check_tab:
    # ---------- Cash check ----------
    step_heading(3, "Galla check")

    if opening_cash is None:
        st.info("Cash check ke liye pehle opening cash save kijiye.")
    else:
        with st.form("cash_check_form"):
            counted = st.number_input(
                "Galla mein kitna cash hai? (₹)", min_value=0, step=1, value=None
            )
            checked = st.form_submit_button("Check cash", type="primary")

        if checked:
            if counted is None:
                st.warning("Gina hua cash likhiye.")
            else:
                st.session_state["counted"] = int(counted)
                st.session_state["helper"] = {"skipped": [], "confirming": None}

        counted_cash = st.session_state.get("counted")

        if counted_cash is not None:
            breakdown = cash_logic.cash_breakdown(opening_cash, entries)
            result = cash_logic.compare_cash(breakdown["expected"], counted_cash)
            difference = (
                0 if result["status"] == "match" else result["difference"]
            )
            col_expected, col_counted, col_gap = st.columns(3)
            col_expected.metric(
                "Hona chahiye", f"₹{breakdown['expected']}", border=True
            )
            col_counted.metric("Gina hua", f"₹{counted_cash}", border=True)
            # The key gives the card a red or green colour (see style.py).
            gap_key = "gap_match" if result["status"] == "match" else "gap_short"
            col_gap.container(key=gap_key).metric(
                "Fark", f"₹{difference}", border=True
            )
            st.caption(
                f"₹{breakdown['opening']} opening "
                f"+ ₹{breakdown['cash_sales']} sales (Cash) "
                f"- ₹{breakdown['cash_expenses']} expenses (Cash) "
                f"= ₹{breakdown['expected']} expected"
            )

            if result["status"] == "match":
                st.success("Hisaab match ho gaya.")
            else:
                word = "kam" if result["status"] == "short" else "zyada"
                st.error(f"Cash ₹{result['difference']} {word} hai.")

                # ---------- Mismatch Helper ----------
                suggestions = []
                if result["status"] == "short":
                    suggestions = find_suggestions(entries, result["difference"])

                helper = st.session_state.setdefault(
                    "helper", {"skipped": [], "confirming": None}
                )

                def suggestion_key(suggestion):
                    return f"{suggestion['kind']}-{suggestion['entry_id']}"

                remaining = [
                    s for s in suggestions if suggestion_key(s) not in helper["skipped"]
                ]
                current = remaining[0] if remaining else None
                if current is None or helper["confirming"] != suggestion_key(current):
                    helper["confirming"] = None

                with st.container(border=True, key="helper_card"):
                    st.subheader("Mismatch Helper")

                    if current is None:
                        st.write(
                            "Cash dobara giniye. Check kijiye ki koi sale ya "
                            "kharch likhna chhoot to nahi gaya, ya koi entry galat to nahi."
                        )
                        if result["status"] == "extra":
                            st.write(
                                "Cash zyada hai, to shayad koi kharch likhna reh gaya ho."
                            )
                    else:
                        st.caption("Ye sirf ek sambhavna hai, pakka kaaran nahi.")

                        if helper["confirming"] is None:
                            st.write(current["question"])

                            with st.form("answer_form", clear_on_submit=True):
                                answer_text = st.text_input(
                                    "Apna jawab boliye ya type kijiye (haan / nahi / pata nahi)"
                                )
                                answered = st.form_submit_button("Jawab do")

                            col_yes, col_no, col_unsure = st.columns(3)
                            answer = None
                            if col_yes.button("Haan", key="answer_yes", width="stretch"):
                                answer = "yes"
                            if col_no.button("Nahi", key="answer_no", width="stretch"):
                                answer = "no"
                            if col_unsure.button("Pata nahi", key="answer_unsure", width="stretch"):
                                answer = "unsure"
                            if answered:
                                answer = parse_answer(answer_text)
                                if answer is None:
                                    st.warning(
                                        "Samajh nahi aaya. Haan, Nahi ya Pata nahi boliye."
                                    )

                            if answer == "yes":
                                helper["confirming"] = suggestion_key(current)
                                st.rerun()
                            elif answer in ("no", "unsure"):
                                helper["skipped"].append(suggestion_key(current))
                                st.rerun()
                        else:
                            action = current["action"]
                            st.write("Ye badlav sujhaya ja raha hai:")
                            st.info(current["if_yes"])
                            if action["type"] == "delete_entry":
                                st.warning(
                                    "Ye entry delete ho jayegi aur wapas nahi aayegi."
                                )

                            fixed = preview_action(entries, action)
                            new_breakdown = cash_logic.cash_breakdown(opening_cash, fixed)
                            new_result = cash_logic.compare_cash(
                                new_breakdown["expected"], counted_cash
                            )
                            st.write(
                                f"Expected cash: ₹{breakdown['expected']} "
                                f"se ₹{new_breakdown['expected']}."
                            )
                            if new_result["status"] == "match":
                                st.write("Badlav ke baad aapka gina hua cash match karega.")
                            else:
                                st.write(
                                    f"Badlav ke baad bhi ₹{new_result['difference']} ka fark rahega."
                                )

                            col_confirm, col_back = st.columns(2)
                            if col_confirm.button("Confirm: badlav karo", key="fix_confirm"):
                                if action["type"] == "set_payment":
                                    done = database.update_entry_payment(
                                        action["entry_id"], action["payment_mode"]
                                    )
                                else:
                                    done = database.delete_entry(action["entry_id"])
                                st.session_state["helper"] = {
                                    "skipped": [],
                                    "confirming": None,
                                }
                                st.session_state["flash"] = (
                                    "Badlav ho gaya. Cash dobara check ho gaya."
                                    if done
                                    else "Entry nahi mili, kuch nahi badla."
                                )
                                st.rerun()
                            if col_back.button("Rehne do", key="fix_back"):
                                helper["confirming"] = None
                                st.rerun()

    # ---------- UPI check ----------
    show_upi_check(entries)
