from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QHBoxLayout, QFrame, QVBoxLayout, QLabel, QProgressBar

from .common import Page, color_cell
from database import db
from frontend.services.auth import show_error


class DashboardPage(Page):
    def __init__(self, user):
        super().__init__(
            "Good day, " + user["full_name"].split()[0],
            "A quick view of attendance across the school.",
        )
        self.cards = QHBoxLayout()
        self.layout.addLayout(self.cards)
        self.stats = []
        metrics = (
            ("Active students", "#147D75"),
            ("Teachers", "#2563EB"),
            ("Classes", "#7C3AED"),
            ("Present today", "#15803D"),
            ("Absent today", "#B91C1C"),
            ("Late today", "#B45309"),
        )
        for title, color in metrics:
            card = QFrame()
            card.setObjectName("statCard")
            box = QVBoxLayout(card)
            value = QLabel("--")
            value.setObjectName("statValue")
            value.setStyleSheet(f"color:{color};")
            caption = QLabel(title)
            caption.setObjectName("muted")
            box.addWidget(value)
            box.addWidget(caption)
            self.cards.addWidget(card)
            self.stats.append(value)

        rate_label = QLabel(
            "Today's attendance rate (present + late; exempted excluded)"
        )
        rate_label.setObjectName("muted")
        self.layout.addWidget(rate_label)
        self.rate_bar = QProgressBar()
        self.rate_bar.setRange(0, 100)
        self.rate_bar.setValue(0)
        self.rate_bar.setFormat("No attendance submitted today")
        self.rate_bar.setStyleSheet(
            "QProgressBar{background:#E2E8F0;border:0;border-radius:6px;text-align:center;height:20px;}"
            "QProgressBar::chunk{background:#147D75;border-radius:6px;}"
        )
        self.layout.addWidget(self.rate_bar)
        self.recent = self.table(
            [
                "Date",
                "Class",
                "Period",
                "Present",
                "Absent",
                "Late",
                "Exempted",
                "Rate",
                "Status",
            ]
        )
        self.refresh()

    def refresh(self):
        try:
            metrics = db.fetch_one("""SELECT
                (SELECT count(*) FROM students WHERE is_active) active_students,
                (SELECT count(*) FROM teachers WHERE is_active) teachers,
                (SELECT count(*) FROM school_classes WHERE is_active) classes,
                count(*) FILTER(WHERE r.attendance_status='Present') present_today,
                count(*) FILTER(WHERE r.attendance_status='Absent') absent_today,
                count(*) FILTER(WHERE r.attendance_status='Late') late_today,
                count(*) FILTER(WHERE r.attendance_status='Excused') exempted_today,
                round(100.0*count(*) FILTER(WHERE r.attendance_status IN ('Present','Late')) /
                    NULLIF(count(*) FILTER(WHERE r.attendance_status <> 'Excused'),0),1) attendance_rate
                FROM attendance_sessions s LEFT JOIN attendance_records r USING(session_id)
                WHERE s.attendance_date=CURRENT_DATE""")
            values = (
                metrics["active_students"],
                metrics["teachers"],
                metrics["classes"],
                metrics["present_today"],
                metrics["absent_today"],
                metrics["late_today"],
            )
            for widget, value in zip(self.stats, values):
                widget.setText(str(value))
            rate = metrics["attendance_rate"]
            if rate is None:
                self.rate_bar.setValue(0)
                self.rate_bar.setFormat("No attendance submitted today")
            else:
                self.rate_bar.setValue(round(float(rate)))
                self.rate_bar.setFormat(f"{rate}% present or late")

            rows = db.fetch_all(
                """SELECT s.attendance_date,c.class_name,s.period_name,
                count(*) FILTER(WHERE r.attendance_status='Present') present,
                count(*) FILTER(WHERE r.attendance_status='Absent') absent,
                count(*) FILTER(WHERE r.attendance_status='Late') late,
                count(*) FILTER(WHERE r.attendance_status='Excused') exempted,
                round(100.0*count(*) FILTER(WHERE r.attendance_status IN ('Present','Late')) /
                    NULLIF(count(*) FILTER(WHERE r.attendance_status <> 'Excused'),0),1) attendance_rate,
                s.session_status
                FROM attendance_sessions s JOIN school_classes c USING(class_id)
                LEFT JOIN attendance_records r USING(session_id)
                GROUP BY s.session_id,c.class_name ORDER BY s.attendance_date DESC,s.created_at DESC LIMIT 8"""
            )
            self.recent.setRowCount(len(rows))
            for row, record in enumerate(rows):
                values = (
                    record["attendance_date"],
                    record["class_name"],
                    record["period_name"],
                    record["present"],
                    record["absent"],
                    record["late"],
                    record["exempted"],
                    (
                        f"{record['attendance_rate']}%"
                        if record["attendance_rate"] is not None
                        else "N/A"
                    ),
                    record["session_status"],
                )
                for column, value in enumerate(values):
                    self.put(self.recent, row, column, value)
                for column, status in (
                    (3, "Present"),
                    (4, "Absent"),
                    (5, "Late"),
                    (6, "Exempted"),
                ):
                    color_cell(self.recent, row, column, status)
                color_cell(self.recent, row, 8, record["session_status"])
                self.color_rate(row, record["attendance_rate"])
        except Exception as exc:
            show_error(self, exc)

    def color_rate(self, row, rate):
        color = (
            "#F0E9E2"
            if rate is None
            else ("#DCFCE7" if rate >= 90 else ("#FEF3C7" if rate >= 75 else "#FEE2E2"))
        )
        self.recent.item(row, 7).setBackground(QColor(color))
