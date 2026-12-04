"""Load fictional demo classes, students, and attendance into the configured database."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database import Database, ROOT, db


def seed_demo():
    db.initialize()
    sql = (ROOT / "database" / "seed_demo.sql").read_text(encoding="utf-8-sig")
    with db.connection() as connection, connection.cursor() as cursor:
        cursor.execute(sql)
    print("Demo data loaded (3 classes, 3 teachers, 20 fictional students, and 7 days of attendance).")
    print("No user accounts were created. Sign in with your administrator account.")


if __name__ == "__main__":
    try:
        seed_demo()
    except Exception as exc:
        print(Database.display_error(exc))
        raise SystemExit(1)
