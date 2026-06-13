"""SQLite schema and connection helpers."""

import sqlite3
from pathlib import Path


def get_db_path() -> Path:
    base = Path(__file__).resolve().parent
    instance = base / "instance"
    instance.mkdir(parents=True, exist_ok=True)
    return instance / "app.db"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS quiz_sessions (
            id TEXT PRIMARY KEY,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            expires_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sd_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            chapter_num INTEGER NOT NULL,
            part_num INTEGER NOT NULL,
            position_order INTEGER NOT NULL,
            prerequisites TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS sd_lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL REFERENCES sd_topics(id) ON DELETE CASCADE,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL DEFAULT '',
            position_order INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sd_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL REFERENCES sd_topics(id) ON DELETE CASCADE,
            lesson_id INTEGER REFERENCES sd_lessons(id) ON DELETE CASCADE,
            position_order INTEGER NOT NULL DEFAULT 0,
            prompt TEXT NOT NULL,
            explanation TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS sd_choices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER NOT NULL REFERENCES sd_questions(id) ON DELETE CASCADE,
            text TEXT NOT NULL,
            is_correct INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS sd_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            topic_id INTEGER NOT NULL REFERENCES sd_topics(id) ON DELETE CASCADE,
            score INTEGER NOT NULL DEFAULT 0,
            total INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 0,
            last_attempted TEXT DEFAULT (datetime('now')),
            UNIQUE(user_id, topic_id)
        );

        CREATE TABLE IF NOT EXISTS sd_lesson_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            lesson_id INTEGER NOT NULL REFERENCES sd_lessons(id) ON DELETE CASCADE,
            completed INTEGER NOT NULL DEFAULT 0,
            completed_at TEXT,
            UNIQUE(user_id, lesson_id)
        );
        """
    )
    conn.commit()
