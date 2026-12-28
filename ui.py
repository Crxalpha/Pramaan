"""Small shared pieces of the two Streamlit screens."""
from html import escape

import streamlit as st

from languages import ROWS, translate
from scan_languages import scan_words


def setup():
    st.set_page_config(page_title="Pramaan", page_icon="💊", layout="centered")
    # Larger controls and wrapping text also work on narrow phone screens.
    st.markdown("""<style>
        .block-container {max-width: 760px; padding-top: 2rem;}
        .pramaan-hero {background: linear-gradient(125deg, #123c48, #087e80);
            border: 1px solid #269a98; border-radius: 22px; padding: 1.6rem;
            margin-bottom: 1.25rem; color: white;}
        .pramaan-brand {font-size: .8rem; letter-spacing: .16em; font-weight: 700;
            opacity: .9; display: flex; align-items: center; gap: .6rem;}
        .pramaan-mark {display: inline-grid; place-items: center; width: 2rem;
            height: 2rem; border-radius: 9px; background: #b8f4dc; color: #123c48;
            font-size: 1.25rem;}
        .pramaan-hero h1 {font-size: clamp(1.7rem, 5vw, 2.6rem); line-height: 1.2;
            color: white; margin: .7rem 0 0; overflow-wrap: anywhere;}
        .stTabs [data-baseweb="tab"] {font-size: 1.05rem; font-weight: 600;}
        .stButton button, .stDownloadButton button, .stFormSubmitButton button {
            min-height: 3.2rem; font-size: 1.15rem; width: 100%; border-radius: 12px;
        }
        .result-card {padding: 1.3rem; border-radius: 1rem; margin: 1rem 0;
            color: #17202a; overflow-wrap: anywhere;}
        .result-card strong {font-size: 2rem; display: block;}
        .result-card p {font-size: 1.2rem; margin-bottom: 0;}
        </style>""", unsafe_allow_html=True)
    language = st.sidebar.selectbox("Language / भाषा", list(ROWS))
    return {**translate(language), **scan_words(language)}


def hero(title):
    """The same brand header appears in both apps."""
    st.markdown(f'<div class="pramaan-hero"><div class="pramaan-brand">'
                f'<span class="pramaan-mark">✓</span> PRAMAAN</div>'
                f'<h1>{escape(title)}</h1></div>', unsafe_allow_html=True)


def result_card(title, line, color):
    st.markdown(f'<div class="result-card" role="status" style="background:{color}">'
                f'<strong>{escape(title)}</strong><p>{escape(line)}</p></div>',
                unsafe_allow_html=True)
