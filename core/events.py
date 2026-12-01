"""Stores events in a small SQLite database, one JSON record per case."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def _connect(db_path):
    # closing() releases the file straight away, which Windows needs.
    return closing(sqlite3.connect(db_path))


def init_db(db_path):
    """Create the database and its table if they do not exist."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS events (case_id TEXT PRIMARY KEY, body TEXT NOT NULL)")
        db.commit()


def load_events(db_path, events):
    """Save events. Loading a case_id again replaces the earlier record."""
    rows = [(event["case_id"], json.dumps(event, ensure_ascii=False)) for event in events]
    with _connect(db_path) as db:
        db.executemany("INSERT OR REPLACE INTO events (case_id, body) VALUES (?, ?)", rows)
        db.commit()


def get_event(db_path, case_id):
    """Return the event as a dict, or None if there is no such case."""
    with _connect(db_path) as db:
        row = db.execute("SELECT body FROM events WHERE case_id = ?", (case_id,)).fetchone()
    return json.loads(row[0]) if row else None
