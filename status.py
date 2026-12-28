"""Verification rules, kept separate so they are easy to test."""
from datetime import date, datetime, timedelta, timezone

from database import connect, find_strip, record_hash

SCAN_LIMIT = 5
SAMPLE_CITIES = ["Demo City A", "Demo City B", "Demo City C"]


def get_status(strip, scan_count=0, recent_other_city=False, today=None):
    """Return a stable result name. Earlier checks always take priority."""
    if strip is None:
        return "not_found"
    expected = record_hash(strip["serial"], strip["medicine_name"], strip["batch_no"],
                           strip["mfg_date"], strip["expiry_date"], strip["manufacturer"])
    if expected != strip["record_hash"]:
        return "changed"
    if date.fromisoformat(strip["expiry_date"]) < (today or date.today()):
        return "expired"
    if scan_count > SCAN_LIMIT or recent_other_city:
        return "careful"
    return "genuine"


def verify(serial, city):
    """Record a scan of a known strip and evaluate the result in one transaction."""
    if city not in SAMPLE_CITIES:
        raise ValueError("Choose a sample city.")
    now = datetime.now(timezone.utc)
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        strip = find_strip(db, serial.strip().upper())
        if strip is None:
            # Unknown serials have no strip to attach an event to.
            return "not_found"
        other_city = db.execute("""SELECT 1 FROM events WHERE serial = ?
            AND event_type = 'verified' AND city != ? AND timestamp >= ? LIMIT 1""",
            (strip["serial"], city, (now - timedelta(hours=1)).isoformat())).fetchone()
        count = strip["scan_count"] + 1
        db.execute("UPDATE strips SET scan_count = ? WHERE serial = ?", (count, strip["serial"]))
        db.execute("""INSERT INTO events (serial, event_type, actor_role, city, timestamp)
            VALUES (?, 'verified', 'consumer', ?, ?)""", (strip["serial"], city, now.isoformat()))
        return get_status(strip, count, bool(other_city))
