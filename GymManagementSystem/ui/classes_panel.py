"""
Class Scheduling Panel
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                             QFormLayout, QMessageBox, QDialogButtonBox, QComboBox, QSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from models.classes import get_all_classes, create_class, get_class_registrations
from models.trainers import get_all_trainers


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QComboBox, QSpinBox {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTableWidget { background: #1a1d23; color: #e0e0e0; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class ClassFormDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Add Class")
        self.setMinimumWidth(450)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.name = QLineEdit()
        self.name.setPlaceholderText("e.g. Yoga Morning")
        layout.addRow("Class Name *", self.name)

        self.description = QLineEdit()
        layout.addRow("Description", self.description)

        self.trainer = QComboBox()
        self.trainer.addItem("-- Select Trainer --", None)
        for t in get_all_trainers():
            self.trainer.addItem(f"{t['first_name']} {t['last_name']}", t['id'])
        layout.addRow("Trainer", self.trainer)

        self.day = QComboBox()
        self.day.addItems(DAYS)
        layout.addRow("Day", self.day)

        self.start_time = QLineEdit()
        self.start_time.setPlaceholderText("HH:MM e.g. 09:00")
        layout.addRow("Start Time *", self.start_time)

        self.end_time = QLineEdit()
        self.end_time.setPlaceholderText("HH:MM e.g. 10:00")
        layout.addRow("End Time *", self.end_time)

        self.capacity = QSpinBox()
        self.capacity.setMinimum(1)
        self.capacity.setMaximum(100)
        self.capacity.setValue(20)
        layout.addRow("Capacity", self.capacity)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self):
        return {
            'name': self.name.text().strip(),
            'description': self.description.text().strip(),
            'trainer_id': self.trainer.currentData(),
            'schedule_day': self.day.currentText(),
            'start_time': self.start_time.text().strip(),
            'end_time': self.end_time.text().strip(),
            'capacity': self.capacity.value()
        }


class ClassesPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("Group Classes")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()
        add_btn = QPushButton("Add Class")
        add_btn.clicked.connect(self.add_class)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Class", "Trainer", "Day", "Time", "Capacity", "Registered"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.refresh()

    def refresh(self):
        classes = get_all_classes(active_only=False)
        self.table.setRowCount(len(classes))
        for i, c in enumerate(classes):
            self.table.setItem(i, 0, QTableWidgetItem(c.get('name', '')))
            self.table.setItem(i, 1, QTableWidgetItem(c.get('trainer_name', '') or '-'))
            self.table.setItem(i, 2, QTableWidgetItem(c.get('schedule_day', '')))
            self.table.setItem(i, 3, QTableWidgetItem(f"{c.get('start_time', '')} - {c.get('end_time', '')}"))
            regs = get_class_registrations(c['id'])
            self.table.setItem(i, 4, QTableWidgetItem(f"{len(regs)}/{c.get('capacity', 0)}"))
            self.table.setItem(i, 5, QTableWidgetItem(str(len(regs))))

    def add_class(self):
        dlg = ClassFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name'] or not d['start_time'] or not d['end_time']:
                QMessageBox.warning(self, "Error", "Name and times required.")
                return
            tid = d['trainer_id']
            create_class(
                d['name'], d['description'], tid,
                d['schedule_day'], d['start_time'], d['end_time'], d['capacity']
            )
            QMessageBox.information(self, "Success", "Class added.")
            self.refresh()
