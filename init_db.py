import sqlite3

from app import get_db_connection

def upgrade_db():
    conn = sqlite3.connect('expert_system.db')
    cursor = conn.cursor()
    try:
        # Running the commands you provided
        cursor.execute("ALTER TABLE jobs ADD COLUMN remote TEXT;")
        cursor.execute("ALTER TABLE jobs ADD COLUMN skill TEXT;")
        conn.commit()
        print("Columns added successfully!")
    except sqlite3.OperationalError:
        print("Columns might already exist.")
    finally:
        conn.close()

if __name__ == '__main__':
    upgrade_db()




def init_db():
    conn = get_db_connection()

    # USERS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password_hash TEXT,
            role TEXT
        )
    """)

    # JOBS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT
        )
    """)

    # DISEASES TABLE (for expert system)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS diseases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT
        )
    """)

    conn.commit()
    conn.close()
