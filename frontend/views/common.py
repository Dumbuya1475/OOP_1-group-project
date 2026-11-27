from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
                             QHeaderView, QAbstractItemView, QDialog, QFormLayout, QLineEdit,
                             QComboBox, QDialogButtonBox)

STATUS_COLORS = {
    "Present": ("#DCFCE7", "#166534"),
    "Absent": ("#FEE2E2", "#991B1B"),
    "Late": ("#FEF3C7", "#92400E"),
    "Excused": ("#E0E7FF", "#3730A3"),
    "Exempted": ("#E0E7FF", "#3730A3"),
    "Submitted": ("#CCFBF1", "#115E59"),
    "Draft": ("#E2E8F0", "#475569"),
}


def color_cell(table, row, column, label):
    """Apply the shared status palette to a table cell."""
    palette = STATUS_COLORS.get(str(label))
    item = table.item(row, column)
    if item is not None and palette:
        item.setBackground(QColor(palette[0]))
        item.setForeground(QColor(palette[1]))
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)


class Page(QWidget):
    def __init__(self, title, subtitle=""):
        super().__init__()
        self.layout = QVBoxLayout(self); self.layout.setContentsMargins(30,25,30,25); self.layout.setSpacing(16)
        heading = QLabel(title); heading.setObjectName("pageTitle"); self.layout.addWidget(heading)
        if subtitle:
            sub = QLabel(subtitle); sub.setObjectName("muted"); self.layout.addWidget(sub)

    def table(self, headers):
        table = QTableWidget(0,len(headers)); table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True); table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.layout.addWidget(table,1)
        return table

    @staticmethod
    def put(table,row,col,value):
        item=QTableWidgetItem("" if value is None else str(value)); item.setData(Qt.ItemDataRole.UserRole,value); table.setItem(row,col,item)


class EntityDialog(QDialog):
    def __init__(self,title,fields,values=None,parent=None):
        super().__init__(parent); self.setWindowTitle(title); self.inputs={}; form=QFormLayout(self); values=values or {}
        for key,label,kind,options in fields:
            if kind=="combo":
                widget=QComboBox()
                for display,value in options: widget.addItem(display,value)
                if key in values:
                    index=widget.findData(values[key])
                    if index>=0: widget.setCurrentIndex(index)
            else:
                widget=QLineEdit(str(values.get(key,"") or ""))
                if kind=="password": widget.setEchoMode(QLineEdit.EchoMode.Password); widget.setPlaceholderText("Leave blank to keep current password")
            self.inputs[key]=widget; form.addRow(label,widget)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject); form.addRow(buttons)

    def data(self):
        return {k:(w.currentData() if isinstance(w,QComboBox) else w.text().strip()) for k,w in self.inputs.items()}
