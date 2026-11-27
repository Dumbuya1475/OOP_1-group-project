from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (QHBoxLayout, QLabel, QComboBox, QDateEdit,
                             QPushButton, QMessageBox)

from frontend.controllers.attendance_controller import AttendanceController
from database import db
from frontend.models.attendance import AttendanceStatus
from frontend.services.auth import show_error
from .common import Page, STATUS_COLORS


STATUS_LABELS = {
    AttendanceStatus.PRESENT: "P - Present",
    AttendanceStatus.ABSENT: "A - Absent",
    AttendanceStatus.LATE: "L - Late",
    AttendanceStatus.EXCUSED: "E - Exempted",
}
LABEL_STATUSES = {label: status for status, label in STATUS_LABELS.items()}


class AttendancePage(Page):
    """Qt view; the controller and domain roster own attendance rules and data."""

    def __init__(self, user):
        super().__init__("Take attendance", "Choose a class and mark every student for this period.")
        self.user = user
        self.controller = AttendanceController(db)
        self.session = None
        bar = QHBoxLayout()
        self.classes = QComboBox()
        self.day = QDateEdit(QDate.currentDate())
        self.day.setCalendarPopup(True)
        self.period = QComboBox()
        self.period.setEditable(True)
        self.period.addItems(["Morning", "Afternoon", "Period 1", "Period 2"])
        load = QPushButton("Load register")
        load.setObjectName("primaryButton")
        load.clicked.connect(self.load)
        for label, widget in (("Class", self.classes), ("Date", self.day), ("Period", self.period)):
            bar.addWidget(QLabel(label))
            bar.addWidget(widget)
        bar.addWidget(load)
        self.layout.addLayout(bar)

        quick_marks = QHBoxLayout()
        hint = QLabel("Quick mark selected row:")
        hint.setObjectName("muted")
        quick_marks.addWidget(hint)
        shortcut_specs = []
        for status, key in ((AttendanceStatus.PRESENT, "P"), (AttendanceStatus.ABSENT, "A"),
                            (AttendanceStatus.LATE, "L"), (AttendanceStatus.EXCUSED, "E")):
            label = STATUS_LABELS[status]
            background, foreground = STATUS_COLORS[status.value]
            button = QPushButton(label)
            button.setStyleSheet(
                f"QPushButton{{background:{background};color:{foreground};border:1px solid {background};}}"
            )
            button.clicked.connect(lambda checked=False, value=status: self.mark_selected(value))
            quick_marks.addWidget(button)
            shortcut_specs.append((key, status))
        quick_marks.addStretch()
        self.layout.addLayout(quick_marks)

        self.grid = self.table(["Admission no.", "Student name", "Mark attendance"])
        self.shortcuts = []
        for key, status in shortcut_specs:
            shortcut = QShortcut(QKeySequence(key), self.grid)
            shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            shortcut.activated.connect(lambda value=status: self.mark_selected(value))
            self.shortcuts.append(shortcut)

        save = QPushButton("Save attendance")
        save.setObjectName("primaryButton")
        save.clicked.connect(self.save)
        self.layout.addWidget(save, 0, Qt.AlignmentFlag.AlignRight)
        self.refresh_classes()

    @staticmethod
    def style_status(combo, status):
        background, foreground = STATUS_COLORS[status.value]
        combo.setStyleSheet(
            f"QComboBox{{background:{background};color:{foreground};font-weight:700;"
            f"border:1px solid {background};border-radius:6px;padding:6px;}}"
        )

    def refresh_classes(self):
        try:
            self.classes.clear()
            for school_class in self.controller.available_classes(self.user):
                self.classes.addItem(
                    f"{school_class.class_name} - {school_class.academic_year}",
                    school_class.class_id,
                )
        except Exception as exc:
            show_error(self, exc)

    def mark_selected(self, status):
        if self.session is None:
            QMessageBox.information(self, "Load a register", "Load a class register before marking attendance.")
            return
        row = self.grid.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select a student", "Choose a student row before marking attendance.")
            return
        combo = self.grid.cellWidget(row, 2)
        if combo is None:
            return
        combo.setCurrentText(STATUS_LABELS[status])
        self.session.roster.mark(combo.property("student_id"), status)
        self.style_status(combo, status)

    def load(self):
        class_id = self.classes.currentData()
        if not class_id:
            QMessageBox.information(self, "No class", "Create or assign a class first.")
            return
        try:
            period = self.period.currentText().strip() or "Morning"
            self.session = self.controller.load_session(
                self.user, class_id, self.day.date().toPyDate(), period
            )
            students = self.session.roster.students
            self.grid.setRowCount(len(students))
            for row, student in enumerate(students):
                self.put(self.grid, row, 0, student.admission_number)
                self.put(self.grid, row, 1, student.full_name)
                combo = QComboBox()
                combo.addItems(STATUS_LABELS.values())
                status = self.session.roster.status_for(student.student_id)
                combo.setCurrentText(STATUS_LABELS[status])
                combo.setProperty("student_id", student.student_id)
                combo.currentTextChanged.connect(
                    lambda label, student_id=student.student_id, box=combo:
                    self._status_changed(student_id, box, label)
                )
                self.style_status(combo, status)
                self.grid.setCellWidget(row, 2, combo)
            if students:
                self.grid.setCurrentCell(0, 2)
            else:
                QMessageBox.information(self, "Empty class", "There are no active students in this class.")
        except Exception as exc:
            show_error(self, exc)

    def _status_changed(self, student_id, combo, label):
        status = LABEL_STATUSES.get(label)
        if status is not None and self.session is not None:
            self.session.roster.mark(student_id, status)
            self.style_status(combo, status)

    def save(self):
        if self.session is None or not self.session.roster.students:
            QMessageBox.information(self, "No register", "Load a class register first.")
            return
        try:
            self.controller.save_session(self.user, self.session)
            summary = self.session.roster.summary()
            QMessageBox.information(
                self, "Attendance saved",
                f"Saved {summary.total} records. Present: {summary.present}; "
                f"absent: {summary.absent}; late: {summary.late}; exempted: {summary.excused}.",
            )
        except Exception as exc:
            show_error(self, exc)
