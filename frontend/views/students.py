from PyQt6.QtWidgets import QHBoxLayout,QLineEdit,QPushButton,QMessageBox,QDialog
from database import db
from frontend.controllers.student_controller import StudentController
from .common import Page,EntityDialog
from frontend.services.auth import show_error


class StudentsPage(Page):
    def __init__(self,user):
        super().__init__("Students","Maintain the school register and keep student records up to date.")
        self.controller=StudentController(db)
        bar=QHBoxLayout();self.search=QLineEdit();self.search.setPlaceholderText("Search name or admission number...")
        self.search.textChanged.connect(self.refresh);bar.addWidget(self.search,1)
        for label,fn in (("+ Add student",self.add),("Edit",self.edit),("Deactivate",self.deactivate)):
            b=QPushButton(label);b.clicked.connect(fn);bar.addWidget(b)
        self.layout.addLayout(bar);self.grid=self.table(["Student identity","Class","Academic year","Student email","Student phone","Address","Guardian","Guardian phone"]);self.refresh()
    def refresh(self):
        try:
            students=self.controller.list_active(self.search.text())
            self.grid.setRowCount(len(students))
            for i,student in enumerate(students):
                for j,value in enumerate((student.display_identity(),student.class_name,student.academic_year,student.email,student.phone,student.address,student.guardian_name,student.guardian_phone)):
                    self.put(self.grid,i,j,value)
                self.grid.item(i,0).setData(256,student.student_id)
        except Exception as exc:show_error(self,exc)
    def selected(self):
        row=self.grid.currentRow();return self.grid.item(row,0).data(256) if row>=0 else None
    def form(self,record=None):
        classes=db.fetch_all("SELECT class_id,class_name,academic_year FROM school_classes WHERE is_active ORDER BY academic_year DESC,class_name")
        if not classes:QMessageBox.information(self,"No classes","Create a class before adding students.");return
        fields=[("admission_number","Admission number","text",None),("full_name","Full name","text",None),
            ("class_id","Class","combo",[(f"{c['class_name']} - {c['academic_year']}",c["class_id"]) for c in classes]),
            ("email","Student email (optional)","text",None),("phone","Student phone (optional)","text",None),
            ("address","Home address (optional)","text",None),
            ("guardian_name","Guardian name","text",None),("guardian_phone","Guardian phone","text",None)]
        dlg=EntityDialog("Edit student" if record else "Add student",fields,record,self)
        if dlg.exec()!=QDialog.DialogCode.Accepted:return
        v=dlg.data()
        if not v["admission_number"] or not v["full_name"]:QMessageBox.warning(self,"Required fields","Admission number and name are required.");return
        self.controller.save(v,record["student_id"] if record else None)
        self.refresh()
    def add(self):
        try:self.form()
        except Exception as exc:show_error(self,exc)
    def edit(self):
        ident=self.selected()
        if not ident:QMessageBox.information(self,"Select a student","Choose a student row first.");return
        try:self.form(self.controller.get_record(ident))
        except Exception as exc:show_error(self,exc)
    def deactivate(self):
        ident=self.selected()
        if not ident:QMessageBox.information(self,"Select a student","Choose a student row first.");return
        if QMessageBox.question(self,"Deactivate student","This hides the student from active registers. Attendance history is kept.")==QMessageBox.StandardButton.Yes:
            try:self.controller.deactivate(ident);self.refresh()
            except Exception as exc:show_error(self,exc)
