from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
                             QHeaderView, QAbstractItemView, QDialog, QFormLayout, QLineEdit,
                             QComboBox, QDialogButtonBox, QStackedWidget, QPushButton, QSizePolicy)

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
        self._table_states = {}
        self.page_layout: QVBoxLayout = QVBoxLayout(self)
        self.page_layout.setContentsMargins(24, 26, 24, 28)
        self.page_layout.setSpacing(14)

        hero = QWidget()
        hero.setObjectName("pageHero")
        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(24, 15, 24, 15)
        hero_layout.setSpacing(18)
        copy = QVBoxLayout()
        copy.setSpacing(2)
        eyebrow = QLabel("CLASSTRACK  /  SCHOOL WORKSPACE")
        eyebrow.setObjectName("pageEyebrow")
        copy.addWidget(eyebrow)
        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        heading.setWordWrap(True)
        copy.addWidget(heading)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setObjectName("pageSubtitle")
            sub.setWordWrap(True)
            copy.addWidget(sub)
        hero_layout.addLayout(copy, 1)
        self.hero_actions = QHBoxLayout()
        self.hero_actions.setSpacing(8)
        hero_layout.addLayout(self.hero_actions)
        self.page_layout.addWidget(hero)

    def table(self, headers, parent_layout: QVBoxLayout | None = None):
        table = QTableWidget(0, len(headers))
        table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        table.setMinimumWidth(0)
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(42)
        table.setShowGrid(False)
        table.setWordWrap(False)
        table.setTextElideMode(Qt.TextElideMode.ElideRight)
        table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        table.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        empty_page = QWidget()
        empty_page.setObjectName("emptyState")
        empty_layout = QVBoxLayout(empty_page)
        empty_layout.setContentsMargins(24, 24, 24, 24)
        empty_layout.setSpacing(8)
        empty_layout.addStretch()
        title = QLabel("Nothing to show yet")
        title.setObjectName("emptyStateTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        detail = QLabel("Try changing your filters or add a record to get started.")
        detail.setObjectName("emptyStateHint")
        detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        detail.setWordWrap(True)
        empty_layout.addWidget(title)
        empty_layout.addWidget(detail)
        empty_layout.addStretch()

        states = QStackedWidget()
        states.setObjectName("tableStates")
        states.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        states.setMinimumWidth(0)
        states.addWidget(table)
        states.addWidget(empty_page)
        states.setCurrentWidget(table)
        target_layout = parent_layout if parent_layout is not None else self.page_layout
        target_layout.addWidget(states, 1)
        self._table_states[table] = (states, empty_page, title, detail)
        return table

    def set_table_empty(self, table, empty, title=None, hint=None):
        states, empty_page, title_label, hint_label = self._table_states[table]
        if title is not None:
            title_label.setText(title)
        if hint is not None:
            hint_label.setText(hint)
        states.setCurrentWidget(empty_page if empty else table)

    @staticmethod
    def make_filter_summary_label(text=""):
        label = QLabel(text)
        label.setObjectName("filterSummary")
        label.setMinimumWidth(0)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        return label

    def filter_toggle(self, panel):
        button = QPushButton("Filters")
        button.setObjectName("filterToggle")
        button.setCheckable(True)
        button.toggled.connect(panel.setVisible)
        button.toggled.connect(
            lambda visible: button.setText("Hide filters" if visible else "Filters")
        )
        panel.setVisible(False)
        return button

    @staticmethod
    def put(table,row,col,value):
        item=QTableWidgetItem("" if value is None else str(value))
        item.setData(Qt.ItemDataRole.UserRole,value)
        if value is not None:
            item.setToolTip(str(value))
        table.setItem(row,col,item)


class EntityDialog(QDialog):
    def __init__(self,title,fields,values=None,parent=None):
        super().__init__(parent)
        self.setObjectName("entityDialog")
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(470)
        self.inputs={}
        values=values or {}
        root=QVBoxLayout(self)
        root.setContentsMargins(24,22,24,20)
        root.setSpacing(12)
        heading=QLabel(title)
        heading.setObjectName("dialogTitle")
        root.addWidget(heading)
        hint=QLabel("Enter the details below, then save your changes.")
        hint.setObjectName("muted")
        root.addWidget(hint)
        form=QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form.setVerticalSpacing(10)
        form.setHorizontalSpacing(16)
        for key,label,kind,options in fields:
            if kind=="combo":
                widget=QComboBox()
                for display,value in options: widget.addItem(display,value)
                if key in values:
                    index=widget.findData(values[key])
                    if index>=0: widget.setCurrentIndex(index)
                widget.setMinimumHeight(40)
            else:
                widget=QLineEdit(str(values.get(key,"") or ""))
                widget.setMinimumHeight(40)
                if kind=="password":
                    widget.setEchoMode(QLineEdit.EchoMode.Password)
                    widget.setPlaceholderText("Leave blank to keep current password")
            label_widget=QLabel(label)
            label_widget.setObjectName("dialogFieldLabel")
            self.inputs[key]=widget
            form.addRow(label_widget,widget)
        root.addLayout(form)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName("primaryButton")
        buttons.button(QDialogButtonBox.StandardButton.Save).setDefault(True)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        root.addSpacing(4)
        root.addWidget(buttons)
        if self.inputs:
            next(iter(self.inputs.values())).setFocus()

    def data(self):
        return {k:(w.currentData() if isinstance(w,QComboBox) else w.text().strip()) for k,w in self.inputs.items()}
