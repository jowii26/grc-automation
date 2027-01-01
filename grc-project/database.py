import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_FILE = Path(__file__).parent / "history.db"


def connect(path=DB_FILE):
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_at TEXT NOT NULL,
            data_date TEXT,
            source TEXT NOT NULL,
            status TEXT NOT NULL,
            error TEXT
        );
        CREATE TABLE IF NOT EXISTS results (
            scan_id INTEGER NOT NULL REFERENCES scans(id),
            control TEXT NOT NULL,
            mapping TEXT NOT NULL,
            result TEXT NOT NULL,
            evidence TEXT NOT NULL
        );
    """)
    return db


def save_scan(source, results, data_date=None, error=None, path=DB_FILE):
    """Add one scan to history. Older scans are never changed."""
    db = connect(path)
    with db:
        cursor = db.execute(
            "INSERT INTO scans (run_at, data_date, source, status, error) "
            "VALUES (?, ?, ?, ?, ?)",
            (datetime.now().astimezone().isoformat(timespec="seconds"),
             data_date, source, "FAILED" if error else "COMPLETE", error))
        db.executemany(
            "INSERT INTO results VALUES (?, ?, ?, ?, ?)",
            [(cursor.lastrowid, control, mapping, result, json.dumps(evidence))
             for control, mapping, result, evidence in results])
    db.close()
    return cursor.lastrowid
