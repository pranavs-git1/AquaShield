import sqlite3
import os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "water_monitor.db"


def get_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ph REAL NOT NULL,
            tds REAL NOT NULL,
            turbidity REAL NOT NULL,
            temperature REAL NOT NULL,
            risk_score REAL NOT NULL,
            risk_level TEXT NOT NULL,
            alert_sent INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def insert_reading(ph, tds, turbidity, temperature, risk_score, risk_level, alert_sent):
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO sensor_readings (ph, tds, turbidity, temperature, risk_score, risk_level, alert_sent)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (ph, tds, turbidity, temperature, risk_score, risk_level, 1 if alert_sent else 0),
    )
    row_id = cursor.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM sensor_readings WHERE id = ?", (row_id,)).fetchone()
    conn.close()
    return dict(row)


def get_latest():
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM sensor_readings ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_history(limit=50):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM sensor_readings ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
