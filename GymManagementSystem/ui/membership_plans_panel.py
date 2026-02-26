"""
Membership Plans Panel
"""
import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                             QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                             QFormLayout, QMessageBox, QDialogButtonBox, QSpinBox, QDoubleSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from models.membership_plans import get_all_plans, create_plan, update_plan, get_plan


PANEL_STYLE = """
    QWidget { background: #0f1114; }
    QLabel { color: #e0e0e0; }
    QLineEdit, QSpinBox, QDoubleSpinBox {
        padding: 8px; background: #1a1d23; color: #fff;
        border: 1px solid #252830; border-radius: 4px;
    }
    QPushButton { padding: 10px 20px; background: #00d4aa; color: #1a1d23;
        border: none; border-radius: 6px; font-weight: bold; }
    QPushButton:hover { background: #00f5c4; }
    QPushButton#secondary { background: #252830; color: #e0e0e0; }
    QTableWidget { background: #1a1d23; color: #e0e0e0; }
    QHeaderView::section { background: #252830; color: #00d4aa; padding: 10px; }
"""


class PlanFormDialog(QDialog):
    def __init__(self, parent=None, plan_data=None):
        super().__init__(parent)
        self.plan_data = plan_data
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle("Edit Plan" if self.plan_data else "Add Plan")
        self.setMinimumWidth(400)
        self.setStyleSheet(PANEL_STYLE)
        layout = QFormLayout(self)

        self.name = QLineEdit()
        self.name.setPlaceholderText("e.g. 1 Month Plan")
        layout.addRow("Plan Name *", self.name)

        self.duration = QSpinBox()
        self.duration.setMinimum(1)
        self.duration.setMaximum(24)
        self.duration.setSuffix(" months")
        layout.addRow("Duration *", self.duration)

        self.price = QDoubleSpinBox()
        self.price.setMinimum(0)
        self.price.setMaximum(999999)
        self.price.setPrefix("₱ ")
        layout.addRow("Price *", self.price)

        self.description = QLineEdit()
        self.description.setPlaceholderText("Optional description")
        layout.addRow("Description", self.description)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if self.plan_data:
            self.name.setText(self.plan_data.get('name', ''))
            self.duration.setValue(self.plan_data.get('duration_months', 1))
            self.price.setValue(self.plan_data.get('price', 0))
            self.description.setText(self.plan_data.get('description', ''))

    def get_data(self):
        return {
            'name': self.name.text().strip(),
            'duration_months': self.duration.value(),
            'price': self.price.value(),
            'description': self.description.text().strip()
        }


class MembershipPlansPanel(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(PANEL_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QHBoxLayout()
        title = QLabel("Membership Plans")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #e0e0e0;")
        header.addWidget(title)
        header.addStretch()
        add_btn = QPushButton("Add Plan")
        add_btn.clicked.connect(self.add_plan)
        header.addWidget(add_btn)
        layout.addLayout(header)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Plan", "Duration", "Price", "Description", "Actions"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.refresh()

    def refresh(self):
        plans = get_all_plans(active_only=False)
        self.table.setRowCount(len(plans))
        for i, p in enumerate(plans):
            self.table.setItem(i, 0, QTableWidgetItem(p.get('name', '')))
            self.table.setItem(i, 1, QTableWidgetItem(f"{p.get('duration_months', 0)} months"))
            self.table.setItem(i, 2, QTableWidgetItem(f"₱{p.get('price', 0):,.2f}"))
            self.table.setItem(i, 3, QTableWidgetItem(p.get('description', '')[:50] or '-'))
            edit_btn = QPushButton("Edit")
            edit_btn.setProperty("id", p['id'])
            edit_btn.clicked.connect(lambda c, pid=p['id']: self.edit_plan(pid))
            self.table.setCellWidget(i, 4, edit_btn)

    def add_plan(self):
        dlg = PlanFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name']:
                QMessageBox.warning(self, "Error", "Plan name required.")
                return
            create_plan(d['name'], d['duration_months'], d['price'], d['description'])
            QMessageBox.information(self, "Success", "Plan added.")
            self.refresh()

    def edit_plan(self, plan_id):
        p = get_plan(plan_id)
        if not p:
            return
        dlg = PlanFormDialog(self, dict(p))
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d['name']:
                QMessageBox.warning(self, "Error", "Plan name required.")
                return
            update_plan(plan_id, d['name'], d['duration_months'], d['price'], d['description'])
            QMessageBox.information(self, "Success", "Plan updated.")
            self.refresh()
