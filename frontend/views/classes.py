from PyQt6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QMessageBox,
    QPushButton,
)

from database import db
from frontend.services.auth import show_error
from .common import EntityDialog, Page


class ClassesPage(Page):
    def __init__(self, user):
        super().__init__("Classes", "Set up class groups and assign their teachers.")
        filters = QFrame()
        filters.setObjectName("filterPanel")
        bar = QHBoxLayout(filters)
        bar.setContentsMargins(14, 12, 14, 12)
        bar.setSpacing(8)
        hint = QLabel("Manage class groups and their teacher assignments.")
        hint.setObjectName("muted")
        bar.addWidget(hint, 1)
        add = QPushButton("+  Add class")
        add.setObjectName("primaryButton")
        add.clicked.connect(self.add)
        bar.addWidget(add)
        assign = QPushButton("Assign teacher")
        assign.clicked.connect(self.assign)
        bar.addWidget(assign)
        self.page_layout.addWidget(filters)

        self.result_count = QLabel("Loading classes…")
        self.result_count.setObjectName("muted")
        self.page_layout.addWidget(self.result_count)
        self.grid = self.table(["Class", "Academic year", "Teachers", "Students", "Status"])
        self.grid.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.grid.doubleClicked.connect(self.assign)
        self.refresh()

    def refresh(self):
        try:
            rows = db.fetch_all("""SELECT c.*,COALESCE(string_agg(t.full_name,' / ' ORDER BY t.full_name),'Unassigned') teachers,
                (SELECT count(*) FROM students s WHERE s.class_id=c.class_id AND s.is_active) student_count
                FROM school_classes c LEFT JOIN class_teachers ct USING(class_id) LEFT JOIN teachers t USING(teacher_id)
                GROUP BY c.class_id ORDER BY c.academic_year DESC,c.class_name""")
            self.grid.setRowCount(len(rows))
            self.set_table_empty(
                self.grid,
                not rows,
                "No classes set up yet",
                "Add a class group, then assign its teacher and register students.",
            )
            for index, row in enumerate(rows):
                values = (row["class_name"], row["academic_year"], row["teachers"],
                          row["student_count"], "Active" if row["is_active"] else "Inactive")
                for column, value in enumerate(values):
                    self.put(self.grid, index, column, value)
                self.grid.item(index, 0).setData(256, row["class_id"])
            self.result_count.setText(f"{len(rows)} class groups")
        except Exception as exc:
            show_error(self, exc)

    def assign(self, *_):
        row = self.grid.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select a class", "Choose a class row first.")
            return
        class_id = self.grid.item(row, 0).data(256)
        try:
            teachers = db.fetch_all("SELECT teacher_id,full_name FROM teachers WHERE is_active ORDER BY full_name")
            if not teachers:
                QMessageBox.information(self, "No teachers", "Register a teacher first.")
                return
            options = [("Unassigned", None)] + [(teacher["full_name"], teacher["teacher_id"]) for teacher in teachers]
            current = db.fetch_one(
                "SELECT teacher_id FROM class_teachers WHERE class_id=%s ORDER BY teacher_id LIMIT 1",
                (class_id,),
            )
            dialog = EntityDialog(
                "Assign class teacher",
                [("teacher_id", "Teacher", "combo", options)],
                {"teacher_id": current["teacher_id"] if current else None},
                self,
            )
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            teacher_id = dialog.data()["teacher_id"]
            with db.connection() as connection, connection.cursor() as cursor:
                cursor.execute("DELETE FROM class_teachers WHERE class_id=%s", (class_id,))
                if teacher_id:
                    cursor.execute(
                        "INSERT INTO class_teachers(class_id,teacher_id) VALUES(%s,%s)",
                        (class_id, teacher_id),
                    )
            self.refresh()
        except Exception as exc:
            show_error(self, exc)

    def add(self):
        try:
            teachers = db.fetch_all("SELECT teacher_id,full_name FROM teachers WHERE is_active ORDER BY full_name")
            options = [("Unassigned", None)] + [(teacher["full_name"], teacher["teacher_id"]) for teacher in teachers]
            fields = [
                ("class_name", "Class name", "text", None),
                ("academic_year", "Academic year", "text", None),
                ("teacher_id", "Teacher (optional)", "combo", options),
            ]
            dialog = EntityDialog("Add class", fields, parent=self)
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            values = dialog.data()
            if not values["class_name"] or not values["academic_year"]:
                QMessageBox.warning(self, "Required", "Enter a class name and academic year.")
                return
            row = db.execute(
                "INSERT INTO school_classes(class_name,academic_year) VALUES(%s,%s) RETURNING class_id",
                (values["class_name"], values["academic_year"]),
                returning=True,
            )
            if values["teacher_id"]:
                db.execute(
                    "INSERT INTO class_teachers(class_id,teacher_id) VALUES(%s,%s)",
                    (row["class_id"], values["teacher_id"]),
                )
            self.refresh()
        except Exception as exc:
            show_error(self, exc)
