"""
Trainers Management Panel
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                             QFormLayout, QMessageBox, QDialogButtonBox, QDateEdit)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

from models.trainers import get_all_trainers, add_trainer, update_trainer, get_trainer, get_trainer_members


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QDateEdit {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QTableWidget { background: #1a1d23; color: #e0e0e0; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class TrainerFormDialog(QDialog):
    def __init__(self, parent=None, trainer_data=None):
        super().__init__(parent)
        self.trainer_data = trainer_data
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Edit Trainer" if self.trainer_data else "Add Trainer")
        self.setMinimumWidth(400)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.email = QLineEdit()
        self.phone = QLineEdit()
        self.specialization = QLineEdit()
        self.hire_date = QDateEdit()
        self.hire_date.setCalendarPopup(True)
        layout.addRow("First Name *", self.first_name)
        layout.addRow("Last Name *", self.last_name)
        layout.addRow("Email", self.email)
        layout.addRow("Phone", self.phone)
        layout.addRow("Specialization", self.specialization)
        layout.addRow("Hire Date", self.hire_date)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if self.trainer_data:
            d = self.trainer_data
            self.first_name.setText(d.get('first_name', ''))
            self.last_name.setText(d.get('last_name', ''))
            self.email.setText(d.get('email', ''))
            self.phone.setText(d.get('phone', ''))
            self.specialization.setText(d.get('specialization', ''))
            if d.get('hire_date'):
                self.hire_date.setDate(QDate.fromString(d['hire_date'], "yyyy-MM-dd"))

    def get_data(self):
        return {
            'first_name': self.first_name.text().strip(),
            'last_name': self.last_name.text().strip(),
            'email': self.email.text().strip(),
            'phone': self.phone.text().strip(),
            'specialization': self.specialization.text().strip(),
            'hire_date': self.hire_date.date().toString("yyyy-MM-dd") if self.hire_date.date().year() > 1900 else '',
            'is_active': 1
        }


class TrainersPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("Trainers")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()
        add_btn = QPushButton("Add Trainer")
        add_btn.clicked.connect(self.add_trainer)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Name", "Phone", "Specialization", "Hire Date", "Members", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.refresh()

    def refresh(self):
        trainers = get_all_trainers(active_only=False)
        self.table.setRowCount(len(trainers))
        for i, t in enumerate(trainers):
            self.table.setItem(i, 0, QTableWidgetItem(f"{t.get('first_name', '')} {t.get('last_name', '')}"))
            self.table.setItem(i, 1, QTableWidgetItem(t.get('phone', '')))
            self.table.setItem(i, 2, QTableWidgetItem(t.get('specialization', '') or '-'))
            self.table.setItem(i, 3, QTableWidgetItem(t.get('hire_date', '') or '-'))
            members = get_trainer_members(t['id'])
            self.table.setItem(i, 4, QTableWidgetItem(str(len(members))))
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda c, tid=t['id']: self.edit_trainer(tid))
            self.table.setCellWidget(i, 5, edit_btn)

    def add_trainer(self):
        dlg = TrainerFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['first_name'] or not d['last_name']:
                QMessageBox.warning(self, "Error", "First and last name required.")
                return
            add_trainer(d)
            QMessageBox.information(self, "Success", "Trainer added.")
            self.refresh()

    def edit_trainer(self, trainer_id):
        t = get_trainer(trainer_id)
        if not t:
            return
        dlg = TrainerFormDialog(self, dict(t))
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['first_name'] or not d['last_name']:
                QMessageBox.warning(self, "Error", "First and last name required.")
                return
            update_trainer(trainer_id, d)
            QMessageBox.information(self, "Success", "Trainer updated.")
            self.refresh()
