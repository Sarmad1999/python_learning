import sqlite3

DB_FILE = "feedback.db"


def get_connection():
    """Create and return a new database connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


def init_db():
    """Create the feedbacks table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedbacks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            label TEXT NOT NULL,
            score REAL NOT NULL,
            theme TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def save_feedback(text: str, label: str, score: float, theme: str):
    """Insert a new feedback analysis into the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO feedbacks (text, label, score, theme) VALUES (?, ?, ?, ?)",
        (text, label, score, theme),
    )
    conn.commit()
    conn.close()


def save_feedbacks_bulk(feedbacks: list[dict]):
    """Insert multiple feedback entries in a single transaction.
    Each dict must have keys: text, label, score, theme.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT INTO feedbacks (text, label, score, theme) VALUES (?, ?, ?, ?)",
        [(f["text"], f["label"], f["score"], f["theme"]) for f in feedbacks],
    )
    conn.commit()
    conn.close()


def get_all_feedbacks():
    """Retrieve all feedbacks ordered by most recent first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedbacks ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_feedback(feedback_id: int):
    """Delete a feedback entry by its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM feedbacks WHERE id = ?", (feedback_id,))
    conn.commit()
    conn.close()
