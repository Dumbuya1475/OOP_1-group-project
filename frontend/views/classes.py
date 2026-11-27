from PyQt6.QtWidgets import QPushButton,QHBoxLayout,QMessageBox,QDialog
from database import db
from .common import Page,EntityDialog
from frontend.services.auth import show_error


class ClassesPage(Page):
    def __init__(self,user):
        super().__init__("Classes","Set up class groups and assign their teachers.")
        bar=QHBoxLayout();button=QPushButton("+ Add class");button.clicked.connect(self.add);bar.addWidget(button)
        assign=QPushButton("Assign teacher");assign.clicked.connect(self.assign);bar.addWidget(assign);bar.addStretch();self.layout.addLayout(bar)
        self.grid=self.table(["Class","Academic year","Teachers","Students","Status"]);self.refresh()
    def refresh(self):
        try:
            rows=db.fetch_all("""SELECT c.*,COALESCE(string_agg(t.full_name,' / ' ORDER BY t.full_name),'Unassigned') teachers,
                (SELECT count(*) FROM students s WHERE s.class_id=c.class_id AND s.is_active) student_count
                FROM school_classes c LEFT JOIN class_teachers ct USING(class_id) LEFT JOIN teachers t USING(teacher_id)
                GROUP BY c.class_id ORDER BY c.academic_year DESC,c.class_name""")
            self.grid.setRowCount(len(rows))
            for i,r in enumerate(rows):
                for j,v in enumerate((r["class_name"],r["academic_year"],r["teachers"],r["student_count"],"Active" if r["is_active"] else "Inactive")):self.put(self.grid,i,j,v)
                self.grid.item(i,0).setData(256,r["class_id"])
        except Exception as exc:show_error(self,exc)
    def assign(self):
        row=self.grid.currentRow()
        if row<0:QMessageBox.information(self,"Select a class","Choose a class row first.");return
        class_id=self.grid.item(row,0).data(256)
        try:
            teachers=db.fetch_all("SELECT teacher_id,full_name FROM teachers WHERE is_active ORDER BY full_name")
            if not teachers:QMessageBox.information(self,"No teachers","Register a teacher first.");return
            options=[("Unassigned",None)]+[(t["full_name"],t["teacher_id"]) for t in teachers]
            current=db.fetch_one("SELECT teacher_id FROM class_teachers WHERE class_id=%s ORDER BY teacher_id LIMIT 1",(class_id,))
            dlg=EntityDialog("Assign class teacher",[("teacher_id","Teacher","combo",options)],{"teacher_id":current["teacher_id"] if current else None},self)
            if dlg.exec()!=QDialog.DialogCode.Accepted:return
            teacher_id=dlg.data()["teacher_id"]
            with db.connection() as conn,conn.cursor() as cur:
                cur.execute("DELETE FROM class_teachers WHERE class_id=%s",(class_id,))
                if teacher_id:cur.execute("INSERT INTO class_teachers(class_id,teacher_id) VALUES(%s,%s)",(class_id,teacher_id))
            self.refresh()
        except Exception as exc:show_error(self,exc)
    def add(self):
        try:
            teachers=db.fetch_all("SELECT teacher_id,full_name FROM teachers WHERE is_active ORDER BY full_name")
            options=[("Unassigned",None)]+[(t["full_name"],t["teacher_id"]) for t in teachers]
            dlg=EntityDialog("Add class",[("class_name","Class name","text",None),("academic_year","Academic year","text",None),("teacher_id","Teacher","combo",options)],parent=self)
            if dlg.exec()!=QDialog.DialogCode.Accepted:return
            v=dlg.data()
            if not v["class_name"] or not v["academic_year"]:QMessageBox.warning(self,"Required","Enter a class and academic year.");return
            row=db.execute("INSERT INTO school_classes(class_name,academic_year) VALUES(%s,%s) RETURNING class_id",(v["class_name"],v["academic_year"]),returning=True)
            if v["teacher_id"]:db.execute("INSERT INTO class_teachers(class_id,teacher_id) VALUES(%s,%s)",(row["class_id"],v["teacher_id"]))
            self.refresh()
        except Exception as exc:show_error(self,exc)
