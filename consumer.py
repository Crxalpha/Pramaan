"""Run with: streamlit run consumer.py --server.port 8502"""
import streamlit as st

from database import demo_change, init_db
from status import SAMPLE_CITIES, verify
from ui import result_card, setup

words = setup()
init_db()
st.title("Pramaan · " + words["consumer"])

COLORS = {"genuine": "#a7e9b2", "changed": "#ffaaaa", "expired": "#ffc58a",
          "careful": "#ffe681", "not_found": "#d8dce1"}

with st.form("verify_form"):
    serial = st.text_input(words["serial"], placeholder="PR-ABC123")
    city = st.selectbox(words["city"], SAMPLE_CITIES)
    submitted = st.form_submit_button(words["verify"])

if submitted:
    result = verify(serial, city)
    result_card(words[result], words[result + "_line"], COLORS[result])

# These controls are for the hackathon presenter, using sample data only.
with st.sidebar.expander("Demo mode"):
    demo_serial = st.text_input("Demo serial", placeholder="PR-ABC123")
    if st.button("Change batch details"):
        if demo_change(demo_serial):
            st.success("Batch changed. Verify the serial to see Changed.")
        else:
            st.warning("Serial not found.")
    if st.button("Simulate 30 scans"):
        if verify(demo_serial, SAMPLE_CITIES[0]) == "not_found":
            st.warning("Serial not found.")
        else:
            for _ in range(29):
                verify(demo_serial, SAMPLE_CITIES[0])
            st.success("30 scans added. Verify the serial to see the result.")
