import csv
from collections import defaultdict

from PyQt6.QtCore import QDate
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QHBoxLayout, QGridLayout, QLabel, QComboBox, QDateEdit, QPushButton,
                             QFileDialog, QMessageBox, QFrame, QVBoxLayout, QHeaderView,
                             QTabWidget, QWidget)

from database import db
from frontend.services.auth import show_error
from frontend.services.report_services import ReportService
from .common import Page, color_cell
from .charts import ReportVisuals


class ReportsPage(Page):
    def __init__(self, user):
        super().__init__("Attendance reports", "Filter attendance and spot patterns across classes.")
        self.service = ReportService(db)
        self.rows = []

        filters = QFrame()
        filters.setObjectName("collapsibleFilters")
        filter_box = QVBoxLayout(filters)
        filter_box.setContentsMargins(14, 12, 14, 12)
        filter_box.setSpacing(9)
        filter_heading = QLabel("Report filters")
        filter_heading.setObjectName("sectionTitle")
        filter_box.addWidget(filter_heading)
        bar = QGridLayout()
        bar.setHorizontalSpacing(12)
        bar.setVerticalSpacing(9)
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
        fields = (
            ("Report type", self.report_type), ("Person", self.target), ("From date", self.start),
            ("To date", self.end), ("Class", self.classes), ("Attendance status", self.status_filter),
        )
        for index, (label, widget) in enumerate(fields):
            field = QVBoxLayout()
            field.setSpacing(4)
            caption = QLabel(label)
            caption.setObjectName("filterLabel")
            field.addWidget(caption)
            field.addWidget(widget)
            bar.addLayout(field, index // 3, index % 3)
        filter_box.addLayout(bar)

        filter_bar = QFrame()
        filter_bar.setObjectName("filterPanel")
        filter_actions = QHBoxLayout(filter_bar)
        filter_actions.setContentsMargins(12, 8, 12, 8)
        filter_actions.setSpacing(10)
        filter_actions.addWidget(self.filter_toggle(filters))
        self.filter_summary = self.make_filter_summary_label("Choose report filters")
        filter_actions.addWidget(self.filter_summary, 1)
        generate = QPushButton("Generate report")
        generate.setObjectName("primaryButton")
        generate.clicked.connect(self.load)
        export = QPushButton("Export CSV")
        export.clicked.connect(self.export)
        filter_actions.addWidget(export)
        filter_actions.addWidget(generate)
        self.page_layout.addWidget(filter_bar)
        self.page_layout.addWidget(filters)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("reportTabs")

        analytics_page = QWidget()
        analytics_layout = QVBoxLayout(analytics_page)
        analytics_layout.setContentsMargins(0, 8, 0, 0)
        analytics_layout.setSpacing(12)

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
        analytics_layout.addLayout(self.cards_layout)
        self.visuals = ReportVisuals()
        analytics_layout.addWidget(self.visuals, 1)
        self.summary = QLabel("Generate a report to see attendance patterns.")
        self.summary.setObjectName("muted")
        analytics_layout.addWidget(self.summary)

        records_page = QWidget()
        records_layout = QVBoxLayout(records_page)
        records_layout.setContentsMargins(0, 8, 0, 0)
        self.grid = self.table(
            ["Date", "Class", "Period", "Admission no.", "Student", "Status", "Student rate"],
            records_layout,
        )
        self.set_table_empty(
            self.grid,
            True,
            "Generate a report",
            "Choose a person and date range, then select Generate report to explore attendance patterns.",
        )
        self.tabs.addTab(analytics_page, "Analytics & charts")
        self.tabs.addTab(records_page, "Attendance records")
        self.page_layout.addWidget(self.tabs, 1)
        self.target.currentIndexChanged.connect(self.update_filter_summary)
        self.report_type.currentIndexChanged.connect(self.update_filter_summary)
        self.start.dateChanged.connect(self.update_filter_summary)
        self.end.dateChanged.connect(self.update_filter_summary)
        self.classes.currentIndexChanged.connect(self.update_filter_summary)
        self.status_filter.currentIndexChanged.connect(self.update_filter_summary)
        self.refresh_classes()
        self.report_type_changed()

    def update_filter_summary(self, *_):
        if not hasattr(self, "filter_summary"):
            return
        parts = [
            self.report_type.currentText() or "Report",
            self.target.currentText() or "Select person",
            f"{self.start.date().toString('d MMM yyyy')} – {self.end.date().toString('d MMM yyyy')}",
        ]
        if self.report_type.currentIndex() == 0:
            parts.extend((
                self.classes.currentText() or "All classes",
                self.status_filter.currentText() or "All statuses",
            ))
        self.filter_summary.setText("  ·  ".join(parts))
        self.filter_summary.setToolTip(self.filter_summary.text())

    def report_type_changed(self):
        is_student = self.report_type.currentIndex() == 0
        self.target.clear()
        self.rows = []
        if hasattr(self, "grid"):
            self.grid.setRowCount(0)
            self.set_table_empty(
                self.grid,
                True,
                "Generate a report",
                "Choose a person and date range, then select Generate report to explore attendance patterns.",
            )
        if hasattr(self, "visuals"):
            self.visuals.set_data({}, [])
        try:
            if is_student:
                for row in self.service.students():
                    self.target.addItem(f"{row['full_name']} ({row['admission_number']})", row["student_id"])
                self.classes.setEnabled(True)
                self.status_filter.setEnabled(True)
                self.grid.setColumnCount(7)
                self.grid.setHorizontalHeaderLabels(["Date", "Class", "Period", "Admission no.", "Student", "Status", "Student rate"])
                self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            else:
                for row in self.service.teachers():
                    self.target.addItem(f"{row['full_name']} ({row['email']})", row["teacher_id"])
                self.classes.setEnabled(False)
                self.status_filter.setEnabled(False)
                self.grid.setColumnCount(9)
                self.grid.setHorizontalHeaderLabels(["Date", "Class", "Period", "Present", "Absent", "Late", "Exempted", "Rate", "Session status"])
                self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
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
        self.set_table_empty(
            self.grid,
            not self.rows,
            "No matching attendance records",
            "Try a wider date range, another class, or a different status filter.",
        )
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
        self.set_table_empty(
            self.grid,
            not self.rows,
            "No sessions in this date range",
            "Try a wider date range to include more teacher sessions.",
        )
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
        counts = {status: 0 for status in ("Present", "Absent", "Late", "Exempted")}
        daily = defaultdict(lambda: [0, 0])
        if self.report_type.currentIndex() == 1:
            submitted = sum(row["session_status"] == "Submitted" for row in self.rows)
            rates = [float(row["attendance_rate"]) for row in self.rows if row["attendance_rate"] is not None]
            average = round(sum(rates) / len(rates), 1) if rates else 0
            self.cards[0].setText(str(len(self.rows)))
            self.cards[1].setText(f"{average}%")
            absences = sum(row["absent"] for row in self.rows)
            self.cards[2].setText(str(absences))
            self.summary.setText(f"Showing {len(self.rows)} sessions; {submitted} submitted; {absences} absences. Rates exclude exempted marks.")
            for row in self.rows:
                counts["Present"] += int(row["present"])
                counts["Absent"] += int(row["absent"])
                counts["Late"] += int(row["late"])
                counts["Exempted"] += int(row["exempted"])
                daily[row["attendance_date"]][0] += int(row["present"]) + int(row["late"])
                daily[row["attendance_date"]][1] += int(row["total"]) - int(row["exempted"])
        else:
            absent = sum(row["attendance_status"] == "Absent" for row in self.rows)
            student_rates = {}
            for row in self.rows:
                if row["attendance_rate"] is not None:
                    student_rates[row["admission_number"]] = row["attendance_rate"]
                status = "Exempted" if row["attendance_status"] == "Excused" else row["attendance_status"]
                if status in counts:
                    counts[status] += 1
                if row["attendance_status"] != "Excused":
                    daily[row["attendance_date"]][1] += 1
                    if row["attendance_status"] in ("Present", "Late"):
                        daily[row["attendance_date"]][0] += 1
            average = round(sum(student_rates.values()) / len(student_rates), 1) if student_rates else 0
            self.cards[0].setText(str(len(self.rows)))
            self.cards[1].setText(f"{average}%")
            self.cards[2].setText(str(absent))
            self.summary.setText(
                f"Showing {len(self.rows)} records for {len(student_rates)} students. "
                "Attendance rate excludes exempted marks."
            )
        trend = []
        for day, (attended, eligible) in sorted(daily.items()):
            trend.append((day, round(100 * attended / eligible, 1) if eligible else None))
        self.visuals.set_data(counts, trend)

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
