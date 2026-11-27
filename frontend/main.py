"""Launch ClassTrack, the PyQt6 school attendance desktop application."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QStackedWidget,
    QMessageBox,
    QDialog,
)

from database import db, Database
from frontend.services.auth import AuthDialog
from frontend.views.dashboard import DashboardPage
from frontend.views.attendance import AttendancePage
from frontend.views.students import StudentsPage
from frontend.views.classes import ClassesPage
from frontend.views.teachers import TeachersPage
from frontend.views.reports import ReportsPage


def stylesheet():
    return """
    QWidget{font-family:'Segoe UI';font-size:10pt;color:#1d2939;background:#f5f7fb}
    #sidebar{background:#102a43}
    QLabel#brand{background:transparent;font-size:20pt;font-weight:700;color:white;padding:4px 0 18px}
    QLabel#sideCaption{background:transparent;font-size:8pt;letter-spacing:1.5px;color:#9fb3c8;font-weight:700}
    #navButton{color:#d9e2ec;background:transparent;border:0;border-radius:8px;text-align:left;padding:11px 13px;font-weight:600}
    #navButton:hover,#navButton:checked{background:#1b4965;color:white}
    QLabel#account{background:transparent;color:#d9e2ec;padding:12px 4px;border-top:1px solid #29465f}
    #contentArea{background:#f5f7fb} #pageTitle{font-size:23pt;font-weight:700;color:#102a43}
    #muted{color:#66788a} #authTitle{font-size:19pt;font-weight:700;color:#102a43}
    QFrame#statCard{background:white;border:1px solid #e3eaf2;border-radius:12px} #statValue{font-size:24pt;font-weight:700;color:#147d75}
    QPushButton{background:white;border:1px solid #d0d9e2;border-radius:7px;padding:8px 13px;font-weight:600}
    QPushButton:hover{border-color:#147d75;color:#11655f} QPushButton#primaryButton{background:#147d75;color:white;border:0}
    QLineEdit,QComboBox,QDateEdit{background:white;border:1px solid #cbd5df;border-radius:6px;padding:8px;min-height:18px}
    QTableWidget{background:white;border:1px solid #e3eaf2;border-radius:8px;gridline-color:#edf1f5;alternate-background-color:#f8fafc}
    QHeaderView::section{background:#edf3f7;color:#52677a;padding:9px;border:0;font-weight:700}
    """


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.signed_out = False
        self.setWindowTitle("ClassTrack | School Attendance")
        self.resize(1180, 760)
        self.setMinimumSize(980, 640)
        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(225)
        nav = QVBoxLayout(side)
        nav.setContentsMargins(18, 24, 18, 18)
        brand = QLabel("ClassTrack")
        brand.setObjectName("brand")
        nav.addWidget(brand)
        cap = QLabel("SCHOOL ATTENDANCE")
        cap.setObjectName("sideCaption")
        nav.addWidget(cap)
        nav.addSpacing(20)
        self.stack = QStackedWidget()
        self.pages = []
        items = [
            ("Overview", DashboardPage(user)),
            ("Attendance", AttendancePage(user)),
        ]
        if user["role"] == "Administrator":
            items += [
                ("Students", StudentsPage(user)),
                ("Classes", ClassesPage(user)),
                ("Teachers", TeachersPage(user)),
                ("Reports", ReportsPage(user)),
            ]
        self.buttons = []
        for name, page in items:
            self.pages.append((name, page))
            self.stack.addWidget(page)
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, p=page: self.navigate(p))
            nav.addWidget(button)
            self.buttons.append(button)
            if name == "Overview":
                button.setChecked(True)
        nav.addStretch()
        account = QLabel(f"{user['full_name']}\n{user['role']}")
        account.setObjectName("account")
        nav.addWidget(account)
        logout = QPushButton("Sign out")
        logout.clicked.connect(self.sign_out)
        nav.addWidget(logout)
        content = QFrame()
        content.setObjectName("contentArea")
        box = QVBoxLayout(content)
        box.setContentsMargins(0, 0, 0, 0)
        box.addWidget(self.stack)
        outer.addWidget(side)
        outer.addWidget(content, 1)
        self.setCentralWidget(root)

    def navigate(self, page):
        self.stack.setCurrentWidget(page)
        for (name, item), button in zip(self.pages, self.buttons):
            button.setChecked(item is page)
        if hasattr(page, "refresh"):
            page.refresh()
        if hasattr(page, "refresh_classes"):
            page.refresh_classes()

    def sign_out(self):
        self.signed_out = True
        self.close()


def run():
    app = QApplication(sys.argv)
    app.setApplicationName("ClassTrack")
    app.setStyle("Fusion")
    app.setStyleSheet(stylesheet())
    try:
        db.initialize()
        first_run = not db.fetch_one(
            "SELECT EXISTS(SELECT 1 FROM administrators) AS found"
        )["found"]
    except Exception as exc:
        QMessageBox.critical(
            None,
            "ClassTrack setup",
            Database.display_error(exc)
            + "\n\nCreate the database, copy .env.example to .env, set credentials, and restart.",
        )
        return 1
    while True:
        login = AuthDialog(first_run)
        if login.exec() != QDialog.DialogCode.Accepted:
            return 0
        first_run = False
        window = MainWindow(login.user)
        window.show()
        app.exec()
        if not window.signed_out:
            return 0


if __name__ == "__main__":
    raise SystemExit(run())
