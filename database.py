import sqlite3

def init_db():
    conn = sqlite3.connect("speech.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transcription TEXT,
        summary TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

def save_report(transcription, summary):
    conn = sqlite3.connect("speech.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO reports (transcription, summary) VALUES (?, ?)",
        (transcription, summary)
    )

    conn.commit()
    conn.close()