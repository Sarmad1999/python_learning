import sqlite3

DB_FILE = "feedback.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedbacks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review TEXT NOT NULL,
            label TEXT NOT NULL,
            score INTEGER NOT NULL,
            theme TEXT NOT NULL,
        )   
    ''')
    conn.commit()
    conn.close()

def save_feedback(text: str, label: str, score: float,theme: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO feedbacks (text, label, score, theme) VALUES (?, ?, ?, ?)",
        (text ,label, score, theme),
    )
    conn.commit()
    conn.close()


def get_all_feedbacks():
    conn = get_connection()
    cursor = conn.cursor

    cursor.execute(
        "SELECT * FROM feedbacks ORDER BY id DESC"
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(rows) for row in row]

def del_feedback(feedback_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM feedbacks WHERE id = ?",
        (feedback_id,),
    )
    conn.commit()
    conn.close()
    



