from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QDialog, QHeaderView, QVBoxLayout,
)

from database import db
from frontend.controllers.student_controller import StudentController
from frontend.services.auth import show_error
from .common import EntityDialog, Page


class StudentsPage(Page):
    def __init__(self, user):
        super().__init__("Students", "Maintain the school register and keep student records up to date.")
        self.controller = StudentController(db)

        filters = QFrame()
        filters.setObjectName("collapsibleFilters")
        panel = QHBoxLayout(filters)
        panel.setContentsMargins(14, 12, 14, 12)
        panel.setSpacing(12)

        search_label = QLabel("Search students")
        search_label.setObjectName("filterLabel")
        self.search = QLineEdit()
        self.search.setPlaceholderText("Name or admission number")
        self.search.setClearButtonEnabled(True)
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(180)
        self.search_timer.timeout.connect(self.refresh)
        self.search.textChanged.connect(lambda *_: self.search_timer.start())
        search_box = QVBoxLayout()
        search_box.setSpacing(4)
        search_box.addWidget(search_label)
        search_box.addWidget(self.search)
        panel.addLayout(search_box, 2)

        class_label = QLabel("Class")
        class_label.setObjectName("filterLabel")
        self.class_filter = QComboBox()
        self.class_filter.currentIndexChanged.connect(self.refresh)
        class_box = QVBoxLayout()
        class_box.setSpacing(4)
        class_box.addWidget(class_label)
        class_box.addWidget(self.class_filter)
        panel.addLayout(class_box, 1)

        self.add_button = QPushButton("+  Add student")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(self.add)
        self.edit_button = QPushButton("Edit selected")
        self.edit_button.clicked.connect(self.edit)
        self.deactivate_button = QPushButton("Deactivate")
        self.deactivate_button.setObjectName("dangerButton")
        self.deactivate_button.clicked.connect(self.deactivate)
        toolbar = QFrame()
        toolbar.setObjectName("filterPanel")
        actions = QHBoxLayout(toolbar)
        actions.setContentsMargins(12, 8, 12, 8)
        actions.setSpacing(8)
        actions.addWidget(self.filter_toggle(filters))
        self.filter_summary = self.make_filter_summary_label("All active students")
        actions.addWidget(self.filter_summary, 1)
        actions.addWidget(self.add_button)
        actions.addWidget(self.edit_button)
        actions.addWidget(self.deactivate_button)
        self.page_layout.addWidget(toolbar)
        self.page_layout.addWidget(filters)

        self.result_count = QLabel("Loading students…")
        self.result_count.setObjectName("muted")
        self.page_layout.addWidget(self.result_count)
        self.grid = self.table(["Admission no.", "Student", "Class", "Year", "Guardian", "Guardian contact"])
        header = self.grid.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grid.doubleClicked.connect(self.edit)
        self.refresh_classes()
        self.refresh()

    def refresh_classes(self):
        try:
            selected = self.class_filter.currentData() if hasattr(self, "class_filter") else None
            self.class_filter.blockSignals(True)
            self.class_filter.clear()
            self.class_filter.addItem("All classes", None)
            for row in db.fetch_all(
                "SELECT class_id,class_name,academic_year FROM school_classes "
                "WHERE is_active ORDER BY academic_year DESC,class_name"
            ):
                self.class_filter.addItem(f"{row['class_name']} · {row['academic_year']}", row["class_id"])
            if selected is not None:
                index = self.class_filter.findData(selected)
                if index >= 0:
                    self.class_filter.setCurrentIndex(index)
            self.class_filter.blockSignals(False)
        except Exception as exc:
            self.class_filter.blockSignals(False)
            show_error(self, exc)

    def refresh(self, *_):
        try:
            students = self.controller.list_active(self.search.text(), self.class_filter.currentData())
            self.grid.setRowCount(len(students))
            self.set_table_empty(
                self.grid,
                not students,
                "No students match your search" if self.search.text() or self.class_filter.currentData() else "No active students yet",
                "Try a different name or class filter." if self.search.text() or self.class_filter.currentData() else "Add a student to start building the school register.",
            )
            for row, student in enumerate(students):
                values = (
                    student.admission_number,
                    student.full_name,
                    student.class_name,
                    student.academic_year,
                    student.guardian_name,
                    student.guardian_phone,
                )
                for column, value in enumerate(values):
                    self.put(self.grid, row, column, value)
                self.grid.item(row, 0).setData(256, student.student_id)
            active_filters = []
            if self.search.text():
                active_filters.append(f"Search: {self.search.text()}")
            if self.class_filter.currentData() is not None:
                active_filters.append(self.class_filter.currentText())
            self.filter_summary.setText("  ·  ".join(active_filters) if active_filters else "All active students")
            self.filter_summary.setToolTip(self.filter_summary.text())
            self.result_count.setText(f"{len(students)} active student{'s' if len(students) != 1 else ''}")
        except Exception as exc:
            show_error(self, exc)

    def selected(self):
        row = self.grid.currentRow()
        return self.grid.item(row, 0).data(256) if row >= 0 else None

    def form(self, record=None):
        classes = db.fetch_all(
            "SELECT class_id,class_name,academic_year FROM school_classes "
            "WHERE is_active ORDER BY academic_year DESC,class_name"
        )
        if not classes:
            QMessageBox.information(self, "No classes", "Create a class before adding students.")
            return
        fields = [
            ("admission_number", "Admission number", "text", None),
            ("full_name", "Full name", "text", None),
            ("class_id", "Class", "combo", [(f"{c['class_name']} - {c['academic_year']}", c["class_id"]) for c in classes]),
            ("email", "Student email (optional)", "text", None),
            ("phone", "Student phone (optional)", "text", None),
            ("address", "Home address (optional)", "text", None),
            ("guardian_name", "Guardian name", "text", None),
            ("guardian_phone", "Guardian phone", "text", None),
        ]
        dialog = EntityDialog("Edit student" if record else "Add student", fields, record, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        values = dialog.data()
        if not values["admission_number"] or not values["full_name"]:
            QMessageBox.warning(self, "Required fields", "Admission number and name are required.")
            return
        try:
            self.controller.save(values, record["student_id"] if record else None)
            self.refresh_classes()
            self.refresh()
        except Exception as exc:
            show_error(self, exc)

    def add(self):
        self.form()

    def edit(self, *_):
        student_id = self.selected()
        if not student_id:
            QMessageBox.information(self, "Select a student", "Choose a student row first.")
            return
        try:
            self.form(self.controller.get_record(student_id))
        except Exception as exc:
            show_error(self, exc)

    def deactivate(self):
        student_id = self.selected()
        if not student_id:
            QMessageBox.information(self, "Select a student", "Choose a student row first.")
            return
        answer = QMessageBox.question(
            self,
            "Deactivate student",
            "This removes the student from active registers. Attendance history is retained.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                self.controller.deactivate(student_id)
                self.refresh()
            except Exception as exc:
                show_error(self, exc)
