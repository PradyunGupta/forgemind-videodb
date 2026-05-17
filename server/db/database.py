import sqlite3
import os
import json
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./forgemind.db")
# Extract path from sqlite:///./path format
DB_PATH = DATABASE_URL.replace("sqlite:///", "")

_connection = None


def get_db() -> sqlite3.Connection:
    """Get or create the SQLite connection."""
    global _connection
    if _connection is None:
        _connection = sqlite3.connect(DB_PATH, check_same_thread=False)
        _connection.row_factory = sqlite3.Row
        _connection.execute("PRAGMA journal_mode=WAL")
    return _connection


def init_db():
    """Initialize database tables."""
    db = get_db()
    
    db.execute("""
        CREATE TABLE IF NOT EXISTS episodes (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            video_id TEXT,
            episode_type TEXT,
            title TEXT,
            summary TEXT,
            key_moments TEXT,
            technologies TEXT,
            errors TEXT,
            start_time REAL,
            end_time REAL,
            stream_url TEXT,
            key_moment_start REAL,
            key_moment_end REAL,
            created_at TEXT NOT NULL
        )
    """)
    
    db.execute("""
        CREATE TABLE IF NOT EXISTS error_events (
            id TEXT PRIMARY KEY,
            episode_id TEXT,
            timestamp REAL,
            description TEXT,
            rtstream_id TEXT,
            FOREIGN KEY (episode_id) REFERENCES episodes(id)
        )
    """)
    
    db.execute("""
        CREATE TABLE IF NOT EXISTS transcript_chunks (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            text TEXT,
            timestamp REAL,
            is_final INTEGER DEFAULT 0
        )
    """)
    
    db.commit()
    print("Database initialized.")


def save_episode(episode: dict):
    """Insert an episode record."""
    db = get_db()
    db.execute("""
        INSERT INTO episodes (id, user_id, video_id, episode_type, title, summary,
            key_moments, technologies, errors, start_time, end_time, stream_url,
            key_moment_start, key_moment_end, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        episode["id"],
        episode["user_id"],
        episode.get("video_id"),
        episode.get("episode_type"),
        episode.get("title"),
        episode.get("summary"),
        json.dumps(episode.get("key_moments", [])),
        json.dumps(episode.get("technologies", [])),
        json.dumps(episode.get("errors", [])),
        episode.get("start_time"),
        episode.get("end_time"),
        episode.get("stream_url"),
        episode.get("key_moment_start"),
        episode.get("key_moment_end"),
        episode["created_at"],
    ))
    db.commit()


def get_episodes(user_id: str, limit: int = 20) -> list:
    """Get episodes for a user, most recent first."""
    db = get_db()
    rows = db.execute(
        "SELECT * FROM episodes WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_episode(episode_id: str) -> dict | None:
    """Get a single episode by ID."""
    db = get_db()
    row = db.execute("SELECT * FROM episodes WHERE id = ?", (episode_id,)).fetchone()
    return _row_to_dict(row) if row else None


def get_latest_episode(user_id: str) -> dict | None:
    """Get the most recent episode for a user."""
    db = get_db()
    row = db.execute(
        "SELECT * FROM episodes WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
        (user_id,)
    ).fetchone()
    return _row_to_dict(row) if row else None


def save_error_event(event: dict):
    """Insert an error event."""
    db = get_db()
    db.execute(
        "INSERT INTO error_events (id, episode_id, timestamp, description, rtstream_id) VALUES (?, ?, ?, ?, ?)",
        (event["id"], event.get("episode_id"), event["timestamp"], event["description"], event.get("rtstream_id"))
    )
    db.commit()


def save_transcript_chunk(chunk: dict):
    """Insert a transcript chunk."""
    db = get_db()
    db.execute(
        "INSERT INTO transcript_chunks (id, session_id, text, timestamp, is_final) VALUES (?, ?, ?, ?, ?)",
        (chunk["id"], chunk["session_id"], chunk["text"], chunk["timestamp"], int(chunk.get("is_final", False)))
    )
    db.commit()


def _row_to_dict(row: sqlite3.Row) -> dict:
    """Convert a sqlite3.Row to a dict, parsing JSON fields."""
    d = dict(row)
    for field in ("key_moments", "technologies", "errors"):
        if d.get(field):
            try:
                d[field] = json.loads(d[field])
            except (json.JSONDecodeError, TypeError):
                d[field] = []
    return d
