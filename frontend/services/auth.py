"""Password helpers and sign-in dialogs for ClassTrack."""
import hashlib
import hmac
import secrets

from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame, QWidget,
)
from database import db, Database


def password_hash(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310_000)
    return f"pbkdf2_sha256$310000${salt}${digest.hex()}"


def password_matches(password, stored):
    try:
        _, rounds, salt, expected = stored.split("$")
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(rounds)).hex()
        return hmac.compare_digest(digest, expected)
    except (ValueError, TypeError):
        return False


def show_error(parent, exc):
    QMessageBox.critical(parent, "ClassTrack", Database.display_error(exc))


class AuthDialog(QDialog):
    def __init__(self, first_run=False):
        super().__init__()
        self.first_run, self.user = first_run, None
        self.setWindowTitle("Set up ClassTrack" if first_run else "Sign in to ClassTrack")
        self.setMinimumSize(760, 500)
        self.resize(860, 540)
        self.setStyleSheet("""
            QDialog { background: #f8faf9; }
            QFrame#authBrandPanel { background: #102f35; border-radius: 14px; }
            QLabel#authBrand { color: #f4fbf8; font-size: 19pt; font-weight: 800; background: transparent; }
            QLabel#authEyebrow { color: #a4d9bd; font-size: 8pt; font-weight: 700; letter-spacing: 1.4px; background: transparent; }
            QLabel#authHeadline { color: #f4fbf8; font-size: 22pt; font-weight: 700; background: transparent; }
            QLabel#authCopy { color: #c3d6d3; font-size: 10pt; background: transparent; }
            QLabel#authTitle { color: #17363a; font-size: 20pt; font-weight: 750; background: transparent; }
            QLabel#authHint { color: #71838a; background: transparent; }
            QLabel#authFieldLabel { color: #344e50; font-weight: 600; background: transparent; }
            QLineEdit { background: white; border: 1px solid #d4dfdb; border-radius: 8px; padding: 11px 12px; min-height: 20px; }
            QLineEdit:focus { border: 2px solid #208773; }
            QPushButton#primaryButton { background: #167b68; color: white; border: 0; border-radius: 8px; padding: 11px; font-weight: 700; }
            QPushButton#primaryButton:hover { background: #116455; }
            QPushButton#primaryButton:focus { border: 2px solid #8bcdbb; }
        """)

        shell = QHBoxLayout(self)
        shell.setContentsMargins(12, 12, 12, 12)
        shell.setSpacing(0)

        brand_panel = QFrame()
        brand_panel.setObjectName("authBrandPanel")
        brand_panel.setMinimumWidth(330)
        brand_layout = QVBoxLayout(brand_panel)
        brand_layout.setContentsMargins(30, 28, 30, 26)
        brand_layout.setSpacing(12)
        brand_row = QHBoxLayout()
        brand_row.setSpacing(12)
        brand_mark = BrandMark()
        brand_name = QLabel("ClassTrack")
        brand_name.setObjectName("authBrand")
        brand_row.addWidget(brand_mark)
        brand_row.addWidget(brand_name)
        brand_row.addStretch()
        brand_layout.addLayout(brand_row)
        brand_layout.addSpacing(18)
        eyebrow = QLabel("SCHOOL ATTENDANCE")
        eyebrow.setObjectName("authEyebrow")
        brand_layout.addWidget(eyebrow)
        headline = QLabel("Every school day,\nclearly in view.")
        headline.setObjectName("authHeadline")
        headline.setWordWrap(True)
        brand_layout.addWidget(headline)
        copy = QLabel("A calmer way to manage registers,\nclasses and attendance reports.")
        copy.setObjectName("authCopy")
        copy.setWordWrap(True)
        brand_layout.addWidget(copy)
        brand_layout.addStretch()
        graph = AttendanceIllustration()
        brand_layout.addWidget(graph)
        graph_caption = QLabel("A better view of every school day")
        graph_caption.setObjectName("authCopy")
        brand_layout.addWidget(graph_caption)
        shell.addWidget(brand_panel, 5)

        form_panel = QWidget()
        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(38, 36, 38, 32)
        form_layout.setSpacing(12)
        form_layout.addStretch()
        title = QLabel("Create your account" if first_run else "Welcome back")
        title.setObjectName("authTitle")
        form_layout.addWidget(title)
        hint = QLabel("Set up your administrator profile to get started." if first_run else "Sign in to continue to your workspace.")
        hint.setObjectName("authHint")
        form_layout.addWidget(hint)
        form = QFormLayout()
        form.setVerticalSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        self.name = QLineEdit(); self.name.setPlaceholderText("Enter your full name")
        self.email = QLineEdit(); self.email.setPlaceholderText("name@school.com")
        self.password = QLineEdit(); self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("Enter your password")
        for label, field in (("Full name", self.name), ("Email address", self.email), ("Password", self.password)):
            label_widget = QLabel(label)
            label_widget.setObjectName("authFieldLabel")
            form.addRow(label_widget, field)
        if not first_run:
            self.name.hide()
            form.labelForField(self.name).hide()
        form_layout.addLayout(form)
        button = QPushButton("Create account" if first_run else "Sign in")
        button.setObjectName("primaryButton"); button.clicked.connect(self.submit); form_layout.addWidget(button)
        form_layout.addStretch()
        shell.addWidget(form_panel, 6)
        self.password.returnPressed.connect(self.submit)
        (self.name if first_run else self.email).setFocus()

    def submit(self):
        name = self.name.text().strip()
        email = self.email.text().strip().lower()
        password = self.password.text()
        if not email or not password or (self.first_run and not name):
            QMessageBox.warning(self, "Missing details", "Complete all required fields.")
            return
        if self.first_run and len(password) < 8:
            QMessageBox.warning(self, "Password too short", "Use at least 8 characters.")
            return
        try:
            if self.first_run:
                self.user = db.execute(
                    "INSERT INTO administrators(full_name,email,password_hash) "
                    "VALUES (%s,%s,%s) RETURNING administrator_id AS user_id,"
                    "full_name,email,'Administrator' AS role",
                    (name, email, password_hash(password)),
                    returning=True,
                )
            else:
                row = db.fetch_one(
                    "SELECT administrator_id AS user_id,full_name,email,password_hash,"
                    "'Administrator' AS role FROM administrators "
                    "WHERE lower(email)=lower(%s) AND is_active",
                    (email,),
                )
                if not row:
                    row = db.fetch_one(
                        "SELECT teacher_id AS user_id,full_name,email,password_hash,"
                        "'Teacher' AS role FROM teachers "
                        "WHERE lower(email)=lower(%s) AND is_active",
                        (email,),
                    )
                if not row or not password_matches(password, row["password_hash"]):
                    QMessageBox.warning(self, "Sign-in failed", "Email or password is incorrect.")
                    return
                row.pop("password_hash", None)
                self.user = row
            self.accept()
        except Exception as exc:
            show_error(self, exc)


