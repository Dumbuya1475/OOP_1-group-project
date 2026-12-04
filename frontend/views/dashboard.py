from PyQt6.QtCore import Qt, QPointF, QEasingCurve, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QFont
from PyQt6.QtWidgets import QGridLayout, QFrame, QHBoxLayout, QVBoxLayout, QLabel, QProgressBar, QPushButton, QWidget

from .common import Page, color_cell
from database import db
from frontend.services.auth import show_error


class AttendanceTrendChart(QWidget):
    """Draw the real, seven-day attendance rate returned by PostgreSQL."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.points = []
        self.setMinimumHeight(175)
        self.setObjectName("attendanceTrendChart")

    def set_points(self, rows):
        self.points = [(row["attendance_date"], row["attendance_rate"]) for row in rows]
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#ffffff"))

        left, right = 48.0, float(self.width() - 16)
        top, bottom = 14.0, float(self.height() - 30)
        if right <= left or bottom <= top:
            return

        painter.setFont(QFont("Segoe UI", 8))
        for value in (100, 50, 0):
            y = bottom - (bottom - top) * value / 100
            painter.setPen(QPen(QColor("#e8efec"), 1))
            painter.drawLine(QPointF(left, y), QPointF(right, y))
            painter.setPen(QColor("#82938f"))
            painter.drawText(0, int(y - 8), 38, 16, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f"{value}%")

        if not self.points or not any(rate is not None for _, rate in self.points):
            painter.setPen(QColor("#71838a"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No attendance records in the last 7 days")
            return

        count = len(self.points)
        x_for = lambda i: left + (right - left) * i / max(1, count - 1)
        y_for = lambda rate: bottom - (bottom - top) * max(0.0, min(100.0, float(rate))) / 100
        valid = [(i, rate) for i, (_, rate) in enumerate(self.points) if rate is not None]

        area = QPainterPath()
        area.moveTo(QPointF(x_for(valid[0][0]), bottom))
        area.lineTo(QPointF(x_for(valid[0][0]), y_for(valid[0][1])))
        for index, rate in valid[1:]:
            area.lineTo(QPointF(x_for(index), y_for(rate)))
        area.lineTo(QPointF(x_for(valid[-1][0]), bottom))
        area.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(40, 145, 112, 24))
        painter.drawPath(area)

        line = QPainterPath(QPointF(x_for(valid[0][0]), y_for(valid[0][1])))
        for index, rate in valid[1:]:
            line.lineTo(QPointF(x_for(index), y_for(rate)))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#208773"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPath(line)

        for i, (day, rate) in enumerate(self.points):
            x = x_for(i)
            if rate is not None:
                y = y_for(rate)
                painter.setPen(QPen(QColor("#ffffff"), 2))
                painter.setBrush(QColor("#208773"))
                painter.drawEllipse(QPointF(x, y), 4, 4)
            label = day.strftime("%a") if hasattr(day, "strftime") else str(day)[5:]
            painter.setPen(QColor("#82938f"))
            painter.drawText(int(x - 22), int(bottom + 6), 44, 18, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, label)


class DashboardPage(Page):
    navigation_requested = pyqtSignal(str)

    def __init__(self, user):
        super().__init__(
            "Good day, " + user["full_name"].split()[0],
            "A quick view of attendance across the school.",
        )
        self._metric_animations = {}
        self._add_hero_action("Take attendance", "Attendance")
        if user["role"] == "Administrator":
            self._add_hero_action("Open reports", "Reports")

        self.cards = QGridLayout()
        self.cards.setHorizontalSpacing(12)
        self.cards.setVerticalSpacing(10)
        self.page_layout.addLayout(self.cards)
        self.stats = []
        metrics = [
            ("Active students", "#147D75"),
            ("Teachers", "#2563EB"),
            ("Classes", "#7C3AED"),
            ("Present today", "#15803D"),
            ("Absent today", "#B91C1C"),
            ("Late today", "#B45309"),
        ]
        for index, (title, color) in enumerate(metrics):
            card = QFrame()
            card.setObjectName("statCard")
            card.setMinimumHeight(82)
            box = QVBoxLayout(card)
            box.setContentsMargins(14, 9, 14, 9)
            box.setSpacing(1)
            accent = QFrame()
            accent.setFixedHeight(3)
            accent.setStyleSheet(f"background:{color};border-radius:1px;")
            value = QLabel("--")
            value.setObjectName("statValue")
            value.setStyleSheet(f"color:{color};")
            caption = QLabel(title)
            caption.setObjectName("muted")
            box.addWidget(accent)
            box.addSpacing(3)
            box.addWidget(value)
            box.addWidget(caption)
            self.cards.addWidget(card, 0, index)
            self.cards.setColumnStretch(index, 1)
            self.stats.append(value)

        trend_card = QFrame()
        trend_card.setObjectName("statCard")
        trend_box = QVBoxLayout(trend_card)
        trend_box.setContentsMargins(16, 12, 16, 10)
        trend_box.setSpacing(4)
        trend_heading = QLabel("Attendance trend")
        trend_heading.setStyleSheet("font-size:12pt;font-weight:700;color:#17363a;")
        trend_hint = QLabel("Daily attendance rate · last 7 days · from saved registers")
        trend_hint.setObjectName("muted")
        self.trend_chart = AttendanceTrendChart()
        self.trend_chart.setVisible(False)
        trend_toolbar = QHBoxLayout()
        trend_toolbar.addWidget(trend_heading)
        trend_toolbar.addStretch()
        self.trend_toggle = QPushButton("Show chart")
        self.trend_toggle.setObjectName("filterToggle")
        self.trend_toggle.setCheckable(True)
        self.trend_toggle.toggled.connect(self.trend_chart.setVisible)
        self.trend_toggle.toggled.connect(
            lambda visible: self.trend_toggle.setText("Hide chart" if visible else "Show chart")
        )
        trend_toolbar.addWidget(self.trend_toggle)
        trend_box.addLayout(trend_toolbar)
        trend_box.addWidget(trend_hint)
        trend_box.addWidget(self.trend_chart, 1)
        self.page_layout.addWidget(trend_card)

        rate_label = QLabel(
            "Today's attendance rate (present + late; exempted excluded)"
        )
        rate_label.setObjectName("muted")
        self.page_layout.addWidget(rate_label)
        self.rate_bar = QProgressBar()
        self.rate_bar.setRange(0, 100)
        self.rate_bar.setValue(0)
        self.rate_bar.setFormat("No attendance submitted today")
        self.rate_bar.setStyleSheet(
            "QProgressBar{background:#E2E8F0;border:0;border-radius:6px;text-align:center;height:20px;}"
            "QProgressBar::chunk{background:#147D75;border-radius:6px;}"
        )
        self.page_layout.addWidget(self.rate_bar)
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
                self._animate_metric(widget, int(value))
            rate = metrics["attendance_rate"]
            if rate is None:
                self.rate_bar.setValue(0)
                self.rate_bar.setFormat("No attendance submitted today")
            else:
                self.rate_bar.setValue(round(float(rate)))
                self.rate_bar.setFormat(f"{rate}% present or late")

            trend_rows = db.fetch_all("""WITH days AS (
                    SELECT generate_series(CURRENT_DATE - 6, CURRENT_DATE, interval '1 day')::date attendance_date
                ), daily AS (
                    SELECT s.attendance_date,
                        round(100.0 * count(*) FILTER(WHERE r.attendance_status IN ('Present','Late')) /
                            NULLIF(count(*) FILTER(WHERE r.attendance_status <> 'Excused'), 0), 1) attendance_rate
                    FROM attendance_sessions s
                    JOIN attendance_records r USING(session_id)
                    WHERE s.attendance_date BETWEEN CURRENT_DATE - 6 AND CURRENT_DATE
                    GROUP BY s.attendance_date
                )
                SELECT days.attendance_date, daily.attendance_rate
                FROM days LEFT JOIN daily USING(attendance_date)
                ORDER BY days.attendance_date""")
            self.trend_chart.set_points(trend_rows)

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
            self.set_table_empty(
                self.recent,
                not rows,
                "No attendance sessions yet",
                "Saved registers will appear here alongside today's school overview.",
            )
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

    def _add_hero_action(self, label, page_name):
        button = QPushButton(label)
        button.setObjectName("heroButton")
        button.clicked.connect(
            lambda checked=False, target=page_name: self.navigation_requested.emit(target)
        )
        self.hero_actions.addWidget(button)

    def _animate_metric(self, label, target):
        previous = self._metric_animations.get(label)
        if not label.text().isdigit() or not self.isVisible():
            if previous is not None:
                previous.stop()
            label.setText(str(target))
            return
        start = int(label.text())
        if start == target:
            return
        if previous is not None:
            previous.stop()
        animation = QVariantAnimation(self)
        animation.setDuration(420)
        animation.setStartValue(start)
        animation.setEndValue(target)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.valueChanged.connect(
            lambda value, target_label=label: target_label.setText(str(round(value)))
        )
        animation.finished.connect(lambda target_label=label, final=target: target_label.setText(str(final)))
        self._metric_animations[label] = animation
        animation.start()

    def color_rate(self, row, rate):
        color = (
            "#F0E9E2"
            if rate is None
            else ("#DCFCE7" if rate >= 90 else ("#FEF3C7" if rate >= 75 else "#FEE2E2"))
        )
        self.recent.item(row, 7).setBackground(QColor(color))
