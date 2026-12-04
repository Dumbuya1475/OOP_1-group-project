from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (QHBoxLayout, QGridLayout, QLabel, QComboBox, QDateEdit,
                             QPushButton, QMessageBox, QFrame, QVBoxLayout)

from frontend.controllers.attendance_controller import AttendanceController
from database import db
from frontend.models.attendance import AttendanceStatus
from frontend.services.auth import show_error
from .common import Page, STATUS_COLORS


STATUS_LABELS = {
    AttendanceStatus.PRESENT: "P  Present",
    AttendanceStatus.ABSENT: "A  Absent",
    AttendanceStatus.LATE: "L  Late",
    AttendanceStatus.EXCUSED: "E  Exempt",
}
LABEL_STATUSES = {label: status for status, label in STATUS_LABELS.items()}


class AttendancePage(Page):
    """Qt view; the controller and domain roster own attendance rules and data."""

    def __init__(self, user):
        super().__init__("Take attendance", "Choose a class and mark every student for this period.")
        self.user = user
        self.controller = AttendanceController(db)
        self.session = None
        self._loaded_marks = None
        self._loaded_filters = None
        self._reverting_filters = False
        filters = QFrame()
        filters.setObjectName("collapsibleFilters")
        bar = QGridLayout(filters)
        bar.setContentsMargins(14, 12, 14, 12)
        bar.setHorizontalSpacing(12)
        bar.setVerticalSpacing(5)
        self.classes = QComboBox()
        self.day = QDateEdit(QDate.currentDate())
        self.day.setCalendarPopup(True)
        self.period = QComboBox()
        self.period.setEditable(True)
        self.period.addItems(["Morning", "Afternoon", "Period 1", "Period 2"])
        for column, (label, widget) in enumerate((
            ("Class", self.classes), ("Date", self.day), ("Period", self.period),
        )):
            caption = QLabel(label)
            caption.setObjectName("filterLabel")
            bar.addWidget(caption, 0, column)
            bar.addWidget(widget, 1, column)

        filter_bar = QFrame()
        filter_bar.setObjectName("filterPanel")
        filter_actions = QHBoxLayout(filter_bar)
        filter_actions.setContentsMargins(12, 8, 12, 8)
        filter_actions.setSpacing(10)
        filter_actions.addWidget(self.filter_toggle(filters))
        self.filter_summary = self.make_filter_summary_label()
        filter_actions.addWidget(self.filter_summary, 1)
        load = QPushButton("Load register")
        load.setObjectName("primaryButton")
        load.clicked.connect(self.load)
        filter_actions.addWidget(load)
        self.page_layout.addWidget(filter_bar)
        self.page_layout.addWidget(filters)

        quick_panel = QFrame()
        quick_panel.setObjectName("filterPanel")
        quick_marks = QHBoxLayout(quick_panel)
        quick_marks.setContentsMargins(12, 7, 12, 7)
        quick_marks.setSpacing(6)
        hint = QLabel("Quick mark")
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
            button.setToolTip(f"Mark selected student {status.value} ({key})")
            button.clicked.connect(lambda checked=False, value=status: self.mark_selected(value))
            quick_marks.addWidget(button)
            shortcut_specs.append((key, status))
        quick_marks.addStretch()
        self.save_button = QPushButton("Submit")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save)
        self.save_button.setEnabled(False)
        quick_marks.addWidget(self.save_button)
        self.page_layout.addWidget(quick_panel)

        self.register_summary = QLabel("Choose a class and load its register to begin.")
        self.register_summary.setObjectName("muted")
        self.page_layout.addWidget(self.register_summary)
        self.grid = self.table(["Admission no.", "Student name", "Mark attendance"])
        self.set_table_empty(
            self.grid,
            True,
            "Load a class register",
            "Choose a class, date and period above to get started.",
        )
        self.shortcuts = []
        for key, status in shortcut_specs:
            shortcut = QShortcut(QKeySequence(key), self.grid)
            shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            shortcut.activated.connect(lambda value=status: self.mark_selected(value))
            self.shortcuts.append(shortcut)

        self.classes.currentIndexChanged.connect(self.filters_changed)
        self.day.dateChanged.connect(self.filters_changed)
        self.period.currentTextChanged.connect(self.filters_changed)
        self.refresh_classes()
        self.update_filter_summary()

    def filters_changed(self, *_):
        self.update_filter_summary()
        self.clear_loaded_register()

    def update_filter_summary(self):
        class_name = self.classes.currentText()
        if not class_name:
            self.filter_summary.setText("Choose a class, date and period")
            return
        self.filter_summary.setText(
            f"{class_name}  ·  {self.day.date().toString('d MMM yyyy')}  ·  "
            f"{self.period.currentText().strip() or 'Morning'}"
        )
        self.filter_summary.setToolTip(self.filter_summary.text())

    def clear_loaded_register(self, *_):
        if self._reverting_filters or self.session is None:
            return
        if self._has_unsaved_changes() and not self._confirm_discard():
            self._restore_loaded_filters()
            return
        self.session = None
        self._loaded_marks = None
        self._loaded_filters = None
        self.grid.setRowCount(0)
        self.set_table_empty(
            self.grid,
            True,
            "Filters changed",
            "Load the register again to review attendance for the new selection.",
        )
        self.save_button.setEnabled(False)
        self.save_button.setText("Submit")
        self.register_summary.setText("Filters changed. Load the register again before marking attendance.")

    def _has_unsaved_changes(self):
        return (
            self.session is not None
            and (
                not self.session.submitted
                or self.session.roster.marks != self._loaded_marks
            )
        )

    def _confirm_discard(self):
        answer = QMessageBox.question(
            self,
            "Discard unsaved attendance?",
            "Your attendance changes have not been saved. Discard them and continue?",
            QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        return answer == QMessageBox.StandardButton.Discard

    def _restore_loaded_filters(self):
        if self._loaded_filters is None:
            return
        class_id, day, period = self._loaded_filters
        self._reverting_filters = True
        try:
            self.classes.setCurrentIndex(self.classes.findData(class_id))
            self.day.setDate(day)
            self.period.setCurrentText(period)
        finally:
            self._reverting_filters = False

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
        if self.session is not None and self._has_unsaved_changes():
            if not self._confirm_discard():
                self._restore_loaded_filters()
                return
        try:
            period = self.period.currentText().strip() or "Morning"
            self.session = self.controller.load_session(
                self.user, class_id, self.day.date().toPyDate(), period
            )
            self._loaded_marks = self.session.roster.marks
            self._loaded_filters = (
                class_id,
                self.day.date(),
                period,
            )
            students = self.session.roster.students
            self.grid.setRowCount(len(students))
            self.set_table_empty(
                self.grid,
                not students,
                "This class has no active students",
                "Add or activate students in this class before taking attendance.",
            )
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
                self._update_register_summary()
                self.save_button.setEnabled(True)
                self.save_button.setText(
                    "Save changes" if self.session.submitted else "Submit attendance"
                )
            else:
                self.register_summary.setText("This class has no active students yet.")
                self.save_button.setEnabled(False)
                self.save_button.setText("Submit")
                QMessageBox.information(self, "Empty class", "There are no active students in this class.")
        except Exception as exc:
            show_error(self, exc)

    def _status_changed(self, student_id, combo, label):
        status = LABEL_STATUSES.get(label)
        if status is not None and self.session is not None:
            self.session.roster.mark(student_id, status)
            self.style_status(combo, status)
            self._update_register_summary()
            self.save_button.setEnabled(True)
            self.save_button.setText(
                "Save changes" if self.session.submitted else "Submit"
            )

    def _update_register_summary(self):
        summary = self.session.roster.summary()
        self.register_summary.setText(
            f"{self.classes.currentText()}  ·  {summary.total} students  ·  "
            f"{summary.present} present  ·  {summary.absent} absent  ·  "
            f"{summary.late} late  ·  {summary.excused} exempted  ·  "
            f"{self.day.date().toString('ddd, d MMM yyyy')}  ·  {self.period.currentText().strip() or 'Morning'}"
        )

    def save(self):
        if self.session is None or not self.session.roster.students:
            QMessageBox.information(self, "No register", "Load a class register first.")
            return
        try:
            self.controller.save_session(self.user, self.session)
            self._loaded_marks = self.session.roster.marks
            summary = self.session.roster.summary()
            self.save_button.setEnabled(False)
            self.save_button.setText("Attendance saved")
            QMessageBox.information(
                self, "Attendance saved",
                f"Saved {summary.total} records. Present: {summary.present}; "
                f"absent: {summary.absent}; late: {summary.late}; exempted: {summary.excused}.",
            )
        except Exception as exc:
            show_error(self, exc)
