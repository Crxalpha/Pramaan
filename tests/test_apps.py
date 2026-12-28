"""Smoke-test the screens with a tiny Streamlit stand-in (no browser needed)."""
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
import runpy
import sys
from types import ModuleType

import database
import qr_scanner


def test_manufacturer_to_consumer(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "apps.db")
    screen = ModuleType("streamlit")
    screen.sidebar = screen
    screen.session_state = {}
    messages = []
    screen.set_page_config = lambda **kwargs: None
    screen.markdown = lambda message, **kwargs: messages.append(message)
    screen.title = lambda *args: None
    screen.image = lambda *args, **kwargs: None
    screen.download_button = lambda *args, **kwargs: False
    screen.selectbox = lambda label, options: list(options)[0]
    screen.text_input = lambda *args, **kwargs: "TEST-UI"
    screen.date_input = lambda label, value: value
    screen.number_input = lambda *args, **kwargs: 1
    screen.form = lambda *args: nullcontext()
    screen.form_submit_button = lambda *args: True
    screen.expander = lambda *args: nullcontext()
    screen.button = lambda *args: False
    screen.tabs = lambda labels: [nullcontext() for _ in labels]
    screen.camera_input = lambda *args, **kwargs: None
    screen.file_uploader = lambda *args, **kwargs: None
    screen.write = lambda *args: None
    monkeypatch.setitem(sys.modules, "streamlit", screen)
    live_scanner = ModuleType("live_scanner")
    live_scanner.live_scan = lambda words: None
    monkeypatch.setitem(sys.modules, "live_scanner", live_scanner)
    # ui imports Streamlit once, so load it against this stand-in.
    monkeypatch.delitem(sys.modules, "ui", raising=False)
    root = Path(__file__).resolve().parent.parent
    runpy.run_path(str(root / "manufacturer.py"))
    serial = screen.session_state["serials"][0]
    screen.text_input = lambda *args, **kwargs: serial
    runpy.run_path(str(root / "consumer.py"))
    assert any("Genuine" in message for message in messages)
    # Simulate a camera photo and confirm the scan path verifies once.
    monkeypatch.setattr(qr_scanner, "decode_serial", lambda image: serial)
    screen.camera_input = lambda *args, **kwargs: BytesIO(b"photo")
    screen.button = lambda *args, **kwargs: kwargs.get("key") == "verify_qr"
    screen.form_submit_button = lambda *args: False
    runpy.run_path(str(root / "consumer.py"))
    with database.connect() as db:
        assert database.find_strip(db, serial)["scan_count"] == 2
    sys.modules.pop("ui", None)
