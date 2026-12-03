import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SI-NOMO - Sistem Identifikasi Nomophobia",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Hilangkan header/footer bawaan Streamlit & buat iframe penuh 100% layar HP/Laptop
st.markdown("""
    <style>
        #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
            display: none !important;
        }
        .stApp {
            background-color: #0B1938 !important;
        }
        .block-container {
            padding: 0 !important;
            margin: 0 !important;
            max-width: 100% !important;
        }
        iframe {
            width: 100vw !important;
            height: 100dvh !important;
            min-height: 100vh !important;
            border: none !important;
            display: block !important;
        }
    </style>
""", unsafe_allow_html=True)

# Cache pembacaan file HTML agar tidak dibaca ulang dari disk setiap kali dibuka
@st.cache_data
def load_html():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

components.html(load_html(), height=900, scrolling=True)
