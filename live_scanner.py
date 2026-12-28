"""A small offline Streamlit component for browsers with BarcodeDetector."""
from pathlib import Path

import streamlit.components.v1 as components
from qr_scanner import SERIAL_PATTERN

_component = components.declare_component("pramaan_live_scanner", path=str(Path(__file__).with_name("live_camera")))


def live_scan(words):
    """Return the latest serial read by the browser, if any."""
    value = _component(label=words["scan"], hint=words["hint"], key="live_scanner", default=None)
    return value if isinstance(value, str) and SERIAL_PATTERN.fullmatch(value) else None
