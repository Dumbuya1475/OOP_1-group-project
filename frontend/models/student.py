"""Student domain object."""
from .person import Person


class Student(Person):
    def __init__(self, student_id, admission_number, full_name, class_id,
                 class_name="", academic_year="", guardian_name=None,
                 guardian_phone=None, is_active=True, email=None, address=None, phone=None):
        super().__init__(full_name, email or "")
        self.student_id = int(student_id) if student_id is not None else None
        self.admission_number = admission_number
        self.class_id = int(class_id)
        self.class_name = str(class_name or "")
        self.academic_year = str(academic_year or "")
        self.guardian_name = str(guardian_name or "")
        self.guardian_phone = str(guardian_phone or "")
        self.phone = str(phone or "")
        self.address = str(address or "")
        self.is_active = bool(is_active)

    @property
    def admission_number(self):
        return self._admission_number

    @admission_number.setter
    def admission_number(self, value):
        value = str(value).strip()
        if not value:
            raise ValueError("An admission number is required.")
        self._admission_number = value

    @property
    def role(self):
        return "Student"

    def display_identity(self):
        return f"{self.full_name} ({self.admission_number})"
