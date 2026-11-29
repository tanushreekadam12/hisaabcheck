import streamlit as st

st.title("HisaabCheck")
st.write("Voice account book that checks your cash box")

with st.form("entry_form"):
    text = st.text_area("Apna hisaab boliye")
    submitted = st.form_submit_button("Submit")

if submitted:
    if text.strip():
        st.write("Aapne kaha:")
        st.info(text)
    else:
        st.warning("Pehle kuch boliye ya type kijiye.")