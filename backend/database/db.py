import sqlite3

DB_FILE = "predictions.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            country TEXT,
            crop TEXT,
            season TEXT,
            year INTEGER,
            latitude REAL,
            longitude REAL,
            predicted_yield REAL,
            confidence REAL
        )
    """)

    conn.commit()
    conn.close()
