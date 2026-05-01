import sqlite3
from flask import g

def get_db(app):
    """Get database connection."""
    if 'db' not in g:
        g.db = sqlite3.connect(
            app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db

def init_db(app):
    """Create tables if they don't exist."""
    db = sqlite3.connect(app.config['DATABASE'])
    db.execute('''
        CREATE TABLE IF NOT EXISTS matches (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            sport   TEXT NOT NULL,
            player1 TEXT NOT NULL,
            player2 TEXT NOT NULL,
            date    TEXT NOT NULL,
            score   TEXT,
            city    TEXT
        )
    ''')
    # Migration: add city column if it doesn't exist yet
    columns = [row[1] for row in db.execute('PRAGMA table_info(matches)').fetchall()]
    if 'city' not in columns:
        db.execute('ALTER TABLE matches ADD COLUMN city TEXT')
    db.commit()
    db.close()
