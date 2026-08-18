import streamlit as st


def show_answer(answer: str) -> None:
    st.chat_message("assistant").write(answer)
