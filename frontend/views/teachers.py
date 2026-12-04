from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMessageBox, QPushButton, QVBoxLayout,
)

from database import db
from frontend.controllers.teacher_controller import TeacherController
from frontend.services.auth import password_hash, show_error
from .common import EntityDialog, Page


class TeachersPage(Page):
    def __init__(self, user):
        super().__init__("Teachers", "Create teacher accounts and assign them to classes.")
        self.controller = TeacherController(db)
        filters = QFrame()
        filters.setObjectName("collapsibleFilters")
        filter_box = QVBoxLayout(filters)
        filter_box.setContentsMargins(14, 12, 14, 12)
        filter_box.setSpacing(4)

        caption = QLabel("Search teachers")
        caption.setObjectName("filterLabel")
        self.search = QLineEdit()
        self.search.setPlaceholderText("Name or email")
        self.search.setClearButtonEnabled(True)
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(180)
        self.search_timer.timeout.connect(self.refresh)
        self.search.textChanged.connect(lambda *_: self.search_timer.start())
        filter_box.addWidget(caption)
        filter_box.addWidget(self.search)

        add = QPushButton("+  Add teacher")
        add.setObjectName("primaryButton")
        add.clicked.connect(self.add)
        edit = QPushButton("Edit selected")
        edit.clicked.connect(self.edit)
        deactivate = QPushButton("Deactivate")
        deactivate.setObjectName("dangerButton")
        deactivate.clicked.connect(self.deactivate)
        toolbar = QFrame()
        toolbar.setObjectName("filterPanel")
        bar = QHBoxLayout(toolbar)
        bar.setContentsMargins(12, 8, 12, 8)
        bar.setSpacing(8)
        bar.addWidget(self.filter_toggle(filters))
        self.filter_summary = self.make_filter_summary_label("All active teachers")
        bar.addWidget(self.filter_summary, 1)
        bar.addWidget(add)
        bar.addWidget(edit)
        bar.addWidget(deactivate)
        self.page_layout.addWidget(toolbar)
        self.page_layout.addWidget(filters)

        self.result_count = QLabel("Loading teachers…")
        self.result_count.setObjectName("muted")
        self.page_layout.addWidget(self.result_count)
        self.grid = self.table(["Teacher", "Phone", "Assigned classes"])
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grid.doubleClicked.connect(self.edit)
        self.refresh()

    def refresh(self, *_):
        try:
            teachers = self.controller.list_active(self.search.text())
            self.grid.setRowCount(len(teachers))
            self.set_table_empty(
                self.grid,
                not teachers,
                "No teachers match your search" if self.search.text() else "No active teachers yet",
                "Try another name or email." if self.search.text() else "Add a teacher to create their sign-in and class assignments.",
            )
            for row, teacher in enumerate(teachers):
                self.put(self.grid, row, 0, teacher.display_identity())
                self.put(self.grid, row, 1, teacher.phone)
                self.put(self.grid, row, 2, " / ".join(teacher.class_names) or "Unassigned")
                self.grid.item(row, 0).setData(256, teacher.teacher_id)
            self.filter_summary.setText(
                f"Search: {self.search.text()}" if self.search.text() else "All active teachers"
            )
            self.filter_summary.setToolTip(self.filter_summary.text())
            self.result_count.setText(f"{len(teachers)} active teacher{'s' if len(teachers) != 1 else ''}")
        except Exception as exc:
            show_error(self, exc)

    def selected(self):
        row = self.grid.currentRow()
        return self.grid.item(row, 0).data(256) if row >= 0 else None

    def form(self, record=None):
        fields = [
            ("full_name", "Full name", "text", None),
            ("email", "Email", "text", None),
            ("phone", "Phone", "text", None),
            ("password", "Temporary password", "password", None),
        ]
        dialog = EntityDialog("Edit teacher" if record else "Register teacher", fields, record or {}, self)
        dialog.inputs["password"].setPlaceholderText(
            "Leave blank to keep the current password" if record else "At least 8 characters"
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        values = dialog.data()
        if not values["full_name"] or not values["email"] or (not record and len(values["password"]) < 8):
            QMessageBox.warning(
                self,
                "Check details",
                "Name and email are required. New accounts need a password of at least 8 characters.",
            )
            return
        try:
            if record:
                if values["password"]:
                    db.execute(
                        "UPDATE teachers SET full_name=%s,email=%s,phone=%s,password_hash=%s WHERE teacher_id=%s",
                        (values["full_name"], values["email"], values["phone"] or None,
                         password_hash(values["password"]), record["teacher_id"]),
                    )
                else:
                    db.execute(
                        "UPDATE teachers SET full_name=%s,email=%s,phone=%s WHERE teacher_id=%s",
                        (values["full_name"], values["email"], values["phone"] or None, record["teacher_id"]),
                    )
            else:
                db.execute(
                    "INSERT INTO teachers(full_name,email,phone,password_hash) VALUES(%s,%s,%s,%s)",
                    (values["full_name"], values["email"], values["phone"] or None,
                     password_hash(values["password"])),
                )
            self.refresh()
        except Exception as exc:
            show_error(self, exc)

    def add(self):
        self.form()

    def edit(self, *_):
        teacher_id = self.selected()
        if not teacher_id:
            QMessageBox.information(self, "Select a teacher", "Choose a teacher row first.")
            return
        try:
            record = db.fetch_one(
                "SELECT teacher_id,full_name,email,phone FROM teachers WHERE teacher_id=%s",
                (teacher_id,),
            )
            self.form(record)
        except Exception as exc:
            show_error(self, exc)

    def deactivate(self):
        teacher_id = self.selected()
        if not teacher_id:
            QMessageBox.information(self, "Select a teacher", "Choose a teacher row first.")
            return
        answer = QMessageBox.question(
            self,
            "Deactivate teacher",
            "This teacher will no longer be able to sign in. Class assignments and attendance history are retained.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                db.execute("UPDATE teachers SET is_active=FALSE WHERE teacher_id=%s", (teacher_id,))
                self.refresh()
            except Exception as exc:
                show_error(self, exc)
