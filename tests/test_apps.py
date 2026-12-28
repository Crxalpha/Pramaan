"""Smoke-test the screens with a tiny Streamlit stand-in (no browser needed)."""
from contextlib import nullcontext
from pathlib import Path
import runpy
import sys
from types import ModuleType

import database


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
    monkeypatch.setitem(sys.modules, "streamlit", screen)
    # ui imports Streamlit once, so load it against this stand-in.
    monkeypatch.delitem(sys.modules, "ui", raising=False)
    root = Path(__file__).resolve().parent.parent
    runpy.run_path(str(root / "manufacturer.py"))
    serial = screen.session_state["serials"][0]
    screen.text_input = lambda *args, **kwargs: serial
    runpy.run_path(str(root / "consumer.py"))
    assert any("Genuine" in message for message in messages)
    sys.modules.pop("ui", None)
