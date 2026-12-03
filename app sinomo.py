import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SI-NOMO — Sistem Identifikasi Nomophobia",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        .block-container {
            padding: 0rem !important;
            max-width: 100% !important;
        }
        header, footer, #MainMenu {
            visibility: hidden;
        }
    </style>
""", unsafe_allow_html=True)

with open("templates/index.html", "r", encoding="utf-8") as f:
    html_code = f.read()

components.html(html_code, height=1100, scrolling=True)
