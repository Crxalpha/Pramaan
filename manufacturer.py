"""Run with: streamlit run manufacturer.py --server.port 8501"""
from datetime import date, timedelta
import sqlite3

import streamlit as st

from database import init_db, register_batch
from qr_utils import qr_image
from seed import SAMPLES
from ui import setup

words = setup()
init_db()
st.title("Pramaan · " + words["manufacturer"])

# Only fictional names can be selected for this practice demo.
with st.form("batch_form"):
    maker = st.selectbox(words["maker"], sorted({maker for maker, _ in SAMPLES}))
    medicine = st.selectbox(words["medicine"], sorted({medicine for _, medicine in SAMPLES}))
    batch = st.text_input(words["batch"], placeholder="DEMO-001", max_chars=40)
    mfg = st.date_input(words["mfg"], date.today())
    expiry = st.date_input(words["expiry"], date.today() + timedelta(days=365))
    count = st.number_input(words["count"], min_value=1, max_value=100, value=1, step=1)
    submitted = st.form_submit_button(words["register"])

if submitted:
    if not batch.strip():
        st.error("Enter a batch number.")
    else:
        try:
            serials = register_batch(medicine, batch.strip(), mfg, expiry, maker, int(count))
            st.session_state["serials"] = serials
        except ValueError:
            st.error("Expiry must be after manufacture date.")
        except sqlite3.IntegrityError:
            st.error("This manufacturer already has that batch number.")

# Keep the codes visible when a download causes the page to rerun.
for serial in st.session_state.get("serials", []):
    image = qr_image(serial)
    st.image(image, caption=serial, width=230)
    st.download_button(words["download"], image, file_name=f"{serial}.png",
                       mime="image/png", key=serial)
