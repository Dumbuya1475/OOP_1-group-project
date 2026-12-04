"""Small report visuals rendered directly from the active report result set."""

from math import ceil

from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QFont
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar, QVBoxLayout, QWidget


STATUS_COLORS = {
    "Present": "#2a9978",
    "Absent": "#db6d6d",
    "Late": "#dca441",
    "Exempted": "#8291c6",
}


class ReportTrendChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.points = []
        self.setMinimumHeight(150)

    def set_points(self, points):
        self.points = points
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        left, right = 42.0, float(self.width() - 12)
        top, bottom = 12.0, float(self.height() - 28)
        if right <= left or bottom <= top:
            return
        painter.setFont(QFont("Segoe UI", 8))
        for value in (100, 50, 0):
            y = bottom - (bottom - top) * value / 100
            painter.setPen(QPen(QColor("#e8efec"), 1))
            painter.drawLine(QPointF(left, y), QPointF(right, y))
            painter.setPen(QColor("#82938f"))
            painter.drawText(0, int(y - 8), 34, 16,
                            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                            f"{value}%")
        values = [(i, float(rate)) for i, (_, rate) in enumerate(self.points) if rate is not None]
        if not values:
            painter.setPen(QColor("#82938f"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No report data to chart")
            return
        x_for = lambda i: left + (right - left) * i / max(1, len(self.points) - 1)
        y_for = lambda rate: bottom - (bottom - top) * max(0, min(100, rate)) / 100
        area = QPainterPath()
        area.moveTo(QPointF(x_for(values[0][0]), bottom))
        area.lineTo(QPointF(x_for(values[0][0]), y_for(values[0][1])))
        for i, rate in values[1:]:
            area.lineTo(QPointF(x_for(i), y_for(rate)))
        area.lineTo(QPointF(x_for(values[-1][0]), bottom))
        area.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(32, 135, 115, 24))
        painter.drawPath(area)
        line = QPainterPath(QPointF(x_for(values[0][0]), y_for(values[0][1])))
        for i, rate in values[1:]:
            line.lineTo(QPointF(x_for(i), y_for(rate)))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#208773"), 2.5, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPath(line)
        painter.setFont(QFont("Segoe UI", 8))
        label_step = max(1, ceil(len(self.points) / max(2, int((right - left) / 68))))
        for i, (day, rate) in enumerate(self.points):
            x = x_for(i)
            if rate is not None:
                painter.setPen(QPen(QColor("#ffffff"), 2))
                painter.setBrush(QColor("#208773"))
                painter.drawEllipse(QPointF(x, y_for(float(rate))), 3.5, 3.5)
            if i % label_step == 0 or i == len(self.points) - 1:
                label = day.strftime("%d %b") if hasattr(day, "strftime") else str(day)
                painter.setPen(QColor("#82938f"))
                painter.drawText(int(x - 25), int(bottom + 5), 50, 18,
                                Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, label)


class ReportVisuals(QWidget):
    """Status distribution and daily rate cards for a generated report."""
    def __init__(self, parent=None):
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)

        trend_card = QFrame()
        trend_card.setObjectName("statCard")
        trend_box = QVBoxLayout(trend_card)
        trend_box.setContentsMargins(14, 10, 14, 10)
        title = QLabel("Attendance over time")
        title.setObjectName("chartTitle")
        hint = QLabel("Rate by day · excludes exempted marks")
        hint.setObjectName("muted")
        self.trend = ReportTrendChart()
        trend_box.addWidget(title)
        trend_box.addWidget(hint)
        trend_box.addWidget(self.trend, 1)
        row.addWidget(trend_card, 3)

        status_card = QFrame()
        status_card.setObjectName("statCard")
        status_box = QVBoxLayout(status_card)
        status_box.setContentsMargins(16, 10, 16, 12)
        status_box.setSpacing(9)
        status_title = QLabel("Status breakdown")
        status_title.setObjectName("chartTitle")
        status_box.addWidget(status_title)
        self.status_rows = {}
        for status in ("Present", "Absent", "Late", "Exempted"):
            line = QHBoxLayout()
            label = QLabel(status)
            label.setMinimumWidth(70)
            bar = QProgressBar()
            bar.setRange(0, 1)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(12)
            bar.setStyleSheet(
                f"QProgressBar{{background:#edf2ef;border:0;border-radius:6px;}}"
                f"QProgressBar::chunk{{background:{STATUS_COLORS[status]};border-radius:6px;}}"
            )
            count = QLabel("0")
            count.setMinimumWidth(28)
            count.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            line.addWidget(label)
            line.addWidget(bar, 1)
            line.addWidget(count)
            status_box.addLayout(line)
            self.status_rows[status] = (bar, count)
        status_box.addStretch()
        row.addWidget(status_card, 2)

    def set_data(self, counts, trend):
        total = max(counts.values(), default=0)
        for status, (bar, label) in self.status_rows.items():
            value = int(counts.get(status, 0))
            bar.setRange(0, max(1, total))
            bar.setValue(value)
            label.setText(str(value))
        self.trend.set_points(trend)
