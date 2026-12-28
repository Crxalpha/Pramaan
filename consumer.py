"""Consumer screen. Run with: streamlit run consumer.py --server.port 8502"""
import streamlit as st

from database import demo_change, init_db
from live_scanner import live_scan
from qr_scanner import ScannerUnavailable, decode_serial
from status import SAMPLE_CITIES, verify
from ui import hero, result_card, setup

words = setup()
init_db()
hero(words["consumer"])

COLORS = {"genuine": "#a7e9b2", "changed": "#ffaaaa", "expired": "#ffc58a",
          "careful": "#ffe681", "not_found": "#d8dce1"}

city = st.selectbox(words["city"], SAMPLE_CITIES)
scan_tab, manual_tab = st.tabs([words["scan"], words["manual"]])


def show_verification(serial):
    """Only count a scan when the visitor presses Verify."""
    st.session_state["last_result"] = verify(serial, city)


with scan_tab:
    st.write(words["hint"])
    live_serial = live_scan(words)
    if live_serial:
        st.write(words["read"] + ": " + live_serial)
        if st.button(words["verify"], key="verify_live"):
            show_verification(live_serial)
    # Keep photo options tucked away until someone needs them.
    with st.expander(words["upload"]):
        photo = st.camera_input(words["camera"], key="qr_camera")
        upload = st.file_uploader(words["upload"], type=["png", "jpg", "jpeg"], key="qr_upload")
    # An uploaded image takes priority if both inputs have a value.
    image = upload if upload is not None else photo
    if image is not None:
        try:
            serial_from_qr = decode_serial(image.getvalue())
        except ScannerUnavailable:
            serial_from_qr = None
            st.warning("Install the scanner packages with: python -m pip install -r requirements.txt")
        else:
            if serial_from_qr is None:
                st.warning(words["unreadable"])
        if serial_from_qr:
            st.write(words["read"] + ": " + serial_from_qr)
            if st.button(words["verify"], key="verify_qr"):
                show_verification(serial_from_qr)

with manual_tab:
    with st.form("verify_form"):
        serial = st.text_input(words["serial"], placeholder="PR-ABC123", max_chars=40)
        submitted = st.form_submit_button(words["verify"])
    if submitted:
        show_verification(serial)

result = st.session_state.get("last_result")
if result:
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
