import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "courttrack.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            jersey_number INTEGER NOT NULL,
            position TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS game_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            game_date TEXT NOT NULL,
            points INTEGER NOT NULL DEFAULT 0,
            rebounds INTEGER NOT NULL DEFAULT 0,
            assists INTEGER NOT NULL DEFAULT 0,
            steals INTEGER NOT NULL DEFAULT 0,
            blocks INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (player_id)
                REFERENCES players(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("CourtTrack database initialized successfully.")
