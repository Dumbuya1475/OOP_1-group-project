"""PostgreSQL access and application bootstrap for ClassTrack."""
from __future__ import annotations

import os
from pathlib import Path
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class Database:
    """Small connection-per-operation PostgreSQL gateway."""

    def __init__(self):
        self.settings = {
            "host": os.getenv("DB_HOST", "localhost"),
            "port": int(os.getenv("DB_PORT", "5432")),
            "dbname": os.getenv("DB_NAME", "classtrack"),
            "user": os.getenv("DB_USER", "postgres"),
            "password": os.getenv("DB_PASSWORD", ""),
            "connect_timeout": 5,
        }

    @contextmanager
    def connection(self):
        conn = psycopg2.connect(**self.settings)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def fetch_all(self, query, params=None):
        with self.connection() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params or ())
            return [dict(row) for row in cur.fetchall()]

    def fetch_one(self, query, params=None):
        with self.connection() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params or ())
            row = cur.fetchone()
            return dict(row) if row else None

    def execute(self, query, params=None, returning=False):
        with self.connection() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params or ())
            return dict(cur.fetchone()) if returning and cur.description else None

    def initialize(self):
        """Apply the checked-in schema. Safe to run each time the app starts."""
        sql = (ROOT / "database" / "schema.sql").read_text(encoding="utf-8-sig")
        with self.connection() as conn, conn.cursor() as cur:
            cur.execute(sql)

    @staticmethod
    def display_error(error):
        text = str(error).strip()
        if "could not translate host name" in text or "Connection refused" in text:
            return "Could not connect to PostgreSQL. Check that the server is running and .env settings are correct."
        if "password authentication failed" in text:
            return "PostgreSQL rejected the credentials. Check DB_USER and DB_PASSWORD in .env."
        if "does not exist" in text and "database" in text:
            return "The PostgreSQL database does not exist. Create it first, then restart ClassTrack."
        return text or "An unexpected database error occurred."


db = Database()
