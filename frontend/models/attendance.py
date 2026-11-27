"""Attendance status, roster dictionary, and session domain object."""
from collections import Counter
from dataclasses import dataclass
from datetime import date
from enum import Enum

from .results import AttendanceSummary


class AttendanceStatus(str, Enum):
    PRESENT = "Present"
    ABSENT = "Absent"
    LATE = "Late"
    EXCUSED = "Excused"


class AttendanceRoster:
    """Keeps students and their marks keyed by student ID for fast lookup."""

    def __init__(self, students, statuses=None):
        self._students = {student.student_id: student for student in students}
        if None in self._students:
            raise ValueError("Roster students must have database IDs.")
        self._statuses = {student_id: AttendanceStatus.PRESENT for student_id in self._students}
        for student_id, status in (statuses or {}).items():
            self.mark(student_id, status)

    @property
    def students(self):
        return tuple(self._students.values())

    @property
    def student_ids(self):
        return frozenset(self._students)

    @property
    def marks(self):
        return dict(self._statuses)

    def mark(self, student_id, status):
        student_id = int(student_id)
        if student_id not in self._students:
            raise KeyError(f"Student {student_id} is not in this roster.")
        try:
            self._statuses[student_id] = AttendanceStatus(status)
        except ValueError as exc:
            raise ValueError(f"Unsupported attendance status: {status}") from exc

    def status_for(self, student_id):
        return self._statuses[int(student_id)]

    def summary(self):
        counts = Counter(self._statuses.values())
        return AttendanceSummary(
            total=len(self._statuses),
            present=counts[AttendanceStatus.PRESENT],
            absent=counts[AttendanceStatus.ABSENT],
            late=counts[AttendanceStatus.LATE],
            excused=counts[AttendanceStatus.EXCUSED],
        )


@dataclass
class AttendanceSession:
    class_id: int
    attendance_date: date
    period_name: str
    roster: AttendanceRoster
    session_id: int | None = None
    teacher_id: int | None = None
    submitted: bool = False

    def __post_init__(self):
        self.class_id = int(self.class_id)
        self.period_name = self.period_name.strip() or "Morning"
        if not self.period_name:
            raise ValueError("An attendance period is required.")
