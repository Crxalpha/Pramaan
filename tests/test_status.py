"""Run with pytest. Tests use a temporary database, never the demo database."""
from datetime import date, timedelta

import pytest

import database
from languages import KEYS, ROWS, translate
from status import SAMPLE_CITIES, get_status, verify


@pytest.fixture
def strip(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()
    serial = database.register_batch("Demo Medicine A1", "TEST-1", date.today(),
                                     date.today() + timedelta(days=30), "Sample Maker A", 1)[0]
    with database.connect() as db:
        return dict(database.find_strip(db, serial))


def test_not_found(strip):
    assert get_status(None) == "not_found"
    assert verify("INVALID-SERIAL", SAMPLE_CITIES[0]) == "not_found"


def test_changed(strip):
    strip["medicine_name"] = "Changed sample"
    assert get_status(strip, 99) == "changed"


def test_expired(strip):
    strip["expiry_date"] = (date.today() - timedelta(days=1)).isoformat()
    strip["record_hash"] = database.record_hash(strip["serial"], strip["medicine_name"],
        strip["batch_no"], strip["mfg_date"], strip["expiry_date"], strip["manufacturer"])
    assert get_status(strip, 99) == "expired"


def test_careful(strip):
    assert get_status(strip, 6) == "careful"
    assert get_status(strip, 1, recent_other_city=True) == "careful"


def test_genuine(strip):
    assert get_status(strip, 5) == "genuine"


def test_scan_events_and_city(strip):
    serial = strip["serial"]
    assert verify(serial, SAMPLE_CITIES[0]) == "genuine"
    assert verify(serial, SAMPLE_CITIES[1]) == "careful"
    with database.connect() as db:
        assert database.find_strip(db, serial)["scan_count"] == 2
        assert db.execute("SELECT COUNT(*) FROM events WHERE event_type='verified'").fetchone()[0] == 2


def test_languages():
    assert len(ROWS) == 23
    for language in ROWS:
        assert len(translate(language)) == len(KEYS)
