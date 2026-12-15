"""Standalone database initialization script.

Usage:
    python database/init_db.py
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.database.connection import SessionLocal
from backend.app.database.seed import seed_database


def main() -> None:
    db = SessionLocal()
    try:
        seed_database(db)
        print("Database initialized and seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
