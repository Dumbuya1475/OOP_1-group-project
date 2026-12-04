"""Launch ClassTrack, the PyQt6 school attendance desktop application."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt6.QtCore import Qt, QSize, QDate, QEasingCurve, QPropertyAnimation
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QDialog, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from database import Database, db
from frontend.services.auth import AuthDialog, BrandMark
from frontend.views.attendance import AttendancePage
from frontend.views.classes import ClassesPage
from frontend.views.dashboard import DashboardPage
from frontend.views.reports import ReportsPage
from frontend.views.students import StudentsPage
from frontend.views.teachers import TeachersPage


def stylesheet():
    return """
    QWidget { font-family: 'Segoe UI'; font-size: 10pt; color: #172b3a; background: #f4f7f6; }
    QMainWindow { background: #f4f7f6; }
    #sidebar { background: #102f35; border-right: 1px solid #24464a; }
    QLabel#brand { background: transparent; color: #f4fbf8; font-size: 21pt; font-weight: 800; padding: 4px 0 2px; }
    QLabel#brandMark { color: #a6e4c1; background: #1d4947; border-radius: 10px; font-size: 15pt; font-weight: 800; padding: 7px; }
    QLabel#sideCaption { background: transparent; color: #87aaa7; font-size: 8pt; font-weight: 700; letter-spacing: 1.5px; }
    #navButton { color: #c3d6d3; background: transparent; border: 0; border-radius: 9px; text-align: left; padding: 11px 12px; font-weight: 600; spacing: 12px; }
    #navButton:hover { background: #1a4144; color: #fff; }
    #navButton:checked { background: #235552; color: #fff; border-left: 3px solid #9ee0b5; padding-left: 9px; }
    QLabel#account { background: transparent; color: #d8e6e2; padding: 14px 2px 8px; border-top: 1px solid #315256; margin-top: 14px; }
    QLabel#accountRole { background: transparent; color: #91b1ad; font-size: 9pt; }
    #contentArea { background: #f4f7f6; }
    QFrame#appHeader { background: #ffffff; border-bottom: 1px solid #e1e9e6; }
    QLabel#workspaceName { background: transparent; color: #17363a; font-size: 13pt; font-weight: 750; }
    QLabel#workspaceHint { background: transparent; color: #71838a; font-size: 9pt; }
    QLabel#workspaceDate { background: transparent; color: #536a68; font-size: 9pt; font-weight: 600; padding-right: 14px; }
    QLabel#profileAvatar { background: #e2f1e9; color: #167b68; border-radius: 18px; font-size: 10pt; font-weight: 750; }
    QLabel#profileName { background: transparent; color: #17363a; font-size: 9pt; font-weight: 700; }
    QLabel#profileRole { background: transparent; color: #71838a; font-size: 8pt; }
    QWidget#pageHero { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #103936, stop:0.62 #176c5d, stop:1 #218c72); border-radius: 16px; }
    QLabel#pageEyebrow { background: transparent; color: #a7e4c3; font-size: 8pt; font-weight: 750; letter-spacing: 1.5px; }
    #pageTitle { background: transparent; font-size: 24pt; font-weight: 750; color: #ffffff; }
    QLabel#pageSubtitle { background: transparent; color: #d3ebe1; font-size: 10pt; }
    #muted { color: #71838a; }
    #sectionTitle, #chartTitle { color: #17363a; font-size: 11pt; font-weight: 700; background: transparent; }
    #filterLabel, #dialogFieldLabel { color: #536a68; font-size: 9pt; font-weight: 650; background: transparent; }
    #authTitle { font-size: 19pt; font-weight: 700; color: #17363a; }
    QFrame#filterPanel, QFrame#collapsibleFilters { background: #ffffff; border: 1px solid #e1e9e6; border-radius: 12px; }
    QDialog#entityDialog { background: #f8faf9; }
    QLabel#dialogTitle { color: #17363a; font-size: 17pt; font-weight: 750; background: transparent; }
    QFrame#statCard { background: #ffffff; border: 1px solid #e2eae7; border-radius: 13px; }
    QTabWidget#reportTabs::pane { background: #f4f7f6; border: 0; top: -1px; }
    QTabWidget#reportTabs QTabBar::tab { background: #e9f0ed; color: #536a68; border: 1px solid #dce6e2; padding: 9px 16px; margin-right: 4px; border-top-left-radius: 8px; border-top-right-radius: 8px; }
    QTabWidget#reportTabs QTabBar::tab:selected { background: #ffffff; color: #167b68; border-bottom-color: #ffffff; font-weight: 700; }
    QTabWidget#reportTabs QTabBar::tab:hover:!selected { background: #f3f7f5; }
    #statValue { font-size: 25pt; font-weight: 800; color: #167b68; }
    QPushButton { background: #ffffff; border: 1px solid #d5e0dc; border-radius: 8px; padding: 9px 14px; min-height: 18px; font-weight: 600; }
    QPushButton:hover { border-color: #248879; color: #116455; }
    QPushButton:pressed { background: #eaf4ef; }
    QPushButton:disabled { background: #edf1ef; color: #9aa9a5; border-color: #e0e7e4; }
    QPushButton:focus { border: 2px solid #55a996; }
    QPushButton#primaryButton { background: #167b68; color: #ffffff; border: 1px solid #167b68; }
    QPushButton#primaryButton:hover { background: #116455; }
    QPushButton#primaryButton:focus { border: 2px solid #8bcdbb; }
    QPushButton#heroButton { background: rgba(255,255,255,36); color: #ffffff; border: 1px solid rgba(255,255,255,90); border-radius: 9px; padding: 10px 14px; font-weight: 700; }
    QPushButton#heroButton:hover { background: rgba(255,255,255,66); border-color: #ffffff; }
    QPushButton#heroButton:focus { border: 2px solid #a7e4c3; }
    QPushButton#filterToggle:checked { background: #e2f1e9; color: #116455; border-color: #9dcfba; }
    QLabel#filterSummary { background: transparent; color: #71838a; font-size: 9pt; }
    QPushButton#dangerButton { color: #a34444; border-color: #e6caca; }
    QPushButton#dangerButton:hover { color: #8e3030; background: #fff5f4; border-color: #dcaeaa; }
    QLineEdit, QComboBox, QDateEdit { background: #ffffff; border: 1px solid #d4dfdb; border-radius: 7px; padding: 8px; min-height: 18px; selection-background-color: #167b68; }
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus { border: 1px solid #208773; }
    QTableWidget:focus { border: 2px solid #55a996; }
    QStackedWidget#tableStates { background: transparent; }
    QWidget#emptyState { background: #ffffff; border: 1px dashed #cbd9d3; border-radius: 12px; }
    QLabel#emptyStateTitle { background: transparent; color: #294b47; font-size: 13pt; font-weight: 700; }
    QLabel#emptyStateHint { background: transparent; color: #71838a; font-size: 9pt; }
    QComboBox QAbstractItemView { background: #ffffff; border: 1px solid #dce6e2; selection-background-color: #dcefe8; selection-color: #17363a; outline: 0; padding: 4px; }
    QCalendarWidget QWidget#qt_calendar_navigationbar { background: #edf3f0; }
    QCalendarWidget QAbstractItemView:enabled { selection-background-color: #167b68; selection-color: #ffffff; }
    QTableWidget { background: #ffffff; border: 1px solid #e1e9e6; border-radius: 10px; gridline-color: #edf1ef; alternate-background-color: #f8faf9; selection-background-color: #dcefe8; selection-color: #17363a; }
    QTableWidget::item { padding: 4px 8px; }
    QTableWidget::item:hover { background: #eef6f2; }
    QHeaderView::section { background: #edf3f0; color: #536a68; padding: 10px 8px; border: 0; border-bottom: 1px solid #dce6e2; font-weight: 700; }
    QProgressBar { background: #e3ece8; border: 0; border-radius: 6px; text-align: center; height: 18px; color: #244640; }
    QProgressBar::chunk { background: #38a17e; border-radius: 6px; }
    QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
    QScrollBar::handle:vertical { background: #ccd9d4; border-radius: 5px; min-height: 24px; }
    QToolTip { background: #102f35; color: #f4fbf8; border: 0; border-radius: 4px; padding: 5px 8px; }
    QMessageBox { background: #f8faf9; }
    """


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.signed_out = False
        self._page_animation = None
        self.setWindowTitle("ClassTrack | School Attendance")
        self.resize(1280, 820)
        self.setMinimumSize(1040, 680)

        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(238)
        nav = QVBoxLayout(side)
        nav.setContentsMargins(18, 24, 18, 18)
        nav.setSpacing(7)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        mark = BrandMark()
        brand = QLabel("ClassTrack")
        brand.setObjectName("brand")
        brand_row.addWidget(mark, 0, Qt.AlignmentFlag.AlignVCenter)
        brand_row.addWidget(brand, 0, Qt.AlignmentFlag.AlignVCenter)
        brand_row.addStretch()
        nav.addLayout(brand_row)
        nav.addSpacing(22)
        cap = QLabel("SCHOOL WORKSPACE")
        cap.setObjectName("sideCaption")
        nav.addWidget(cap)
        nav.addSpacing(8)

        self.stack = QStackedWidget()
        self.pages = []
        items = [("Overview", "overview.svg", DashboardPage(user)), ("Attendance", "attendance.svg", AttendancePage(user))]
        if user["role"] == "Administrator":
            items += [
                ("Students", "students.svg", StudentsPage(user)),
                ("Classes", "classes.svg", ClassesPage(user)),
                ("Teachers", "teachers.svg", TeachersPage(user)),
                ("Reports", "reports.svg", ReportsPage(user)),
            ]
        self.buttons = []
        for index, (name, icon_file, page) in enumerate(items):
            self.pages.append((name, page))
            self.stack.addWidget(page)
            if isinstance(page, DashboardPage):
                page.navigation_requested.connect(self.navigate_to)
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setIcon(QIcon(str(PROJECT_ROOT / "assets" / "icons" / icon_file)))
            button.setIconSize(QSize(19, 19))
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, p=page: self.navigate(p))
            nav.addWidget(button)
            self.buttons.append(button)
            if index == 0:
                button.setChecked(True)
        nav.addStretch()

        account = QLabel(user["full_name"])
        account.setObjectName("account")
        role = QLabel(user["role"])
        role.setObjectName("accountRole")
        nav.addWidget(account)
        nav.addWidget(role)
        logout = QPushButton("Sign out")
        logout.clicked.connect(self.sign_out)
        nav.addWidget(logout)

        content = QFrame()
        content.setObjectName("contentArea")
        box = QVBoxLayout(content)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)

        header = QFrame()
        header.setObjectName("appHeader")
        header.setFixedHeight(76)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(30, 10, 30, 10)
        header_layout.setSpacing(12)

        workspace = QVBoxLayout()
        workspace.setSpacing(1)
        workspace_name = QLabel("School workspace")
        workspace_name.setObjectName("workspaceName")
        workspace_hint = QLabel("Attendance, people & reporting")
        workspace_hint.setObjectName("workspaceHint")
        workspace.addWidget(workspace_name)
        workspace.addWidget(workspace_hint)
        header_layout.addLayout(workspace)
        header_layout.addStretch()

        date = QLabel(QDate.currentDate().toString("dddd, d MMMM yyyy"))
        date.setObjectName("workspaceDate")
        header_layout.addWidget(date, 0, Qt.AlignmentFlag.AlignVCenter)

        initials = "".join(part[0] for part in user["full_name"].split()[:2]).upper()
        avatar = QLabel(initials)
        avatar.setObjectName("profileAvatar")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(36, 36)
        header_layout.addWidget(avatar, 0, Qt.AlignmentFlag.AlignVCenter)

        profile = QVBoxLayout()
        profile.setSpacing(1)
        profile_name = QLabel(user["full_name"])
        profile_name.setObjectName("profileName")
        profile_role = QLabel(user["role"])
        profile_role.setObjectName("profileRole")
        profile.addWidget(profile_name)
        profile.addWidget(profile_role)
        header_layout.addLayout(profile)

        box.addWidget(header)
        box.addWidget(self.stack, 1)
        outer.addWidget(side)
        outer.addWidget(content, 1)
        self.setCentralWidget(root)

    def navigate(self, page):
        self.stack.setCurrentWidget(page)
        for button, (_, candidate) in zip(self.buttons, self.pages):
            button.setChecked(candidate is page)
        if hasattr(page, "refresh"):
            page.refresh()
        if hasattr(page, "refresh_classes"):
            page.refresh_classes()
        if self._page_animation is not None:
            self._page_animation.stop()
        effect = QGraphicsOpacityEffect(page)
        effect.setOpacity(0)
        page.setGraphicsEffect(effect)
        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(180)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._page_animation = animation
        animation.start()

    def navigate_to(self, name):
        for page_name, page in self.pages:
            if page_name == name:
                self.navigate(page)
                return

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
        first_run = not db.fetch_one("SELECT administrator_id FROM administrators LIMIT 1")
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
