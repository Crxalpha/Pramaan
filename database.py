"""Shared SQLite storage. Both apps open the same file beside this module."""
import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

DB_PATH = Path(__file__).resolve().with_name("pramaan.db")


def connect():
    """Open a short-lived connection with foreign keys enabled."""
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with connect() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS batches (
                id INTEGER PRIMARY KEY, medicine_name TEXT NOT NULL,
                batch_no TEXT NOT NULL, mfg_date TEXT NOT NULL,
                expiry_date TEXT NOT NULL, manufacturer TEXT NOT NULL,
                created_at TEXT NOT NULL, UNIQUE(manufacturer, batch_no)
            );
            CREATE TABLE IF NOT EXISTS strips (
                serial TEXT PRIMARY KEY, batch_id INTEGER NOT NULL REFERENCES batches(id),
                record_hash TEXT NOT NULL, scan_count INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY, serial TEXT NOT NULL REFERENCES strips(serial),
                event_type TEXT NOT NULL, actor_role TEXT NOT NULL,
                city TEXT NOT NULL, timestamp TEXT NOT NULL
            );
        """)


def record_hash(serial, medicine, batch, mfg, expiry, manufacturer):
    # Length prefixes prevent different field combinations producing the same text.
    fields = (serial, medicine, batch, mfg, expiry, manufacturer)
    text = "".join(f"{len(str(value))}:{value}" for value in fields)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def register_batch(medicine, batch, mfg, expiry, manufacturer, count):
    """Save a batch and its strips together. Return the new serials."""
    if not 1 <= count <= 100:
        raise ValueError("Choose between 1 and 100 strips.")
    if str(expiry) <= str(mfg):
        raise ValueError("Expiry must be after manufacture date.")
    now = datetime.now(timezone.utc).isoformat()
    serials = []
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO batches (medicine_name, batch_no, mfg_date, expiry_date, manufacturer, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (medicine, batch, str(mfg), str(expiry), manufacturer, now),
        )
        for _ in range(count):
            # The primary key also guards against the unlikely random collision.
            while True:
                serial = "PR-" + uuid4().hex[:6].upper()
                digest = record_hash(serial, medicine, batch, str(mfg), str(expiry), manufacturer)
                try:
                    db.execute("INSERT INTO strips (serial, batch_id, record_hash) VALUES (?, ?, ?)",
                               (serial, cursor.lastrowid, digest))
                    break
                except sqlite3.IntegrityError:
                    continue
            db.execute("INSERT INTO events (serial, event_type, actor_role, city, timestamp) VALUES (?, 'made', 'manufacturer', '', ?)", (serial, now))
            serials.append(serial)
    return serials


def find_strip(db, serial):
    return db.execute("""SELECT s.*, b.medicine_name, b.batch_no, b.mfg_date,
        b.expiry_date, b.manufacturer FROM strips s JOIN batches b ON b.id = s.batch_id
        WHERE s.serial = ?""", (serial,)).fetchone()


def demo_change(serial):
    """Change a batch field without changing its hash, for the demo only.

    All strips in this batch will then show Changed.
    """
    with connect() as db:
        strip = find_strip(db, serial.strip().upper())
        if strip is None:
            return False
        db.execute("UPDATE batches SET medicine_name = ? WHERE id = ?",
                   ("Changed sample medicine", strip["batch_id"]))
        return True
