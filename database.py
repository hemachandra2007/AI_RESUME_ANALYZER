import sqlite3
import hashlib


def create_database():
    conn = sqlite3.connect("resume_analyzer.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            ats_score REAL,
            matched_skills TEXT,
            missing_skills TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_analysis(filename, score, matched, missing):
    conn = sqlite3.connect("resume_analyzer.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO analysis
        (filename, ats_score, matched_skills, missing_skills)
        VALUES (?, ?, ?, ?)
    """, (
        filename,
        score,
        ", ".join(matched),
        ", ".join(missing)
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect("resume_analyzer.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM analysis")
    data = cursor.fetchall()

    conn.close()
    return data


def register_user(username, password):
    conn = sqlite3.connect("resume_analyzer.db")
    cursor = conn.cursor()

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    try:
        cursor.execute("""
            INSERT INTO users (username, password)
            VALUES (?, ?)
        """, (username, hashed_password))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(username, password):
    conn = sqlite3.connect("resume_analyzer.db")
    cursor = conn.cursor()

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    cursor.execute("""
        SELECT * FROM users
        WHERE username = ? AND password = ?
    """, (username, hashed_password))

    user = cursor.fetchone()

    conn.close()
    return user


# Create database when module loads
create_database()