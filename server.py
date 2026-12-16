import os
import csv
import io
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request, send_file, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
DB_PATH = "leads.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT NOT NULL,
                destination TEXT NOT NULL,
                travel_month TEXT NOT NULL,
                planned_when TEXT,
                intent TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                visits INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS site_stats (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                total_visits INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute("INSERT OR IGNORE INTO site_stats (id, total_visits) VALUES (1, 0)")
        conn.commit()


@app.route("/")
def home():
    return send_file("index.html")


@app.route("/api/visits", methods=["POST"])
def record_visit():
    with get_db() as conn:
        conn.execute("UPDATE site_stats SET total_visits = total_visits + 1 WHERE id = 1")
        conn.commit()
        row = conn.execute("SELECT total_visits FROM site_stats WHERE id = 1").fetchone()
        return jsonify({"total_visits": row["total_visits"]})


@app.route("/api/leads", methods=["GET"])
def list_leads():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
        stats = conn.execute("SELECT total_visits FROM site_stats WHERE id = 1").fetchone()
        return jsonify({
            "total_visits": stats["total_visits"] if stats else 0,
            "leads": [dict(r) for r in rows]
        })


@app.route("/api/leads", methods=["POST"])
def create_lead():
    data = request.get_json(force=True)
    ts = datetime.now().strftime("%d %b %Y, %I:%M %p")
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO leads (name, contact, destination, travel_month, planned_when, intent, timestamp, visits)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("name", "").strip(),
                data.get("contact", "").strip(),
                data.get("destination", "").strip(),
                data.get("travelMonth", "Flexible").strip(),
                data.get("plannedWhen", "").strip(),
                data.get("intent", "Willing to Travel").strip(),
                ts,
                int(data.get("visits", 1)),
            ),
        )
        conn.commit()
        return jsonify({"id": cur.lastrowid, "timestamp": ts}), 201


@app.route("/api/leads/export.csv", methods=["GET"])
def export_csv():
    with get_db() as conn:
        rows = conn.execute("SELECT name, contact, destination, travel_month, planned_when, intent, timestamp, visits FROM leads ORDER BY id DESC").fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Contact Info", "Destination", "Travel Month", "Notes", "Intent", "Timestamp", "Visits"])
    for r in rows:
        writer.writerow(list(r))
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=traveler_leads.csv"},
    )


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
