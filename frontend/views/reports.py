import csv

from PyQt6.QtCore import QDate
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QHBoxLayout, QGridLayout, QLabel, QComboBox, QDateEdit, QPushButton,
                             QFileDialog, QMessageBox, QFrame, QVBoxLayout)

from database import db
from frontend.services.auth import show_error
from frontend.services.report_services import ReportService
from .common import Page, color_cell


class ReportsPage(Page):
    def __init__(self, user):
        super().__init__("Attendance reports", "Filter attendance and spot patterns across classes.")
        self.service = ReportService(db)
        self.rows = []

        bar = QGridLayout()
        self.report_type = QComboBox()
        self.report_type.addItems(["Student attendance", "Teacher sessions"])
        self.report_type.currentIndexChanged.connect(self.report_type_changed)
        self.target = QComboBox()
        self.classes = QComboBox()
        self.classes.addItem("All classes", None)
        self.start = QDateEdit(QDate.currentDate().addMonths(-1))
        self.start.setCalendarPopup(True)
        self.end = QDateEdit(QDate.currentDate())
        self.end.setCalendarPopup(True)
        self.status_filter = QComboBox()
        self.status_filter.addItem("All statuses", None)
        for label, db_value in (("Present", "Present"), ("Absent", "Absent"),
                                ("Late", "Late"), ("Exempted", "Excused")):
            self.status_filter.addItem(label, db_value)
        for column, (label, widget) in enumerate((
            ("Report", self.report_type), ("Person", self.target),
            ("From", self.start), ("To", self.end),
        )):
            bar.addWidget(QLabel(label), 0, column)
            bar.addWidget(widget, 1, column)
        for column, (label, widget) in enumerate((("Class", self.classes), ("Status", self.status_filter))):
            bar.addWidget(QLabel(label), 2, column)
            bar.addWidget(widget, 3, column)
        generate = QPushButton("Generate report")
        generate.setObjectName("primaryButton")
        generate.clicked.connect(self.load)
        bar.addWidget(generate, 3, 2)
        export = QPushButton("Export CSV")
        export.clicked.connect(self.export)
        bar.addWidget(export, 3, 3)
        self.layout.addLayout(bar)

        self.cards_layout = QHBoxLayout()
        self.cards = []
        for label in ("Records", "Avg. attendance", "Absences"):
            card = QFrame()
            card.setObjectName("statCard")
            box = QVBoxLayout(card)
            value = QLabel("--")
            value.setObjectName("statValue")
            caption = QLabel(label)
            caption.setObjectName("muted")
            box.addWidget(value)
            box.addWidget(caption)
            self.cards_layout.addWidget(card)
            self.cards.append(value)
        self.layout.addLayout(self.cards_layout)
        self.summary = QLabel("Generate a report to see attendance patterns.")
        self.summary.setObjectName("muted")
        self.layout.addWidget(self.summary)
        self.grid = self.table([
            "Date", "Class", "Period", "Admission no.", "Student", "Status", "Student rate",
        ])
        self.refresh_classes()
        self.report_type_changed()

    def report_type_changed(self):
        is_student = self.report_type.currentIndex() == 0
        self.target.clear()
        self.rows = []
        if hasattr(self, "grid"):
            self.grid.setRowCount(0)
        try:
            if is_student:
                for row in self.service.students():
                    self.target.addItem(f"{row['full_name']} ({row['admission_number']})", row["student_id"])
                self.classes.setEnabled(True)
                self.status_filter.setEnabled(True)
                self.grid.setColumnCount(7)
                self.grid.setHorizontalHeaderLabels(["Date", "Class", "Period", "Admission no.", "Student", "Status", "Student rate"])
            else:
                for row in self.service.teachers():
                    self.target.addItem(f"{row['full_name']} ({row['email']})", row["teacher_id"])
                self.classes.setEnabled(False)
                self.status_filter.setEnabled(False)
                self.grid.setColumnCount(9)
                self.grid.setHorizontalHeaderLabels(["Date", "Class", "Period", "Present", "Absent", "Late", "Exempted", "Rate", "Session status"])
        except Exception as exc:
            show_error(self, exc)

    def refresh(self):
        self.report_type_changed()

    def refresh_classes(self):
        try:
            self.classes.clear()
            self.classes.addItem("All classes", None)
            for row in self.service.classes():
                self.classes.addItem(row["class_name"], row["class_id"])
        except Exception as exc:
            show_error(self, exc)

    def load(self):
        if self.start.date() > self.end.date():
            QMessageBox.warning(self, "Check the date range", "The start date must be before the end date.")
            return
        try:
            if self.target.currentData() is None:
                QMessageBox.information(self, "Select a person", "Add an active student or teacher before generating this report.")
                return
            if self.report_type.currentIndex() == 0:
                self.rows = self.service.attendance_between(
                    self.start.date().toPyDate(), self.end.date().toPyDate(),
                    self.classes.currentData(), self.status_filter.currentData(), self.target.currentData(),
                )
                self.show_student_rows()
            else:
                self.rows = self.service.teacher_sessions(
                    self.start.date().toPyDate(), self.end.date().toPyDate(), self.target.currentData(),
                )
                self.show_teacher_rows()
            self.update_summary()
        except Exception as exc:
            show_error(self, exc)

    def show_student_rows(self):
        self.grid.setRowCount(len(self.rows))
        for row, record in enumerate(self.rows):
            display_status = "Exempted" if record["attendance_status"] == "Excused" else record["attendance_status"]
            values = (
                record["attendance_date"], record["class_name"], record["period_name"],
                record["admission_number"], record["full_name"], display_status,
                f"{record['attendance_rate']}%" if record["attendance_rate"] is not None else "N/A",
            )
            for column, value in enumerate(values):
                self.put(self.grid, row, column, value)
            color_cell(self.grid, row, 5, display_status)
            rate = record["attendance_rate"]
            rate_color = "#E2E8F0" if rate is None else (
                "#DCFCE7" if rate >= 90 else ("#FEF3C7" if rate >= 75 else "#FEE2E2")
            )
            self.grid.item(row, 6).setBackground(QColor(rate_color))

    def show_teacher_rows(self):
        self.grid.setRowCount(len(self.rows))
        for row, record in enumerate(self.rows):
            values = (record["attendance_date"], record["class_name"], record["period_name"],
                      record["present"], record["absent"], record["late"], record["exempted"],
                      f"{record['attendance_rate']}%" if record["attendance_rate"] is not None else "N/A",
                      record["session_status"])
            for column, value in enumerate(values):
                self.put(self.grid, row, column, value)
            for column, status in ((3, "Present"), (4, "Absent"), (5, "Late"), (6, "Exempted")):
                color_cell(self.grid, row, column, status)
            color_cell(self.grid, row, 8, record["session_status"])
            rate = record["attendance_rate"]
            shade = "#E2E8F0" if rate is None else ("#DCFCE7" if rate >= 90 else ("#FEF3C7" if rate >= 75 else "#FEE2E2"))
            self.grid.item(row, 7).setBackground(QColor(shade))

    def update_summary(self):
        if self.report_type.currentIndex() == 1:
            submitted = sum(row["session_status"] == "Submitted" for row in self.rows)
            rates = [float(row["attendance_rate"]) for row in self.rows if row["attendance_rate"] is not None]
            average = round(sum(rates) / len(rates), 1) if rates else 0
            self.cards[0].setText(str(len(self.rows)))
            self.cards[1].setText(f"{average}%")
            absences = sum(row["absent"] for row in self.rows)
            self.cards[2].setText(str(absences))
            self.summary.setText(f"Showing {len(self.rows)} sessions; {submitted} submitted; {absences} absences. Rates exclude exempted marks.")
            return
        absent = sum(row["attendance_status"] == "Absent" for row in self.rows)
        student_rates = {}
        for row in self.rows:
            if row["attendance_rate"] is not None:
                student_rates[row["admission_number"]] = row["attendance_rate"]
        average = round(sum(student_rates.values()) / len(student_rates), 1) if student_rates else 0
        self.cards[0].setText(str(len(self.rows)))
        self.cards[1].setText(f"{average}%")
        self.cards[2].setText(str(absent))
        self.summary.setText(
            f"Showing {len(self.rows)} records for {len(student_rates)} students. "
            "Rates exclude exempted marks; green is 90%+, yellow is 75-89%, red is below 75%."
        )

    def export(self):
        if not self.rows:
            self.load()
        if not self.rows:
            QMessageBox.information(self, "No records", "Generate a report with records before exporting.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export attendance report", "classtrack-attendance.csv", "CSV files (*.csv)"
        )
        if path:
            try:
                with open(path, "w", newline="", encoding="utf-8-sig") as file:
                    writer = csv.DictWriter(file, fieldnames=list(self.rows[0].keys()))
                    writer.writeheader()
                    writer.writerows(self.rows)
                QMessageBox.information(self, "Export complete", f"Saved report to {path}")
            except OSError as exc:
                show_error(self, exc)