class BrandMark(QWidget):
    """Small vector logo: an open register with a checked attendance mark."""
    def __init__(self):
        super().__init__()
        self.setFixedSize(48, 48)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#1d4947"))
        painter.drawRoundedRect(0, 0, 48, 48, 12, 12)
        painter.setPen(QPen(QColor("#d9f1df"), 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        book = QPainterPath()
        book.moveTo(12, 14); book.lineTo(22, 14); book.quadTo(24, 14, 24, 17)
        book.lineTo(24, 35); book.quadTo(21, 32, 12, 33); book.closeSubpath()
        book.moveTo(24, 17); book.quadTo(24, 14, 27, 14); book.lineTo(36, 14); book.lineTo(36, 33)
        book.quadTo(28, 32, 24, 35)
        painter.drawPath(book)
        painter.setPen(QPen(QColor("#9ee0b5"), 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawLine(QPointF(27, 24), QPointF(30, 27))
        painter.drawLine(QPointF(30, 27), QPointF(35, 21))


class AttendanceIllustration(QWidget):
    """Decorative, data-free attendance graph for the sign-in brand panel."""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(125)
        self.setMaximumHeight(150)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect().adjusted(0, 0, -1, -1)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#173d40"))
        painter.drawRoundedRect(rect, 12, 12)
        left, right = 18, rect.width() - 18
        top, bottom = 20, rect.height() - 18
        painter.setPen(QPen(QColor("#31585a"), 1))
        for step in range(1, 4):
            y = top + (bottom - top) * step / 4
            painter.drawLine(QPointF(left, y), QPointF(right, y))
        points = [QPointF(left, bottom - 15), QPointF(left + (right-left)*.18, bottom-31),
                  QPointF(left + (right-left)*.36, bottom-27), QPointF(left + (right-left)*.54, bottom-54),
                  QPointF(left + (right-left)*.72, bottom-48), QPointF(right, top+12)]
        line = QPainterPath(points[0])
        for point in points[1:]:
            line.lineTo(point)
        area = QPainterPath(line)
        area.lineTo(QPointF(right, bottom))
        area.lineTo(QPointF(left, bottom))
        area.closeSubpath()
        painter.setBrush(QColor(89, 190, 145, 35))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(area)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#9ee0b5"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawPath(line)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#d8f4df"))
        for point in points:
            painter.drawEllipse(point, 3, 3)

