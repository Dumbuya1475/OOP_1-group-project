"""Student queries and record changes, kept outside the GUI layer."""
from frontend.models.student import Student


class StudentController:
    def __init__(self, database):
        self.database = database

    def list_active(self, search="", class_id=None):
        term = f"%{search.strip()}%"
        query = """SELECT s.*,c.class_name,c.academic_year
            FROM students s JOIN school_classes c USING(class_id)
            WHERE s.is_active AND (s.full_name ILIKE %s OR s.admission_number ILIKE %s)
        """
        params = [term, term]
        if class_id is not None:
            query += " AND s.class_id=%s"
            params.append(class_id)
        query += " ORDER BY s.full_name"
        rows = self.database.fetch_all(query, tuple(params))
        return [Student(
            student_id=r["student_id"], admission_number=r["admission_number"],
            full_name=r["full_name"], class_id=r["class_id"], class_name=r["class_name"],
            academic_year=r["academic_year"], guardian_name=r["guardian_name"],
            guardian_phone=r["guardian_phone"], is_active=r["is_active"],
            email=r.get("email"), address=r.get("address"), phone=r.get("phone"),
        ) for r in rows]

    def get_record(self, student_id):
        return self.database.fetch_one("SELECT * FROM students WHERE student_id=%s", (student_id,))

    def save(self, values, student_id=None):
        # Constructing the domain object applies validation before SQL is issued.
        Student(student_id, values["admission_number"], values["full_name"], values["class_id"])
        params = (values["admission_number"], values["full_name"], values["class_id"],
                  values.get("guardian_name") or None, values.get("guardian_phone") or None,
                  values.get("email") or None, values.get("address") or None,
                  values.get("phone") or None)
        if student_id:
            self.database.execute("""UPDATE students SET admission_number=%s,full_name=%s,class_id=%s,
                guardian_name=%s,guardian_phone=%s,email=%s,address=%s,phone=%s WHERE student_id=%s""", params + (student_id,))
        else:
            self.database.execute("""INSERT INTO students(admission_number,full_name,class_id,guardian_name,guardian_phone,email,address,phone)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""", params)

    def deactivate(self, student_id):
        self.database.execute("UPDATE students SET is_active=FALSE WHERE student_id=%s", (student_id,))
