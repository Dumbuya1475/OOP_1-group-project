"""Attendance aggregates returned by domain collections."""
from dataclasses import dataclass


@dataclass(frozen=True)
class AttendanceSummary:
    total: int
    present: int
    absent: int
    late: int
    excused: int

    @property
    def attendance_rate(self):
        eligible = self.total - self.excused
        if eligible <= 0:
            return 0.0
        return round(100 * (self.present + self.late) / eligible, 1)
