"""Attendance workflow controller with class authorization and transaction handling."""
from frontend.models.attendance import AttendanceRoster, AttendanceSession
from frontend.models.school_class import SchoolClass
from frontend.models.student import Student


class AttendanceController:
    def __init__(self, database):
        self.database = database

    def available_classes(self, user):
        if user["role"] == "Teacher":
            rows = self.database.fetch_all("""SELECT c.class_id,c.class_name,c.academic_year,c.is_active
                FROM school_classes c JOIN class_teachers ct USING(class_id)
                WHERE ct.teacher_id=%s AND c.is_active ORDER BY c.class_name""", (user["user_id"],))
        else:
            rows = self.database.fetch_all("""SELECT class_id,class_name,academic_year,is_active
                FROM school_classes WHERE is_active ORDER BY class_name""")
        return [SchoolClass(r["class_id"], r["class_name"], r["academic_year"], is_active=r["is_active"])
                for r in rows]

    def _assert_class_access(self, cursor, user, class_id):
        cursor.execute("SELECT class_name,academic_year,is_active FROM school_classes WHERE class_id=%s", (class_id,))
        row = cursor.fetchone()
        if not row or not row[2]:
            raise PermissionError("This class is unavailable.")
        if user["role"] == "Teacher":
            cursor.execute("SELECT 1 FROM class_teachers WHERE class_id=%s AND teacher_id=%s",
                           (class_id, user["user_id"]))
            if not cursor.fetchone():
                raise PermissionError("You are not assigned to this class.")
        elif user["role"] != "Administrator":
            raise PermissionError("This account cannot take attendance.")
        return SchoolClass(class_id, row[0], row[1], is_active=row[2])

    def load_session(self, user, class_id, attendance_date, period_name):
        class_id = int(class_id)
        with self.database.connection() as conn, conn.cursor() as cursor:
            school_class = self._assert_class_access(cursor, user, class_id)
            cursor.execute("""SELECT session_id,teacher_id,session_status FROM attendance_sessions
                WHERE class_id=%s AND attendance_date=%s AND period_name=%s""",
                           (class_id, attendance_date, period_name))
            session = cursor.fetchone()
            session_id = session[0] if session else None
            cursor.execute("""SELECT s.student_id,s.admission_number,s.full_name,s.class_id,
                s.guardian_name,s.guardian_phone,s.is_active,c.class_name,c.academic_year,
                r.attendance_status FROM students s JOIN school_classes c USING(class_id)
                LEFT JOIN attendance_records r ON r.student_id=s.student_id AND r.session_id=%s
                WHERE s.class_id=%s AND s.is_active ORDER BY s.full_name""", (session_id or -1, class_id))
            rows = cursor.fetchall()
        students = [Student(r[0], r[1], r[2], r[3], r[7], r[8], r[4], r[5], r[6]) for r in rows]
        initial_statuses = {r[0]: r[9] for r in rows if r[9]}
        for student in students:
            school_class.add_student(student)
        roster = AttendanceRoster(school_class.students, initial_statuses)
        return AttendanceSession(
            class_id=class_id, attendance_date=attendance_date, period_name=period_name,
            roster=roster, session_id=session[0] if session else None,
            teacher_id=session[1] if session else None,
            submitted=bool(session and session[2] == "Submitted"),
        )

    def save_session(self, user, session):
        if not session.roster.student_ids:
            raise ValueError("There are no active students in this class.")
        teacher_id = user["user_id"] if user["role"] == "Teacher" else None
        with self.database.connection() as conn, conn.cursor() as cursor:
            self._assert_class_access(cursor, user, session.class_id)
            cursor.execute("SELECT student_id FROM students WHERE class_id=%s AND is_active ORDER BY student_id",
                           (session.class_id,))
            active_ids = frozenset(row[0] for row in cursor.fetchall())
            if active_ids != session.roster.student_ids:
                raise ValueError("The class register changed. Reload it before saving attendance.")
            cursor.execute("""INSERT INTO attendance_sessions(class_id,teacher_id,attendance_date,period_name,session_status)
                VALUES(%s,%s,%s,%s,'Submitted') ON CONFLICT(class_id,attendance_date,period_name)
                DO UPDATE SET teacher_id=EXCLUDED.teacher_id,session_status='Submitted',updated_at=now()
                RETURNING session_id""", (session.class_id, teacher_id, session.attendance_date, session.period_name))
            session_id = cursor.fetchone()[0]
            cursor.executemany("""INSERT INTO attendance_records(session_id,student_id,attendance_status)
                VALUES(%s,%s,%s) ON CONFLICT(session_id,student_id)
                DO UPDATE SET attendance_status=EXCLUDED.attendance_status,marked_at=now()""",
                [(session_id, student_id, status.value) for student_id, status in session.roster.marks.items()])
        session.session_id = session_id
        session.teacher_id = teacher_id
        session.submitted = True
        return session
