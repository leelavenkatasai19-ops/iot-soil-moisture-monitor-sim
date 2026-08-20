"""
mock_cloud_server.py
---------------------
ThingSpeak-like mock REST API, same pattern as Project 01, used here for
soil moisture readings (field1 = moisture percentage).
"""

from flask import Flask, request, jsonify
import sqlite3
import time
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cloud_data.db")
VALID_API_KEY = "DEMO_WRITE_KEY_SOIL"

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT NOT NULL,
            field1 REAL,
            created_at REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/update", methods=["GET", "POST"])
def update():
    api_key = request.values.get("api_key")
    channel_id = request.values.get("channel_id", "soil_channel")
    field1 = request.values.get("field1")

    if api_key != VALID_API_KEY:
        return "0", 400

    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        "INSERT INTO readings (channel_id, field1, created_at) VALUES (?, ?, ?)",
        (channel_id, field1, time.time()),
    )
    conn.commit()
    entry_id = cur.lastrowid
    conn.close()
    return str(entry_id), 200


@app.route("/channel/<channel_id>/feed", methods=["GET"])
def feed(channel_id):
    limit = int(request.args.get("results", 50))
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM readings WHERE channel_id = ? ORDER BY id DESC LIMIT ?",
        (channel_id, limit),
    ).fetchall()
    conn.close()

    feeds = [{"created_at": r["created_at"], "field1": r["field1"]} for r in reversed(rows)]
    return jsonify({"channel": {"id": channel_id}, "feeds": feeds})


if __name__ == "__main__":
    init_db()
    print("Mock ThingSpeak-like cloud server (soil) running on http://localhost:5002")
    app.run(port=5002, debug=False)
