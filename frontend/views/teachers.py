from PyQt6.QtWidgets import QHBoxLayout,QLineEdit,QPushButton,QMessageBox,QDialog
from database import db
from frontend.controllers.teacher_controller import TeacherController
from .common import Page,EntityDialog
from frontend.services.auth import password_hash,show_error


class TeachersPage(Page):
    def __init__(self,user):
        super().__init__("Teachers","Create teacher accounts and assign them to classes.")
        self.controller=TeacherController(db)
        bar=QHBoxLayout();self.search=QLineEdit();self.search.setPlaceholderText("Search teachers...");self.search.textChanged.connect(self.refresh);bar.addWidget(self.search,1)
        for label,fn in (("+ Add teacher",self.add),("Edit",self.edit),("Deactivate",self.deactivate)):
            b=QPushButton(label);b.clicked.connect(fn);bar.addWidget(b)
        self.layout.addLayout(bar);self.grid=self.table(["Teacher identity","Phone","Assigned classes"]);self.refresh()
    def refresh(self):
        try:
            teachers=self.controller.list_active(self.search.text())
            self.grid.setRowCount(len(teachers))
            for i,teacher in enumerate(teachers):
                self.put(self.grid,i,0,teacher.display_identity())
                self.put(self.grid,i,1,teacher.phone)
                self.put(self.grid,i,2," / ".join(teacher.class_names) or "Unassigned")
                self.grid.item(i,0).setData(256,teacher.teacher_id)
        except Exception as exc:show_error(self,exc)
    def selected(self):
        row=self.grid.currentRow();return self.grid.item(row,0).data(256) if row>=0 else None
    def form(self,record=None):
        fields=[("full_name","Full name","text",None),("email","Email","text",None),("phone","Phone","text",None),("password","Temporary password","password",None)]
        dlg=EntityDialog("Edit teacher" if record else "Register teacher",fields,record or {},self)
        if dlg.exec()!=QDialog.DialogCode.Accepted:return
        v=dlg.data()
        if not v["full_name"] or not v["email"] or (not record and len(v["password"])<8):
            QMessageBox.warning(self,"Check details","Name and email are required. New accounts need a password of at least 8 characters.");return
        if record:
            if v["password"]:db.execute("UPDATE teachers SET full_name=%s,email=%s,phone=%s,password_hash=%s WHERE teacher_id=%s",(v["full_name"],v["email"],v["phone"] or None,password_hash(v["password"]),record["teacher_id"]))
            else:db.execute("UPDATE teachers SET full_name=%s,email=%s,phone=%s WHERE teacher_id=%s",(v["full_name"],v["email"],v["phone"] or None,record["teacher_id"]))
        else:db.execute("INSERT INTO teachers(full_name,email,phone,password_hash) VALUES(%s,%s,%s,%s)",(v["full_name"],v["email"],v["phone"] or None,password_hash(v["password"])))
        self.refresh()
    def add(self):
        try:self.form()
        except Exception as exc:show_error(self,exc)
    def edit(self):
        ident=self.selected()
        if not ident:QMessageBox.information(self,"Select teacher","Choose a teacher row first.");return
        try:self.form(db.fetch_one("SELECT teacher_id,full_name,email,phone FROM teachers WHERE teacher_id=%s",(ident,)))
        except Exception as exc:show_error(self,exc)
    def deactivate(self):
        ident=self.selected()
        if ident and QMessageBox.question(self,"Deactivate teacher","The teacher will no longer be able to sign in.")==QMessageBox.StandardButton.Yes:
            try:db.execute("UPDATE teachers SET is_active=FALSE WHERE teacher_id=%s",(ident,));self.refresh()
            except Exception as exc:show_error(self,exc)
