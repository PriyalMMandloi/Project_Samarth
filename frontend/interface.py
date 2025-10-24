import streamlit as st
from app.query_engine import answer_question
from app.data_preprocessing import prepare
import os

st.set_page_config(page_title="Project Samarth - Q&A Prototype", page_icon="🌾")
st.title("Project Samarth — Agriculture ↔ Climate Q&A Prototype")

st.markdown("""
This is a lightweight prototype that answers simple questions from the provided agriculture dataset.
It is offline (uses the CSV you uploaded) and attempts to cite the source file for every answer.
""")

if st.button("Prepare / Refresh Data"):
    df, db = prepare()
    st.success(f"Data prepared. DB at {db}")
    st.write("Detected columns:", list(df.columns))

query = st.text_input("Ask a question (examples: 'Top 5 crops in Madhya Pradesh in 2020', 'Compare rainfall in Kerala and Tamil Nadu 2015-2019')")

if st.button("Ask") and query.strip():
    answer, sources = answer_question(query)
    st.subheader("Answer")
    st.text(answer)
    st.caption("Sources: " + ", ".join(sources))
