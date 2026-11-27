"""Teacher queries, returning Teacher objects instead of raw database rows."""
from frontend.models.teacher import Teacher


class TeacherController:
    def __init__(self, database):
        self.database = database

    def list_active(self, search=""):
        term = f"%{search.strip()}%"
        rows = self.database.fetch_all("""SELECT t.*,
            COALESCE(array_agg(c.class_name ORDER BY c.class_name)
                FILTER (WHERE c.class_id IS NOT NULL), ARRAY[]::varchar[]) AS class_names
            FROM teachers t LEFT JOIN class_teachers ct USING(teacher_id)
            LEFT JOIN school_classes c USING(class_id)
            WHERE t.is_active AND (t.full_name ILIKE %s OR t.email ILIKE %s)
            GROUP BY t.teacher_id ORDER BY t.full_name""", (term, term))
        return [Teacher(
            teacher_id=r["teacher_id"], full_name=r["full_name"], email=r["email"],
            phone=r["phone"], class_names=r["class_names"], is_active=r["is_active"],
        ) for r in rows]
