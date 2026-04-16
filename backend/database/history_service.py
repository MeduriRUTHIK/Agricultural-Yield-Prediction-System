import sqlite3
from datetime import datetime
from database.db import DB_FILE

def save_prediction(country, crop, season, year, lat, lon, predicted_yield, confidence):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO predictions (timestamp, country, crop, season, year, latitude, longitude, predicted_yield, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.utcnow().isoformat(),
        country,
        crop,
        season,
        year,
        lat,
        lon,
        predicted_yield,
        confidence
    ))

    conn.commit()
    conn.close()


def get_history(limit=50):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        SELECT timestamp, country, crop, season, year, latitude, longitude, predicted_yield, confidence
        FROM predictions
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    rows = cur.fetchall()
    conn.close()

    history = []
    for r in rows:
        history.append({
            "timestamp": r[0],
            "country": r[1],
            "crop": r[2],
            "season": r[3],
            "year": r[4],
            "latitude": r[5],
            "longitude": r[6],
            "predicted_yield": r[7],
            "confidence": r[8]
        })

    return history
