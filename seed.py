"""Run once to add fictional sample batches. Safe to run again."""
import sqlite3
from datetime import date, timedelta

from database import connect, init_db, register_batch

SAMPLES = [
    ("Sample Maker A", "Demo Medicine A1"), ("Sample Maker A", "Demo Medicine A2"),
    ("Sample Maker B", "Demo Medicine B1"), ("Sample Maker B", "Demo Medicine B2"),
    ("Sample Maker C", "Demo Medicine C1"), ("Sample Maker C", "Demo Medicine C2"),
]

if __name__ == "__main__":
    init_db()
    for index, (maker, medicine) in enumerate(SAMPLES, 1):
        try:
            serials = register_batch(medicine, f"SAMPLE-{index}", date.today() - timedelta(days=30),
                                     date.today() + timedelta(days=365), maker, 2)
            print(medicine, ", ".join(serials))
        except sqlite3.IntegrityError:
            # Show existing serials too, so they are easy to copy for the demo.
            with connect() as db:
                rows = db.execute("""SELECT s.serial FROM strips s JOIN batches b ON b.id = s.batch_id
                    WHERE b.manufacturer = ? AND b.batch_no = ?""", (maker, f"SAMPLE-{index}"))
                print(medicine, ", ".join(row[0] for row in rows))
