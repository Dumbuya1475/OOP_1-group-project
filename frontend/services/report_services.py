"""Attendance report queries separated from report widgets."""


class ReportService:
    def __init__(self, database):
        self.database = database

    def classes(self):
        return self.database.fetch_all(
            "SELECT class_id,class_name FROM school_classes ORDER BY class_name"
        )

    def students(self):
        return self.database.fetch_all(
            "SELECT student_id,admission_number,full_name FROM students WHERE is_active ORDER BY full_name"
        )

    def teachers(self):
        return self.database.fetch_all(
            "SELECT teacher_id,full_name,email FROM teachers WHERE is_active ORDER BY full_name"
        )

    def attendance_between(
        self, start_date, end_date, class_id=None, status=None, student_id=None
    ):
        params = [start_date, end_date]
        class_filter = ""
        if class_id is not None:
            class_filter = " AND c.class_id=%s"
            params.append(class_id)
        if student_id is not None:
            class_filter += " AND st.student_id=%s"
            params.append(student_id)
        query = (
            """WITH report_rows AS (
            SELECT s.attendance_date,c.class_name,s.period_name,st.admission_number,st.full_name,
                r.attendance_status,
                round(100.0*count(*) FILTER(WHERE r.attendance_status IN ('Present','Late'))
                    OVER(PARTITION BY st.student_id)/
                    NULLIF(count(*) FILTER(WHERE r.attendance_status <> 'Excused')
                        OVER(PARTITION BY st.student_id),0),1) attendance_rate
            FROM attendance_records r JOIN attendance_sessions s USING(session_id)
            JOIN school_classes c USING(class_id) JOIN students st USING(student_id)
            WHERE s.attendance_date BETWEEN %s AND %s"""
            + class_filter
            + ") SELECT * FROM report_rows"
        )
        if status is not None:
            query += " WHERE attendance_status=%s"
            params.append(status)
        query += " ORDER BY attendance_date DESC,class_name,full_name"
        return self.database.fetch_all(query, tuple(params))

    def teacher_sessions(self, start_date, end_date, teacher_id):
        return self.database.fetch_all(
            """SELECT s.attendance_date,c.class_name,s.period_name,
            count(r.record_id) total,
            count(*) FILTER(WHERE r.attendance_status='Present') present,
            count(*) FILTER(WHERE r.attendance_status='Absent') absent,
            count(*) FILTER(WHERE r.attendance_status='Late') late,
            count(*) FILTER(WHERE r.attendance_status='Excused') exempted,
            round(100.0*count(*) FILTER(WHERE r.attendance_status IN ('Present','Late')) /
                NULLIF(count(*) FILTER(WHERE r.attendance_status <> 'Excused'),0),1) attendance_rate,
            s.session_status
            FROM attendance_sessions s JOIN school_classes c USING(class_id)
            LEFT JOIN attendance_records r USING(session_id)
            WHERE s.teacher_id=%s AND s.attendance_date BETWEEN %s AND %s
            GROUP BY s.session_id,c.class_name ORDER BY s.attendance_date DESC,s.created_at DESC""",
            (teacher_id, start_date, end_date),
        )
