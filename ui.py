"""Small shared pieces of the two Streamlit screens."""
from html import escape

import streamlit as st

from languages import ROWS, translate


def setup():
    st.set_page_config(page_title="Pramaan", page_icon="💊", layout="centered")
    # Larger controls and wrapping text also work on narrow phone screens.
    st.markdown("""<style>
        .stButton button, .stDownloadButton button, .stFormSubmitButton button {
            min-height: 3.2rem; font-size: 1.15rem; width: 100%;
        }
        .result-card {padding: 1.3rem; border-radius: 1rem; margin: 1rem 0;
            color: #17202a; overflow-wrap: anywhere;}
        .result-card strong {font-size: 2rem; display: block;}
        .result-card p {font-size: 1.2rem; margin-bottom: 0;}
        </style>""", unsafe_allow_html=True)
    language = st.sidebar.selectbox("Language / भाषा", list(ROWS))
    return translate(language)


def result_card(title, line, color):
    st.markdown(f'<div class="result-card" role="status" style="background:{color}">'
                f'<strong>{escape(title)}</strong><p>{escape(line)}</p></div>',
                unsafe_allow_html=True)
