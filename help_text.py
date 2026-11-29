import streamlit as st

HELP = {
    "English": {
        "intro": (
            "Say 3 things in one sentence: the amount, what happened "
            "(sold or spent), and Cash or UPI."
        ),
        "examples": [
            "2500 sold cash",
            "300 transport expense cash",
            "150 tea UPI",
        ],
        "tip": (
            "One entry at a time. If Wispr writes the amount in words, type "
            "it as a number in the Amount box. If something is missing, you "
            "can fix it before saving."
        ),
    },
    "Hinglish": {
        "intro": (
            "Ek sentence mein teen cheezein boliye: amount, kya hua "
            "(bika ya kharch), aur Cash ya UPI."
        ),
        "examples": [
            "2500 ka maal bika cash",
            "300 auto kharch cash",
            "150 chai UPI",
        ],
        "tip": (
            "Ek baar mein ek hi entry. Agar Wispr amount shabdon mein likhe, "
            "to use Amount box mein number mein likh dijiye. Kuch chhoot jaye "
            "to save karne se pehle theek kar sakte hain."
        ),
    },
}


def show_help():
    with st.expander("Kaise boliye? | How to speak"):
        tabs = st.tabs(list(HELP))
        for tab, (language, text) in zip(tabs, HELP.items()):
            with tab:
                st.write(text["intro"])
                for example in text["examples"]:
                    st.code(example, language=None)
                st.write(text["tip"])