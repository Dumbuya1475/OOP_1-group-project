"""Teacher domain object."""
from .person import Person


class Teacher(Person):
    def __init__(self, teacher_id, full_name, email, phone=None,
                 class_names=(), is_active=True):
        super().__init__(full_name, email)
        self.teacher_id = int(teacher_id) if teacher_id is not None else None
        self.phone = str(phone or "")
        self.class_names = tuple(class_names)
        self.is_active = bool(is_active)

    @property
    def role(self):
        return "Teacher"

    def display_identity(self):
        return f"{self.full_name} ({self.email})"
