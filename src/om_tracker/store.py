from pathlib import Path
import json
import sqlite3

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS hands (
 hand_id TEXT PRIMARY KEY, room TEXT NOT NULL, variant TEXT NOT NULL,
 table_name TEXT, timestamp_text TEXT, source_file TEXT NOT NULL,
 raw_sha256 TEXT NOT NULL, raw_text TEXT NOT NULL, parsed_json TEXT NOT NULL,
 imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_hands_variant ON hands(variant);
CREATE INDEX IF NOT EXISTS idx_hands_timestamp ON hands(timestamp_text);
CREATE TABLE IF NOT EXISTS import_runs (
 id INTEGER PRIMARY KEY, source_path TEXT NOT NULL, files_seen INTEGER NOT NULL,
 hands_seen INTEGER NOT NULL, inserted INTEGER NOT NULL, duplicates INTEGER NOT NULL,
 errors INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(path: str | Path) -> sqlite3.Connection:
    p = Path(path).expanduser()
    p.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(p)
    db.executescript(SCHEMA)
    return db


def insert_hand(db, hand, source_file: str, room="WPN") -> bool:
    try:
        db.execute("INSERT INTO hands(hand_id,room,variant,table_name,timestamp_text,source_file,raw_sha256,raw_text,parsed_json) VALUES(?,?,?,?,?,?,?,?,?)",
                   (hand.hand_id, room, hand.variant, hand.table_name, hand.timestamp_text,
                    source_file, hand.raw_sha256, hand.raw_text, json.dumps(hand.to_dict(), ensure_ascii=False)))
        return True
    except sqlite3.IntegrityError:
        return False
