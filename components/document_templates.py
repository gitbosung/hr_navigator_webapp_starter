from __future__ import annotations

import streamlit as st


def render_document_template(title: str, content: str) -> None:
    st.subheader(title)
    st.markdown(content)
