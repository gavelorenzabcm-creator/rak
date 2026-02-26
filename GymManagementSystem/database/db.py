"""
Gym Management System - Database Layer
"""
import sqlite3
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH, BASE_DIR

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')


def get_connection():
    """Get database connection with row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    """Initialize database with schema."""
    conn = get_connection()
    try:
        with open(SCHEMA_PATH, 'r') as f:
            conn.executescript(f.read())
        conn.commit()

        # Lightweight schema migrations for existing databases
        # Ensure new member columns exist (registration_fee, registration_expiry)
        try:
            cursor = conn.execute("PRAGMA table_info(members)")
            existing_cols = {row["name"] for row in cursor.fetchall()}
            if "registration_fee" not in existing_cols:
                conn.execute("ALTER TABLE members ADD COLUMN registration_fee REAL DEFAULT 0")
            if "registration_expiry" not in existing_cols:
                conn.execute("ALTER TABLE members ADD COLUMN registration_expiry DATE")
            conn.commit()
        except Exception:
            # Fail silently; app will still run even if migration fails
            pass
        
        # Create default admin if no users exist
        cursor = conn.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            from utils.security import hash_password
            default_hash = hash_password("admin123")
            conn.execute(
                "INSERT INTO users (username, password_hash, role, full_name) VALUES (?, ?, ?, ?)",
                ("admin", default_hash, "admin", "Administrator")
            )
            conn.commit()

        # Create default membership plans if none exist
        cursor = conn.execute("SELECT COUNT(*) FROM membership_plans")
        if cursor.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO membership_plans (name, duration_months, price, description) VALUES (?, ?, ?, ?)",
                [
                    ("1 Month", 1, 1500, "Monthly access"),
                    ("3 Months", 3, 4000, "3 months - Save 11%"),
                    ("6 Months", 6, 7500, "6 months - Save 17%"),
                    ("12 Months", 12, 14000, "12 months - Save 22%"),
                ]
            )
            conn.commit()
    finally:
        conn.close()


def _row_to_dict(row):
    """Convert sqlite3.Row to dict."""
    if row is None:
        return None
    return {k: row[k] for k in row.keys()}


def execute_query(query, params=(), fetch_one=False):
    """Execute query and return results."""
    conn = get_connection()
    try:
        cursor = conn.execute(query, params)
        if fetch_one:
            row = cursor.fetchone()
            return _row_to_dict(row)
        return [_row_to_dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def execute_update(query, params=()):
    """Execute update/insert and return last row id."""
    conn = get_connection()
    try:
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def execute_many(query, params_list):
    """Execute many updates."""
    conn = get_connection()
    try:
        conn.executemany(query, params_list)
        conn.commit()
    finally:
        conn.close()
