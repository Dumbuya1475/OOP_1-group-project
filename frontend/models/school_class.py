"""School class aggregate with an encapsulated student collection."""


class SchoolClass:
    def __init__(self, class_id, class_name, academic_year, students=(), is_active=True):
        self.class_id = int(class_id) if class_id is not None else None
        self.class_name = str(class_name).strip()
        self.academic_year = str(academic_year).strip()
        if not self.class_name or not self.academic_year:
            raise ValueError("Class name and academic year are required.")
        self.is_active = bool(is_active)
        self._students = []
        for student in students:
            self.add_student(student)

    @property
    def students(self):
        """A read-only snapshot; updates go through add/remove methods."""
        return tuple(self._students)

    @property
    def student_count(self):
        return len(self._students)

    def add_student(self, student):
        from .student import Student
        if not isinstance(student, Student):
            raise TypeError("Only Student objects can be added to a class.")
        if self.class_id is not None and student.class_id != self.class_id:
            raise ValueError("The student belongs to a different class.")
        if all(existing.student_id != student.student_id for existing in self._students):
            self._students.append(student)

    def remove_student(self, student_id):
        self._students = [student for student in self._students if student.student_id != student_id]
